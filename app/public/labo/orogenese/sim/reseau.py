"""Tracés des grands affluents alpins, lus sur le relief publié (ETOPO1, NOAA) : entre des lieux connus de chaque
vallée (villes, confluents), le chemin de moindre altitude (coût (z + 100 m)², skimage.graph) — le fond de la vallée,
lacs compris —, lissé sur 3 nœuds (sans escalier de la grille, sans couper les coudes des confluents).

Sortie : reel/reseau.json — {nom: {"trace": [[lon, lat], ...] de l'amont vers l'aval}}. Calcul déterministe, fait
une fois ; vallees.py le lit.
Usage : python3 reseau.py
"""
import json, os
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
# (nom, lieux de l'amont vers l'aval : lon, lat)
AFFLUENTS = [
    ("Rhône supérieur", [(7.99, 46.32), (7.36, 46.23), (7.07, 46.10), (7.00, 46.22), (6.92, 46.39), (6.15, 46.21),
                         (5.83, 46.11), (5.83, 45.96), (5.78, 45.85), (5.76, 45.70), (5.62, 45.64), (5.40, 45.85),
                         (5.21, 45.78), (4.95, 45.79), (4.85, 45.76)]),
    ("Arve", [(6.87, 45.92), (6.63, 45.94), (6.58, 46.06), (6.41, 46.08), (6.15, 46.20)]),
    ("Fier", [(6.13, 45.90), (6.03, 45.90), (5.94, 45.87), (5.83, 45.96)]),
    ("Leysse et lac du Bourget", [(5.92, 45.57), (5.87, 45.65), (5.86, 45.75), (5.79, 45.81)]),
    ("Cluse de Chambéry", [(5.92, 45.57), (5.98, 45.52), (6.05, 45.49)]),
    ("Isère (Tarentaise)", [(6.77, 45.62), (6.65, 45.56), (6.53, 45.485), (6.45, 45.58), (6.39, 45.67)]),
    ("Arc", [(6.67, 45.20), (6.47, 45.22), (6.35, 45.28), (6.30, 45.36), (6.26, 45.52), (6.20, 45.55)]),
    ("Romanche", [(6.03, 45.055), (5.84, 45.06), (5.77, 45.08), (5.70, 45.12)]),
    ("Drac", [(6.08, 44.68), (5.95, 44.82), (5.70, 44.95), (5.67, 45.06), (5.70, 45.12), (5.70, 45.19)]),
    ("Drôme", [(5.37, 44.75), (5.20, 44.70), (5.02, 44.73), (4.80, 44.77)]),
    ("Durance", [(6.64, 44.90), (6.50, 44.56), (6.05, 44.46), (5.94, 44.195), (5.79, 43.83), (5.66, 43.70),
                 (5.04, 43.84), (4.85, 43.92)]),
    ("Doire baltée", [(6.97, 45.79), (7.32, 45.737), (7.61, 45.75), (7.80, 45.60), (7.88, 45.47)]),
    ("Doire ripaire", [(6.83, 45.03), (7.05, 45.14), (7.40, 45.08), (7.68, 45.07)]),
]


def main():
    from skimage.graph import route_through_array
    R = np.load(os.path.join(ICI, "reel", "etopo1_cadre.npz"))
    lat, lon, z = R["lat"], R["lon"], R["z"].astype(float)
    cout = (np.maximum(z, 0) + 100.0) ** 2
    out = {}
    for nom, lieux in AFFLUENTS:
        ij = [(int(np.argmin(abs(lat - la))), int(np.argmin(abs(lon - lo)))) for lo, la in lieux]
        chemin = [ij[0]]
        for a, b in zip(ij[:-1], ij[1:]):
            p, _ = route_through_array(cout, a, b, fully_connected=True, geometric=True)
            chemin += [tuple(q) for q in p[1:]]
        p = np.array([[lon[j], lat[i]] for i, j in chemin], float)
        if len(p) > 6:
            q = p.copy()
            q[1:-1] = np.array([np.convolve(p[:, k], np.ones(3) / 3, "valid") for k in (0, 1)]).T
            p = q
        zf = [z[i, j] for i, j in chemin]
        out[nom] = dict(trace=[[round(float(a_), 4), round(float(b_), 4)] for a_, b_ in p])
        print(f"{nom} : {len(p)} nœuds, fond {zf[0]:.0f} → {zf[-1]:.0f} m, point le plus haut {max(zf):.0f} m")
    json.dump(out, open(os.path.join(ICI, "reel", "reseau.json"), "w"), ensure_ascii=False)


if __name__ == "__main__":
    main()
