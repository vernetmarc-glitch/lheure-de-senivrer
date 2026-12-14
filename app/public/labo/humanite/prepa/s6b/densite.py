#!/usr/bin/env python3
"""Chantier S6b — répartition de la population par époque (−10 000 → −1000), puis HYDE.

Remplace la répartition HYDE 3.2.1 d'avant notre ère (qui reprend les contours des pays
actuels : maximum mondial à Mexico en −10 000) par un modèle fondé sur des données publiées,
HYPOTHÈSE signalée comme telle sur la page :

  chasseurs-cueilleurs  : habitabilité de sapiens (Timmermann et al. 2022, grille du chantier) ;
                          foyers sédentaires (Natoufien, Néolithique précéramique, Jōmon…) ;
  front agricole        : temps d'arrivée = départ du foyer + chemin / vitesse (Pinhasi, Fort &
                          Ammerman 2005 : 0,6–1,3 km/an ; ici 0,84 km/an depuis −8700, chemin sur la
                          grille, la mer coûte moitié moins que la terre : diffusion maritime du Cardial) ; autres foyers : prepa/s6b/foyers_agricoles.csv ;
  densité agricole      : capacité ∝ HYDE an 0 lissée (σ = 1,5°) ;
  radiocarbone          : p3k14c (Bird et al. 2022, Sci. Data 9, 27 ; dépôt people3k/p3k14c) :
                          modulation temporelle LOCALE (densité de dates d'une fenêtre / moyenne
                          de toutes les fenêtres au même lieu, puissance 0,3, bornée 0,81–1,23) : le biais
                          d'échantillonnage entre régions s'annule ;
  totaux                : HYDE 3.2.1 (interpolation log entre les tranches de 1 000 ans) ;
  −3000 → −1000         : glissement linéaire vers la répartition HYDE, puis HYDE seule.

Sortie : donnees/densite.bin.gz (même format que hyde.bin.gz, plus l'année d'arrivée de
l'agriculture par maille codage u8 logarithmique), et la
section « densite » de donnees/meta.json.

  python3 densite.py <dossier p3k14c (inst/p3k14c_scrubbed_fuzzed.csv)>
"""
import csv
import gzip
import json
import math
import os
import sys

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

ICI = os.path.dirname(os.path.abspath(__file__))
HUM = os.path.abspath(os.path.join(ICI, '..', '..'))
DON = os.path.join(HUM, 'donnees')
INTER = os.path.join(HUM, 'prepa', 'intermediaires')
W, H, NC = 720, 360, 720 * 360
LAT = 90 - (np.arange(H) + 0.5) * 0.5
LON = -180 + (np.arange(W) + 0.5) * 0.5
AIRE = (55.66 ** 2) * np.cos(np.radians(LAT))[:, None] * np.ones((1, W))
journal = []


def log(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True)
    journal.append(s)


def lire_csv(p):
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader([l for l in f if l.strip() and not l.startswith('#')], delimiter=';'))


# ------------------------------------------------------------------ entrées
META = json.load(open(os.path.join(DON, 'meta.json')))
HM = META['hyde']
B = gzip.open(os.path.join(DON, 'hyde.bin.gz')).read()
HC = np.frombuffer(B, np.int32, HM['ncell'], HM['o_cellules'])
HQ = np.frombuffer(B, np.uint16, HM['ncell'] * HM['nslice'], HM['o_pop']).reshape(HM['nslice'], -1)
HPOP = 2.0 ** (HQ / 2600.0) - 1
HLPC = np.frombuffer(B, np.float32, HM['ncell'], HM['o_lpc'])
HSOUS = np.frombuffer(B, np.uint8, HM['ncell'] * 36, HM['o_sous']).reshape(-1, 36)
HAN = HM['annees']
HTOT = dict(zip(HAN, HM['totaux']))


def grille(s):
    g = np.zeros(NC)
    g[HC] = HPOP[s]
    return g.reshape(H, W)


POIDS = np.frombuffer(gzip.open(os.path.join(DON, 'poids.u8.gz')).read(), np.uint8)
HAB = POIDS[5 * NC:6 * NC].reshape(H, W) / 255.0
LIGN = np.load(os.path.join(INTER, 'lignees_0p5.npz'))
A_SAP = np.maximum(LIGN['A_sapiens'], LIGN['A_sapiens1'])
SEUIL = np.frombuffer(gzip.open(os.path.join(DON, 'seuil_0p5.i16.gz')).read(), np.int16).reshape(H, W)
NIV = np.frombuffer(gzip.open(os.path.join(DON, 'niveau_marin.f32.gz')).read(), np.float32)
REL = np.load(os.path.join(INTER, 'relief_0p1.npz'))['z']          # 1800 × 3600, m


def niveau(age):
    x = age / 1000.0
    i = int(min(len(NIV) - 2, max(0, math.floor(x))))
    return float(NIV[i] + (NIV[i + 1] - NIV[i]) * (x - i))


def total(annee):
    """HYDE 3.2.1, interpolation log entre tranches."""
    a = sorted(HTOT)
    if annee in HTOT:
        return HTOT[annee]
    for x0, x1 in zip(a[:-1], a[1:]):
        if x0 < annee < x1:
            w = (annee - x0) / (x1 - x0)
            return math.exp(math.log(HTOT[x0]) * (1 - w) + math.log(HTOT[x1]) * w)
    raise ValueError(annee)


def lissage(g, sigma):
    return ndimage.gaussian_filter(g, sigma, mode=('nearest', 'wrap'))


def disque(lon, lat, r_km):
    la, lo = np.radians(LAT)[:, None], np.radians(LON)[None, :]
    la0, lo0 = math.radians(lat), math.radians(lon)
    c = np.sin(la) * math.sin(la0) + np.cos(la) * math.cos(la0) * np.cos(lo - lo0)
    return 6371 * np.arccos(np.clip(c, -1, 1)) <= r_km


def boites(spec):
    m = np.zeros((H, W), bool)
    for b in spec.split('|'):
        lo0, lo1, la0, la1 = map(float, b.split(','))
        m |= (LON[None, :] >= lo0) & (LON[None, :] < lo1) & (LAT[:, None] >= la0) & (LAT[:, None] < la1)
    return m


# ------------------------------------------------------------------ front agricole
TERRE_ACT = SEUIL > niveau(7000)        # côtes vers −5000


def temps_arrivee():
    T = np.full((H, W), 99999.0)
    intens = np.zeros((H, W))
    for f in lire_csv(os.path.join(ICI, 'foyers_agricoles.csv')):
        dom = boites(f['domaine'])
        if f.get('exclu'):
            dom &= ~boites(f['exclu'])
        idx = np.flatnonzero(dom.ravel())
        pos = -np.ones(NC, np.int64)
        pos[idx] = np.arange(len(idx))
        i, j = idx // W, idx % W
        rows, cols, w = [], [], []
        for di, dj in [(0, 1), (1, 0), (1, 1), (1, -1)]:
            i2, j2 = i + di, (j + dj) % W
            ok = (i2 < H)
            c2 = np.where(ok, i2 * W + j2, 0)
            p2 = np.where(ok, pos[c2], -1)
            ok &= p2 >= 0
            la = np.radians((LAT[i[ok]] + LAT[i2[ok]]) / 2)
            d = 55.66 * np.sqrt((dj * np.cos(la)) ** 2 + di ** 2)
            cout = np.where(TERRE_ACT.ravel()[idx[ok]] & TERRE_ACT.ravel()[c2[ok]], 1.0, 0.5)
            rows.append(pos[idx[ok]]); cols.append(p2[ok]); w.append(d * cout)
        G = coo_matrix((np.concatenate(w), (np.concatenate(rows), np.concatenate(cols))), shape=(len(idx), len(idx))).tocsr()
        i0 = int((90 - float(f['lat'])) / 0.5); j0 = int((float(f['lon']) + 180) / 0.5)
        src = pos[i0 * W + j0]
        if src < 0:
            log('foyer hors domaine :', f['nom']); continue
        dist = dijkstra(G, directed=False, indices=src)
        t = float(f['debut']) + dist / float(f['vitesse_km_an'])
        tt = np.full(NC, 99999.0); tt[idx] = t
        tt = tt.reshape(H, W)
        if f.get('plancher'):
            tt = np.maximum(tt, float(f['plancher']))
        neuf = tt < T
        T = np.where(neuf, tt, T)
        intens = np.where(neuf, float(f['intensite']), intens)
    # retards régionaux publiés (hypothèse : arrêt du front au contact des chasseurs-cueilleurs
    # côtiers du nord ; Rowley-Conwy 2011, Curr. Anthropol. 52 S4) : îles Britanniques et
    # Scandinavie méridionale vers −4000 ; pas d'agriculture au nord de 61° N avant −1000
    nord = boites(f'-12,30,52,61|-12,-2,49.5,61')
    T = np.where(nord & (T < 99999), np.maximum(T, -4000.0), T)
    T = np.where(boites('-30,180,61,90'), 99999.0, T)
    return T, intens


# ------------------------------------------------------------------ radiocarbone p3k14c
CAL = [(0, 0), (500, 530), (1000, 930), (1500, 1380), (2000, 1950), (2500, 2600), (3000, 3200), (3500, 3780),
       (4000, 4480), (4500, 5150), (5000, 5730), (5500, 6300), (6000, 6840), (6500, 7420), (7000, 7830),
       (7500, 8330), (8000, 8870), (8500, 9500), (9000, 10200), (9500, 10750), (10000, 11600), (10500, 12500),
       (11000, 12900), (11500, 13350), (12000, 13900), (13000, 15600), (14000, 17100), (15000, 18400)]
# étalonnage approché (points lus sur IntCal20, Reimer et al. 2020) : suffisant pour des fenêtres de 500 ans


def p3k14c(chemin):
    xs, ys = zip(*CAL)
    lon, lat, an = [], [], []
    with open(chemin, encoding='utf-8', errors='replace') as f:
        for r in csv.DictReader(f):
            try:
                a, e, lo, la = float(r['Age']), float(r['Error']), float(r['Long']), float(r['Lat'])
            except (ValueError, TypeError):
                continue
            if not (0 < a < 15000) or e > 300 or not (-180 <= lo <= 180 and -90 <= la <= 90):
                continue
            lon.append(lo); lat.append(la); an.append(1950 - np.interp(a, xs, ys))
    return np.array(lon), np.array(lat), np.array(an)


def modulation(annees, chemin):
    lon, lat, an = p3k14c(chemin)
    log(f'p3k14c : {len(an)} dates retenues (erreur ≤ 300 ans)')
    i = np.clip(((90 - lat) / 0.5).astype(int), 0, H - 1)
    j = np.clip(((lon + 180) / 0.5).astype(int), 0, W - 1)
    K = []
    for y in annees:
        w = np.clip(1 - np.abs(an - y) / 500.0, 0, None)       # fenêtre triangulaire ± 500 ans
        g = np.zeros((H, W))
        np.add.at(g, (i, j), w)
        K.append(lissage(g, 4.0))                               # σ = 2°
    K = np.array(K)
    eps = 0.02
    moy = K.mean(axis=0)
    return np.clip((K + eps) / (moy + eps), 0.5, 2.0) ** 0.3


# ------------------------------------------------------------------ modèle
def modele(annees, T, intens, M):
    hyde0 = grille(HAN.index(0)) / AIRE
    cap = np.sqrt(10 * np.clip(lissage(hyde0, 3.0), 0, 40))      # capacité agricole : écarts adoucis (racine)
    foyers = lire_csv(os.path.join(ICI, 'foyers_sedentaires.csv'))
    out = []
    for k, y in enumerate(annees):
        age = 2023 - y
        occ = (A_SAP >= age) & (SEUIL > niveau(age)) & (HAB > 0)
        hg = 0.05 * HAB
        for f in foyers:
            if float(f['debut']) <= y <= float(f['fin']):
                hg = np.where(disque(float(f['lon']), float(f['lat']), float(f['rayon_km'])), hg * float(f['facteur']), hg)
        u = np.clip((y - T) / 1200.0, 0, 1)
        a = u * u * (3 - 2 * u)
        g = np.exp(np.clip((y - T - 1200) / 2500.0, 0, 2.1))         # croissance après l'arrivée : × e tous les 2 500 ans, au plus × 8
        d = (hg * (1 - a) + 0.25 * cap * intens * a * g) * M[k]
        d = np.where(occ, d, 0.0)
        p = d * AIRE
        out.append(p / p.sum() * total(y))
    return out


def main():
    p3 = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/people3k/p3k14c'
    p3 = os.path.join(p3, 'inst', 'p3k14c_scrubbed_fuzzed.csv') if os.path.isdir(p3) else p3
    modele_an = list(range(-10000, -2999, 250)) + [-2500, -2000, -1500, -1000]
    hyde_an = [a for a in HAN if a >= 0]
    T, intens = temps_arrivee()
    M = modulation(modele_an, p3)
    P = modele(modele_an, T, intens, M)
    # glissement vers HYDE : −3000 → −1000
    for k, y in enumerate(modele_an):
        b = min(1.0, max(0.0, (y + 3000) / 2000.0))
        if b > 0:
            hy = None
            if y in HAN:
                hy = grille(HAN.index(y))
            else:
                y0 = max(a for a in HAN if a <= y); y1 = min(a for a in HAN if a >= y)
                w = (y - y0) / (y1 - y0)
                hy = grille(HAN.index(y0)) * (1 - w) + grille(HAN.index(y1)) * w
            hy = hy / hy.sum() * total(y)
            P[k] = (1 - b) * P[k] + b * hy
    annees = modele_an + hyde_an
    tranches = P + [grille(HAN.index(a)) / grille(HAN.index(a)).sum() * total(a) for a in hyde_an]
    # cellules : toutes celles qui sont peuplées à une tranche
    peuple = np.zeros(NC, bool)
    for t in tranches:
        peuple |= t.ravel() > 0
    cel = np.flatnonzero(peuple).astype(np.int32)
    n, s = len(cel), len(annees)
    LMAX = math.log1p(5e7)
    q = np.array([np.round(255 * np.log1p(t.ravel()[cel]) / LMAX) for t in tranches]).clip(0, 255).astype(np.int16)
    dq = (np.diff(q, axis=0, prepend=0) % 256).astype(np.uint8)       # écarts d'une tranche à l'autre (mod 256)
    # lumière par humain et répartition infra-maille de 2017 (HYDE) ; ailleurs : 0 et uniforme
    rang = -np.ones(NC, np.int64); rang[HC] = np.arange(len(HC))
    r = rang[cel]
    lpc = np.where(r >= 0, HLPC[np.maximum(r, 0)], 0).astype(np.float32)
    sous = np.where((r >= 0)[:, None], HSOUS[np.maximum(r, 0)], 1).astype(np.uint8)
    arr = np.clip(T.ravel()[cel], -32000, 32000).astype(np.int16)
    parts, off = [], {}

    def ajoute(nom, a, align=4):
        pos = sum(len(x) for x in parts)
        pad = (-pos) % align
        if pad:
            parts.append(b'\0' * pad); pos += pad
        off[nom] = pos
        parts.append(a.tobytes())
    ajoute('o_cellules', cel); ajoute('o_lpc', lpc); ajoute('o_pop', dq); ajoute('o_sous', sous, 1)
    ajoute('o_arrivee', arr, 2)
    with gzip.GzipFile(os.path.join(DON, 'densite.bin.gz'), 'wb', 9, mtime=0) as f:
        f.write(b''.join(parts))
    sec = dict(ncell=n, nslice=s, annees=annees, ages=[2023 - a for a in annees],
               totaux=[float(t.sum()) for t in tranches], codage_pop='u8, écarts mod 256 entre tranches ; q cumulé : effectif = exp(q · ln(1 + 5e7) / 255) − 1', **off,
               version='S6b : modèle −10 000 → −1000 (hypothèse : front de Pinhasi et al. 2005, p3k14c, habitabilité) '
                       'puis HYDE 3.2.1', modele_jusqua=-1000, hyde_depuis=-3000)
    META['densite'] = sec
    json.dump(META, open(os.path.join(DON, 'meta.json'), 'w'), ensure_ascii=False, indent=1)
    # diagnostics
    regions = {'Proche-Orient': '34,50,29,42|26,34,36,42', 'Europe du Nord': '-10,32,52,71', 'Europe de l\'Ouest': '-10,16,36,52',
               'Mésoamérique': '-118,-77,7,25', 'Chine': '98,123,20,42', 'Japon': '124,146,30,46', 'Asie du Sud': '66,92,6,30',
               'Afrique de l\'Ouest': '-17,30,-5,15'}
    for y in (-10000, -8000, -6000, -4000, -3000, -1000):
        t = tranches[annees.index(y)]
        log(y, ' ; '.join(f'{k} {t[boites(v)].sum() / AIRE[boites(v) & (t > 0)].sum():.3f}' for k, v in regions.items()))
    log(f'{n} mailles, {s} tranches ; {sum(len(x) for x in parts) / 1e6:.1f} Mo bruts')
    open(os.path.join(ICI, 'journal-densite.txt'), 'w').write('\n'.join(journal) + '\n')


if __name__ == '__main__':
    main()
