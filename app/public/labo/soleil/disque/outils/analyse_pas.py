#!/usr/bin/env python3
"""Pourquoi la simulation du disque ralentit-elle ? Analyse des pas de temps d'une sortie Phantom.

    python3 analyse_pas.py SORTIE_PHANTOM

Pour chaque particule : pas de temps individuel (`dt`, écrit par Phantom), temps d'arrêt
(`tstop` = min sur les voisins de l'autre espèce), longueur de lissage, densité (h ↦ ρ),
vitesse du son du modèle localement isotherme. On compare dt à 0,9 tstop (pas limité par la
traînée explicite) et à 0,3 h/c_s (borne de Courant), par rayon et par espèce, et on regarde
où sont les particules aux plus petits pas (étoile, planètes, plan médian).
"""
import sys
import numpy as np
import sarracen

UA = 1.495978707e13
AN = 3.15576e7

f = sys.argv[1]
lu = sarracen.read_phantom(f, separate_types="all", ignore_inactive=True)
p = lu[0].params
print("fichier", f, "t =", p["time"] * p["utime"] / AN, "ans ; utime (s) =", p["utime"])
print("paramètres :", {k: p[k] for k in sorted(p) if any(s in k.lower() for s in ("hfact", "polyk", "qfac", "grain", "massoftype", "alpha", "ieos", "dtmax"))})
gaz = pou = puits = None
for x in lu:
    if "itype" in x.columns and len(x):
        it = int(x["itype"].iloc[0])
        if it == 1:
            gaz = x
        else:
            pou = x
    elif "maccreted" in x.columns or "hsoft" in x.columns:
        puits = x
print("colonnes gaz :", list(gaz.columns))
print("colonnes poussière :", list(pou.columns))
print("puits :\n", puits.to_string())
S = puits[["x", "y", "z"]].to_numpy(); Ms = puits["m"].to_numpy()
hfact = float(p.get("hfact", 1.2))
utime_an = p["utime"] / AN
q = float(p.get("qfacdisc", 0.25)); cs0 = np.sqrt(float(p.get("polyk", 0.0)))


def etude(nom, x, m):
    r = x[["x", "y", "z"]].to_numpy() - S[0]
    R = np.hypot(r[:, 0], r[:, 1]); z = r[:, 2]
    h = x["h"].to_numpy(); rho = m * (hfact / h) ** 3
    dt = x["dt"].to_numpy() if "dt" in x.columns else np.full(len(x), np.nan)
    ts = x["tstop"].to_numpy() if "tstop" in x.columns else np.full(len(x), np.nan)
    rs = np.sqrt((r ** 2).sum(1)); cs = cs0 * rs ** (-q)
    dcou = 0.3 * h / cs
    trainee = np.isfinite(ts) & (dt <= 0.9 * ts * 1.0001) & (dt * 2 > 0.9 * ts)
    print(f"\n=== {nom} : {len(x)} particules ; dt min {np.nanmin(dt):.4g} code ({np.nanmin(dt)*utime_an*365.25:.2f} j)")
    for k, v in zip(*np.unique(np.round(np.log2(np.nanmax(dt) / dt)).astype(int), return_counts=True)):
        sel = np.round(np.log2(np.nanmax(dt) / dt)).astype(int) == k
        print(f"  dt = {np.nanmax(dt)/2**k:9.4g} : {v:6d} ; R méd {np.median(R[sel]):6.1f} UA ; |z|/R méd {np.median(np.abs(z[sel])/R[sel]):.4f} ;"
              f" ρ méd {np.median(rho[sel]):.3g} ; tstop méd {np.nanmedian(ts[sel]):.4g} ; 0,9 tstop/dt méd {np.nanmedian(0.9*ts[sel]/dt[sel]):.3g} ;"
              f" Courant(cs)/dt méd {np.median(dcou[sel]/dt[sel]):.3g}")
    print(f"  pas limité par la traînée (dt ≈ 0,9 tstop à un rang près) : {trainee.sum()} ({100*trainee.mean():.1f} %)")
    for a, b in [(0, 6), (6, 10), (10, 16), (16, 25), (25, 40), (40, 60), (60, 80), (80, 120), (120, 1e5)]:
        s = (R >= a) & (R < b)
        if s.sum():
            print(f"  R {a:4.0f}–{b:<5.0f} n {s.sum():6d} dt méd {np.median(dt[s]):.4g} min {dt[s].min():.4g} ; tstop méd {np.nanmedian(ts[s]):.4g} min {np.nanmin(ts[s]):.4g} ;"
                  f" ρ méd {np.median(rho[s]):.3g} max {rho[s].max():.3g} ; h méd {np.median(h[s]):.3g} ; traînée {trainee[s].mean()*100:.0f} %")
    # où sont les plus petits pas : distance aux puits
    d = np.sqrt(((x[["x", "y", "z"]].to_numpy()[:, None, :] - S[None]) ** 2).sum(-1))
    pire = dt <= np.nanmin(dt) * 1.01
    if pire.sum():
        j = np.argmin(d[pire] / np.cbrt(Ms)[None], 1)
        print(f"  plus petit pas ({pire.sum()} part.) : puits le plus proche (en rayons de Hill relatifs) ->",
              dict(zip(*np.unique(j, return_counts=True))), "; distance méd à ce puits (UA)",
              np.round(np.median(d[pire][np.arange(pire.sum()), j]), 3))
    return R, rho, dt, ts


Rg, rhog, dtg, tsg = etude("gaz", gaz, float(p["massoftype"]))
mp = float(p.get("massoftype_7", p.get("massoftype_8", 0)))
Rd, rhod, dtd, tsd = etude("poussière", pou, mp)
print("\n=== rapport poussière/gaz local (ρ issues de h), poussière au plan médian")
for a, b in [(10, 16), (16, 25), (25, 40), (40, 60), (60, 80), (80, 120)]:
    s = (Rd >= a) & (Rd < b); g = (Rg >= a) & (Rg < b)
    if s.sum() and g.sum():
        print(f"  R {a}–{b} : ρ_poussière méd {np.median(rhod[s]):.3g} (max {rhod[s].max():.3g}) ; ρ_gaz méd {np.median(rhog[g]):.3g} (max {rhog[g].max():.3g})")
