"""Bilan hors navigateur de la mécanique (S3b) : lit le paquet de la page (donnees/) et
estime, sans le rendu WebGL, ce que mesureront C13 (réunions) et C14 (montagnes).
Diagnostic seulement : les contrôles qui font foi sont ceux de controles.py sur la page servie.

Usage : python3 bilan.py <donnees> [t1 t2 ...]
"""
import sys, json, pathlib
import numpy as np
from PIL import Image
from scipy import ndimage

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent)); sys.path.insert(0, str(ICI.parent.parent))
from cuire import decoder, xyz, qrot, Grille
from controles import composantes

D = pathlib.Path(sys.argv[1])
man = json.loads((D / "manifeste.json").read_text()); S = man["segments"]["C"]
g = Grille(man["W"]); N = g.H * g.W
p1 = np.asarray(Image.open(D / S["points"][0])).astype(np.int64)
p2 = np.asarray(Image.open(D / S["points"][1])).astype(np.int64)
drap = p1[..., 2].ravel(); pts = (drap & 4) > 0; croute = (drap & 2) > 0
row = (p2[..., 0] + 256 * p2[..., 1]).ravel(); deb = p2[..., 2].ravel() * S["pasDebut"]
q = np.fromfile(D / S["rot"], "<i2").astype(np.float64).reshape(S["rangees"], S["cols"], 4) / 32767
imgs = {}


def elev(t):
    m = S["meca"]; f = min(max((t - m["t0"]) / m["pas"], 0), m["n"] - 1); k0 = int(f); k1 = min(k0 + 1, m["n"] - 1)
    def cle(k):
        fi = k // 3
        if fi not in imgs: imgs[fi] = np.asarray(Image.open(D / m["fichiers"][fi])).astype(np.int64)
        return decoder(imgs[fi][..., k % 3]).ravel()
    return (1 - (f - k0)) * cle(k0) + (f - k0) * cle(k1)


gv = xyz(g.lat.ravel(), g.lon.ravel())
L = p1.shape[0] // g.H; gvp = np.concatenate([gv] * L)          # couches de points
W = np.cos(np.radians(g.lat))


def carte(t, avec_actuel=False):
    """Élévation à l'instant t comme la page la cumule : chaque point vivant (croûte née,
    poids lissé sur ±20 Ma) ajoute son élévation au pixel où il tombe ; moyenne pondérée ;
    pixels sans point : océan (-4 200 m). Avec avec_actuel : position actuelle moyenne."""
    e = elev(t)
    a = min(max((t - S["effacement"][0]) / (S["effacement"][1] - S["effacement"][0]), 0), 1); a = a * a * (3 - 2 * a)
    vie = np.clip((deb - t) / 40 + .5, 0, 1); vie = vie * vie * (3 - 2 * vie); vie[~croute] = 0
    typeA = (drap & 1) > 0
    w = np.where(typeA, np.maximum(vie, 1 - a), vie * a) * pts
    k = np.clip((t - S["t0"]) / S["pasRot"], 0, S["cols"] - 1); c0 = int(k); c1 = min(c0 + 1, S["cols"] - 1); f = k - c0
    idx = np.where(w > 0)[0]
    a_, b_ = q[row[idx], c0], q[row[idx], c1]; b_ = np.where(((a_ * b_).sum(-1) < 0)[:, None], -b_, b_)
    qq = (1 - f) * a_ + f * b_; qq /= np.linalg.norm(qq, axis=1, keepdims=True)
    j, i = g.indices(qrot(qq, gvp[idx])); pix = j * g.W + i
    sw = np.bincount(pix, weights=w[idx], minlength=N)
    sh = np.bincount(pix, weights=w[idx] * e[idx], minlength=N)
    out = np.where(sw > 1e-6, sh / np.maximum(sw, 1e-9), -4000.0).reshape(g.H, g.W)
    # trous d'un pixel entre points voisins : le noyau de la page les couvre
    vu = sw.reshape(g.H, g.W) > 1e-6
    for _ in range(1):
        s_ = ndimage.uniform_filter(np.where(vu, out, 0.0), 3); n_ = ndimage.uniform_filter(vu * 1.0, 3)
        out = np.where(vu, out, np.where(n_ > 0.2, s_ / np.maximum(n_, 1e-9), out)); vu = vu | (n_ > 0.2)
    if not avec_actuel: return out
    act = np.stack([np.bincount(pix, weights=w[idx] * gvp[idx][:, c], minlength=N) for c in range(3)], -1)
    nn = np.linalg.norm(act, axis=1); propre = gv.copy(); ok = nn > 1e-9
    propre[ok] = act[ok] / nn[ok, None]
    return out, propre.reshape(g.H, g.W, 3)


def bloc(t):
    m = carte(t) > -200
    lab, n = composantes(m)
    a = np.bincount(lab[m].ravel(), weights=W[m].ravel())
    return float(a.max() / a.sum()) if a.sum() else 0.0


if __name__ == "__main__":
    out = {}
    for nom, a_, b_ in (("Nuna", 1650, 1450), ("Rodinia", 950, 750)):
        r = [(t, bloc(t)) for t in range(a_, b_ - 1, -20) if t <= S["t1"]]
        out[nom] = r
        print(nom, " ".join(f"{t}:{p*100:.0f}%" for t, p in r), flush=True)
    for nom, la, lo, tp in (("Grenville", 46, -76, 1050), ("Nuna", None, None, 1600)):
        r = []
        for t in range(tp + 40, tp - 191, -10):
            if t > S["t1"]: continue
            c, act = carte(t, True)
            if la is None: z_ = c.ravel()
            else:
                cc = act @ xyz(la, lo); z_ = c[np.arccos(np.clip(cc, -1, 1)) * 6371 < 400]
            r.append((t, float(z_.max()), float(np.percentile(z_, 90))))
        print(nom, "(max/90e c., comme C14)", " ".join(f"{t}:{mx:.0f}/{p9:.0f}" for t, mx, p9 in r), flush=True)
    # hypsométrie (C33, revue du 08/12) : part des terres au-dessus de 2 000 et 4 500 m, latitude
    # médiane des hautes terres ; Terre actuelle : ≈ 11 % et ≈ 1,5 % (Tibet)
    r = []
    for t in (1600, 1400, 1200, 1000, 900, 750, 700, 650, 620, 600, 580, 560):
        if t > S["t1"]: continue
        c = carte(t); terre_ = c > 0; ht = c > 4500; lat = np.broadcast_to(g.lat, c.shape)
        sw = (W * terre_).sum() or 1
        r.append(f"{t}:{(W*(c>2000)).sum()/sw*100:.1f}/{(W*ht).sum()/sw*100:.1f}%"
                 + (f"@{np.median(np.abs(lat[ht])):.0f}°" if ht.any() else ""))
    print("Hypsométrie (> 2 000 / > 4 500 m, |lat| médiane des > 4 500 m)", " ".join(r), flush=True)
