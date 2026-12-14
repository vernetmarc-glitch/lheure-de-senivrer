#!/usr/bin/env python3
"""Disque C (FARGO3D, grille 2D) → points publiés, au format du disque A (disque.json + paquets).

Chaque point porte une masse FIXE (masse de poussière initiale / 25 000 ; masse de gaz initiale
/ 8 192) : le nombre de points d'une maille est sa masse divisée par cette masse (partie entière,
plus un tirage pour le reste), jamais normalisé par l'image ni par l'instant. Position tirée
uniformément dans la maille ; hauteur tirée d'une gaussienne d'écart H (gaz) ou
H √(α/(α+St)) (grains sédimentés, Dubrulle et al. 1995) — la simulation est plane : hypothèse
signalée. Masse physique : disque de gaz de 0,005 M☉ entre 8 et 150 UA (comme le disque A).

    python3 assembler.py SORTIE_FARGO DOSSIER_DONNEES [--instants 20] [--diag diag.txt]
"""
import argparse
import glob
import json
import os
import re

import numpy as np
from scipy.spatial import cKDTree

R0_UA = 10.0
AN_PAR_UNITE = 31.6227766 / (2 * np.pi)       # orbite à 10 UA autour de 1 M☉ : 31,62 ans
M_GAZ_DISQUE = 0.005                          # M☉, gaz entre Ymin et Ymax à t = 0
N_POUSSIERE, N_GAZ = 25000, 8192
LOG_H = (-2.0, 3.0)
KVOIS = 32
PAR_PAQUET = 5
NGHY = 3


def lit_par(dossier):
    p = {}
    for nom in glob.glob(os.path.join(dossier, "variables.par")):
        for l in open(nom):
            s = l.split()
            if len(s) >= 2:
                p[s[0].upper()] = s[1]
    return p


def code_pos(p, L):
    q = np.zeros(p.shape, np.uint16)
    ok = ~np.isnan(p[:, 0])
    q[ok] = np.clip(np.round(32768 + p[ok] / L * 32767), 1, 65535).astype(np.uint16)
    return q, ok


def code_h(p, ok):
    c = np.zeros(len(p), np.uint8)
    if ok.sum() > KVOIS + 1:
        d, _ = cKDTree(p[ok]).query(p[ok], k=KVOIS + 1)
        h = np.maximum(d[:, -1] / 2, 1e-2)
        c[ok] = np.clip(np.round(1 + 254 * (np.log10(h) - LOG_H[0]) / (LOG_H[1] - LOG_H[0])), 1, 255).astype(np.uint8)
    return c


class Grille:
    def __init__(self, d):
        self.d = d
        self.par = lit_par(d)
        xe = np.loadtxt(os.path.join(d, "domain_x.dat"))
        ye = np.loadtxt(os.path.join(d, "domain_y.dat"))[NGHY:-NGHY]
        self.xe, self.ye = xe, ye                 # azimut (rad), rayon (unités R0)
        self.Nx, self.Ny = len(xe) - 1, len(ye) - 1
        self.aire = 0.5 * np.outer(ye[1:] ** 2 - ye[:-1] ** 2, np.diff(xe))   # (Ny, Nx)
        self.h0 = float(self.par.get("ASPECTRATIO", 0.05)); self.fl = float(self.par.get("FLARINGINDEX", 0.25))
        self.alpha = float(self.par.get("ALPHA", 1e-3))
        self.st = [1 / float(self.par.get("INVSTOKES1", 50)), 1 / float(self.par.get("INVSTOKES2", 10))]
        self.dt_sortie = float(self.par.get("DT", 11.341)) * int(self.par.get("NINTERM", 50))

    def champ(self, nom, n):
        f = os.path.join(self.d, f"{nom}{n}.dat")
        return np.fromfile(f, "<f8").reshape(self.Ny, self.Nx)

    def sorties(self):
        ns = []
        for f in glob.glob(os.path.join(self.d, "gasdens*.dat")):
            m = re.search(r"gasdens(\d+)\.dat$", f)
            if m and all(os.path.exists(os.path.join(self.d, f"{c}{m.group(1)}.dat")) and
                         os.path.getsize(os.path.join(self.d, f"{c}{m.group(1)}.dat")) == 8 * self.Nx * self.Ny
                         for c in ("gasdens", "dust1dens", "dust2dens")):
                ns.append(int(m.group(1)))
        return sorted(ns)

    def planetes(self, n):
        P = []
        for k in range(8):
            f = os.path.join(self.d, f"planet{k}.dat")
            if not os.path.exists(f):
                break
            a = np.loadtxt(f, ndmin=2)
            ligne = a[np.argmin(np.abs(a[:, 0] - n))]
            P.append({"x": float(ligne[1] * R0_UA), "y": float(ligne[2] * R0_UA), "z": 0.0, "m": float(ligne[7])})
        return P


def tire(g, sig, m_pt, H_de_r, rng):
    """Points de masse m_pt tirés de la densité de surface sig (Ny, Nx) ; hauteur ~ N(0, H(r))."""
    m = sig * g.aire
    lam = m / m_pt
    n = np.floor(lam).astype(np.int64)
    n += (rng.random(lam.shape) < (lam - n))
    jj, ii = np.nonzero(n)
    k = n[jj, ii]
    jj, ii = np.repeat(jj, k), np.repeat(ii, k)
    r1, r2 = g.ye[jj], g.ye[jj + 1]
    r = np.sqrt(r1 ** 2 + rng.random(len(jj)) * (r2 ** 2 - r1 ** 2))
    ph = g.xe[ii] + rng.random(len(ii)) * (g.xe[ii + 1] - g.xe[ii])
    z = rng.standard_normal(len(r)) * H_de_r(r, jj, ii)
    return np.stack([r * np.cos(ph), r * np.sin(ph), z], 1) * R0_UA


def profil(g, sig):
    """Densité de surface moyennée en azimut (même unité que sig)."""
    return (sig * g.aire).sum(1) / g.aire.sum(1)


def paires(prof, rmil, rmin=10.0, rmax=140.0):
    """Extrema alternés du profil (log) ; une paire anneau/sillon compte si le rapport ≥ 2."""
    sel = (rmil >= rmin) & (rmil <= rmax)
    p, r = prof[sel], rmil[sel]
    ext = [(r[i], p[i]) for i in range(1, len(p) - 1) if (p[i] - p[i-1]) * (p[i+1] - p[i]) < 0]
    ok = [(a, b) for a, b in zip(ext, ext[1:]) if max(a[1], b[1]) >= 2 * min(a[1], b[1])]
    return ext, ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sortie"); ap.add_argument("donnees")
    ap.add_argument("--instants", type=int, default=20)
    ap.add_argument("--diag", default=None)
    a = ap.parse_args()
    g = Grille(a.sortie)
    ns = g.sorties()
    if len(ns) < 2:
        raise SystemExit("moins de deux sorties complètes : rien à publier")
    rng = np.random.default_rng(20261207)
    # échelle de masse : le gaz initial pèse M_GAZ_DISQUE
    mg0 = (g.champ("gasdens", ns[0]) * g.aire).sum()
    k_masse = M_GAZ_DISQUE / mg0
    md0 = sum((g.champ(f"dust{s}dens", ns[0]) * g.aire).sum() for s in (1, 2))
    m_pd, m_pg = md0 / N_POUSSIERE, mg0 / N_GAZ                       # unités du code, fixes
    rmil = np.sqrt(0.5 * (g.ye[1:] ** 2 + g.ye[:-1] ** 2)) * R0_UA
    Hg = lambda r: g.h0 * (r) ** (1 + g.fl)                          # H en unités R0 (r en R0)
    cibles = np.linspace(ns[0], ns[-1], min(a.instants, len(ns)))
    choix = sorted({min(ns, key=lambda n: abs(n - c)) for c in cibles})
    os.makedirs(a.donnees, exist_ok=True)
    instants, paquets, journal = [], {}, []
    for j, n in enumerate(choix):
        sg = g.champ("gasdens", n); s1 = g.champ("dust1dens", n); s2 = g.champ("dust2dens", n)
        sd = s1 + s2
        f2 = np.where(sd > 0, s2 / np.maximum(sd, 1e-300), 0.0)
        def Hd(r, jj, ii):
            # chaque point appartient à une famille, tirée selon la part de masse de la maille
            st = np.where(rng.random(len(r)) < f2[jj, ii], g.st[1], g.st[0])
            return Hg(r) * np.sqrt(g.alpha / (g.alpha + st))
        pd = tire(g, sd, m_pd, Hd, rng)
        pg = tire(g, sg, m_pg, lambda r, jj, ii: Hg(r), rng)
        if len(pd) > N_POUSSIERE:
            pd = pd[rng.choice(len(pd), N_POUSSIERE, replace=False)]
        if len(pg) > N_GAZ:
            pg = pg[rng.choice(len(pg), N_GAZ, replace=False)]
        PD = np.full((N_POUSSIERE, 3), np.nan); PD[:len(pd)] = pd
        PG = np.full((N_GAZ, 3), np.nan); PG[:len(pg)] = pg
        tout = np.concatenate([pd, pg])
        L = float(np.nanmax(np.abs(tout))) * 1.001
        qd, okd = code_pos(PD, L); qg, okg = code_pos(PG, L)
        hd, hg = code_h(PD, okd), code_h(PG, okg)
        bloc = qd.astype("<u2").tobytes() + hd.tobytes() + qg.astype("<u2").tobytes() + hg.tobytes()
        nom = f"paquet_disque_{j // PAR_PAQUET:02d}.bin"
        octet = sum(len(b) for b in paquets.get(nom, []))
        paquets.setdefault(nom, []).append(bloc)
        t_an = n * g.dt_sortie * AN_PAR_UNITE
        puits = [{"x": 0.0, "y": 0.0, "z": 0.0, "m": 1.0}] + g.planetes(n)
        instants.append({"t": t_an, "num": n, "L": L, "puits": puits, "fichier": nom, "octet": octet,
                         "n_poussiere": int(okd.sum()), "n_gaz": int(okg.sum())})
        pr = profil(g, sd)
        ext, ok = paires(pr, rmil)
        journal.append(f"sortie {n:4d} : t = {t_an:8.0f} ans ; poussière {okd.sum():5d} points "
                       f"({(sd * g.aire).sum() / md0 * 100:5.1f} % de la masse initiale), gaz {okg.sum()} ; "
                       f"paires anneau/sillon de contraste ≥ 2 dans Σ_poussière : {len(ok)} "
                       + " ".join(f"[{x[0]:.0f}→{y[0]:.0f} UA ×{max(x[1], y[1]) / max(min(x[1], y[1]), 1e-300):.1f}]" for x, y in ok))
    for nom, blocs in paquets.items():
        with open(os.path.join(a.donnees, nom), "wb") as f:
            for b in blocs:
                f.write(b)
    meta = {
        "version": 1,
        "source": {
            "code": "FARGO3D (Benítez-Llambay & Masset 2016, ApJS 223, 11), hydrodynamique 2D sur grille, "
                    "gaz + deux familles de grains (Benítez-Llambay, Krapp & Pessah 2019, ApJS 241, 25)",
            "fargo3d": open("fargo_sha.txt").read().strip() if os.path.exists("fargo_sha.txt") else "?",
            "modele": "trois planètes enfouies aux sillons de HL Tauri, d'après Dipierro et al. 2015 (MNRAS 453, L73)",
            "etoile_Msol": 1.0,
            "planetes": "0,36 ; 0,49 ; 1,0 MJ à 13,2 ; 32,3 ; 68,8 UA, orbites fixes",
            "disque": f"gaz {M_GAZ_DISQUE} M☉ de 8 à 150 UA, Σ ∝ R⁻¹, H/R = {g.h0} (R/10 UA)^{g.fl}, α = {g.alpha}",
            "poussiere": f"deux familles de grains, St = {g.st[0]:.3g} et {g.st[1]:.3g}, 0,5 % de la masse du gaz chacune, jusqu'à 120 UA",
            "points": "points de masse fixe tirés des densités de surface de la grille ; hauteur gaussienne "
                      "H (gaz), H √(α/(α+St)) (grains) : la simulation est plane, la hauteur est une hypothèse",
        },
        "unites": {"longueur": "UA", "temps": "an (depuis l'insertion des planètes)", "masse": "M☉"},
        "n_poussiere": N_POUSSIERE, "n_gaz": N_GAZ,
        "m_poussiere": float(m_pd * k_masse), "m_gaz_particule": float(m_pg * k_masse),
        "fraction_gaz_publiee": 1.0,
        "codage_h": {"log_min": LOG_H[0], "log_max": LOG_H[1], "voisins": KVOIS},
        "instants": instants,
    }
    with open(os.path.join(a.donnees, "disque.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False)
    print(f"{len(instants)} instants publiés (t = 0 → {instants[-1]['t']:.0f} ans), {N_POUSSIERE} grains, {N_GAZ} points de gaz")
    print("\n".join(journal))
    if a.diag:
        # profil complet du dernier instant (pour suivre la croissance des anneaux)
        n = choix[-1]
        sd = g.champ("dust1dens", n) + g.champ("dust2dens", n); sg = g.champ("gasdens", n)
        pd_, pg_ = profil(g, sd), profil(g, sg)
        pd0 = profil(g, g.champ("dust1dens", ns[0]) + g.champ("dust2dens", ns[0]))
        pg0 = profil(g, g.champ("gasdens", ns[0]))
        with open(a.diag, "w", encoding="utf-8") as f:
            f.write("\n".join(journal) + "\n\nR (UA) | Σ_gaz/Σ_gaz(0) | Σ_poussière/Σ_poussière(0) — dernier instant\n")
            for i in range(0, g.Ny, 4):
                f.write(f"{rmil[i]:6.1f} {pg_[i] / pg0[i]:7.3f} {pd_[i] / max(pd0[i], 1e-300):9.3f}\n")


if __name__ == "__main__":
    main()
