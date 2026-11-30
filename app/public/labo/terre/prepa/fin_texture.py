"""Grain fin des terres du passé (vue rapprochée, ≈ 1 km par point).

Le passé n'a pas de photographie : à moins de 28 km, la page pose sur les couleurs de
l'époque les variations de luminance de la Terre réelle, prises dans Blue Marble NG à
1/90° (tuiles publiées de donnees/fin, juin 2004) sur deux régions sans champs cultivés :
  nu   : Hoggar, Tassili, Aïr (17–28,5° N, 0,5–12° E), roche et ergs ;
  vert : forêt claire du miombo, Angola et Zambie (8–19° S, 20–31° E), végétation naturelle.
Chaque région (1 024 × 1 024 points ≈ 1 100 km) est réduite à son contraste local :
ln(Y / Y lissé à σ = 10 km), Y luminance linéaire ; puis rendue raccordable (mélange avec
elle-même décalée d'une demi-période, contraste rétabli) et codée sur 8 bits :
v = 128 + 60 ln(rapport). Hypothèse affichée : le grain de la Terre actuelle, pas celui du
passé. Rien n'est normalisé par une statistique de l'image : le rapport est local.

Sortie : donnees/grain-fin.png (R : nu, G : vert), 1 024 × 1 024.
Usage : python3 fin_texture.py <dossier labo/terre>
"""
import pathlib, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

LABO = pathlib.Path(sys.argv[1]); FIN = LABO / "donnees" / "fin"
N = 1024


def mosaique(lat_n, lon_o):
    """Assemble les tuiles de 5° autour du coin nord-ouest (lat_n, lon_o), découpe N × N."""
    r0, c0 = int((90 - lat_n) // 5), int((lon_o + 180) // 5)
    m = np.zeros((4 * 450, 4 * 450, 3))
    for dr in range(4):
        for dc in range(4):
            f = FIN / f"{r0 + dr}-{c0 + dc}.webp"
            if not f.exists(): raise SystemExit(f"tuile absente {f.name}")
            m[dr * 450:(dr + 1) * 450, dc * 450:(dc + 1) * 450] = np.asarray(Image.open(f).convert("RGB")) / 255
    oy, ox = int(((90 - lat_n) - r0 * 5) * 90), int(((lon_o + 180) - c0 * 5) * 90)
    return m[oy:oy + N, ox:ox + N]


def contraste(rgb):
    li = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    Y = li @ np.array([0.2126, 0.7152, 0.0722]) + 1e-3
    return np.log(Y / ndi.gaussian_filter(Y, 9.0, mode="reflect"))


def raccord(L):
    y = np.sin(np.pi * (np.arange(N) + .5) / N) ** 2
    m = np.outer(y, y)
    out = m * L + (1 - m) * np.roll(L, (N // 2, N // 2), (0, 1))
    return out / np.sqrt(m ** 2 + (1 - m) ** 2)


canaux = []
for nom, (la, lo) in (("nu", (28.5, 0.5)), ("vert", (-8.0, 20.0))):
    L = raccord(contraste(mosaique(la, lo)))
    print(nom, "écart type ln(rapport)", round(float(L.std()), 3), "1er/99e c.", np.round(np.percentile(L, [1, 99]), 3))
    canaux.append(np.clip(np.round(128 + 60 * L), 0, 255).astype(np.uint8))
img = np.stack(canaux + [np.full((N, N), 128, np.uint8)], -1)
Image.fromarray(img, "RGB").save(LABO / "donnees" / "grain-fin.png", optimize=True)
print("grain-fin.png", (LABO / "donnees" / "grain-fin.png").stat().st_size // 1024, "Ko")
