#!/usr/bin/env python3
"""Chantier S6b — toute population est nommée (Marc, 14/12/2026).

Complète les cartes d'entités (donnees/civ/civ_XXX.u16.gz, 0,25°) là où une maille est peuplée
(donnees/densite.bin.gz) sans entité : culture archéologique, sinon groupe ethnolinguistique
(prepa/s6b/populations.csv), sinon mode de vie (« chasseurs-cueilleurs », « agriculteurs
villageois », « pasteurs nomades »). Idempotent : les ajouts d'un passage précédent sont retirés
avant d'être refaits. Noms ajoutés à prepa/noms_fr.csv et donnees/civ/noms_fr.json (statut
« littérature »).
"""
import colorsys
import csv
import gzip
import hashlib
import json
import math
import os

import numpy as np
from scipy import ndimage

ICI = os.path.dirname(os.path.abspath(__file__))
HUM = os.path.abspath(os.path.join(ICI, '..', '..'))
DON = os.path.join(HUM, 'donnees')
CIVD = os.path.join(DON, 'civ')
W, H = 720, 360
LAT4 = 90 - (np.arange(720) + 0.5) * 0.25
LON4 = -180 + (np.arange(1440) + 0.5) * 0.25
INTERDITS = ('tribu', 'sauvage', 'primiti', 'barbare')


def lire_csv(p):
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader([l for l in f if l.strip() and not l.startswith('#')], delimiter=';'))


_rng = np.random.default_rng(14122026)
_BX = ndimage.gaussian_filter(_rng.normal(size=(720, 1440)), 12, mode='wrap')
_BY = ndimage.gaussian_filter(_rng.normal(size=(720, 1440)), 12, mode='wrap')
_BX *= 1.5 / _BX.std(); _BY *= 1.5 / _BY.std()
LONW, LATW = LON4[None, :] + _BX, LAT4[:, None] + _BY       # contours flous : boîtes déformées (±1,5°)


def boites(spec):
    m = np.zeros((720, 1440), bool)
    for b in spec.split('|'):
        lo0, lo1, la0, la1 = map(float, b.split(','))
        m |= (LONW >= lo0) & (LONW < lo1) & (LATW >= la0) & (LATW < la1)
    return m


def lab(rgb):
    c = np.array(rgb, float) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    x, y, z = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]) @ c
    f = lambda t: np.cbrt(t) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(x / 0.95047), f(y), f(z / 1.08883)
    return np.array([116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)])


def couleur(nom, s=0.62, v=1.0):
    h = int(hashlib.md5(nom.encode()).hexdigest()[:6], 16) / 0xFFFFFF
    return [int(round(255 * c)) for c in colorsys.hsv_to_rgb(h, s, v)]


def main():
    meta = json.load(open(os.path.join(DON, 'meta.json')))
    D = meta['densite']
    b = gzip.open(os.path.join(DON, 'densite.bin.gz')).read()
    n, s = D['ncell'], D['nslice']
    cel = np.frombuffer(b, np.int32, n, D['o_cellules'])
    dq = np.frombuffer(b, np.uint8, n * s, D['o_pop']).reshape(s, n)
    q = np.cumsum(dq.astype(np.int64), axis=0) % 256
    pop = np.expm1(q * math.log1p(5e7) / 255)
    arr = np.full(W * H, 99999.0)
    arr[cel] = np.frombuffer(b, np.int16, n, D['o_arrivee'])
    arr4 = np.repeat(np.repeat(arr.reshape(H, W), 2, 0), 2, 1)
    AN = D['annees']

    def peuple(y):
        if y < AN[0]:
            return np.zeros((H, W), bool)
        y = min(y, AN[-1])
        k = max(i for i, a in enumerate(AN) if a <= y)
        k1 = min(k + 1, s - 1)
        w = 0 if k1 == k else (y - AN[k]) / (AN[k1] - AN[k])
        g = np.zeros(W * H)
        g[cel] = pop[k] * (1 - w) + pop[k1] * w
        return g.reshape(H, W) > 0

    cm = json.load(open(os.path.join(CIVD, 'civ_meta.json')))
    base = cm.get('id_base_s6b') or max(e['id'] for e in cm['entites'])
    cm['id_base_s6b'] = base
    cm['entites'] = [e for e in cm['entites'] if e['id'] <= base]
    nouveaux, par_cle = [], {}

    def entite(nom, niveau, cle, coul, debut, fin, source):
        if cle not in par_cle:
            assert not any(x in nom.lower() for x in INTERDITS), nom
            e = dict(id=base + 1 + len(nouveaux), nom=nom, nom_en=nom, debut=debut, fin=fin, couleur=coul, flou=True,
                     niveau=niveau, source=source + ' (zone floue : hypothèse)')
            nouveaux.append(e); par_cle[cle] = e
        return par_cle[cle]['id']

    rows = lire_csv(os.path.join(ICI, 'populations.csv'))
    zones = [boites(r['zone']) for r in rows]
    afrique = (LON4[None, :] >= -20) & (LON4[None, :] < 52) & (LAT4[:, None] < 36) & ~((LON4[None, :] > 34) & (LAT4[:, None] > 12))
    ameriques = np.broadcast_to(LON4[None, :] < -25, (720, 1440))
    oceanie = (LON4[None, :] > 112) & (LAT4[:, None] < -10) | (LON4[None, :] > 129) & (LAT4[:, None] < 0)
    oceanie = oceanie | (LON4[None, :] < -130) & (LAT4[:, None] < 0)
    continents = [('Afrique', afrique), ('Amériques', ameriques & ~afrique), ('Océanie', oceanie & ~ameriques)]
    eurasie = ~(afrique | ameriques | oceanie)
    continents.append(('Eurasie', eurasie))
    pasteurs = [(boites('-5,35,15,30'), -7000, -3500), (boites('30,120,42,55'), -3500, 1900),
                (boites('35,60,15,30'), -3000, 1900), (boites('-17,40,12,18'), -3000, 1900)]
    MODES = {'chasseurs': ('Chasseurs-cueilleurs', [205, 160, 92]), 'agriculteurs': ('Agriculteurs villageois', [150, 214, 96]),
             'pasteurs': ('Pasteurs nomades', [232, 128, 84])}
    annees = cm['annees']
    G = cm['groupe']
    stats = []
    voisins = {}
    for g in range(math.ceil(len(annees) / G)):
        f = os.path.join(CIVD, f'civ_{g:03d}.u16.gz')
        t = np.frombuffer(gzip.open(f).read(), np.uint16).reshape(-1, 720, 1440).copy()
        t[t > base] = 0
        for kk in range(t.shape[0]):
            k = g * G + kk
            y0 = annees[k]
            y1 = annees[k + 1] if k + 1 < len(annees) else 2024
            p = peuple(y0) | peuple((y0 + y1) // 2) | peuple(y1 - 1)
            p = ndimage.binary_dilation(p, iterations=2, structure=np.ones((3, 3)))
            p4 = np.repeat(np.repeat(p, 2, 0), 2, 1)
            m = t[kk]
            libre = p4 & (m == 0)
            if not libre.any():
                continue
            ym = (y0 + y1) / 2
            fb = np.zeros((720, 1440), np.int32)
            for r, z in zip(rows, zones):
                if not (float(r['debut']) <= ym < float(r['fin'])):
                    continue
                sel = libre & (fb == 0) & z
                if r['agricole'] == '1':
                    sel &= arr4 <= ym
                if sel.any():
                    fb[sel] = entite(r['nom'], r['niveau'], ('l', r['nom']), couleur(r['nom']), int(r['debut']), int(r['fin']), r['source'])
            reste = libre & (fb == 0)
            if reste.any():
                agri = arr4 <= ym
                past = np.zeros_like(reste)
                for z, a, bb in pasteurs:
                    if a <= ym < bb:
                        past |= z
                for mode, sel in (('agriculteurs', reste & agri), ('pasteurs', reste & ~agri & past),
                                  ('chasseurs', reste & ~agri & ~past)):
                    sel = sel & (fb == 0)
                    if sel.any():
                        nom, c = MODES[mode]
                        fb[sel] = entite(nom, 'mode de vie', ('m', mode), c, -10000, 2023,
                                         'mode de vie, terme de l\'anthropologie')
            m[libre] = fb[libre]
            stats.append((y0, int(libre.sum())))
            if y0 <= 1950:
                for a_, b_ in ((m[:, :-1], m[:, 1:]), (m[:-1, :], m[1:, :])):
                    d = (a_ != b_) & (a_ > 0) & (b_ > 0) & ((a_ > base) | (b_ > base))
                    if d.any():
                        pr = np.unique(np.stack([a_[d], b_[d]], 1), axis=0)
                        for x, y in pr.tolist():
                            voisins.setdefault(x, set()).add(y); voisins.setdefault(y, set()).add(x)
        with gzip.GzipFile(f, 'wb', 9, mtime=0) as o:
            o.write(t.tobytes())
    fixes = {e['id']: e['couleur'] for e in cm['entites']}
    cand = [[int(round(255 * c)) for c in colorsys.hsv_to_rgb(h / 72, sa, va)]
            for h in range(72) for sa in (0.45, 0.65, 0.85) for va in (0.8, 1.0)]
    LC = np.array([lab(c) for c in cand])
    for e in sorted(nouveaux, key=lambda e: -len(voisins.get(e['id'], ()))):
        vs = [fixes[v] for v in voisins.get(e['id'], ()) if v in fixes]
        voulu = lab(e['couleur'])
        if vs:
            dmin = np.min(np.linalg.norm(LC[:, None, :] - np.array([lab(c) for c in vs])[None], axis=2), axis=1)
        else:
            dmin = np.full(len(cand), 99.0)
        score = np.minimum(dmin, 40) * 10 - np.linalg.norm(LC - voulu, axis=1)
        k = int(np.argmax(score))
        e['couleur'] = cand[k]; fixes[e['id']] = cand[k]
        if dmin[k] < 30:
            print('couleur serrée :', e['nom'], round(float(dmin[k]), 1))
    cm['entites'] += nouveaux
    cm['sources'] = cm['sources'].split(' ; populations sans État')[0] + ' ; populations sans État : prepa/s6b/populations.csv (hypothèse)'
    json.dump(cm, open(os.path.join(CIVD, 'civ_meta.json'), 'w'), ensure_ascii=False)
    nf = json.load(open(os.path.join(CIVD, 'noms_fr.json')))
    for e in nouveaux:
        nf[e['nom_en']] = {'nom': e['nom'], 'courant': '', 'sous': ''}
    json.dump(nf, open(os.path.join(CIVD, 'noms_fr.json'), 'w'), ensure_ascii=False)
    pc = os.path.join(HUM, 'prepa', 'noms_fr.csv')
    lignes = open(pc, encoding='utf-8').read().splitlines()
    connus = {l.split(';')[0] for l in lignes}
    with open(pc, 'a', encoding='utf-8') as o:
        for e in nouveaux:
            if e['nom'] not in connus:
                o.write(f"{e['nom']};{e['nom']};littérature;;\n"); connus.add(e['nom'])
    print(f'{len(nouveaux)} entités ajoutées ; mailles complétées (0,25°) :', stats[::25])


if __name__ == '__main__':
    main()
