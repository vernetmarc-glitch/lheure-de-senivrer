#!/usr/bin/env python3
"""Les particules à grand noyau (gaz égaré loin du disque) ralentissent-elles tout le disque ?

    python3 halo.py SORTIE_PHANTOM [C_COUR]

Hypothèse (30/11, 23 h) : un grain de l'anneau à 21 UA reçoit dans Phantom une vitesse de
signal ≈ 0,29 (unités code, ≈ 8,7 km/s), dix fois ce que donnent ses 96 plus proches voisins.
Les voisins « vus depuis j » (|r_ij| < 2 h_j, force.F90 : usej) comprennent tout le gaz égaré
dont le noyau, immense, couvre l'anneau : sa vitesse relative entre dans v_sig du grain (Courant)
et son rang de pas se propage à tout ce qu'il couvre (limiteur de Saitoh & Makino, réveil).

Ce script recalcule, avec TOUS les voisins (dans les deux sens), v_sig et dt_C de chaque
particule, puis propage les rangs par le limiteur (un rang d'écart au plus entre voisins) et
estime le coût par unité de temps simulé (Σ 2^rang). Il le refait en retirant le gaz au-delà
d'un rayon R_kill (option rkill de Phantom) pour plusieurs valeurs.
"""
import sys
import numpy as np
import sarracen
from scipy.spatial import cKDTree

f = sys.argv[1]; C = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3
lu = sarracen.read_phantom(f, separate_types="all", ignore_inactive=True)
p = lu[0].params
gaz = pou = puits = None
for x in lu:
    if "itype" in x.columns and len(x):
        if int(x["itype"].iloc[0]) == 1: gaz = x
        else: pou = x
    elif "maccreted" in x.columns or "hsoft" in x.columns:
        puits = x
S = puits[["x", "y", "z"]].to_numpy()
X0 = np.concatenate([gaz[["x", "y", "z"]].to_numpy(), pou[["x", "y", "z"]].to_numpy()])
V0 = np.concatenate([gaz[["vx", "vy", "vz"]].to_numpy(), pou[["vx", "vy", "vz"]].to_numpy()])
H0 = np.concatenate([gaz["h"].to_numpy(), pou["h"].to_numpy()])
G0 = np.r_[np.ones(len(gaz), bool), np.zeros(len(pou), bool)]
DT0 = np.concatenate([gaz["dt"].to_numpy(), pou["dt"].to_numpy()]) if "dt" in gaz.columns else None
uv = p["udist"] / p["utime"]
cs10 = np.sqrt(1.380649e-16 * 108.1 / (2.381 * 1.6726e-24)) / uv
dtmax = float(p.get("dtmax", 357.987533))
an = p["utime"] / 3.15576e7
mg = float(p["massoftype"])
r0 = np.linalg.norm(X0 - S[0], axis=1)
R0 = np.hypot(X0[:, 0] - S[0, 0], X0[:, 1] - S[0, 1])
print(f"{f} ; t = {float(p['time']) * an:.0f} ans ; {G0.sum()} gaz, {(~G0).sum()} poussière ; dtmax {dtmax:.4g}")
print("gaz par distance à l'étoile r (sphère) et par h :")
for a, b in ((0, 120), (120, 150), (150, 200), (200, 250), (250, 300), (300, 500), (500, 1e9)):
    s = G0 & (r0 >= a) & (r0 < b)
    if s.sum():
        print(f"  r {a:5.0f}–{b:<5.0f} : {s.sum():6d} part. ({100 * s.sum() / G0.sum():.2f} % du gaz) ; h méd {np.median(H0[s]):.3g} max {H0[s].max():.3g} UA")
big = G0 & (2 * H0 > 20)
print(f"gaz dont le noyau (2h) dépasse 20 UA : {big.sum()} ; r méd {np.median(r0[big]) if big.any() else 0:.0f} UA ;"
      f" |z| méd {np.median(np.abs(X0[big, 2])) if big.any() else 0:.1f} UA")


def analyse(garde, nom):
    X, V, H, G = X0[garde], V0[garde], H0[garde], G0[garde]
    r = np.linalg.norm(X - S[0], axis=1); R = np.hypot(X[:, 0] - S[0, 0], X[:, 1] - S[0, 1])
    CS = cs10 * (np.maximum(r, 1e-3) / 10.0) ** -0.25
    n = len(X)
    arbre = cKDTree(X)
    vs = np.zeros(n); src = np.full(n, -1)
    PI, PJ = [], []
    ordre = np.argsort(-H)
    for k0 in range(0, n, 2000):
        js = ordre[k0:k0 + 2000]
        listes = arbre.query_ball_point(X[js], 2 * H[js])
        for j, li in zip(js, listes):
            li = np.asarray(li, dtype=np.int64); li = li[li != j]
            if not len(li): continue
            dx = X[li] - X[j]; dv = V[li] - V[j]
            d = np.maximum(np.linalg.norm(dx, axis=1), 1e-12)
            projv = (dx * dv).sum(1) / d
            # vu depuis i : j est gaz → c_s,j − 2 v_ij·r̂ si j gaz (branche usej) ; sinon max(−v·r̂, 0)
            v = np.where(G[j], CS[j] - 2.0 * projv, np.maximum(-projv, 0.0))
            # et la paire gaz–gaz vue depuis i : c_s,i − 2 v·r̂
            v = np.where(G[j] & G[li], np.maximum(v, CS[li] - 2.0 * projv), v)
            plus = v > vs[li]
            vs[li[plus]] = v[plus]; src[li[plus]] = j
            # i dans le noyau de j : paire de voisins (relation symétrique du limiteur et du réveil)
            PI.append(li); PJ.append(np.full(len(li), j, np.int64))
    paires_i = np.concatenate(PI); paires_j = np.concatenate(PJ)
    vs = np.maximum(vs, np.where(G, CS, 0.0))
    dtc = C * H / np.maximum(vs, 1e-12)
    propre = np.clip(np.floor(np.log2(2 * dtmax / dtc) - 1e-12), 0, 30).astype(int)
    rang = propre.copy()
    for _ in range(60):
        m = np.zeros(n, int)
        np.maximum.at(m, paires_i, rang[paires_j]); np.maximum.at(m, paires_j, rang[paires_i])
        nv = np.maximum(rang, m - 1)
        if np.array_equal(nv, rang): break
        rang = nv
    cout = float(np.sum(2.0 ** rang)); cout_p = float(np.sum(2.0 ** propre))
    if DT0 is not None:
        reel = np.clip(np.round(np.log2(dtmax / np.maximum(DT0[garde], 1e-30))), 0, 30).astype(int)
        print(f"  rangs réels de la sortie (0→15) : {[int(x) for x in np.bincount(reel, minlength=16)[:16]]}")
        prof = reel.max()
        loin = G & (R > 60) & (reel >= prof - 1)
        if loin.any():
            mv = np.zeros(n, int); np.maximum.at(mv, paires_i, reel[paires_j]); np.maximum.at(mv, paires_j, reel[paires_i])
            print(f"  gaz à R > 60 UA au rang réel ≥ {prof-1} : {loin.sum()} ; rang max de leurs voisins : "
                  f"{dict(zip(*[x.tolist() for x in np.unique(mv[loin], return_counts=True)]))}")
            # longueur des arêtes qui relient ces particules à un voisin aussi profond qu'elles
            sel = loin[paires_i] & (reel[paires_j] >= reel[paires_i])
            sel2 = loin[paires_j] & (reel[paires_i] >= reel[paires_j])
            dl = np.r_[np.linalg.norm(X[paires_i[sel]] - X[paires_j[sel]], axis=1), np.linalg.norm(X[paires_i[sel2]] - X[paires_j[sel2]], axis=1)]
            hh = np.r_[np.maximum(H[paires_i[sel]], H[paires_j[sel]]), np.maximum(H[paires_i[sel2]], H[paires_j[sel2]])]
            if len(dl):
                print(f"  arêtes vers un voisin au moins aussi profond : {len(dl)} ; longueur méd {np.median(dl):.2f} UA (90 % {np.percentile(dl,90):.1f}) ; h porteur méd {np.median(hh):.2f}")
    anneau = ~G & (R > 19.5) & (R < 22)
    print(f"\n== {nom} : {n} particules ({G.sum()} gaz)")
    if anneau.any():
        a = np.where(anneau)[0]
        k = a[np.argmin(dtc[a])]
        print(f"  grains de l'anneau (19,5–22 UA) : {anneau.sum()} ; dt_C min {dtc[a].min():.3g} méd {np.median(dtc[a]):.3g} ;"
              f" v_sig méd {np.median(vs[a]):.3g} (code), soit {np.median(vs[a]) * uv / 1e5:.2f} km/s")
        s = src[k]
        if s >= 0:
            print(f"  voisin qui fixe le pire grain : {'gaz' if G[s] else 'poussière'} à r {r[s]:.1f} UA, R {R[s]:.1f}, z {X[s,2]:.1f}, h {H[s]:.3g} ;"
                  f" distance {np.linalg.norm(X[s]-X[k]):.1f} UA ; |v_s − v_k| {np.linalg.norm(V[s]-V[k]) * uv / 1e5:.2f} km/s")
        srcs = src[a][src[a] >= 0]
        if len(srcs):
            print(f"  voisins responsables (anneau) : r méd {np.median(r[srcs]):.0f} UA, h méd {np.median(H[srcs]):.3g} ; à r > 150 UA : {100*np.mean(r[srcs] > 150):.0f} %")
    for nm, s in (("gaz", G), ("poussière", ~G)):
        h_ = np.bincount(rang[s], minlength=16)[:16]
        print(f"  {nm} : rangs après limiteur (0→15) {[int(x) for x in h_]}")
    print(f"  rangs propres (Courant seul) : max {propre.max()} ; après limiteur : médiane {np.median(rang):.0f}, max {rang.max()}")
    print(f"  coût estimé par dtmax (Σ 2^rang) : {cout:.3g} ; sans limiteur {cout_p:.3g}")
    return cout


base = analyse(np.ones(len(X0), bool), "tel quel")
for rk in (400, 300, 250, 200, 160):
    garde = ~(G0 & (r0 > rk)) & ~(~G0 & (r0 > rk))
    c = analyse(garde, f"R_kill = {rk} UA (retire {(~garde & G0).sum()} gaz = {100*(~garde & G0).sum()/G0.sum():.2f} % ; {(~garde & ~G0).sum()} grains)")
    print(f"  gain estimé : × {base / c:.2f}")
