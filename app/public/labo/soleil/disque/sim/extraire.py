#!/usr/bin/env python3
"""Extrait chaque sortie Phantom du disque (gaz + poussière + étoile + planètes) en forme compacte.

    python3 extraire.py RUN SORTIE [--nettoie] [--sauf-plus-recente]

Pour chaque sortie `RUN/disque_NNNNN` pas encore extraite :
  - bilan sur TOUTES les particules : masses (gaz, poussière, puits), moment cinétique total ;
  - poussière : positions (UA, float32) de toutes les particules vivantes, identifiées par
    leur rang d'origine (NaN si accrétée) ;
  - gaz : positions et longueurs de lissage d'un sous-échantillon fixe (graine fixe) ;
  - puits (étoile + planètes) : position, vitesse, masse.
Écrit `SORTIE/instant_NNNNN.npz` et ajoute une ligne à `SORTIE/bilan.jsonl`.
"""
import argparse
import glob
import json
import os

import numpy as np
import sarracen

AN = 3.15576e7
UA = 1.495978707e13
N_GAZ = 16384


def lit(f):
    lu = sarracen.read_phantom(f, separate_types="all", ignore_inactive=False)
    p = lu[0].params
    gaz, pou, puits = None, None, None
    for x in lu:
        if "itype" in x.columns:
            it = int(x["itype"].iloc[0]) if len(x) else -1
            if it == 1:
                gaz = x
            elif it == int(p.get("idust", 7)):
                pou = x
        elif "maccreted" in x.columns or "hsoft" in x.columns:
            puits = x
    return p, gaz, pou, puits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run"); ap.add_argument("sortie")
    ap.add_argument("--nettoie", action="store_true")
    ap.add_argument("--sauf-plus-recente", action="store_true")
    ap.add_argument("--ecart-an", type=float, default=0.0,
                    help="n'écrit un instant que s'il suit le précédent d'au moins ECART_AN ans (sorties rapprochées)")
    a = ap.parse_args()
    os.makedirs(a.sortie, exist_ok=True)
    fichiers = sorted(glob.glob(os.path.join(a.run, "disque_[0-9][0-9][0-9][0-9][0-9]")))
    if a.sauf_plus_recente:
        fichiers = fichiers[:-1]
    for f in fichiers:
        num = f[-5:]
        dest = os.path.join(a.sortie, f"instant_{num}.npz")
        if os.path.exists(dest):
            if a.nettoie and f != fichiers[-1]:
                os.remove(f)
            continue
        if a.ecart_an > 0:
            deja = sorted(glob.glob(os.path.join(a.sortie, "instant_*.npz")))
            t_prec = float(np.load(deja[-1])["t"]) if deja else -1e30
            p0 = sarracen.read_phantom(f, separate_types=None)
            p0 = p0.params if hasattr(p0, "params") else p0[0].params
            if p0["time"] * p0["utime"] / AN - t_prec < a.ecart_an * 0.999:
                if a.nettoie and f != fichiers[-1]:
                    os.remove(f)
                continue
        p, gaz, pou, puits = lit(f)
        ua = p["udist"] / UA
        t_an = p["time"] * p["utime"] / AN
        mgaz = float(p["massoftype"]); mpou = float(p.get("massoftype_7", 0.0))
        # h < 0 : particule accrétée ou morte (Phantom) ; ignore_inactive=False garde l'ordre d'origine
        def vivants(x):
            return (x["h"].to_numpy() > 0) if x is not None else np.zeros(0, bool)
        vg, vp = vivants(gaz), vivants(pou)
        # sous-échantillon fixe du gaz, tiré une fois (graine fixe), sur l'ordre d'origine
        choix_f = os.path.join(a.sortie, "choix_gaz.npy")
        if os.path.exists(choix_f):
            choix = np.load(choix_f)
        else:
            rng = np.random.default_rng(20261130)
            choix = np.sort(rng.choice(len(gaz), size=min(N_GAZ, len(gaz)), replace=False))
            np.save(choix_f, choix)
        def xyz(x):
            return np.stack([x["x"].to_numpy(), x["y"].to_numpy(), x["z"].to_numpy()], 1) * ua
        pg = xyz(gaz)[choix].astype(np.float32); hg = (gaz["h"].to_numpy()[choix] * ua).astype(np.float32)
        pg[~vg[choix]] = np.nan
        pp = xyz(pou).astype(np.float32); pp[~vp] = np.nan
        s = puits
        S = np.stack([s["x"], s["y"], s["z"], s["vx"], s["vy"], s["vz"], s["m"]], 1).astype(np.float64)
        S[:, :3] *= ua
        # bilan : masse et moment cinétique (code), gaz + poussière + puits (orbital + spin)
        def L(x, m, v):
            r = np.stack([x["x"], x["y"], x["z"]], 1)[v]; u = np.stack([x["vx"], x["vy"], x["vz"]], 1)[v]
            return m * np.cross(r, u).sum(0)
        Lt = L(gaz, mgaz, vg) + L(pou, mpou, vp)
        for _, r in s.iterrows():
            Lt += r["m"] * np.cross([r["x"], r["y"], r["z"]], [r["vx"], r["vy"], r["vz"]])
            Lt += np.array([r.get("spinx", 0.0), r.get("spiny", 0.0), r.get("spinz", 0.0)])
        bil = {"num": int(num), "t_an": t_an, "m_gaz": mgaz * int(vg.sum()), "m_poussiere": mpou * int(vp.sum()),
               "m_puits": [float(m) for m in s["m"]], "masse": mgaz * int(vg.sum()) + mpou * int(vp.sum()) + float(s["m"].sum()),
               "Lx": float(Lt[0]), "Ly": float(Lt[1]), "Lz": float(Lt[2]),
               "n_gaz": int(vg.sum()), "n_poussiere": int(vp.sum())}
        np.savez_compressed(dest, t=t_an, gaz=pg, h_gaz=hg, poussiere=pp, puits=S,
                            m_gaz=mgaz, m_poussiere=mpou, taille_grain_cm=float(p["grainsize"] * p["udist"]))
        with open(os.path.join(a.sortie, "bilan.jsonl"), "a") as fb:
            fb.write(json.dumps(bil) + "\n")
        print(f"{os.path.basename(f)} : t = {t_an:.0f} ans, {bil['n_gaz']} gaz, {bil['n_poussiere']} poussière, "
              f"puits {[round(m, 5) for m in bil['m_puits']]}", flush=True)
        if a.nettoie and f != fichiers[-1]:
            os.remove(f)


if __name__ == "__main__":
    main()
