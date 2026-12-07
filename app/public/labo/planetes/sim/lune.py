#!/usr/bin/env python3
"""La Lune s'en va : modèle de marées recalé (chantier S2, N6).

    python3 app/public/labo/planetes/sim/lune.py    → donnees/lune.json

Loi des marées : da/dt = k(t) · a^(−11/2) (couple de marée d'un retard constant, Darwin ;
MacDonald 1964). L'efficacité k(t) n'est pas constante : l'océan actuel est proche d'une
résonance (Farhat et al. 2022), et prolonger le taux d'aujourd'hui en arrière ferait naître
la Lune il y a 1,5 Ga seulement. On recale donc log k(t), linéaire par morceaux dans le temps,
pour que la distance passe par les points publiés :

  aujourd'hui   a = 384 400 km, da/dt = 3,82 cm/an          (tirs laser, Dickey et al. 1994)
  0,62 Ga       a = 0,965 a₀                               (Williams 2000, Elatina–Reynella)
  1,4 Ga        a = 341 000 km  (jour de 18,7 h)           (Meyers & Malinverno 2018)
  2,46 Ga       a = 321 800 km  (jour de 16,9 h)           (Lantink et al. 2022)
  4,51 Ga       a = 3,5 rayons terrestres, la Lune vient de se former (Barboni et al. 2017 pour
                l'âge ; Canup 2004 pour la distance) — hypothèse.

Durée du jour : moment cinétique du couple Terre–Lune conservé (moment d'inertie de la Terre
constant, couple de marée solaire négligé : hypothèses). Il redonne, sans recalage, 18,7 h à
1,4 Ga et 16,9 h à 2,46 Ga, comme les mesures cyclostratigraphiques.
"""
import json
import math
import os

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(os.path.dirname(ICI), "donnees", "lune.json")

G = 6.674e-11
M_T, M_L = 5.9722e24, 7.342e22
R_T = 6.371e6
C_T = 0.3307 * M_T * R_T ** 2          # moment d'inertie polaire de la Terre
AN = 3.15576e7
OMEGA0 = 7.2921159e-5                   # rotation sidérale actuelle (rad/s)
A0 = 384_400e3                          # distance moyenne actuelle (m)
DADT0 = 0.0382                          # m/an (3,82 cm/an)
MU = M_T * M_L / (M_T + M_L)
L_TOT = C_T * OMEGA0 + MU * math.sqrt(G * (M_T + M_L) * A0)

T_LUNE = 4.51e9                         # âge de la Lune (ans avant aujourd'hui), Barboni et al. 2017
ANCRES = [  # (temps avant aujourd'hui en années, distance en m, source)
    (0.62e9, 0.965 * A0, "Williams 2000"),
    (1.40e9, 341_000e3, "Meyers & Malinverno 2018"),
    (2.46e9, 321_800e3, "Lantink et al. 2022"),
    (T_LUNE, 3.5 * R_T, "hypothèse (Canup 2004)"),
]


def jour(a):
    """Durée du jour solaire (h) pour une distance a (m), moment cinétique conservé."""
    om = (L_TOT - MU * math.sqrt(G * (M_T + M_L) * a)) / C_T
    sid = 2 * math.pi / om
    an_s = 365.25636 * 86400
    return sid / (1 - sid / an_s) / 3600


def mois(a):
    return 2 * math.pi * math.sqrt(a ** 3 / (G * (M_T + M_L))) / 86400


def main():
    # y = a^(13/2) ; dy/dτ = −(13/2) k(τ), τ = temps avant aujourd'hui (ans)
    k0 = DADT0 * A0 ** 5.5
    noeuds_t, noeuds_lk = [0.0], [math.log(k0)]
    y0 = A0 ** 6.5

    def integrale(t0, lk0, t1, lk1):
        # ∫ exp(lk0 + (lk1 − lk0)(τ − t0)/(t1 − t0)) dτ
        d = lk1 - lk0
        if abs(d) < 1e-12:
            return math.exp(lk0) * (t1 - t0)
        return (t1 - t0) * (math.exp(lk1) - math.exp(lk0)) / d

    y = y0
    for t1, a1, _ in ANCRES:
        cible = a1 ** 6.5
        t0, lk0 = noeuds_t[-1], noeuds_lk[-1]
        bas, haut = lk0 - 30, lk0 + 30
        for _ in range(200):
            m = 0.5 * (bas + haut)
            if y - 6.5 * integrale(t0, lk0, t1, m) > cible:
                bas = m
            else:
                haut = m
        lk1 = 0.5 * (bas + haut)
        y = y - 6.5 * integrale(t0, lk0, t1, lk1)
        noeuds_t.append(t1); noeuds_lk.append(lk1)

    def a_de(tau):
        yy = y0
        for (t0, lk0, t1, lk1) in zip(noeuds_t, noeuds_lk, noeuds_t[1:], noeuds_lk[1:]):
            if tau <= t0:
                break
            te = min(tau, t1)
            lke = lk0 + (lk1 - lk0) * (te - t0) / (t1 - t0)
            yy -= 6.5 * integrale(t0, lk0, te, lke)
        return max(yy, 0.0) ** (1 / 6.5)

    # échantillonnage : serré juste après la formation (la Lune file), puis régulier
    dt_form = np.concatenate([[0.0], np.logspace(0, math.log10(T_LUNE), 520)])
    taus = sorted(set([max(T_LUNE - d, 0.0) for d in dt_form] + list(np.linspace(0, T_LUNE, 300))))
    taus = np.array(sorted(taus, reverse=True))
    table = []
    for tau in taus:
        a = a_de(tau)
        table.append([float(tau), round(a / 1e3, 3), round(jour(a), 4), round(mois(a), 5)])
    verif = {
        "a_aujourdhui_km": a_de(0) / 1e3,
        "dadt_aujourdhui_cm_an": 100 * (a_de(0) - a_de(1e5)) / 1e5,
        "jour_aujourdhui_h": jour(A0),
        "jour_1_4Ga_h": jour(a_de(1.4e9)),
        "jour_2_46Ga_h": jour(a_de(2.46e9)),
        "jour_0_62Ga_h": jour(a_de(0.62e9)),
        "jour_formation_h": jour(a_de(T_LUNE)),
    }
    sortie = {
        "description": "Distance Terre–Lune et durée du jour, modèle de marées recalé (da/dt = k(t) a^-11/2, "
                       "log k linéaire par morceaux), moment cinétique Terre–Lune conservé.",
        "colonnes": ["temps_avant_aujourdhui_an", "distance_km", "jour_h", "mois_sideral_j"],
        "age_lune_an": T_LUNE,
        "dadt_aujourdhui_cm_an": DADT0 * 100,
        "ancres": [{"t_an": 0.0, "a_km": A0 / 1e3, "source": "Dickey et al. 1994 (tirs laser), 3,82 cm/an"}]
                  + [{"t_an": t, "a_km": a / 1e3, "source": s} for t, a, s in ANCRES],
        "noeuds_log_k": [[t, lk] for t, lk in zip(noeuds_t, noeuds_lk)],
        "hypotheses": ["moment d'inertie de la Terre constant", "couple de marée solaire négligé",
                       "orbite circulaire dans le plan de l'équateur", "distance initiale 3,5 rayons terrestres"],
        "verification": verif,
        "table": table,
    }
    os.makedirs(os.path.dirname(SORTIE), exist_ok=True)
    with open(SORTIE, "w", encoding="utf-8") as f:
        json.dump(sortie, f, ensure_ascii=False, separators=(",", ":"))
    print(json.dumps(verif, indent=1), len(table), "lignes")


if __name__ == "__main__":
    main()
