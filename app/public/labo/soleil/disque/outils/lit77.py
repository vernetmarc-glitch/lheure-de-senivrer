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

# 01/12 : les enregistrements « limités » (rang propre plus grossier que le rang réel) — par rayon,
# quel est leur pas propre, et quel rang ont leurs voisins ? (le limiteur de Saitoh & Makino
# exige un voisin au rang + 1 ; sinon c'est la règle de remontée, un rang à la fois)
print("\n== enregistrements limités, par rayon (R en UA)")
for nom, m in (("gaz", ~dust), ("poussière", dust)):
    for a, b in ((0, 16), (16, 25), (25, 40), (40, 60), (60, 90), (90, 150), (150, 1e9)):
        q = m & lim & (R >= a) & (R < b)
        if q.sum() < 5: continue
        dif = ib[q] - propre[q]
        print(f"  {nom} R {a:3.0f}–{b:<5.0f} n {q.sum():7d} : rang réel méd {np.median(ib[q]):.0f} ; rang propre méd {np.median(propre[q]):.0f}"
              f" (écart méd {np.median(dif):.0f}, max {dif.max()}) ; rang voisins méd {np.median(ibn[q]):.0f} (≥ réel+1 : {100*np.mean(ibn[q] >= ib[q]+1):.0f} %) ;"
              f" dti méd {np.median(dti[q]):.3g} dt_C {np.median(dtc[q]):.3g} dt_f {np.median(dtf[q]):.3g} dt_drag {np.median(dtd[q]):.3g} ; v_sig {np.median(vs[q]):.3g} ; h {np.median(h[q]):.3g}")
