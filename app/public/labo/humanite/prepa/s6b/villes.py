#!/usr/bin/env python3
"""Chantier S6b — villes depuis −3700 (Stadestér 1.0, Confoederatio, licence MIT).

Source : dépôt GitHub Confoederatio/Stadester (« Stadestér », Kätzchen et Tacitus 2025,
doi:10.5281/zenodo.17172244, licence MIT) — base urbaine de ≈ 40 000 villes, 3000 av. J.-C. → 2025,
qui reprend Chandler (1987), Modelski (2003), Reba, Reitsma et Seto (2016), Buringh, De Vries,
Populstat, GHSL.

  · jusqu'à l'an 1000 : les tables de Reba et al. 2016 que le dépôt fournit (input/modelski/
    modelskiAncientV2.csv, input/chandler/chandlerV2.csv ; mêmes colonnes et coordonnées que Reba) :
    la table fusionnée du dépôt (input/uud/processed_stadester_cities.json) place les cités de
    Basse-Mésopotamie (Uruk, Ur, Lagash, Nippur, Umma…) aux coordonnées de Babylone et les y fond ;
    Modelski est préféré à Chandler quand les deux donnent la même date (Reba et al. 2016) ;
  · après l'an 1000 : la base fusionnée Stadestér (processed_stadester_cities.json), valeurs
    non nulles, années ≥ 1000 ;
  · entre deux dates publiées : interpolation logarithmique ; avant la première date d'une ville :
    apparition linéaire en 100 ans ; après la dernière : extinction linéaire en 200 ans (HYPOTHÈSE) ;
    passage des tables de Reba à la base fusionnée entre 1000 et 1050 (fondu linéaire).

Sortie : donnees/villes.bin.gz (float32 lon, float32 lat, puis uint16 population codée en log
par ville et par année de la grille) et donnees/villes.json (années, noms, codage, sources).

  python3 villes.py <dossier du dépôt Stadester>
"""
import csv
import gzip
import json
import math
import os
import sys

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
HUM = os.path.abspath(os.path.join(ICI, '..', '..'))
DON = os.path.join(HUM, 'donnees')
GRILLE = list(range(-3700, 1001, 100)) + list(range(1050, 1801, 50)) + list(range(1810, 2021, 10)) + [2025]
PMIN = 10000                  # une ville entre dans le paquet si elle atteint 10 000 habitants
PMAX = 5e7
CODE = 65535 / math.log1p(PMAX)
BASCULE = 1000                # Reba (≤ 1000) → base fusionnée (≥ 1050)


def lire_reba(chemin):
    with open(chemin, encoding='latin-1') as f:
        r = list(csv.reader(f))
    tete = r[0]
    annees = {}
    for i, c in enumerate(tete):
        if c.startswith('BC_'):
            annees[i] = -int(c[3:])
        elif c.startswith('AD_'):
            annees[i] = int(c[3:])
    out = []
    for l in r[1:]:
        if len(l) < 6 or not l[3] or not l[4]:
            continue
        vals = {}
        for i, a in annees.items():
            if i < len(l) and l[i].strip():
                try:
                    v = float(l[i])
                except ValueError:
                    continue
                if v > 0:
                    vals[a] = v
        if vals:
            out.append({'nom': l[0].strip(), 'pays': l[2].strip(), 'lat': float(l[3]), 'lon': float(l[4]), 'val': vals})
    return out


def dist_km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a['lat'], a['lon'], b['lat'], b['lon']))
    return 6371 * 2 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))


def reba(depot):
    """Tables de Reba et al. 2016 : Modelski (ancien) prioritaire, Chandler complète ; jusqu'à l'an 1000."""
    mod = lire_reba(os.path.join(depot, 'input', 'modelski', 'modelskiAncientV2.csv'))
    cha = lire_reba(os.path.join(depot, 'input', 'chandler', 'chandlerV2.csv'))
    villes = [dict(v, src='Modelski') for v in mod]
    for c in cha:
        m = next((v for v in villes if v['src'] == 'Modelski' and (v['nom'] == c['nom'] or dist_km(v, c) < 10)), None)
        if m:
            for a, x in c['val'].items():
                m['val'].setdefault(a, x)
        else:
            villes.append(dict(c, src='Chandler'))
    for v in villes:
        v['val'] = {a: x for a, x in v['val'].items() if a <= BASCULE}
    return [v for v in villes if v['val']]


def fusionnee(depot):
    d = json.load(open(os.path.join(depot, 'input', 'uud', 'processed_stadester_cities.json'), encoding='utf-8'))
    out = []
    for k, e in d.items():
        vals = {}
        for a, x in (e.get('population') or {}).items():
            try:
                a, x = int(a), float(x)
            except (TypeError, ValueError):
                continue
            if x > 0 and a >= BASCULE and a <= 2025:
                vals[a] = x
        if not vals or not e.get('coords'):
            continue
        la, lo = e['coords']
        out.append({'nom': e.get('name') or k, 'pays': e.get('country', ''), 'lat': float(la), 'lon': float(lo), 'val': vals, 'src': 'Stadestér'})
    return out


def serie(vals, debut_min=None, fin_max=None):
    """Population aux années de la grille (interpolation log ; apparition 100 ans, extinction 200 ans)."""
    ans = sorted(vals)
    a0, a1 = ans[0], ans[-1]
    out = np.zeros(len(GRILLE))
    for g, y in enumerate(GRILLE):
        if debut_min is not None and y < debut_min:
            continue
        if fin_max is not None and y > fin_max:
            continue
        if y < a0:
            out[g] = vals[a0] * max(0.0, 1 - (a0 - y) / 100)
        elif y > a1:
            out[g] = vals[a1] * max(0.0, 1 - (y - a1) / 200)
        else:
            j = max(i for i, a in enumerate(ans) if a <= y)
            if ans[j] == y:
                out[g] = vals[y]
            else:
                p, q = ans[j], ans[j + 1]
                t = (y - p) / (q - p)
                out[g] = math.exp(math.log(vals[p]) * (1 - t) + math.log(vals[q]) * t)
    return out


def main():
    depot = sys.argv[1]
    A = reba(depot)
    B = fusionnee(depot)
    lignes, meta_v = [], []
    for v in A:
        s = serie(v['val'], fin_max=BASCULE)
        if s.max() >= PMIN:
            lignes.append(s); meta_v.append(v)
    for v in B:
        s = serie(v['val'], debut_min=BASCULE + 1)
        if s.max() >= PMIN:
            lignes.append(s); meta_v.append(v)
    P = np.array(lignes)
    q = np.round(np.log1p(np.minimum(P, PMAX)) * CODE).astype(np.uint16)
    lon = np.array([v['lon'] for v in meta_v], np.float32)
    lat = np.array([v['lat'] for v in meta_v], np.float32)
    n, T = q.shape
    # colonne par année (toutes les villes d'une année contiguës : meilleure compression)
    brut = lon.tobytes() + lat.tobytes() + np.ascontiguousarray(q.T).tobytes()
    with gzip.open(os.path.join(DON, 'villes.bin.gz'), 'wb', compresslevel=9) as f:
        f.write(brut)
    meta = {'n': n, 'annees': GRILLE, 'code': CODE, 'pmin': PMIN,
            'noms': [v['nom'] for v in meta_v], 'pays': [v['pays'] for v in meta_v],
            'sources': [v['src'] for v in meta_v],
            'source': 'Stadestér 1.0 (Confoederatio, MIT) : tables de Reba et al. 2016 (Chandler, Modelski) jusqu\'à l\'an 1000, base fusionnée ensuite',
            'bascule': BASCULE}
    json.dump(meta, open(os.path.join(DON, 'villes.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'{n} villes (Reba : {sum(1 for v in meta_v if v["src"] != "Stadestér")}, base fusionnée : {sum(1 for v in meta_v if v["src"] == "Stadestér")}), '
          f'{T} années ; {os.path.getsize(os.path.join(DON, "villes.bin.gz")) / 1e6:.2f} Mo')
    for y in [-3500, -3000, -2500, -2000, -1000, 0, 1000, 1500, 1800, 1900, 2000, 2025]:
        g = GRILLE.index(y) if y in GRILLE else None
        if g is None:
            continue
        o = np.argsort(-P[:, g])[:3]
        print(y, ' ; '.join(f'{meta_v[i]["nom"]} {P[i, g]:.0f}' for i in o if P[i, g] > 0), f'| {int((P[:, g] > 0).sum())} villes, {P[:, g].sum() / 1e6:.2f} M')


if __name__ == '__main__':
    main()
