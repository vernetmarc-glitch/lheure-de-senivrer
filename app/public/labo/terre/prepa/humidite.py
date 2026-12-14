"""Couvert végétal du passé, calibré sur la Terre d'aujourd'hui (01/12/2026).

Hypothèse : la part verte d'un lieu dépend surtout de sa latitude (ceintures de pluie) et de la
part de mer qui l'entoure (apport d'humidité, continentalité). On la mesure sur la Terre actuelle
— Blue Marble NG de juin (vert : a* < -4, comme le contrôle C15) sur les terres de Natural Earth
1:50 m — en fonction de |latitude| (tranches de 5°) et de la part de mer à ≈ 640 et 1 600 km
(huit directions, poids 0,6 et 0,4, exactement ce que la page calcule sur le relief de l'époque).
La page applique cette table au relief du passé, multipliée par l'avancée de la végétation
terrestre (roche nue jusqu'à 470 Ma, verdissement de 420 à 300 Ma).

Sortie : donnees/couvert-table.json (lignes : |lat| 0–90° par 5°, colonnes : part de mer 0–1 par 0,1).
Usage : python3 prepa/humidite.py   (depuis labo/terre)
"""
import json, pathlib, importlib.util
import numpy as np
from PIL import Image

ICI = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("c", ICI / "controles.py"); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
bm = np.asarray(Image.open(ICI / "donnees" / "surface-juin.jpg").convert("RGB")).astype(float) / 255
terre = np.asarray(Image.open(ICI / "controles" / "terres-actuelles-ne50m.png")) > 127
H, W = terre.shape
lat = 90 - (np.arange(H) + .5) * 180 / H; lon = -180 + (np.arange(W) + .5) * 360 / W
LA, LO = np.meshgrid(np.radians(lat), np.radians(lon), indexing="ij")
P = np.stack([np.cos(LA) * np.cos(LO), np.cos(LA) * np.sin(LO), np.sin(LA)], -1)
est = np.stack([-np.sin(LO), np.cos(LO), np.zeros_like(LO)], -1); nord = np.cross(P, est)
def mer_en(Q):
    Q = Q / np.linalg.norm(Q, axis=-1, keepdims=True)
    la = np.degrees(np.arcsin(np.clip(Q[..., 2], -1, 1))); lo = np.degrees(np.arctan2(Q[..., 1], Q[..., 0]))
    j = np.clip(((90 - la) / 180 * H).astype(int), 0, H - 1); i = np.clip(((lo + 180) / 360 * W).astype(int), 0, W - 1)
    return ~terre[j, i]
mar = np.zeros((H, W))
for k in range(8):
    a = k * 0.7853982 + .39; d = np.cos(a) * est + np.sin(a) * nord
    mar += .6 * mer_en(P + .10 * d) + .4 * mer_en(P + .25 * d)
mar /= 8
L = C.lab(bm); vert = (L[..., 1] < -4) & (L[..., 0] < 80)
glace = L[..., 0] >= 80
sel = terre & ~glace
nl, nm = 18, 11
T = np.zeros((nl, nm)); N = np.zeros((nl, nm))
il = np.clip((np.abs(lat)[:, None] * np.ones((1, W)) / 5).astype(int), 0, nl - 1)
im = np.clip(np.round(mar * 10).astype(int), 0, nm - 1)
w = np.cos(LA)
np.add.at(T, (il[sel], im[sel]), (vert[sel] * w[sel])); np.add.at(N, (il[sel], im[sel]), w[sel])
# cases vides ou presque : la moyenne de la tranche de latitude (puis lissage léger)
moy = T.sum(1) / np.maximum(N.sum(1), 1e-9)
F = np.where(N > 2, T / np.maximum(N, 1e-9), moy[:, None])
from scipy import ndimage as ndi
F = ndi.gaussian_filter(F, (0.7, 0.8), mode="nearest")
F = np.maximum.accumulate(F, axis=1) * 0 + F   # pas de contrainte : on garde la mesure
print("part verte (lignes |lat| 0-85 par 5°, colonnes mer 0-1 par 0,1) :")
for r in range(nl): print(f"{r*5:3d}° " + " ".join(f"{x:4.2f}" for x in F[r]) + f"   n={N[r].sum():.0f}")
tot = (vert[sel] * w[sel]).sum() / w[sel].sum(); est_ = (F[il, im][sel] * w[sel]).sum() / w[sel].sum()
print(f"part verte des terres non glacées : mesurée {tot:.3f}, table {est_:.3f}")
(ICI / "donnees" / "couvert-table.json").write_text(json.dumps({"pasLat": 5, "pasMer": 0.1, "table": np.round(F, 3).tolist(),
    "source": "Blue Marble NG juin 2004 (a* < -4) sur les terres Natural Earth 1:50 m, |lat| × part de mer à 640 et 1 600 km"}))
