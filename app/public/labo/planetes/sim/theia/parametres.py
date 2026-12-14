#!/usr/bin/env python3
"""Fichiers de paramètres SWIFT (d'après les exemples planétaires de SWIFT, J. Kegerreis).

    python3 parametres.py assise <ic.hdf5> <nom> <adoucissement> <tables> > assise.yml
    python3 parametres.py impact <ic.hdf5> <nom> <adoucissement> <tables> <heures_max> > impact.yml

Unités internes : 1e24 g... (masse 1e27 g, longueur 1e8 cm = 1 000 km, vitesse 1e8 cm/s = 1 000 km/s,
temps en secondes). L'adoucissement gravitationnel vaut environ la distance minimale entre
particules (0,16 pour 1e5 particules, 0,11 pour 10^5,5).
"""
import sys

mode, ic, nom, eps, tables = sys.argv[1:6]
if mode == "assise":
    t_fin, snap = 10000, "    time_first: 0\n    delta_time: 2000\n"
    restart = "    enable: 0\n"
else:
    heures = float(sys.argv[6])
    # contact à 3 600 s ; sorties toutes les 10 min jusqu'à 8 h après le contact, puis toutes les 30 min
    t = list(range(0, 3600 + 8 * 3600 + 1, 600)) + list(range(3600 + 8 * 3600 + 1800, 3600 + 36 * 3600 + 1, 1800))
    with open(f"{nom}_sorties.txt", "w") as f:
        f.write("# Time\n" + "".join(f"{x}\n" for x in t))
    t_fin = 3600 + 36 * 3600
    snap = f"    output_list_on: 1\n    output_list: {nom}_sorties.txt\n"
    restart = f"    enable: 1\n    onexit: 1\n    max_run_time: {heures}\n    resubmit_on_exit: 0\n    delta_hours: 100\n"

print(f"""InternalUnitSystem:
    UnitMass_in_cgs:        1e27
    UnitLength_in_cgs:      1e8
    UnitVelocity_in_cgs:    1e8
    UnitCurrent_in_cgs:     1
    UnitTemp_in_cgs:        1
InitialConditions:
    file_name:  {ic}
    periodic:   0
TimeIntegration:
    time_begin:     0
    time_end:       {t_fin}
    dt_min:         0.000001
    dt_max:         1000
Snapshots:
    subdir:             snapshots
    basename:           {nom}
{snap}Statistics:
    time_first: 0
    delta_time: 1000
Restarts:
{restart}SPH:
    resolution_eta:     1.2348
    CFL_condition:      0.2
    h_max:              1.0
    viscosity_alpha:    1.5
Gravity:
    eta:                            0.025
    MAC:                            adaptive
    epsilon_fmm:                    0.001
    theta_cr:                       0.5
    max_physical_baryon_softening:  {eps}
Scheduler:
    max_top_level_cells:    64
EoS:
    planetary_use_ANEOS_forsterite:   1
    planetary_use_ANEOS_Fe85Si15:     1
    planetary_ANEOS_forsterite_table_file:  {tables}/ANEOS_forsterite_S19.txt
    planetary_ANEOS_Fe85Si15_table_file:    {tables}/ANEOS_Fe85Si15_S20.txt
""")
