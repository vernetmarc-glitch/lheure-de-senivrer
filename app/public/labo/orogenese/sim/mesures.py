"""Mesures d'une coupe calculée (.npz) confrontées aux contrôles S7b, pour les balayages.
Usage : python3 mesures.py <coupe.npz> <nom> > mesures.json"""
import json, sys
import numpy as np

d = np.load(sys.argv[1]); T = d["t"]; z = d["topo"]; img = d["image"]; p = float(d["pas_km"]); pr = p / 2
su = {k: np.array(v, float) for k, v in json.loads(str(d["suivi"])).items()}
it = lambda t: int(np.argmin(abs(T - t)))
x = np.arange(z.shape[1]) * p
w = max(1, int(round(100 / p)))
mio = (T >= -23) & (T <= -5.3)
moy = [np.convolve(z[k], np.ones(w) / w, "valid").max() for k in np.nonzero(mio)[0]]
# océan ouvert : socle liguro-piémontais sous un fond à plus de 1 000 m
lit, dom = img % 8, img // 8
socle = (lit != 0) & (dom != 6)
isoc = np.argmax(socle, axis=1)
dsoc = np.take_along_axis(dom, isoc[:, None, :], 1)[:, 0, :]
xr = (np.arange(img.shape[2]) + 0.5) * pr
zr = np.array([np.interp(xr, x, zz) for zz in z])
oc = ((dsoc == 4) & (zr < -1000)).sum(1) * pr
ferm = next((float(T[k]) for k in range(len(T)) if oc[k] < 0.05 * oc[0]), None)
eu = (x > 100) & (x < su["Europe"][-1] + 200)
dA = su["Adria"] - su["Europe"]
print(json.dumps(dict(nom=sys.argv[2], moyenne_miocene_m=round(float(np.mean(moy))), sommet_miocene_m=round(float(z[mio].max())),
                      sommet_max_m=round(float(z.max())), fermeture_ma=ferm, ocean0_km=round(float(oc[0])),
                      europe_0_m=round(float(z[-1][eu].mean())), europe_0_min_m=round(float(z[-1][eu].min())),
                      conv_84_35=round(float(dA[0] - dA[it(-35)])), conv_35_0=round(float(dA[it(-35)] - dA[-1])),
                      chaine_0_m=round(float(np.convolve(z[-1], np.ones(w) / w, "valid").max())))))
