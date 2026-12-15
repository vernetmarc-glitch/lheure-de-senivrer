#!/usr/bin/env python3
"""Accrétion : un calcul REBOUND → données de la page (labo/planetes/donnees).

    python3 assembler.py <run> <sortie>            assemble un calcul
    python3 assembler.py --choisit <sortie> <run>…  assemble le meilleur d'un ensemble

Calendrier recalé (le calcul grossit les rayons : son temps propre n'est pas celui du
Système solaire). âge(τ) = 3,8 Ma + c·τ^p, temps comptés depuis les premiers solides
(inclusions réfractaires, 4 567,3 Ma, Connelly et al. 2012) :
  τ = 0                        ↔ 3,8 Ma : le gaz du disque est parti (Wang et al. 2017) ;
  la Terre a 63 % de sa masse  ↔ 11 Ma (accrétion de temps caractéristique ≈ 11 Ma,
                                  Yin et al. 2002, système Hf–W) ;
  dernier impact géant (Théia) ↔ 4,51 Ga, soit 57,3 Ma (Barboni et al. 2017).

Choix dans un ensemble : la Terre (corps le plus massif entre 0,8 et 1,25 UA) doit peser
0,9–1,1 M⊕ ; parmi ceux qui le font, celui dont Vénus et Mars ressemblent le plus aux
vraies (masses et distances). Le choix est écrit dans `accretion.json` (« choix »).
"""
import json
import math
import os
import sys

import numpy as np

AGE_GAZ, AGE_63, AGE_THEIA = 3.8e6, 11.0e6, 57.3e6
SEUIL_GEANT = 0.04          # M⊕ : impacteur compté comme « impact géant »


def charge(run):
    z = np.load(os.path.join(run, "etat.npz"))
    with open(os.path.join(run, "evenements.json")) as f:
        ev = json.load(f)
    return z["t"].astype(float), z["elem"].astype(np.float32), ev


def analyse(run):
    T, E, ev = charge(run)
    fin = E[-1]
    vivants = [i for i in range(10, E.shape[1]) if fin[i, 0] > 0]
    cand = [i for i in vivants if 0.8 <= fin[i, 1] <= 1.25]
    if not cand:
        return None
    terre = max(cand, key=lambda i: fin[i, 0])
    mT, aT = float(fin[terre, 0]), float(fin[terre, 1])
    interieurs = [i for i in vivants if fin[i, 1] < aT]
    exterieurs = [i for i in vivants if aT < fin[i, 1] < 2.0]
    venus = max(interieurs, key=lambda i: fin[i, 0]) if interieurs else None
    mars = max(exterieurs, key=lambda i: fin[i, 0]) if exterieurs else None
    m0 = float(np.sum(np.where(E[0, 10:, 1] > 2.0, E[0, 10:, 0], 0)))
    m1 = float(np.sum(np.where((fin[10:, 1] > 2.0) & (fin[10:, 0] > 0), fin[10:, 0], 0)))
    eE = ev.get("erreur_energie")
    ecart = 0.0
    ecart += abs(fin[venus, 0] - 0.815) + abs(fin[venus, 1] - 0.723) if venus is not None else 2.0
    ecart += 2 * abs(fin[mars, 0] - 0.107) + abs(fin[mars, 1] - 1.524) if mars is not None else 1.0
    return {"run": run, "terre": terre, "mT": mT, "aT": aT, "n_final": len(vivants), "menage": m1 / max(m0, 1e-9),
            "venus": venus, "mars": mars, "ecart": ecart, "t_fin": float(T[-1]),
            "eE": eE, "venus_m": float(fin[venus, 0]) if venus is not None else None,
            "venus_a": float(fin[venus, 1]) if venus is not None else None,
            "mars_m": float(fin[mars, 0]) if mars is not None else None, "mars_a": float(fin[mars, 1]) if mars is not None else None,
            "ok": 0.9 <= mT <= 1.1 and 0.85 <= aT <= 1.15 and len(vivants) <= 6 and m1 <= 0.2 * m0
                  and eE is not None and eE <= 1e-3}


def origines(E, ev, T):
    """Origine moyenne (UA, pondérée par la masse) de la matière de chaque corps, à chaque sortie."""
    n = E.shape[1]
    a0 = E[0, :, 1].astype(float).copy()
    comp = {i: {i: float(E[0, i, 0])} for i in range(n) if E[0, i, 0] > 0}
    evs = sorted([e for e in ev["evenements"] if e["type"] == "fusion"], key=lambda e: e["t"])
    O = np.zeros(E.shape[:2], dtype=np.float32)
    j = 0
    for k, t in enumerate(T):
        while j < len(evs) and evs[j]["t"] <= t:
            r, a = evs[j]["reste"], evs[j]["absorbe"]
            if r in comp and a in comp:
                for kk, v in comp.pop(a).items():
                    comp[r][kk] = comp[r].get(kk, 0.0) + v
            j += 1
        for i, c in comp.items():
            m = sum(c.values())
            O[k, i] = sum(a0[kk] * v for kk, v in c.items()) / m if m > 0 else a0[i]
    return O


def assemble(run, sortie, choix=None):
    T, E, ev = charge(run)
    info = analyse(run)
    terre = info["terre"]
    evts = ev["evenements"]
    # Théia : dernier impacteur ≥ 0,04 M⊕ tombé sur la Terre (sur sa branche principale)
    sur_terre = [e for e in evts if e["type"] == "fusion" and e["reste"] == terre and e["m_absorbe"] >= SEUIL_GEANT]
    theia = max(sur_terre, key=lambda e: e["t"])
    # masse de la Terre au fil du calcul → 63 %
    mT = E[:, terre, 0]
    k63 = int(np.argmax(mT >= 0.63 * mT[-1]))
    tau63, tauT = max(float(T[k63]), 1.0), float(theia["t"])
    if tauT / tau63 >= 1.5:
        p = math.log((AGE_THEIA - AGE_GAZ) / (AGE_63 - AGE_GAZ)) / math.log(tauT / tau63)
    else:
        p = 1.0
    c = (AGE_THEIA - AGE_GAZ) / tauT ** p
    age = lambda tau: AGE_GAZ + c * max(tau, 0.0) ** p
    # instants retenus : log en τ, plus les sorties qui encadrent chaque événement
    idx = set(np.unique(np.round(np.geomspace(1, len(T) - 1, 420)).astype(int)).tolist()) | {0, len(T) - 1}
    for e in evts:
        k = int(np.searchsorted(T, e["t"]))
        idx |= {max(k - 1, 0), min(k, len(T) - 1)}
    idx = sorted(idx)
    O = origines(E, ev, T)
    D = np.concatenate([E[idx, :, :7], O[idx, :, None]], axis=2).astype("<f4")
    os.makedirs(sortie, exist_ok=True)
    D.tofile(os.path.join(sortie, "accretion.bin"))
    fin = E[-1]
    planetes = []
    for i in range(10, E.shape[1]):
        if fin[i, 0] > 0:
            planetes.append({"id": i, "m": round(float(fin[i, 0]), 4), "a": round(float(fin[i, 1]), 4),
                             "e": round(float(fin[i, 2]), 4)})
    noms = {info["terre"]: "Terre"}
    if info["venus"] is not None:
        noms[info["venus"]] = "Vénus"
    if info["mars"] is not None:
        noms[info["mars"]] = "Mars"
    for pl in planetes:
        pl["nom"] = noms.get(pl["id"])
    meta = {
        "description": "Accrétion des planètes telluriques, calcul REBOUND (MERCURIUS), rayons grossis, calendrier recalé.",
        "graine": ev["graine"], "grossi": ev["grossi"], "modele": ev.get("modele", "mmsn"), "n_embryons": ev["n_embryons"],
        "m_embryons_initiale": ev["m_embryons_initiale"], "erreur_energie": ev["erreur_energie"],
        "t_calcul_fin": float(T[-1]),
        "fichier": "accretion.bin", "n_id": int(E.shape[1]), "n_champs": 8,
        "champs": ["m (M⊕)", "a (UA)", "e", "i (rad)", "Ω (rad)", "ω (rad)", "M (rad)", "origine (UA)"],
        "instants": [round(float(T[k]), 3) for k in idx],
        "ages": [round(age(float(T[k])), 1) for k in idx],
        "calendrier": {"age_gaz_fin": AGE_GAZ, "age_63": AGE_63, "age_theia": AGE_THEIA, "p": p, "c": c,
                       "tau_63": tau63, "tau_theia": tauT,
                       "sources": ["Connelly et al. 2012 (âge des premiers solides)", "Wang et al. 2017 (gaz parti à 3,8 Ma)",
                                   "Yin et al. 2002 (Hf–W, ≈ 11 Ma)", "Barboni et al. 2017 (Lune à 4,51 Ga)"]},
        "evenements": [dict(e, age=round(age(e["t"]), 1)) for e in evts],
        "terre": {"id": terre, "m_finale": round(float(fin[terre, 0]), 4), "a_finale": round(float(fin[terre, 1]), 4),
                  "theia": {"age": round(age(tauT), 1), "t": tauT, "id": theia["absorbe"], "m": theia["m_absorbe"],
                            "m_terre_avant": theia["m_reste"], "v_sur_vesc": theia["v_sur_vesc"]}},
        "geantes": [{"id": 1, "nom": "Jupiter"}, {"id": 2, "nom": "Saturne"}],
        "planetes": planetes,
        "menage": info["menage"],
        "choix": choix,
        "hypotheses": ["rayons des corps grossis (collisions plus rapides), calendrier recalé sur les âges publiés",
                       (("anneau de 2 M⊕ de corps égaux entre 0,7 et 1,0 UA (Hansen 2009), " if ev.get("modele") == "anneau" else "")
                        + "disque tronqué par le grand virement de bord de Jupiter (Walsh et al. 2011) ; ceinture primitive 2–3 UA, "
                        f"Σ = {str(ev.get('sigma', 7.1)).replace('.', ',')} g/cm² (r/1 UA)^-1,5 appauvrie ×4"
                        if str(ev.get("modele", "")).startswith("anneau") else
                        f"Σ solides = {str(ev.get('sigma', 10.0)).replace('.', ',')} g/cm² (r/1 UA)^-1,5"
                        + (" (nébuleuse de masse minimale, Hayashi 1981)" if abs(ev.get("sigma", 10.0) - 7.1) < 0.01 else "")
                        + ", appauvrie ×4 au-delà de 1,2 UA (Walsh et al. 2011 ; Hansen 2009)"),
                       "fusion parfaite à chaque collision",
                       ("Jupiter et Saturne excentriques, e = 0,1 (« EEJS », Raymond et al. 2009)"
                        if str(ev.get("modele", "")).endswith("eejs") else "Jupiter et Saturne sur leurs orbites actuelles")]
                      + (["anneau de 1,8 M⊕ (36 corps égaux) entre 0,7 et 1,0 UA (Hansen 2009)"]
                         if str(ev.get("modele", "")).startswith("anneau-") else [])
                      + (["région de Mars appauvrie : 0,15 M⊕ en 6 embryons entre 1,15 et 1,75 UA (Izidoro et al. 2014)"]
                         if "queue" in str(ev.get("modele", "")) else []),
    }
    with open(os.path.join(sortie, "accretion.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{run} : Terre {meta['terre']['m_finale']} M⊕ à {meta['terre']['a_finale']} UA ; Théia {theia['m_absorbe']:.3f} M⊕ "
          f"à τ = {tauT:,.0f} ans ; p = {p:.3f} ; {len(idx)} instants ; {len(planetes)} corps")


def main():
    if sys.argv[1] == "--choisit":
        sortie, runs = sys.argv[2], sys.argv[3:]
        res = [r for r in (analyse(x) for x in runs) if r is not None]
        for r in sorted(res, key=lambda r: (not r["ok"], r["ecart"])):
            print(f"{r['run']}: Terre {r['mT']:.3f} M⊕ à {r['aT']:.3f} UA, {r['n_final']} corps, reste au-delà de 2 UA {100*r['menage']:.0f} %, "
                  f"écart {r['ecart']:.2f}, énergie {r['eE']:.1e}, Vénus {r['venus_m']} M⊕ à {r['venus_a']} UA, Mars {r['mars_m']} M⊕ à {r['mars_a']} UA, "
              f"t {r['t_fin']:,.0f} ans, {'retenu possible' if r['ok'] else 'non'}")
        bons = sorted(res, key=lambda r: (not r["ok"], r["ecart"]))
        if not bons:
            sys.exit(1)
        b = bons[0]
        assemble(b["run"], sortie, choix={"run": os.path.basename(b["run"].rstrip("/")),
                                          "ensemble": [os.path.basename(r["run"].rstrip("/")) for r in res],
                                          "critere": "Terre 0,9–1,1 M⊕ à 0,85–1,15 UA ; ≤ 6 corps ; ménage ≥ 80 % ; énergie à 1e-3 ; puis Vénus et Mars les plus proches des vraies"})
    else:
        assemble(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()
