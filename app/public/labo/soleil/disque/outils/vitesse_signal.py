#!/usr/bin/env python3
"""Quelles particules imposent le plus petit pas de Courant du disque, et pourquoi ?

    python3 vitesse_signal.py SORTIE_PHANTOM C_COUR

Recalcule pour chaque particule la vitesse de signal de Phantom (force.F90) :
gaz–gaz : c_s − β (v_ij · r̂_ij), β = 2 ; autres paires : max(−v_ij · r̂_ij, 0), sur les voisins à
moins de 2 h ; puis dt_C = C_cour h / v_sig. Liste les particules aux plus petits dt_C et le
voisin responsable.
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
S = puits[["x", "y", "z"]].to_numpy(); Sv = puits[["vx", "vy", "vz"]].to_numpy(); Ms = puits["m"].to_numpy()
X = np.concatenate([gaz[["x", "y", "z"]].to_numpy(), pou[["x", "y", "z"]].to_numpy()])
V = np.concatenate([gaz[["vx", "vy", "vz"]].to_numpy(), pou[["vx", "vy", "vz"]].to_numpy()])
H = np.concatenate([gaz["h"].to_numpy(), pou["h"].to_numpy()])
G = np.r_[np.ones(len(gaz), bool), np.zeros(len(pou), bool)]
# vitesse du son du disque localement isotherme (ieos 6, centré sur l'étoile) : T = 108 K à 10 UA, q = 0,25
uv = p["udist"] / p["utime"]
cs10 = np.sqrt(1.380649e-16 * 108.1 / (2.381 * 1.6726e-24)) / uv
r_et = np.linalg.norm(X - S[0], axis=1)
CS = cs10 * (np.maximum(r_et, 1e-3) / 10.0) ** -0.25
arbre = cKDTree(X)
K = 96
d, j = arbre.query(X, k=K)
dx = X[:, None, :] - X[j]; dv = V[:, None, :] - V[j]
rr = np.maximum(d, 1e-12)
projv = (dx * dv).sum(-1) / rr
dans = (d < 2 * H[:, None]) & (d > 0)
gg = G[:, None] & G[j]
vs = np.where(gg, CS[:, None] - 2.0 * projv, np.maximum(-projv, 0.0))
vs = np.where(dans, vs, 0.0)
# paires vues depuis j (j dont le noyau 2 h_j atteint i : « usej » dans force.F90) : la particule i
# reçoit aussi max(−v_ij·r̂, 0) (ou c_s − β v_ij·r̂ entre gaz) — essentiel pour une poussière de h minuscule
vs_rev = np.full(len(X), 0.0); src_rev = np.full(len(X), -1)
dansj = (d < 2 * H[:, None]) & (d > 0)
vrev = np.where(gg, CS[:, None] - 2.0 * projv, np.maximum(-projv, 0.0))
vrev = np.where(dansj, vrev, 0.0)
ii = np.repeat(np.arange(len(X)), K)
cible = j.ravel(); val = vrev.ravel()
ordre = np.argsort(val)
vs_rev[cible[ordre]] = val[ordre]; src_rev[cible[ordre]] = ii[ordre]
k = vs.argmax(1); vsig = vs[np.arange(len(X)), k]
rev = vs_rev > vsig
vsig = np.maximum(vsig, vs_rev)
vsig = np.where(G, np.maximum(vsig, CS), vsig)
dtc = C * H / np.maximum(vsig, 1e-30)
U = p["utime"] / 3.15576e7
print(f"fichier {f} ; t = {p['time']*U:.1f} ans ; C_cour = {C} ; unité de vitesse {uv/1e5:.2f} km/s ; c_s(10 UA) = {cs10*uv/1e5:.3f} km/s")
DT = np.concatenate([gaz["dt"].to_numpy(), pou["dt"].to_numpy()]) if "dt" in gaz.columns else None
print(f"voisin responsable vu depuis j (noyau de j) : {rev.sum()} particules")
if DT is not None:
    for nom, m in (("gaz", G), ("poussière", ~G)):
        r_ = dtc[m] / DT[m]
        print(f"{nom} : dt Phantom / dt_C estimé — dt_C < 2 dt (Courant explique le rang) : {100*np.mean(r_ < 2):.1f} % ;"
              f" dt_C > 8 dt (autre cause : force, traînée ou limiteur de voisins) : {100*np.mean(r_ > 8):.1f} %")
        for b in sorted(set(np.round(DT[m], 4)))[:4]:
            q = m & (np.round(DT, 4) == b)
            print(f"   rang dt = {b} : {q.sum()} part. ; dt_C médian {np.median(dtc[q]):.4g} ; min {dtc[q].min():.4g}")
print(f"voisins complets (< 2h parmi {K}) : {100*np.mean(dans.sum(1) < K-1):.1f} % des particules")
for nom, m in (("gaz", G), ("poussière", ~G)):
    q = np.percentile(dtc[m], [0, 0.1, 1, 10, 50])
    print(f"{nom} : dt_C min {q[0]:.4g} ; 0,1 % {q[1]:.4g} ; 1 % {q[2]:.4g} ; 10 % {q[3]:.4g} ; médiane {q[4]:.4g} (code)")
    for s in (0.0874, 0.1748, 0.3496):
        print(f"   dt_C < {s} : {(dtc[m] < s).sum()}")
R = np.hypot(*(X - S[0])[:, :2].T)
vk = np.sqrt(Ms[0] / np.maximum(r_et, 1e-3))
o = np.argsort(dtc)[:30]
print("\n30 plus petits pas de Courant :")
print(" type  dt_C    R(UA)   z(UA)   h(UA)   |v|/vK  vsig(km/s) | voisin : type R z |v|/vK  dist(UA) ; puits le plus proche (UA)")
for i in o:
    jj = src_rev[i] if rev[i] else j[i, k[i]]
    dpu = np.linalg.norm(S - X[i], axis=1)
    print(f" {'gaz' if G[i] else 'pou'} {dtc[i]:.4g} {R[i]:8.2f} {X[i,2]-S[0,2]:7.3f} {H[i]:7.3f} {np.linalg.norm(V[i]-Sv[0])/vk[i]:6.2f} {vsig[i]*uv/1e5:9.2f} |"
          f" {'gaz' if G[jj] else 'pou'} {R[jj]:7.2f} {X[jj,2]-S[0,2]:7.3f} {np.linalg.norm(V[jj]-Sv[0])/vk[jj]:6.2f} {np.linalg.norm(X[i]-X[jj]):.3f} ;"
          f" puits {dpu.argmin()} à {dpu.min():.3f}")
# vitesses anormales : particules liées ? |v| > 1,5 v_K
rapide = np.linalg.norm(V - Sv[0], axis=1) / vk > 1.5
print(f"\nparticules à |v| > 1,5 v_K : {rapide.sum()} (gaz {(rapide&G).sum()}, poussière {(rapide&~G).sum()}) ; R méd {np.median(R[rapide]) if rapide.any() else 0:.1f}")
print(f"particules à r > 150 UA : {(r_et>150).sum()} ; à r > 300 UA : {(r_et>300).sum()}")
