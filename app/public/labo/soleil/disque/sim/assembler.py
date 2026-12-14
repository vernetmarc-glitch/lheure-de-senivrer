#!/usr/bin/env python3
"""Assemble les données publiées du disque à partir des instants extraits.

    python3 assembler.py EXTRAIT SORTIE [--instants 20] [--n-gaz 8192]

Sorties (`SORTIE/`) :
  disque.json          méta-données, bilans, instants (temps, étoile et planètes, codage) ;
  paquet_disque_KK.bin  pour chaque instant, à la suite : poussière (positions uint16 × 3,
                        puis log h uint8), gaz (idem). Positions relatives à l'étoile, en UA,
                        codées sur [−L, L] ; 0 = particule absente (accrétée).
Les longueurs de lissage h (UA) sont la demi-distance au 32ᵉ voisin parmi les points
publiés de la même espèce : la page dessine des noyaux de largeur physique.
"""
import argparse
import glob
import json
import os

import numpy as np
from scipy.spatial import cKDTree

LOG_H = (-2.0, 3.0)
KVOIS = 32
PAR_PAQUET = 5


def code_pos(p, L):
    q = np.zeros(p.shape, np.uint16)
    ok = ~np.isnan(p[:, 0])
    q[ok] = np.clip(np.round(32768 + p[ok] / L * 32767), 1, 65535).astype(np.uint16)
    return q, ok


def code_h(p, ok):
    c = np.zeros(len(p), np.uint8)
    if ok.sum() > KVOIS + 1:
        d, _ = cKDTree(p[ok]).query(p[ok], k=KVOIS + 1)
        h = np.maximum(d[:, -1] / 2, 1e-2)
        c[ok] = np.clip(np.round(1 + 254 * (np.log10(h) - LOG_H[0]) / (LOG_H[1] - LOG_H[0])), 1, 255).astype(np.uint8)
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("extrait"); ap.add_argument("sortie")
    ap.add_argument("--instants", type=int, default=20)
    ap.add_argument("--n-gaz", type=int, default=8192)
    a = ap.parse_args()
    fichiers = sorted(glob.glob(os.path.join(a.extrait, "instant_*.npz")))
    if len(fichiers) < 2:
        raise SystemExit("moins de deux instants extraits : rien à publier")
    bilan = [json.loads(l) for l in open(os.path.join(a.extrait, "bilan.jsonl"))]
    bilan = list({b["num"]: b for b in bilan}.values())
    bilan.sort(key=lambda b: b["num"])
    ts = np.array([float(np.load(f)["t"]) for f in fichiers])
    # instants régulièrement espacés dans le temps simulé (premier et dernier compris)
    cibles = np.linspace(ts[0], ts[-1], min(a.instants, len(fichiers)))
    choix = sorted({int(np.argmin(np.abs(ts - c))) for c in cibles})
    os.makedirs(a.sortie, exist_ok=True)
    instants, paquets = [], {}
    n_d = n_g = None
    for j, i in enumerate(choix):
        z = np.load(fichiers[i])
        S = z["puits"]
        etoile = S[np.argmax(S[:, 6]), :3]
        pd = z["poussiere"].astype(np.float64) - etoile
        pg = z["gaz"][: a.n_gaz].astype(np.float64) - etoile
        n_d, n_g = len(pd), len(pg)
        tout = np.concatenate([pd, pg])
        L = float(np.nanmax(np.abs(tout))) * 1.001 if np.isfinite(tout).any() else 1.0
        qd, okd = code_pos(pd, L); qg, okg = code_pos(pg, L)
        hd, hg = code_h(pd, okd), code_h(pg, okg)
        bloc = qd.astype("<u2").tobytes() + hd.tobytes() + qg.astype("<u2").tobytes() + hg.tobytes()
        nom = f"paquet_disque_{j // PAR_PAQUET:02d}.bin"
        octet = sum(len(b) for b in paquets.get(nom, []))
        paquets.setdefault(nom, []).append(bloc)
        instants.append({"t": float(z["t"]), "num": int(os.path.basename(fichiers[i])[8:13]), "L": L,
                         "puits": [{"x": float(s[0] - etoile[0]), "y": float(s[1] - etoile[1]), "z": float(s[2] - etoile[2]),
                                    "m": float(s[6])} for s in S],
                         "fichier": nom, "octet": octet,
                         "n_poussiere": int(okd.sum()), "n_gaz": int(okg.sum())})
    for nom, blocs in paquets.items():
        with open(os.path.join(a.sortie, nom), "wb") as f:
            for b in blocs:
                f.write(b)
    z0 = np.load(fichiers[0])
    src = {
            "code": "Phantom (Price et al. 2018, PASA 35, e031), SPH à deux fluides gaz + poussière (Laibe & Price 2012)",
            "phantom": os.environ.get("PHANTOM_SHA", "?"),
            "modele": "d'après Dipierro et al. 2015 (MNRAS 453, L73), HL Tauri : trois planètes enfouies",
            "etoile_Msol": 1.0,
            "planetes": "0,36 ; 0,49 ; 1,0 MJ à 13,2 ; 32,3 ; 68,8 UA (rapports de masses de Dipierro et al. 2015)",
            "disque": "gaz 0,005 M☉, Σ ∝ R⁻¹ de 6 à 120 UA, H/R = 0,065 à 10 UA, T ∝ R^−½, α ≈ 0,005",
            "poussiere": (f"galets de {float(z0['taille_grain_cm']) * 10:.1f}".replace('.', ',') + " mm, 1 % de la masse du gaz"),
    }
    meta = {
        "version": 1,
        "source": src,
        **({"source": {**src, **json.loads(os.environ["MODELE_DISQUE"])}} if os.environ.get("MODELE_DISQUE") else {}),
        "unites": {"longueur": "UA", "temps": "an (depuis l'insertion des planètes)", "masse": "M☉"},
        "n_poussiere": n_d, "n_gaz": n_g,
        "m_poussiere": float(z0["m_poussiere"]), "m_gaz_particule": float(z0["m_gaz"]),
        "fraction_gaz_publiee": a.n_gaz / max(bilan[0]["n_gaz"], 1),
        "codage_h": {"log_min": LOG_H[0], "log_max": LOG_H[1], "voisins": KVOIS},
        "instants": instants,
        "bilan": bilan,
    }
    with open(os.path.join(a.sortie, "disque.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False)
    print(f"{len(instants)} instants publiés (t = {instants[0]['t']:.0f} → {instants[-1]['t']:.0f} ans), "
          f"{n_d} grains, {n_g} points de gaz ; paquets : {sorted(paquets)}")


if __name__ == "__main__":
    main()
