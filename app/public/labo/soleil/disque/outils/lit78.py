#!/usr/bin/env python3
"""Résume fort.78 (voir instrumente_voisin.py) : les voisins profonds des particules lointaines."""
import sys, collections
import numpy as np
L = [l.split() for l in open(sys.argv[1], errors="replace")]
L = [l for l in L if len(l) == 16]
print(len(L), "paires (particule lointaine i, voisin profond j)")
if not L: sys.exit()
a = np.array([[float(x) for x in l] for l in L])
i, j, ibo, ibj, tj = a[:, 0].astype(int), a[:, 1].astype(int), a[:, 2].astype(int), a[:, 3].astype(int), a[:, 4].astype(int)
xi, yi, zi, xj, yj, zj, hi, hj, q2i, q2j, r2 = a[:, 5:].T
Ri = np.hypot(xi, yi); Rj = np.hypot(xj, yj); d = np.sqrt(r2)
print("type de j (1 gaz, 2 bord, 7+ poussière) :", dict(collections.Counter(tj.tolist())))
print("ibin_old(j) :", dict(collections.Counter(ibo.tolist())), "; ibin(j) actuel :", dict(collections.Counter(ibj.tolist())))
print(f"h_j < 0 (j mort ou accrété) : {100*np.mean(hj < 0):.1f} %")
print(f"distance |r_ij| méd {np.median(d):.3g} UA (10–90 % {np.percentile(d,10):.3g}–{np.percentile(d,90):.3g}) ; h_i méd {np.median(hi):.3g} ; |h_j| méd {np.median(np.abs(hj)):.3g}")
print(f"q²_i < 4 (j dans le noyau de i) : {100*np.mean(q2i < 4):.1f} % ; q²_j < 4 (i dans le noyau de j) : {100*np.mean(q2j < 4):.1f} %")
print(f"R_i méd {np.median(Ri):.1f} UA ; R_j méd {np.median(Rj):.1f} UA (10–90 % {np.percentile(Rj,10):.1f}–{np.percentile(Rj,90):.1f}) ; |z_j| méd {np.median(np.abs(zj)):.2f}")
print(f"j distincts : {len(set(j.tolist()))} ; i distincts : {len(set(i.tolist()))}")
c = collections.Counter(j.tolist()).most_common(8)
print("j les plus fréquents :")
for jj, n in c:
    k = np.where(j == jj)[0][0]
    print(f"  j {jj} : {n} paires ; type {tj[k]} ; ibin_old {ibo[k]} ibin {ibj[k]} ; R {Rj[k]:.1f} z {zj[k]:.2f} ; h {hj[k]:.3g} ; d méd {np.median(d[j==jj]):.2f}")
