"""Jonction avec le globe de labo/terre (S3/S3b), passage 12.

Entrées : les fichiers publiés de labo/terre sur main (copiés octet pour octet dans
donnees/terre/ : cles/P0000.png = PaleoDEM 0 Ma de Scotese & Wright 2018, codage 8 bits de
labo/terre ; surface-juin.jpg = Blue Marble, juin) ; relief SRTM15+ 0,1° (intermediaires).

Sorties :
  donnees/terre/P0000.png, donnees/terre/surface-juin.jpg  copies exactes (sha256 contrôlé, C48)
  donnees/relief25.u8.gz   relief des époques passées, nœuds 0,25° de labo/terre (1440 × 720,
                           ligne 0 au nord), codage u8 de la page ; signe FORCÉ sur celui du
                           PaleoDEM 0 Ma à chaque nœud : aujourd'hui, mêmes terres que labo/terre ;
                           sous le niveau actuel, la profondeur fine (2 m) de SRTM15+ dessine les
                           ponts de terre (Béringie, Sonde, Sahul, Doggerland).
  donnees/habite25.u16.gz  3 × 3 bits par nœud de 0,25° : mailles de 5' d'au moins 1 000
                           habitants en 2017 (HYDE), et la plus peuplée de chaque maille de 0,5° et que la grille de
                           0,25° de labo/terre laisse en mer (presqu'îles, îlots) ; la page y
                           ajoute la maille de 5' de chaque ville (Stadestér), là où elle la pose : la terre y est
                           ajoutée, sans quoi des villes côtières brilleraient en mer.
Usage : python3 jonction.py <dossier labo/terre/donnees de main>
"""
import gzip, shutil, sys, json, hashlib, pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

ICI = pathlib.Path(__file__).parent
DON = ICI.parent / 'donnees'
INTER = ICI / 'intermediaires'
src = pathlib.Path(sys.argv[1])
(DON / 'terre').mkdir(exist_ok=True)
for f, d in [('cles/P0000.png', 'P0000.png'), ('surface-juin.jpg', 'surface-juin.jpg')]:
    shutil.copyfile(src / f, DON / 'terre' / d)

def dec(c):   # codage des clés de labo/terre (manifeste : terre 7000 ; mer 9000, 1,5)
    c = c.astype(np.float64)
    return np.where(c >= 128, 10 + 7000 * ((c - 128) / 127) ** 2, -10 - 9000 * (np.clip(127 - c, 0, None) / 127) ** 1.5)

zP = dec(np.asarray(Image.open(DON / 'terre' / 'P0000.png'))[..., 0])
H, W = zP.shape
j, i = np.mgrid[:H, :W]
lat = 90 - (j + .5) * 180 / H; lon = -180 + (i + .5) * 360 / W
zs = np.load(INTER / 'relief_0p1.npz')['z'].astype(np.float64)       # 1800 × 3600, centres de 0,1°
def srtm(la, lo):
    return map_coordinates(zs, [np.clip((90 - la) / .1 - .5, 0, 1799), np.mod((lo + 180) / .1 - .5, 3600)], order=1, mode='grid-wrap')
z25 = srtm(lat, lon)
zm = np.where(zP > 0, np.maximum(z25, 1.0), np.minimum(z25, -1.0))

def code(z):   # codage u8 de la page (elevation() du shader)
    c = np.where(z <= -200, np.round((z + 11000) / 10800 * 39), np.where(z <= 50, np.round((z + 200) / 2 + 40),
                 np.round(166 + 89 * np.log1p((np.maximum(z, 50) - 50) / 50) / np.log(1 + 8800 / 50))))
    return np.clip(c, 0, 255).astype(np.uint8)
cz = code(zm)
# le code doit garder le signe de chaque nœud (−1 m → code 139 = −2 m ; +1 m → 140 = 0 m : on
# force +2 m sur terre pour que « z > niveau » tienne aujourd'hui)
cz = np.where(zP > 0, np.maximum(cz, 141), np.minimum(cz, 139)).astype(np.uint8)
open(DON / 'relief25.u8.gz', 'wb').write(gzip.compress(cz.tobytes(), 9))

# terres habitées que la grille de 0,25° laisse en mer
def terreP(la, lo):
    return map_coordinates(zP, [np.clip((90 - la) / .25 - .5, 0, H - 1), np.mod((lo + 180) / .25 - .5, W)], order=1, mode='grid-wrap') > 0
h = np.load(INTER / 'hyde_0p5.npz')
cel = h['cellules']; s = h['sous_2017'].astype(np.float64); ever = (h['pop'] > 0).any(axis=0)
ci, cj = cel // 720, cel % 720
q = np.arange(36); si, sj = q // 6, q % 6
LAT = 90 - ci[:, None] * .5 - (si[None, :] + .5) / 12; LON = -180 + cj[:, None] * .5 + (sj[None, :] + .5) / 12
ps = h['pop'][-1][:, None] * s / np.maximum(s.sum(axis=1, keepdims=True), 1e-9)
habite = ever[:, None] & (ps >= 1000)      # mailles de 5' d'au moins 1 000 habitants en 2017 (≈ 12 hab./km²)
mer = ~terreP(LAT, LON)
sel = habite & mer
# toute maille de 0,5° peuplée garde au moins sa maille de 5' la plus peuplée sur terre
sans = ever & mer.all(axis=1)
sel[np.nonzero(sans)[0], np.argmax(np.where(s > 0, s, -1)[sans], axis=1)] = True
bits = np.zeros((H, W), np.uint16)
la, lo = LAT[sel], LON[sel]
n_y = np.clip(((90 - la) / .25).astype(int), 0, H - 1); n_x = np.clip(((lo + 180) / .25).astype(int), 0, W - 1)
by = np.clip(((90 - la) / .25 - n_y) * 3, 0, 2.999).astype(int); bx = np.clip(((lo + 180) / .25 - n_x) * 3, 0, 2.999).astype(int)
np.bitwise_or.at(bits, (n_y, n_x), (1 << (by * 3 + bx)).astype(np.uint16))
open(DON / 'habite25.u16.gz', 'wb').write(gzip.compress(bits.tobytes(), 9))

# éclat de la surface la nuit : la photographie, éteinte d'un facteur fixe (constante de la page,
# calculée une fois sur les données sources, pas sur l'image rendue)
ph = (np.asarray(Image.open(DON / 'terre' / 'surface-juin.jpg').convert('RGB')) / 255.0) ** 2.2
Y = ph @ np.array([.2126, .7152, .0722])
info = {'grille': [W, H], 'mailles_ajoutees': int(sel.sum()), 'noeuds_bits': int((bits > 0).sum()),
        'luminance_mediane_terres_photo': float(np.median(Y[(zP > 0) & (np.abs(lat) < 60)])),
        'sha256': {f: hashlib.sha256(open(DON / 'terre' / f, 'rb').read()).hexdigest() for f in ['P0000.png', 'surface-juin.jpg']}}
json.dump(info, open(DON / 'terre' / 'jonction.json', 'w'), ensure_ascii=False, indent=1)
print(info)
