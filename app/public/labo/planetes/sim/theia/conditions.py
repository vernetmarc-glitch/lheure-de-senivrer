#!/usr/bin/env python3
"""Théia : planètes de départ (WoMa) pour la simulation SPH de l'impact (SWIFT).

    python3 conditions.py <N> <dossier>

D'après l'exemple DemoImpactInitCond de SWIFT (J. Kegerreis, scénario de Kegerreis et al.
2022, ApJL 937 L40) : proto-Terre de 0,887 M⊕ et Théia de 0,133 M⊕, noyau de Fe85Si15
(30 % de la masse) et manteau de forstérite (70 %), équations d'état ANEOS (Stewart 2019,
2020), profils adiabatiques, surface à 2 000 K. Particules de masses presque égales placées
par SEAGen (Kegerreis et al. 2019). Les deux corps sont ensuite « assis » isolément (SWIFT,
entropie fixée) avant l'impact.
"""
import json
import os
import sys

import numpy as np
import woma

N = int(float(sys.argv[1]))
D = sys.argv[2]
os.makedirs(D, exist_ok=True)
M_E, R_E = 5.9724e24, 6.3710e6
M_t, M_i = 0.887 * M_E, 0.133 * M_E

cible = woma.Planet(name="proto_terre", A1_mat_layer=["ANEOS_Fe85Si15", "ANEOS_forsterite"],
                    A1_T_rho_type=["adiabatic", "adiabatic"], M=M_t, A1_M_layer=[0.3 * M_t, 0.7 * M_t],
                    P_s=1e5, T_s=2000)
theia = woma.Planet(name="theia", A1_mat_layer=["ANEOS_Fe85Si15", "ANEOS_forsterite"],
                    A1_T_rho_type=["adiabatic", "adiabatic"], M=M_i, A1_M_layer=[0.3 * M_i, 0.7 * M_i],
                    P_s=1e5, T_s=2000)
woma.load_eos_tables(np.unique(np.append(cible.A1_mat_layer, theia.A1_mat_layer)))
cible.gen_prof_L2_find_R_R1_given_M1_M2(R_min=0.95 * R_E, R_max=1.05 * R_E)
theia.gen_prof_L2_find_R_R1_given_M1_M2(R_min=0.5 * R_E, R_max=0.6 * R_E)

pc = woma.ParticlePlanet(cible, 0.887 * N, seed=12345)
pi = woma.ParticlePlanet(theia, 0.133 * N, seed=23456)
conv = woma.Conversions(m=1e24, l=1e6, t=1)
pc.save(os.path.join(D, "cible.hdf5"), boxsize=10 * R_E, file_to_SI=conv, do_entropies=True)
pi.save(os.path.join(D, "theia.hdf5"), boxsize=10 * R_E, file_to_SI=conv, do_entropies=True)
with open(os.path.join(D, "corps.json"), "w") as f:
    json.dump({"N_cible": int(pc.N_particles), "N_theia": int(pi.N_particles),
               "R_cible": cible.R, "R_theia": theia.R, "R_noyau_cible": cible.A1_R_layer[0],
               "M_cible": M_t, "M_theia": M_i}, f)
print("cible", pc.N_particles, cible.R / R_E, "théia", pi.N_particles, theia.R / R_E)
