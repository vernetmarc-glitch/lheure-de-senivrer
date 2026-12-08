#!/usr/bin/env python3
"""Conditions initiales de l'impact à partir des deux corps assis (d'après SWIFT, exemple
DemoImpactInitCond, J. Kegerreis).

    python3 impact_ci.py <dossier> <angle_deg> <v_sur_vesc> <cible_assise.hdf5> <theia_assise.hdf5>

Théia part une heure avant le contact, sur l'orbite qui la mène au contact avec l'angle et
la vitesse demandés (en vitesse d'évasion mutuelle). Repère du centre de masse.
"""
import json
import os
import sys

import h5py
import numpy as np
import woma

D, B, V, FC, FI = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]
M_E, R_E = 5.9724e24, 6.3710e6


def val(x):
    return float(np.array(x).ravel()[0])


def lit(fn):
    with h5py.File(fn, "r") as f:
        conv = woma.Conversions(m=val(f["Units"].attrs["Unit mass in cgs (U_M)"]) * 1e-3,
                                l=val(f["Units"].attrs["Unit length in cgs (U_L)"]) * 1e-2,
                                t=val(f["Units"].attrs["Unit time in cgs (U_t)"]))
        pos = (np.array(f["PartType0/Coordinates"][()]) - 0.5 * f["Header"].attrs["BoxSize"]) * conv.l
        return (pos, np.array(f["PartType0/Masses"][()]) * conv.m,
                np.array(f["PartType0/SmoothingLengths"][()]) * conv.l,
                np.array(f["PartType0/Densities"][()]) * conv.rho,
                np.array(f["PartType0/Pressures"][()]) * conv.P,
                np.array(f["PartType0/InternalEnergies"][()]) * conv.u,
                np.array(f["PartType0/MaterialIDs"][()]))


with open(os.path.join(D, "corps.json")) as f:
    corps = json.load(f)
pt, mt, ht, rt, Pt, ut, it = lit(FC)
pi, mi, hi, ri, Pi, ui, ii = lit(FI)
Mt, Mi = mt.sum(), mi.sum()
# rayons des profils WoMa, comme l'exemple de SWIFT (1,000 et 0,566 R⊕)
Rt, Ri = corps["R_cible"], corps["R_theia"]
pt -= pt.mean(0); pi -= pi.mean(0)
xi, vi = woma.impact_pos_vel_b_v_c_t(b=np.sin(B * np.pi / 180), v_c=V, units_v_c="v_esc", t=3600,
                                     R_t=Rt, R_i=Ri, M_t=Mt, M_i=Mi)
xc = (Mi * np.asarray(xi)) / (Mt + Mi)
vc = (Mi * np.asarray(vi)) / (Mt + Mi)
pos = np.append(pt - xc, pi + xi - xc, axis=0)
vel = np.append(np.zeros_like(pt) - vc, np.zeros_like(pi) + vi - vc, axis=0)
with h5py.File(os.path.join(D, "impact.hdf5"), "w") as f:
    woma.save_particle_data(f, A2_pos=pos, A2_vel=vel, A1_m=np.append(mt, mi), A1_h=np.append(ht, hi),
                            A1_rho=np.append(rt, ri), A1_P=np.append(Pt, Pi), A1_u=np.append(ut, ui),
                            A1_mat_id=np.append(it, ii), boxsize=100 * R_E,
                            file_to_SI=woma.Conversions(m=1e24, l=1e6, t=1))
corps.update({"N_cible_assise": int(len(mt)), "N_theia_assise": int(len(mi)), "angle_deg": B, "v_sur_vesc": V,
              "R_cible_assise": float(Rt), "R_theia_assise": float(Ri), "t_avant_contact_s": 3600})
with open(os.path.join(D, "corps.json"), "w") as f:
    json.dump(corps, f)
print("impact :", len(mt), "+", len(mi), "particules ; R", Rt / R_E, Ri / R_E)
