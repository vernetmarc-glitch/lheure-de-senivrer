#!/usr/bin/env python3
"""Théia : instantanés SWIFT de l'impact → données de la page (points, par matière).

    python3 assembler.py <dossier_run> <sortie> [n_page]

Sortie :
  theia.json      instants (heures après le contact), boîte de quantification, centre de la
                  Terre, analyse du satellite à chaque instant (amis-des-amis au-delà de la
                  limite de Roche, 2,9 R⊕), paramètres de l'impact ;
  theia_mat.bin   matière de chaque particule (u8 : 0 noyau de la Terre, 1 manteau de la
                  Terre, 2 noyau de Théia, 3 manteau de Théia) ;
  theia_NN.bin    positions : u32 par particule, x et y sur 11 bits, z sur 10 bits, dans
                  [−L, L] (km) ; 0xFFFFFFFF = hors de la boîte (non dessinée).
"""
import glob
import json
import os
import sys

import h5py
import numpy as np
from scipy.spatial import cKDTree

R_E = 6371.0           # km
M_LUNE = 7.342e22      # kg


def val(x):
    return float(np.array(x).ravel()[0])


def lit(fn):
    with h5py.File(fn, "r") as f:
        ul = val(f["Units"].attrs["Unit length in cgs (U_L)"]) * 1e-5       # km
        um = val(f["Units"].attrs["Unit mass in cgs (U_M)"]) * 1e-3         # kg
        ut = val(f["Units"].attrs["Unit time in cgs (U_t)"])
        box = np.array(f["Header"].attrs["BoxSize"]).ravel()[0]
        t = float(np.array(f["Header"].attrs["Time"]).ravel()[0]) * ut
        ids = np.array(f["PartType0/ParticleIDs"][()])
        o = np.argsort(ids)
        pos = (np.array(f["PartType0/Coordinates"][()])[o] - 0.5 * box) * ul
        m = np.array(f["PartType0/Masses"][()])[o] * um
        h = np.array(f["PartType0/SmoothingLengths"][()])[o] * ul
        mat = np.array(f["PartType0/MaterialIDs"][()])[o]
        return t, ids[o], pos, m, h, mat


def fof(pos, l):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    paires = cKDTree(pos).query_pairs(l, output_type="ndarray")
    n = len(pos)
    g = coo_matrix((np.ones(len(paires)), (paires[:, 0], paires[:, 1])), shape=(n, n)) if len(paires) else coo_matrix((n, n))
    return connected_components(g, directed=False)[1]


def main():
    run, sortie = sys.argv[1], sys.argv[2]
    os.makedirs(sortie, exist_ok=True)
    with open(os.path.join(run, "corps.json")) as f:
        corps = json.load(f)
    Nt = corps["N_cible_assise"]
    fichiers = sorted(glob.glob(os.path.join(run, "snapshots", "impact_*.hdf5")))
    if not fichiers:
        print("aucun instantané"); sys.exit(1)
    # instants retenus pour la page (heures après le contact)
    voulus = [h / 3 for h in range(-3, 25)] + [9.5 + 1.5 * k for k in range(10)] + [30.0, 36.0]
    dispo = {}
    for fn in fichiers:
        with h5py.File(fn, "r") as f:
            t = float(np.array(f["Header"].attrs["Time"]).ravel()[0]) * val(f["Units"].attrs["Unit time in cgs (U_t)"])
        dispo[fn] = (t - 3600.0) / 3600.0
    choix = []
    for h in voulus:
        fn = min(dispo, key=lambda k: abs(dispo[k] - h))
        if abs(dispo[fn] - h) < 0.05 and fn not in choix:
            choix.append(fn)
    instants, matos = [], None
    for k, fn in enumerate(choix):
        t, ids, pos, m, h, mat = lit(fn)
        if matos is None:
            theia = ids >= Nt
            noyau = mat == 402
            matos = (noyau & ~theia) * 0 + (~noyau & ~theia) * 1 + (noyau & theia) * 2 + (~noyau & theia) * 3
            matos.astype(np.uint8).tofile(os.path.join(sortie, "theia_mat.bin"))
            n_part = len(ids)
            mtot = float(m.sum())
        # centre de la Terre : centre de masse du fer à moins de 1,5 R⊕ de la médiane du fer
        fe = pos[mat == 402]
        c = np.median(fe, axis=0)
        for _ in range(5):
            sel = np.linalg.norm(fe - c, axis=1) < 1.5 * R_E
            c = fe[sel].mean(axis=0)
        rel = pos - c
        r = np.linalg.norm(rel, axis=1)
        # boîte de codage : tout ce que le cadre de la page peut montrer (au plus 20 R⊕ du centre de la Terre),
        # pas un centile (le 99,5e coupait Théia avant le choc et le bout du bras : bords droits à l'écran)
        L = float(min(max(np.abs(rel).max() * 1.001, 3 * R_E), 20 * R_E))
        q = np.clip(np.round((rel / L + 1) / 2 * np.array([2047, 2047, 1023])), 0, [2047, 2047, 1023]).astype(np.uint32)
        code = q[:, 0] | (q[:, 1] << 11) | (q[:, 2] << 22)
        code[(np.abs(rel) > L).any(axis=1)] = 0xFFFFFFFF
        nom = f"theia_{k:02d}.bin"
        code.astype("<u4").tofile(os.path.join(sortie, nom))
        # satellite : amas amis-des-amis au-delà de la limite de Roche (2,9 R⊕)
        dehors = r > 2.9 * R_E
        sat = {"masse_lunes": 0.0, "distance_RT": None, "part_theia": None, "n": 0}
        disque = float(m[dehors].sum() / M_LUNE)
        if dehors.sum() > 20:
            gr = fof(rel[dehors], 0.6 * float(np.median(h)))
            u, inv, cnt = np.unique(gr, return_inverse=True, return_counts=True)
            mg = np.bincount(inv, weights=m[dehors])
            j = int(np.argmax(mg))
            if cnt[j] >= 10:
                mm = inv == j
                cg = (rel[dehors][mm] * m[dehors][mm, None]).sum(0) / mg[j]
                sat = {"masse_lunes": float(mg[j] / M_LUNE), "distance_RT": float(np.linalg.norm(cg) / R_E),
                       "part_theia": float(m[dehors][mm][(ids[dehors][mm] >= Nt)].sum() / mg[j]), "n": int(cnt[j])}
        instants.append({"h": round((t - 3600.0) / 3600.0, 4), "fichier": nom, "L_km": L,
                         "centre_km": [float(x) for x in c], "hors_roche_lunes": disque, "satellite": sat})
        print(f"{instants[-1]['h']:6.2f} h  L = {L/R_E:5.1f} R⊕  hors Roche {disque:6.2f} M☾  satellite {sat}", flush=True)
    meta = {"n_particules": int(n_part), "masse_totale_kg": mtot, "rayon_terre_km": R_E,
            "materiaux": ["noyau de la Terre", "manteau de la Terre", "noyau de Théia", "manteau de Théia"],
            "codage": "u32 : x 11 bits, y 11 bits, z 10 bits, dans [−L, L] km autour du centre de la Terre ; 0xFFFFFFFF hors boîte",
            "impact": corps, "instants": instants,
            "source": "SWIFT (hydrodynamique SPH, Schaller et al. 2024) + WoMa/SEAGen (Ruiz-Bonilla et al. 2021 ; "
                      "Kegerreis et al. 2019), scénario de Kegerreis et al. 2022, ANEOS forstérite et Fe85Si15"}
    with open(os.path.join(sortie, "theia.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, separators=(",", ":"))
    print(len(instants), "instants publiés,", n_part, "particules")


if __name__ == "__main__":
    main()
