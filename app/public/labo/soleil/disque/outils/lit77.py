#!/usr/bin/env python3
"""Résume fort.77 (voir instrumente.py) : qui fixe les pas profonds, et où."""
import sys, collections
import numpy as np
L = [l.split() for l in open(sys.argv[1], errors="replace") if len(l.split()) == 17]
print(len(L), "enregistrements")
if not L: sys.exit()
L = L[-400000:]
dust = np.array([l[1] == "T" for l in L]); chars = np.array([l[2] for l in L])
ib = np.array([int(l[3]) for l in L]); ibn = np.array([int(l[4]) for l in L])
v = np.array([[float(x) for x in l[5:]] for l in L])
dti, dtc, dtf, dtd, tsm, vs, h, f2, fon, x, y, z = v.T
dtmax = 357.987533
propre = np.maximum(np.floor(np.log2(2 * dtmax / dti) - 1e-12), 0).astype(int)
lim = propre < ib
R = np.hypot(x, y)
for nom, m in (("gaz", ~dust), ("poussière", dust)):
    print(f"\n== {nom} : {m.sum()} enregistrements aux rangs profonds ; imposés par le limiteur de voisins : {100*np.mean(lim[m]):.1f} %")
    pm = m & ~lim
    c = collections.Counter(chars[pm])
    print("   contrainte propre (hors limiteur) :", dict(c.most_common()))
    for k_, n_ in c.most_common(4):
        q = pm & (chars == k_)
        print(f"   {k_} : R méd {np.median(R[q]):.1f} UA (10–90 % {np.percentile(R[q],10):.1f}–{np.percentile(R[q],90):.1f}) ; |z| méd {np.median(abs(z[q])):.3f} ; h méd {np.median(h[q]):.3g} ;"
              f" dti méd {np.median(dti[q]):.3g} ; dt_C méd {np.median(dtc[q]):.3g} ; dt_f méd {np.median(dtf[q]):.3g} ; dt_drag méd {np.median(dtd[q]):.3g} ; ts_min méd {np.median(tsm[q]):.3g} ;"
              f" |f| méd {np.median(np.sqrt(f2[q])):.3g} ; v_sig méd {np.median(vs[q]):.3g}")
    ids = collections.Counter(int(l[0]) for l, mm, ll in zip(L, m, lim) if mm and not ll)
    print(f"   particules distinctes à pas propre profond : {len(ids)}")
