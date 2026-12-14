"""Bords de croûte fractals du segment C (chantier S3b, C34 ; revue d'usage du 08/12).

Les polygones du modèle de plaques de Cao et al. 2024 (croûte continentale, dates de naissance,
plaques) ont des bords rectilignes de centaines de kilomètres : de 1,6 à 1 Ga, ils se lisaient
en trapèzes d'océan aux bords droits au milieu des continents (C34 : 17–21 % des bords de croûte
en segments droits de 500 km, 3,8 % aujourd'hui). Une vraie marge continentale est découpée à
toutes les échelles (rifts, promontoires, golfes : Mandelbrot 1967 ; dimension ≈ 1,2).

Ce script déplace ces bords d'un champ fractal porté par la croûte, sans rien changer au modèle
mécanique (hypothèse de forme, signalée) : chaque pixel actuel de la première couche de points
prend la croûte, la date de naissance et le relief mécanique du pixel décalé d'un vecteur D(p)
(deux composantes tangentes, mouvement brownien fractionnaire, H = 0,6, longueurs d'onde de 40 à
1 000 km, écart type SIGMA km par composante). Les bords de croûte, de naissance et de plaque
(pour la croûte qui ne vient pas du PaleoDEM de 540 Ma) deviennent fractals ; l'intérieur des
morceaux n'est que légèrement déformé.

Ce qui ne bouge pas, pour que le raccord de 540 Ma reste exact (C4, C5) :
  - les points du PaleoDEM de 540 Ma (type a) gardent leur élévation de 540 Ma et leur rotation
    PALEOMAP ; leur rotation de Cao ne change que si la paire (même plaque PALEOMAP, plaque de
    Cao du pixel source) existe déjà ; la seconde couche (terres de 540 Ma non atteintes) n'est
    pas touchée ;
  - la croûte qui naît ou disparaît ainsi est de la croûte seule (type b) : elle s'efface en
    remontant vers 540 Ma (poids a·vie de la page), comme toute la croûte seule.

Entrée et sortie : dossier donnees/ (C-points-1.png, C-points-2.png, C-h-NN.png, manifeste.json).
Le manifeste reçoit segments.C.bords (paramètres) ; un paquet déjà traité n'est pas retraité
(le workflow appelle ce script juste après mecanique.py, qui réécrit les points bruts).

Usage : python3 bords.py <donnees> [--depuis <dossier des points bruts>]
"""
import sys, json, pathlib, time
import numpy as np
from PIL import Image

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent))
from cuire import xyz, Grille

SIGMA, HURST, LAMBDA = 55.0, 0.6, (40.0, 1000.0)     # km, -, km
R_KM = 6371.0
T0 = time.time()


def log(*a): print(f"[bords {time.time()-T0:6.1f} s]", *a, flush=True)


def fbm_spherique(v, graine, n=240):
    """Champ isotrope sur la sphère (somme d'ondes planes 3D), spectre fractal : amplitude
    ∝ λ^H, longueurs d'onde log-uniformes dans LAMBDA ; écart type 1."""
    rng = np.random.default_rng(graine)
    lam = np.exp(rng.uniform(np.log(LAMBDA[0]), np.log(LAMBDA[1]), n))
    k = 2 * np.pi * R_KM / lam
    d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True)
    a = lam ** HURST; ph = rng.uniform(0, 2 * np.pi, n)
    s = np.zeros(len(v), np.float64)
    for m in range(n):
        s += a[m] * np.sin(v @ (d[m] * k[m]) + ph[m])
    return s / np.sqrt((a ** 2).sum() / 2)


def main():
    D = pathlib.Path(sys.argv[1])
    SRC = pathlib.Path(sys.argv[sys.argv.index("--depuis") + 1]) if "--depuis" in sys.argv else D
    man = json.loads((D / "manifeste.json").read_text()); S = man["segments"]["C"]
    if S.get("bords") and SRC == D:
        log("bords déjà fractals (manifeste) : rien à faire"); return
    g = Grille(man["W"]); H, W = g.H, g.W; N = H * W
    im1 = np.array(Image.open(SRC / S["points"][0])); im2 = np.array(Image.open(SRC / S["points"][1]))
    hs = [np.array(Image.open(SRC / f)) for f in S["meca"]["fichiers"]]
    rac = np.load(ICI / "raccord-cao.npz"); pp, mm = rac["pp"].astype(np.int64), rac["mm"].astype(np.int64)
    assert len(pp) + 1 == S["rangees"], "raccord-cao.npz ne correspond pas au paquet"
    paire = {(int(a), int(b)): r + 1 for r, (a, b) in enumerate(zip(pp, mm))}

    # couche 1 seulement (les H premières rangées)
    drap = im1[:H, :, 2].ravel().astype(np.int64)
    row = (im2[:H, :, 0].astype(np.int64) + 256 * im2[:H, :, 1].astype(np.int64)).ravel()
    deb = im2[:H, :, 2].ravel().copy()
    h0 = im1[:H, :, 0].ravel()
    hc = np.stack([x[:H].reshape(N, 3) for x in hs], 0)               # (fichiers, N, 3) codes
    typeA, croute, point = (drap & 1) > 0, (drap & 2) > 0, (drap & 4) > 0

    v = xyz(g.lat.ravel(), g.lon.ravel())
    lo = np.radians(g.lon.ravel()); la = np.radians(g.lat.ravel())
    est = np.stack([-np.sin(lo), np.cos(lo), np.zeros_like(lo)], -1)
    nord = np.stack([-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)], -1)
    log("champ de déplacement")
    dx, dy = fbm_spherique(v, 101) * SIGMA, fbm_spherique(v, 202) * SIGMA
    vs = v + (dx[:, None] * est + dy[:, None] * nord) / R_KM
    vs /= np.linalg.norm(vs, axis=1, keepdims=True)
    js, is_ = g.indices(vs); s = js * W + is_
    log(f"déplacement : écart type {np.hypot(dx, dy).std():.0f} km, médiane {np.median(np.hypot(dx, dy)):.0f} km")

    cs = croute[s]
    n_drap = drap.copy(); n_row = row.copy(); n_deb = deb.copy(); n_hc = hc.copy()
    # cible devenue croûte (source croûte) : naissance et relief de la source
    a = cs
    n_deb[a] = deb[s[a]]; n_hc[:, a] = hc[:, s[a]]
    n_drap[a] |= 2 | 4
    # plaque : la croûte seule (et la croûte nouvelle) suit la plaque de la source ; un point du
    # PaleoDEM de 540 Ma garde sa plaque PALEOMAP et ne prend la plaque de Cao de la source que
    # si cette paire existe déjà
    b = a & ~typeA
    n_row[b] = row[s[b]]
    k = np.where(a & typeA & (row > 0) & (row[s] > 0))[0]
    pt, ms = pp[row[k] - 1], mm[row[s[k]] - 1]
    nouv = np.array([paire.get((int(x), int(y)), 0) for x, y in zip(pt, ms)], np.int64)
    ok = nouv > 0; n_row[k[ok]] = nouv[ok]
    log(f"points du PaleoDEM de 540 Ma : {int((ok & (nouv != row[k])).sum())} changent de plaque de Cao, "
        f"{int((~ok & (mm[row[k] - 1] != ms)).sum())} la gardent (paire absente)")
    # cible qui perd la croûte (source hors croûte)
    c = croute & ~cs
    n_drap[c] &= ~2
    n_drap[c & ~typeA] &= ~4                        # croûte seule : plus de point
    n_deb[c] = 255
    for f in range(len(hs)):
        n_hc[f, c] = np.where(typeA[c], h0[c], np.uint8(1))[:, None]
    gagne = cs & ~croute; perd = c
    log(f"croûte : {int(croute.sum())} -> {int((n_drap & 2 > 0).sum())} pixels ; gagnés {int(gagne.sum())}, perdus {int(perd.sum())}")

    im1[:H, :, 2] = n_drap.reshape(H, W).astype(np.uint8)
    im2[:H, :, 0] = (n_row & 255).reshape(H, W).astype(np.uint8)
    im2[:H, :, 1] = (n_row >> 8).reshape(H, W).astype(np.uint8)
    im2[:H, :, 2] = n_deb.reshape(H, W)
    Image.fromarray(im1, "RGB").save(D / S["points"][0], optimize=True)
    Image.fromarray(im2, "RGB").save(D / S["points"][1], optimize=True)
    for f, nom in enumerate(S["meca"]["fichiers"]):
        x = hs[f]; x[:H] = n_hc[f].reshape(H, W, 3)
        Image.fromarray(x, "RGB").save(D / nom, optimize=True)
    S["bords"] = {"sigma_km": SIGMA, "hurst": HURST, "lambda_km": list(LAMBDA), "graines": [101, 202]}
    (D / "manifeste.json").write_text(json.dumps(man, ensure_ascii=False, indent=0))
    log("fin")


if __name__ == "__main__":
    main()
