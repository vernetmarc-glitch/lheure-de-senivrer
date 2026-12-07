"""Sols photographiques de la Terre ancienne (retour de Marc du 30/11 : « couleurs du sol et
finesse des détails du même ordre que la Terre actuelle »).

Entrées (déjà publiées dans donnees/) : surface-juin.jpg (NASA Blue Marble NG, juin 2004,
1440 × 720) et cles/P0000.png (relief d'aujourd'hui, PaleoDEM 0 Ma : terres et mers).
Sorties, en coordonnées ACTUELLES (la page les lit là où chaque morceau de croûte est
aujourd'hui, elles voyagent donc avec les plaques) :

  sol-nu.jpg    la roche et le sol nus. Là où la Terre d'aujourd'hui est nue (déserts,
                roches), sa vraie couleur ; ailleurs (forêts, prairies, glaces, plateaux
                aujourd'hui sous la mer), un patchwork de fenêtres de 8° prises dans les
                déserts d'aujourd'hui (Sahara, Arabie, Australie, Asie centrale, Kalahari…),
                fondues sans couture. Hypothèse signalée : avant les plantes, les terres
                avaient les couleurs des déserts actuels (oxydes de fer, roches, sables).
  sol-vert.jpg  les terres couvertes de vie. Là où la Terre d'aujourd'hui a des terres sans
                glace, sa vraie couleur ; ailleurs (glaces, plateaux sous la mer), un
                patchwork de fenêtres de terres végétalisées d'aujourd'hui.

Aucune grandeur n'est normalisée : les pixels sont des pixels de Blue Marble, déplacés.
Usage : python3 sols.py   (écrit dans ../donnees/)
"""
import pathlib
import numpy as np
from PIL import Image

ICI = pathlib.Path(__file__).resolve().parent
DON = ICI.parent / "donnees"
GRAINE = 30112026


def lab(rgb):
    c = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def patchwork(src, ok, H, W, T=32, recouvre=10, frac=0.97, latmax=50, graine=GRAINE, K=160, amax=None):
    """Image H × W tissée de fenêtres T × T de src dont au moins frac des pixels sont ok
    (« image quilting », Efros & Freeman 2001) : chaque fenêtre est choisie parmi K tirées au
    hasard, celle qui prolonge le mieux ce qui est déjà posé sur la bande de recouvrement ;
    fondu en cosinus sur le recouvrement. Les fenêtres sont tirées de sorte que leur clarté
    moyenne suive celle des régions ok d'aujourd'hui (pas seulement du plus grand désert)."""
    from scipy import ndimage
    rng = np.random.default_rng(graine)
    h, w = ok.shape
    cum = np.pad(ok.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    somme = cum[T:, T:] - cum[:-T, T:] - cum[T:, :-T] + cum[:-T, :-T]
    jj, ii = np.nonzero(somme >= frac * T * T)
    lat = 90 - (jj + T / 2) * 180 / h
    sel = np.abs(lat) < latmax
    if amax is not None:
        # revue d'usage du 07/12 (C30) : les fenêtres rouges (dunes rouges du centre de l'Australie,
        # quelques ergs) sont si reconnaissables qu'une fois copiées elles se lisaient en motif répété ;
        # elles restent à leur vraie place et ne sont plus tissées ailleurs
        A_ = ndimage.uniform_filter(lab(src)[..., 1], T, mode="wrap")
        sel &= A_[np.clip(jj + T // 2, 0, h - 1), np.clip(ii + T // 2, 0, w - 1)] < amax
        Amax_ = ndimage.maximum_filter(ndimage.uniform_filter(lab(src)[..., 1], 6, mode="wrap"), T, mode="wrap")
        sel &= Amax_[np.clip(jj + T // 2, 0, h - 1), np.clip(ii + T // 2, 0, w - 1)] < amax + 2
    jj, ii = jj[sel], ii[sel]
    if len(jj) == 0:
        raise SystemExit("aucune fenêtre source")
    # clarté régionale (moyenne sur T × T des pixels ok) : cible = sa distribution sur les
    # pixels ok d'aujourd'hui ; fenêtres pondérées par cible / distribution des fenêtres
    Ls = lab(src)[..., 0]
    num = ndimage.uniform_filter(np.where(ok, Ls, 0.), T, mode="wrap"); den = ndimage.uniform_filter(ok * 1., T, mode="wrap")
    reg = num / np.maximum(den, 1e-6)
    Lw = reg[np.clip(jj + T // 2, 0, h - 1), np.clip(ii + T // 2, 0, w - 1)]
    bords = np.arange(0, 101, 4.)
    p_ = np.histogram(reg[ok], bords)[0] + 1e-9; q_ = np.histogram(Lw, bords)[0] + 1e-9
    k_ = np.clip(np.digitize(Lw, bords) - 1, 0, len(p_) - 1)
    poidsF = (p_ / p_.sum())[k_] / (q_ / q_.sum())[k_]; poidsF /= poidsF.sum()
    # provinces (~ 1 000 km) : un champ aléatoire lisse choisit, région par région, la clarté
    # visée (ergs clairs, regs et roches sombres…), tirée dans la distribution d'aujourd'hui
    g = ndimage.gaussian_filter(rng.normal(size=(H // 8, W // 8)), 2.5, mode="wrap")
    g = ndimage.zoom(g, (H / g.shape[0], W / g.shape[1]), order=3, mode="grid-wrap")
    u = (np.argsort(np.argsort(g.ravel())) + .5) / g.size
    Lcible = np.quantile(reg[ok], u).reshape(H, W)
    print(f"  {len(jj)} fenêtres sources de {T} px ; clarté régionale médiane {np.median(reg[ok]):.1f}")
    fen = np.lib.stride_tricks.sliding_window_view(src, (T, T), axis=(0, 1))      # (h', w', 3, T, T)
    # poids : 1 au cœur de la fenêtre (photographie intacte), rampe en cosinus sur la seule
    # bande de recouvrement (pas de « bulles » au rythme des fenêtres)
    x_ = np.arange(T) + .5
    r = np.clip(np.minimum(x_, T - x_) / recouvre, 0, 1); r = .5 - .5 * np.cos(np.pi * r)
    w2 = np.outer(r, r) + 1e-3
    pas = T - recouvre
    acc = np.zeros((H + 2 * T, W + 3 * T, 3)); poids = np.zeros((H + 2 * T, W + 3 * T))
    usage = np.zeros(len(jj))
    for y in range(-T // 2, H, pas):
        for x in range(-T, W + T, pas):
            y0, x0 = y + T // 2, x + T
            Pz = poids[y0:y0 + T, x0:x0 + T]; deja = Pz > 1e-6
            lc = Lcible[min(max(y + T // 2, 0), H - 1), (x + T // 2) % W]
            pw = poidsF * np.exp(-((Lw - lc) / 6.) ** 2) / (1. + usage) ** 2; pw /= pw.sum()   # sans redites
            ks = rng.choice(len(jj), K, p=pw)
            cand = fen[jj[ks], ii[ks]].transpose(0, 2, 3, 1)                         # (K, T, T, 3)
            if rng.random() < .5: cand = cand[:, :, ::-1]
            if rng.random() < .5: cand = cand[:, ::-1]
            if deja.any():
                C = acc[y0:y0 + T, x0:x0 + T] / np.maximum(Pz, 1e-9)[..., None]
                err = (((cand - C) ** 2).sum(-1) * deja).sum((1, 2))
                k = int(np.argsort(err)[rng.integers(3)])
            else:
                k = 0
            usage[ks[k]] += 1
            acc[y0:y0 + T, x0:x0 + T] += cand[k] * w2[..., None]; poids[y0:y0 + T, x0:x0 + T] += w2
    # repli en longitude (le globe se referme sur lui-même) : colonne X -> longitude (X - T) mod W
    col = (np.arange(W + 3 * T) - T) % W
    A = np.zeros((H + 2 * T, W, 3)); P = np.zeros((H + 2 * T, W))
    np.add.at(A, (slice(None), col), acc); np.add.at(P, (slice(None), col), poids)
    return A[T // 2:T // 2 + H] / np.maximum(P[T // 2:T // 2 + H], 1e-9)[..., None]


def sans_eventail(pn, lat0=42., lat1=58.):
    """Au-delà de lat0, le patchwork est relu dans un repère tourné de 90° (le pôle ramené sur
    l'équateur) : une fenêtre équirectangulaire posée près du pôle s'étirait en éventail de
    rayons sur le globe (revue d'usage du 07/12, C27) ; fondu en cosinus de lat0 à lat1."""
    from scipy import ndimage
    H, W = pn.shape[:2]
    lat = np.radians(90 - (np.arange(H) + .5) * 180 / H)[:, None]; lon = np.radians(-180 + (np.arange(W) + .5) * 360 / W)[None, :]
    x, y, z = np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat) * np.ones_like(lon)
    lat2, lon2 = np.arcsin(np.clip(-x, -1, 1)), np.arctan2(y, z)          # v' = (z, y, -x)
    r = (np.pi / 2 - lat2) / np.pi * H - .5; c = (lon2 + np.pi) / (2 * np.pi) * W - .5
    tourne = np.stack([ndimage.map_coordinates(pn[..., k], [r, c], order=1, mode="grid-wrap") for k in range(3)], -1)
    u = np.clip((np.degrees(np.abs(lat)) - lat0) / (lat1 - lat0), 0, 1); u = .5 - .5 * np.cos(np.pi * u)
    return (1 - u[..., None]) * pn + u[..., None] * tourne


def fondu(masque, rayon=3):
    """Poids 0–1 qui monte de 0 à 1 sur rayon pixels à l'intérieur du masque (transition douce)."""
    from scipy import ndimage
    d = ndimage.distance_transform_edt(masque)
    return np.clip(d / rayon, 0, 1)


def main():
    bm = np.asarray(Image.open(DON / "surface-juin.jpg").convert("RGB")).astype(np.float64) / 255
    H, W = bm.shape[:2]
    p0 = np.asarray(Image.open(DON / "cles" / "P0000.png"))[..., 0]
    if p0.shape != (H, W):
        p0 = np.asarray(Image.open(DON / "cles" / "P0000.png").resize((W, H), Image.NEAREST))[..., 0]
    terre = p0 >= 128
    L = lab(bm)
    lat = 90 - (np.arange(H) + .5) * 180 / H
    LAT = np.repeat(lat[:, None], W, 1)
    glace = terre & (((L[..., 0] > 72) & (np.hypot(L[..., 1], L[..., 2]) < 14)) | (LAT < -60))
    # revue d'usage du 07/12 (C31) : neige ou nuage mêlés à la végétation dans un texel de 28 km
    # (Scandinavie, Rocheuses, Alaska, Alpes en juin) — un vert voilé de gris-blanc, la « brume
    # blanchâtre » des verts en vue rapprochée : ni source du patchwork vert, ni gardé tel quel
    from scipy import ndimage
    gris = terre & ~glace & (L[..., 0] > 35) & (L[..., 2] < 0.3 * L[..., 0])
    gris &= (ndimage.median_filter(L[..., 1], 7, mode="wrap") < -1) | (np.abs(LAT) > 50)   # parmi les verts, pas dans les déserts gris
    vert = terre & ~glace & ~gris & (L[..., 1] < -2) & (L[..., 0] > 12) & (L[..., 0] < 62) & (L[..., 2] > 2)   # ni lacs ni neige
    nu = terre & ~glace & ~vert & (L[..., 2] > 8) & (L[..., 0] > 30) & (L[..., 0] < 85)
    print(f"terres {terre.mean()*100:.1f} % ; nues {nu.sum()} px ; vertes {vert.sum()} px ; glaces {glace.sum()} px")
    from scipy import ndimage
    nu_coeur = ndimage.binary_erosion(nu, iterations=1)
    pn = sans_eventail(patchwork(bm, nu_coeur, H, W, graine=GRAINE, amax=8.))
    k = fondu(nu, 3)[..., None]
    sol_nu = k * bm + (1 - k) * pn
    terre_vive = terre & ~glace & ~ndimage.binary_dilation(gris, iterations=1)
    pv = sans_eventail(patchwork(bm, ndimage.binary_erosion(vert, iterations=1), H, W, frac=0.97, latmax=60, graine=GRAINE + 1))
    k = fondu(terre_vive, 3)[..., None]
    sol_vert = k * bm + (1 - k) * pv
    for nom, im in (("sol-nu.jpg", sol_nu), ("sol-vert.jpg", sol_vert)):
        Image.fromarray(np.clip(im * 255 + .5, 0, 255).astype(np.uint8)).save(DON / nom, quality=90, optimize=True)
        Ln = lab(np.clip(im, 0, 1)[terre | ~terre])
        print(f"{nom} : L*a*b* médian {np.round(np.median(Ln.reshape(-1, 3), 0), 1).tolist()}")


if __name__ == "__main__":
    main()
