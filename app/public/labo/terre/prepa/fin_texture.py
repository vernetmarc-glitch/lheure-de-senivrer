"""Grain fin des terres du passé (vue rapprochée, ≈ 1 km par point).

Le passé n'a pas de photographie : à moins de 28 km, la page pose sur les couleurs de
l'époque les variations de luminance de la Terre réelle, prises dans Blue Marble NG à 15″
(≈ 463 m, juin 2004), rééchantillonnées sur une grille de 0,5 km (moyenne par aires, même pas
en kilomètres vers l'est et vers le nord), sur des régions sans champs cultivés :
  nu   : deux bandes de 1 024 × 512 km, déserts de montagne : Lob Nor et Altun Shan (depuis
         43° N, 86° E), Kopet-Dagh oriental, Khorassan et nord de l'Afghanistan (depuis 37° N,
         60° E) — choisies parmi seize bandes arides pour n'avoir ni champs, ni lacs, ni étendue
         lisse (sables du Tarim, ergs) : le moins contrasté de leurs carrés de 256 km l'est encore ;
  vert : forêt claire du miombo, Angola et Zambie (depuis 8° S, 20° E), 1 024 × 1 024 km.
Chaque région est réduite à son contraste local, ln(Y / Y lissé à σ = 9 km), Y luminance
linéaire ; lacs et névés écrêtés (ln borné à [-0,5 ; 0,4]) ; rendue raccordable (mélange avec
elle-même décalée d'une demi-période, contraste rétabli) et codée sur 8 bits :
v = 128 + 60 ln(rapport). Hypothèse affichée : le grain de la Terre actuelle, pas celui du
passé. Rien n'est normalisé par une statistique de l'image : le rapport est local.

Sortie : donnees/grain-fin.png (R : nu, G : vert), 2 048 × 2 048 (0,5 km, période 1 024 km).
Usage : python3 fin_texture.py <dossier des 8 tuiles Blue Marble> <dossier labo/terre>
"""
import math, pathlib, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

Image.MAX_IMAGE_PIXELS = None
SRC, LABO = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
N, KM = 2048, 0.5                                  # points, km par point
NATIF = 240                                        # px par degré de la source
_ouvertes = {}


def tuile(i, bande):
    nom = f"world.200406.3x21600x21600.{'ABCD'[i % 4]}{bande}.jpg"
    if nom not in _ouvertes:
        if len(_ouvertes) >= 2: _ouvertes.pop(next(iter(_ouvertes)))
        _ouvertes[nom] = Image.open(SRC / nom).convert("RGB")
    return _ouvertes[nom]


def region(lat_n, lon_o, haut_km):
    """Fenêtre de 1 024 km (est) × haut_km (sud) depuis le coin nord-ouest, grille de 0,5 km
    (peut chevaucher deux tuiles de la source en longitude)."""
    bande, lat0 = (1, 90) if lat_n > 0 else (2, 0)
    dlat = haut_km / 111.195
    dlon = N * KM / (111.195 * math.cos(math.radians(lat_n - dlat / 2)))
    y0, y1 = int((lat0 - lat_n) * NATIF), int((lat0 - lat_n + dlat) * NATIF)
    assert y1 <= 21600, "région hors de la bande"
    x0, x1 = int((lon_o + 180) * NATIF), int((lon_o + dlon + 180) * NATIF)
    morceaux = []
    for i in range(x0 // 21600, (x1 - 1) // 21600 + 1):
        a, b = max(x0, i * 21600) - i * 21600, min(x1, (i + 1) * 21600) - i * 21600
        morceaux.append(np.asarray(tuile(i, bande).crop((a, y0, b, y1))))
    brut = Image.fromarray(np.concatenate(morceaux, 1))
    return np.asarray(brut.resize((N, int(round(haut_km / KM))), Image.BOX)) / 255


def contraste(rgb):
    li = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    Y = li @ np.array([0.2126, 0.7152, 0.0722]) + 1e-3
    return np.log(Y / ndi.gaussian_filter(Y, 9.0 / KM, mode="reflect"))


def raccord(L):
    y = np.sin(np.pi * (np.arange(N) + .5) / N) ** 2
    m = np.outer(y, y)
    out = m * L + (1 - m) * np.roll(L, (N // 2, N // 2), (0, 1))
    return out / np.sqrt(m ** 2 + (1 - m) ** 2)


if __name__ == "__main__":
    sources = {"nu": [(43.0, 86.0), (37.0, 60.0)], "vert": [(-8.0, 20.0)]}
    canaux = []
    for nom, zones in sources.items():
        h = N * KM / len(zones)
        L = np.concatenate([contraste(region(la, lo, h)) for la, lo in zones], 0)
        L = raccord(np.clip(L, -0.5, 0.4))
        print(nom, "écart type ln(rapport)", round(float(L.std()), 3), "1er/99e c.", np.round(np.percentile(L, [1, 99]), 3), flush=True)
        canaux.append(np.clip(np.round(128 + 60 * L), 0, 255).astype(np.uint8))
    img = np.stack(canaux + [np.full((N, N), 128, np.uint8)], -1)
    Image.fromarray(img, "RGB").save(LABO / "donnees" / "grain-fin.png", optimize=True)
    print("grain-fin.png", (LABO / "donnees" / "grain-fin.png").stat().st_size // 1024, "Ko", flush=True)
