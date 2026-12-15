#!/usr/bin/env python3
"""Contrôles de la page labo « humanité » (chantier S6 ; exigences N13, N14, N28, N29).

Mesure la page SERVIE (serveur local, Chrome sans tête, WebGL2 logiciel), pas un aperçu.
Les références viennent des sources, jamais de la page :
  - sites datés : prepa/sites_cles.csv (publications ; ROAD et Timmermann et al. 2022) ;
  - effectifs : prepa/effectifs_litterature.csv (avant l'Holocène, estimations publiées)
    et prepa/intermediaires/hyde_totaux.json (HYDE 3.2.1, sommes des grilles à 5′ ; 2023 : ONU) ;
  - Black Marble 2016 (NASA) : prepa/intermediaires/blackmarble_0p1.npz ;
  - relief et bathymétrie : prepa/intermediaires/relief_0p1.npz ; niveau marin : Spratt &
    Lisiecki 2016 (prepa/intermediaires/spratt2016.txt).

La page dessine, à la demande du contrôle, les mêmes points et les mêmes territoires que
le globe, mais en projection équirectangulaire (720 × 360, une maille de 0,5°), dans une
cible flottante relue par readPixels : c'est ce qui est dessiné qui est mesuré.

  C1 données     : paquet publié présent ; chaque site daté et chaque effectif sont repris
                   tels quels ; HYDE 3.3 couvre 10 000 av. J.-C. → 2023
  C2 sites       : chaque site daté est atteint par le territoire de sa lignée au plus tard
                   à sa date (à 10 % de son âge près : présent à 0,9, 0,95 ou 1 fois l'âge) ; chaque dernier refuge est encore
                   habité juste avant sa date (+10 %) et la lignée a disparu partout après
                   (−10 %)
  C3 remplacement: après 30 000 ans, plus aucune autre lignée que sapiens (territoires et
                   points)
  C4 densité     : à 30 instants de 7 Ma à aujourd'hui, nombre de points dessinés =
                   population / K (K fixe, celui de la légende), à 1 % + 1 point près,
                   lignée par lignée
  C5 Black Marble: aujourd'hui, lumière des points (1°, log) corrélée à Black Marble 2016
                   (log) : r ≥ 0,8 sur les terres
  C6 compteur    : aiguille = vitesse réelle du temps (log, 1 an → 10 Ga par seconde) à 1°
                   près après amortissement ; butée à l'arrêt ; flèche quand le temps
                   remonte ; lecture en clair ; cadran ≥ 80 px, ne masque ni le globe ni
                   les textes
  C7 erreurs     : aucune erreur JavaScript ni de console
  C8 lecture     : date, légende des 6 lignées, valeur de K, 3 fenêtres de temps,
                   lecture/pause ; globe non vide
  C9 générations : aux vitesses lentes, les points se renouvellent au rythme d'une
                   génération (≈ 25 ans) : ≥ 70 % inchangés après 5 ans, ≤ 30 % après 60 ans
  C10 ponts      : niveau marin : Béringie et plateau de la Sonde émergés il y a 20 000 ans,
                   submergés aujourd'hui (terres dessinées par la page)
  C11 fluidité   : 390 × 844 : temps JavaScript médian par image < 8 ms en lecture ;
                   poids avant la première image ≤ 10 Mo
  — passage 2 (relecture du maître, 23/11) —
  C12 traînées   : la teinte des territoires, dessinée en équirectangulaire (0,25°), n'a
                   pas de traînées : cohérence moyenne du tenseur de structure ≤ 0,45 à
                   2 Ma, 100 000, 40 000 et 10 000 ans (un semis isotrope ≈ 0,3 ; des
                   traînées parallèles → 1)
  C13 foyers     : avant l'Holocène, les points se regroupent en foyers comme de vraies
                   populations : indice de Clark et Evans (distance au plus proche voisin
                   / distance attendue au hasard sur l'aire habitée) ≤ 0,6 pour sapiens à
                   100 000 et 50 000 ans et pour erectus à 1 Ma (semis régulier > 1)
  C14 contact    : entre 60 000 et 30 000 ans (16 instants), sapiens et Néandertaliens ou
                   Dénisoviens se côtoient : au moins 6 instants où une même maille de 5°
                   porte des points des deux couleurs
  — passage 3 (retour de Marc, 23/11, 17 h 25 ; règle 0 bis) —
  C12 points intacts (remplace « aucun aplat » du passage 3 : Marc est revenu sur l'aplat le
                   24/11, 13 h 44 — léger et sous les points) : les points isolés ont le même
                   rendu avant et après 10 000 av. J.-C. (15 %) et avec ou sans le fond teinté
                   (éclat de crête et taille mesurés sur l'écran, écart ≤ 2 %)
  C13 densité    : avant l'Holocène, les points couvrent le territoire de leur lignée (pas de
                   « feux » groupés : indice de Clark et Evans ≥ 0,5) et sont plus denses près
                   des présences attestées (densité à moins de 300 km d'un site daté ≥ 1,5 ×
                   densité ailleurs) : sapiens 50 000 ans, erectus 1 Ma, Néandertaliens 60 000 ans
  C16 étiquettes : à 12 instants, chaque lignée présente (effectif de référence > 0) dont le
                   territoire fait face à l'observateur a son
                   étiquette lisible (≥ 11 px, opaque) dans le cadre, aucune lignée absente n'en
                   a, aucune ne chevauche une autre ni le cadran ; « arrive » dans les premiers
                   15 % de son existence, « s'efface » dans les derniers 15 %
  C17 couleurs   : couleurs des points de lignées différentes séparées (ΔE CIE76 ≥ 30 entre
                   toutes les paires, mesuré sur les points dessinés à l'écran)
  — passage 4 (demande de Marc, 23/11, 22 h 19 ; N38, N39, D-50) —
  C18 entités    : aux 10 dates témoins (−9000, −5000, −2500, −500, 100, 800, 1279, 1500,
                   1900, 2024), la carte des entités dessinée par la page (0,25°) correspond
                   aux données à ≥ 95 % en surface (Cliopatria rastérisée ici par shapely,
                   au centre des mailles ; foyers néolithiques de prepa/neolithique.csv) ;
                   chaque nom affiché est celui d'une entité présente, posé sur sa zone ;
                   toute entité de plus de 2 millions de km² visible est nommée tant que
                   l'écran porte moins de 12 noms (au-delà, la priorité est celle de C25)
  C19 couleurs   : tout point dans une entité en prend la couleur (≥ 99 % des pixels de
                   points hors frontières) ; deux entités voisines ont des couleurs écartées
                   de ΔE ≥ 30 (couleurs mesurées sur les points dessinés)
  C20 noms       : aucune étiquette (entités, lignées, cadran) n'en chevauche une autre, aux
                   10 dates ; apparition et disparition en fondu (transition d'opacité)
  C21 2024       : les frontières sont celles des États actuels : ≥ 90 % de la surface des
                   pays de Natural Earth (50 m) porte l'entité majoritaire de son pays, et
                   moins de 5 % des grands pays partagent leur entité avec un autre
  C22 temps      : en lecture, la vitesse juste après −3000 est au moins 10 fois plus lente
                   que juste avant ; le bouton « Époque historique » saute à −3000 et lit
  — passage 5 (relecture du maître, 24/11) —
  C23 français   : aux 10 dates, chaque nom d'entité affiché est celui de la table relue
                   prepa/noms_fr.csv, commence par une majuscule et ne contient aucun mot
                   anglais (Kingdom, Empire of, Dynasty, Republic, of, the…), sauf noms propres
                   invariants de la liste blanche
  C24 nuit       : aujourd'hui, la couleur des points retrouve celle des lumières de Black
                   Marble 2016 (ΔE ≤ 15 entre teintes médianes, éclat normalisé) ; en 1950, ≥ 99 %
                   des points portent encore la couleur de leur entité ; entre les deux, la
                   couleur glisse vers la lumière des villes (part 0 en 1950 → 0,9 en 2010)
  C25 noms choisis : au plus 12 noms d'entités à l'écran ; aucun à moins de 10 px du bord, ni
                   tronqué ; les 3 entités visibles qui pèsent le plus (aire × durée de vie)
                   sont nommées
  — passage 6 (retour de Marc, 24/11, 13 h 44) —
  C26 fond léger : chaque lignée présente a une zone très légèrement teintée sous ses points
                   (≤ 20 % de luminance ajoutée — D-51 —, mesurée à l'écran avec et sans fond, et visible
                   sur au moins 3 % du cadre) ; là où sapiens et Néandertaliens se recouvrent,
                   les deux teintes se lisent (chacune 20–80 % du mélange)
  C27 frontière  : diffuse (le fond déborde du territoire : ≥ 15 % de l'intérieur sur 2 px),
                   nettement plus marquée sur le front qui avance que sur un bord immobile
                   (× ≥ 2), contour découpé comme un lichen (rugosité ≥ 1,15)
  C29 fond perçu (passage 7, D-51) : à 1 Ma, 100 000 et 46 000 ans, chaque territoire de lignée
                   présente se distingue du sol nu : ΔE CIE76 moyen ≥ 6 entre l'écran avec et
                   sans fond, sur les pixels de terre du territoire, hors points
  — passage 8 (Marc, 24/11, 19 h 59, et revue d'usage) —
  C30 pays       : en 2023, zoomé (× 4) sur le Royaume-Uni, la France, l'Italie, le Japon,
                   l'Allemagne, l'Espagne, la Russie, la Chine, les États-Unis, l'Inde, le Brésil,
                   chacun porte son nom courant ; vue de l'Europe (× 3,2) : Royaume-Uni, France,
                   Allemagne, Italie, Espagne nommés (revue d'usage) ; aucun nom de régime en titre (le régime va en
                   sous-titre)
  C31 geste      : après un déplacement, les noms suivent en moins d'une seconde (12 au plus,
                   choisis sur la surface visible × durée) ; aucun ancré sur la face cachée ; le
                   zoom garde le point sous le doigt (≤ 15 px)
  C32 objet      : aucune étiquette sans objet : chaque nom d'entité est posé sur elle, chaque
                   nom de lignée à moins de 40 px de son territoire, plus de « Homo sapiens » après −10 000
  — passage 9 (noms d'avant 1800) —
  C33 noms anciens : 50 entités majeures de −3000 à 1800 (prepa/reference_noms_avant1800.csv, liste
                   relue) portent le nom attendu par un visiteur ; aucun nom affiché avant 1800 n'est
                   un libellé brut (Histoire…, Période…, Guerre…, Époque…, dates, numéro de
                   souverain) ni un nom anglais
  C34 revue 1/12 : (revue d'usage du passage 9) à −2500, vue du Proche-Orient à l'Indus, l'Égypte,
                   Sumer et l'Indus sont nommés ; zoomé (× 2,2), le globe ne brouille pas la
                   légende : fond du panneau ≤ 20/255 en moyenne sous ses textes
  C28 entités    : après −10 000, la teinte de fond est celle de l'entité (ΔE ≤ 15), légère
  C15 Timmermann : les 3 245 entrées datées de Timmermann et al. 2022 (table S1, d'après
                   ROAD) : la lignée de l'espèce est présente au lieu (± 1 maille) à un
                   instant de [0,9 × âge min ; âge max] pour ≥ 95 % des entrées, et
                   ≥ 90 % par espèce
  — passage 12 (jonction avec le globe de labo/terre, S3/S3b) —
  C47 côtes      : aujourd'hui, côtes de la page (plan 0,125°) et de labo/terre (PaleoDEM 0 Ma
                   de main, sa règle bilinéaire > 0 m) : médiane ≤ 1 km, 95 % ≤ 10 km, dans les
                   deux sens (hors |lat| ≥ 60°, glace, et hors terres ajoutées sous les humains) ;
                   terres ajoutées (mailles de 5' habitées que la grille de 0,25° met en mer)
                   ≤ 0,5 % des terres ; terres de labo/terre absentes ≤ 0,01 %
  C48 sources    : P0000.png et surface-juin.jpg chargés par la page, identiques (sha256) à ceux
                   de labo/terre sur main ; chromaticité des terres rendues ~ photographie (r ≥ 0,8)
  C49 mer        : aucune maille de 0,5° peuplée sans terre dessinée (9 époques, 2023 → 130 ka)
  C50 caméra     : orthographique, nord en haut, méridien central vertical (≤ 0,5 px), 3 vues
  C51 ponts fins : Béringie, Sonde, Sahul, Doggerland émergés à 21 ka, submergés aujourd'hui

Usage : python3 app/public/labo/humanite/controles.py [--port 8860] [--seul C4]
Code de sortie 0 si tout passe.
"""
import argparse
import csv
import functools
import http.server
import json
import math
import os
import re
import socket
import sys
import threading
import time

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.abspath(os.path.join(ICI, '..', '..'))
PREPA = os.path.join(ICI, 'prepa')
INTER = os.path.join(PREPA, 'intermediaires')
URL_PAGE = 'labo/humanite/index.html'

LIGNEES = ['hominines', 'erectus', 'neandertal', 'denisova', 'insulaires', 'sapiens']
CARTES = ['hominines', 'erectus', 'neandertal', 'denisova', 'insulaires', 'sapiens', 'sapiens1']
LIGNEE_DE_CARTE = {c: ('sapiens' if c == 'sapiens1' else c) for c in CARTES}

resultats = []


def verdict(code, ok, detail):
    resultats.append((code, bool(ok), detail))
    print(f"{'PASSE' if ok else 'ÉCHEC'}  {code}  {detail}", flush=True)


def port_libre(prefere):
    for p in [prefere] + list(range(8860, 8870)):
        with socket.socket() as s:
            try:
                s.bind(('127.0.0.1', p))
                return p
            except OSError:
                continue
    raise SystemExit('aucun port libre entre 8860 et 8869')


class Silencieux(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


def serveur(port):
    h = functools.partial(Silencieux, directory=PUBLIC)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


# ------------------------------------------------------------------ références (sources)

def lire_csv(chemin):
    with open(chemin, encoding='utf-8') as f:
        lignes = [l for l in f if l.strip() and not l.startswith('#')]
    return list(csv.DictReader(lignes, delimiter=';'))


def sites_reference():
    return [dict(r, lat=float(r['lat']), lon=float(r['lon']), age=float(r['age_ans']))
            for r in lire_csv(os.path.join(PREPA, 'sites_cles.csv'))]


def effectifs_reference():
    """{lignée: [(âge, effectif)]} : littérature avant l'Holocène, HYDE 3.3 ensuite (sapiens)."""
    p = os.path.join(PREPA, 'effectifs_litterature.csv')
    h = os.path.join(INTER, 'hyde_totaux_annees.json')
    if not (os.path.exists(p) and os.path.exists(h)):
        return None
    eff = {}
    for r in lire_csv(p):
        eff.setdefault(r['lignee'], []).append((float(r['age_ans']), float(r['effectif'])))
    # âges avant 2023 ; 2023 : Nations unies (WPP 2024), la dernière tranche HYDE 3.2.1 étant 2017
    hyde = {str(2023 - int(a)): float(v) for a, v in json.load(open(h)).items()}
    hyde['0'] = 8.09e9
    a_hyde = max(float(a) for a in hyde)
    eff['sapiens'] = [(a, e) for a, e in eff.get('sapiens', []) if a > a_hyde] + \
        [(float(a), float(v)) for a, v in hyde.items()]
    for k in eff:
        eff[k].sort(key=lambda x: -x[0])
    return eff


def interp_effectif(noeuds, age):
    """Interpolation log-linéaire en effectif, linéaire en âge ; 0 hors des noeuds."""
    if not noeuds or age > noeuds[0][0] or age < noeuds[-1][0]:
        return 0.0
    for (a0, e0), (a1, e1) in zip(noeuds, noeuds[1:]):
        if a0 >= age >= a1:
            if a0 == a1:
                return e1
            w = (a0 - age) / (a0 - a1)
            if e0 <= 0 or e1 <= 0:
                return e0 * (1 - w) + e1 * w
            return math.exp(math.log(e0) * (1 - w) + math.log(e1) * w)
    return noeuds[-1][1]


def niveau_marin():
    p = os.path.join(INTER, 'spratt2016.txt')
    if not os.path.exists(p):
        return None
    ages, sl = [], []
    for l in open(p, encoding='latin-1'):
        if l.startswith('#') or not l.strip():
            continue
        parts = l.split()
        try:
            a, s = float(parts[0]), float(parts[1])
        except (ValueError, IndexError):
            continue
        ages.append(a * 1000.0)
        sl.append(s)
    return np.array(ages), np.array(sl)


# ------------------------------------------------------------------ page

def ouvrir(pw, port, largeur=390, hauteur=844):
    nav = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True,
                             args=['--no-sandbox', '--use-angle=swiftshader',
                                   '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
                                   '--enable-webgl'])
    ctx = nav.new_context(viewport={'width': largeur, 'height': hauteur}, device_scale_factor=2,
                          is_mobile=True, has_touch=True)
    page = ctx.new_page()
    erreurs = []
    page.on('pageerror', lambda e: erreurs.append(f'pageerror: {e}'))
    page.on('console', lambda m: erreurs.append(f'console.{m.type}: {m.text}')
            if m.type == 'error' else None)
    octets = {'total': 0, 'avant': None}

    def reponse(r):
        try:
            n = r.headers.get('content-length')
            octets['total'] += int(n) if n else len(r.body())
        except Exception:
            pass
    page.on('response', reponse)
    page.goto(f'http://127.0.0.1:{port}/{URL_PAGE}?controle=1', wait_until='load')
    try:
        page.wait_for_function('window.__hum && window.__hum.pret === true', timeout=180000)
        octets['avant'] = octets['total']
    except Exception as e:
        erreurs.append(f'page non prête : {str(e)[:200]}')
    return nav, page, erreurs, octets


def plan(page, age, mode, carte=None):
    import base64
    r = page.evaluate('([a, m, c]) => window.__hum.plan(a, m, c)', [age, mode, carte])
    a = np.frombuffer(base64.b64decode(r['b64']), dtype=np.uint8 if r.get('u8') else np.float32).astype(np.float64)
    return a.reshape(r['h'], r['w'])


def pixel(lat, lon, w=720, h=360):
    x = int(min(w - 1, max(0, math.floor((lon + 180.0) / 360.0 * w))))
    y = int(min(h - 1, max(0, math.floor((90.0 - lat) / 180.0 * h))))
    return y, x


def present(masque_bits, bit, lat, lon, r=1):
    y, x = pixel(lat, lon, masque_bits.shape[1], masque_bits.shape[0])
    b = masque_bits[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].astype(np.int64)
    return bool(np.any((b >> bit) & 1))


# ------------------------------------------------------------------ contrôles

def c1_donnees(page):
    ok = True
    det = []
    manquants = [f for f in ['donnees/meta.json', 'donnees/sites.json', 'donnees/population.json']
                 if not os.path.exists(os.path.join(ICI, f))]
    if manquants:
        verdict('C1', False, f'paquet absent : {manquants}')
        return
    ref = sites_reference()
    pub = json.load(open(os.path.join(ICI, 'donnees/sites.json')))
    cle = lambda s: (s['lignee'], s['nom'], round(float(s['lat']), 3), round(float(s['lon']), 3),
                     round(float(s['age'])))
    a, b = sorted(map(cle, ref)), sorted(map(cle, pub))
    if a != b:
        ok = False
        det.append(f'sites publiés ≠ sources ({len(b)} / {len(a)})')
    eff = effectifs_reference()
    popu = json.load(open(os.path.join(ICI, 'donnees/population.json')))
    if eff is None:
        ok = False
        det.append('effectifs de référence absents (HYDE ou littérature)')
    else:
        for lig, noeuds in eff.items():
            pubn = sorted(((float(x), float(y)) for x, y in popu['noeuds'].get(lig, [])), key=lambda t: -t[0])
            if len(pubn) != len(noeuds) or any(abs(x0 - x1) > 0.5 or abs(y0 - y1) > 1e-6 * max(1, y0)
                                               for (x0, y0), (x1, y1) in zip(noeuds, pubn)):
                ok = False
                det.append(f'effectifs {lig} publiés ≠ sources')
        hy = {str(2023 - int(a)): v for a, v in json.load(open(os.path.join(INTER, 'hyde_totaux_annees.json'))).items()}
        ages = sorted(float(x) for x in hy)
        if not (ages[0] <= 10 and ages[-1] >= 12000):
            ok = False
            det.append(f'HYDE couvre {ages[-1]:.0f} → {ages[0]:.0f} ans seulement')
        det.append(f'{len(ages)} tranches HYDE, {hy[min(hy, key=float)] / 1e9:.2f} milliards aujourd\'hui')
    det.append(f'{len(ref)} sites')
    verdict('C1', ok, ' ; '.join(det))


def c2_sites(page):
    ref = sites_reference()
    echecs, n = [], 0
    caches = {}

    def bits(age):
        k = round(age, 3)
        if k not in caches:
            caches[k] = plan(page, age, 'territoire')
        return caches[k]
    for s in ref:
        bit = CARTES.index(s['lignee'])
        if s['role'] in ('origine', 'site'):
            n += 1
            if not any(present(bits(s['age'] * f), bit, s['lat'], s['lon']) for f in (0.9, 0.95, 1.0)):
                echecs.append(f"{s['nom']} ({s['lignee']}, {s['age']:.0f} ans)")
        elif s['role'] == 'refuge':
            n += 1
            m_avant = bits(s['age'] * 1.1)
            m_apres = bits(s['age'] * 0.9)
            if not present(m_avant, bit, s['lat'], s['lon'], r=4):
                echecs.append(f"refuge {s['nom']} vide avant {s['age']:.0f} ans")
            if np.any((m_apres.astype(np.int64) >> bit) & 1):
                echecs.append(f"{s['lignee']} encore présent après {s['age']:.0f} ans")
    verdict('C2', not echecs and n > 0,
            f'{n - len(echecs)}/{n} sites et refuges conformes' + (' ; ' + ' ; '.join(echecs[:8]) if echecs else ''))


def c3_remplacement(page):
    autres = 0
    for c in CARTES:
        if c not in ('sapiens', 'sapiens1'):
            autres |= 1 << CARTES.index(c)
    fautes = []
    for age in [30000, 25000, 20000, 12000, 1000, 0]:
        m = plan(page, age, 'territoire').astype(np.int64)
        n_terr = int(np.count_nonzero(m & autres))
        n_pts = 0
        for lig in LIGNEES[:-1]:
            n_pts += int(round(plan(page, age, 'comptage', lig).sum()))
        sap = int(np.count_nonzero(m & (1 << CARTES.index('sapiens'))))
        if n_terr or n_pts or sap == 0:
            fautes.append(f'{age} ans : {n_terr} mailles et {n_pts} points d\'autres lignées, {sap} mailles sapiens')
    verdict('C3', not fautes, 'seul sapiens après 30 000 ans' if not fautes else ' ; '.join(fautes))


def k_legende(page):
    t = page.evaluate("() => (document.querySelector('#legende-k') || {}).textContent || ''")
    m = re.search(r'([\d\s  ]+)\s*humains', t)
    return (float(re.sub(r'\D', '', m.group(1))) if m else None), t


INSTANTS = [7.0e6, 5.0e6, 3.0e6, 2.0e6, 1.5e6, 1.0e6, 7.0e5, 4.0e5, 3.0e5, 2.0e5, 1.2e5, 7.0e4,
            5.0e4, 4.0e4, 3.0e4, 2.0e4, 1.3e4, 1.25e4, 1.2e4, 9.0e3, 5.0e3, 2023, 1000, 500, 300,
            200, 100, 50, 20, 0]


def c4_densite(page):
    K, txt = k_legende(page)
    eff = effectifs_reference()
    if not K or eff is None:
        verdict('C4', False, f'K illisible dans la légende ({txt!r}) ou effectifs absents')
        return
    fautes, lignes = [], []
    for age in INSTANTS:
        tot_m, tot_a = 0, 0.0
        for lig in LIGNEES:
            att = interp_effectif(eff.get(lig, []), age) / K
            if lig == 'sapiens':
                att += interp_effectif(eff.get('sapiens1', []), age) / K
            mes = plan(page, age, 'comptage', lig).sum()
            tot_m += mes
            tot_a += att
            if abs(mes - att) > 1 + 0.01 * att:
                fautes.append(f'{age:.0f} ans {lig} : {mes:.0f} points pour {att:.1f} attendus')
        lignes.append(f'{age:.0f}:{tot_m:.0f}')
    verdict('C4', not fautes, (f'K = {K:.0f} humains par point ; ' + ' '.join(lignes[::5])) if not fautes
            else ' ; '.join(fautes[:8]) + f' (+{max(0, len(fautes) - 8)})')


def bloc(a, f):
    h, w = a.shape
    return a.reshape(h // f, f, w // f, f).mean(axis=(1, 3))


def c5_black_marble(page):
    p = os.path.join(INTER, 'blackmarble_0p1.npz')
    r = os.path.join(INTER, 'relief_0p1.npz')
    if not (os.path.exists(p) and os.path.exists(r)):
        verdict('C5', False, 'Black Marble ou relief absents des intermédiaires')
        return
    bm = bloc(np.load(p)['v'].astype(np.float64), 10)  # 1°
    terre = bloc((np.load(r)['z'] > 0).astype(np.float64), 10) > 0.5
    lum = bloc(plan(page, 0, 'lumiere'), 2)  # 0,5° -> 1°
    sel = terre & ((bm > 0) | (lum > 0))
    x, y = np.log10(1.0 + lum[sel]), np.log10(1.0 + bm[sel])
    rr = float(np.corrcoef(x, y)[0, 1]) if sel.sum() > 10 and x.std() > 0 else 0.0
    # pour information : nombre de points par maille (sans la lumière par humain) contre Black Marble
    n = bloc(plan(page, 0, 'comptage', 'sapiens'), 2)
    rn = float(np.corrcoef(np.log10(1.0 + n[sel]), y)[0, 1])
    verdict('C5', rr >= 0.8, f'r(log) = {rr:.3f} sur {int(sel.sum())} mailles de 1° (seuil 0,8) ; '
            f'densité de points seule : r = {rn:.3f}')


def angle_attendu(v):
    # spécification N28, composant commun app/public/commun/compteur.js : 27° par décade,
    # −135° à 1 an par seconde, +135° à 10 Ga par seconde, butée à −146° à l'arrêt
    if v == 0:
        return -146.0
    a = abs(v)
    return -135.0 + 27.0 * min(10.0, max(0.0, math.log10(a)))


def c6_compteur(page):
    fautes = []
    det = []
    for v in [1, 37, 1e4, 3.2e6, 1e9, 1e10, 0, -5e3]:
        page.evaluate('v => window.__hum.vitesse(v)', v)
        page.wait_for_timeout(1500)
        e = page.evaluate('() => window.__hum.compteur()')
        for _ in range(30):       # après amortissement : l'aiguille ne bouge plus
            page.wait_for_timeout(300)
            e2 = page.evaluate('() => window.__hum.compteur()')
            if abs(e2['angle'] - e['angle']) < 0.05:
                break
            e = e2
        e = e2
        att = angle_attendu(v)
        if abs(e['angle'] - att) > 1.0:
            fautes.append(f'{v:g} an/s : aiguille {e["angle"]:.1f}° pour {att:.1f}°')
        if v < 0 and not e['retour']:
            fautes.append('pas de flèche quand le temps remonte')
        if v > 0 and e['retour']:
            fautes.append('flèche de retour en marche avant')
        det.append(f'{v:g}→{e["angle"]:.1f}°')
        if v == 1e4 and '10 000 ans par seconde' not in e['texte'].replace(' ', ' ').replace(' ', ' '):
            fautes.append(f'lecture « {e["texte"]} » pour 10 000 ans par seconde')
    # en lecture réelle : l'aiguille suit la vitesse mesurée du curseur
    page.evaluate('() => { window.__hum.regler(2.0e5); window.__hum.lecture(true); }')
    page.wait_for_timeout(3000)
    a0 = page.evaluate('() => window.__hum.etat()')
    page.wait_for_timeout(300)
    a1 = page.evaluate('() => window.__hum.etat()')
    e = page.evaluate('() => window.__hum.compteur()')
    page.evaluate('() => window.__hum.lecture(false)')
    dt = (a1['horloge'] - a0['horloge']) / 1000.0
    v_mes = (a0['age'] - a1['age']) / dt if dt > 0 else 0
    if v_mes <= 0 or abs(e['angle'] - angle_attendu(v_mes)) > 1.5:
        fautes.append(f'lecture : vitesse mesurée {v_mes:.0f} an/s, aiguille {e["angle"]:.1f}° '
                      f'pour {angle_attendu(v_mes) if v_mes > 0 else float("nan"):.1f}°')
    # lisibilité et place
    g = page.evaluate('() => window.__hum.geometrie()')
    c = g['compteur']
    if min(c['w'], c['h']) < 80:
        fautes.append(f'cadran trop petit ({c["w"]:.0f} × {c["h"]:.0f} px)')
    if c['x'] < 0 or c['y'] < 0 or c['x'] + c['w'] > g['vw'] or c['y'] + c['h'] > g['vh']:
        fautes.append('cadran hors de l\'écran')
    gx, gy, gr = g['globe']['cx'], g['globe']['cy'], g['globe']['r']
    px = min(max(gx, c['x']), c['x'] + c['w'])
    py = min(max(gy, c['y']), c['y'] + c['h'])
    if math.hypot(px - gx, py - gy) < gr:
        fautes.append('le cadran masque le globe')
    for t in g['textes']:
        if not (t['x'] + t['w'] <= c['x'] or c['x'] + c['w'] <= t['x'] or
                t['y'] + t['h'] <= c['y'] or c['y'] + c['h'] <= t['y']):
            fautes.append(f'le cadran masque « {t["nom"]} »')
    verdict('C6', not fautes, ' '.join(det) if not fautes else ' ; '.join(fautes[:6]))


def c8_lecture(page):
    fautes = []
    t = page.evaluate("() => document.body.innerText")
    for mot in ['Australopithèques', 'erectus', 'Néandertal', 'Dénisov', 'Florès', 'sapiens']:
        if mot.lower() not in t.lower():
            fautes.append(f'légende sans « {mot} »')
    K, txt = k_legende(page)
    if not K:
        fautes.append('valeur de K absente')
    for f in ['7 Ma', '300 000 ans', '10 000 ans']:
        if page.locator(f'button:has-text("{f}")').count() == 0:
            fautes.append(f'fenêtre « {f} » absente')
    if page.locator('#lecture').count() == 0:
        fautes.append('bouton lecture/pause absent')
    if not page.evaluate("() => (document.querySelector('#date') || {}).textContent || ''").strip():
        fautes.append('date absente')
    page.evaluate('() => window.__hum.regler(0)')
    page.wait_for_timeout(500)
    img = page.screenshot()
    from PIL import Image
    import io
    a = np.asarray(Image.open(io.BytesIO(img)).convert('L'), dtype=np.float64)
    if (a > 40).mean() < 0.005:
        fautes.append('globe noir')
    verdict('C8', not fautes, 'textes, légende, fenêtres, image' if not fautes else ' ; '.join(fautes))


def c9_generations(page):
    def ech(age):
        r = page.evaluate('a => window.__hum.echantillon(a, "sapiens")', age)
        return set((round(p[0], 4), round(p[1], 4)) for p in r)
    a = ech(50000)
    b = ech(50000 - 5)
    c = ech(50000 - 60)
    if len(a) < 10:
        verdict('C9', False, f'trop peu de points sapiens à 50 000 ans ({len(a)})')
        return
    f5 = len(a & b) / len(a)
    f60 = len(a & c) / len(a)
    verdict('C9', f5 >= 0.7 and f60 <= 0.3,
            f'{len(a)} points ; inchangés après 5 ans : {f5:.0%} (≥ 70 %), après 60 ans : {f60:.0%} (≤ 30 %)')


def c10_ponts(page):
    fautes = []
    lieux = {'Béringie': (65.5, -169.0), 'plateau de la Sonde': (2.0, 107.0)}
    t20 = plan(page, 20000, 'terre')
    t0 = plan(page, 0, 'terre')
    for nom, (la, lo) in lieux.items():
        y, x = pixel(la, lo)
        if t20[y, x] < 0.5:
            fautes.append(f'{nom} sous la mer il y a 20 000 ans')
        if t0[y, x] > 0.5:
            fautes.append(f'{nom} émergé aujourd\'hui')
    verdict('C10', not fautes, 'Béringie et Sonde émergées à 20 000 ans, submergées aujourd\'hui'
            if not fautes else ' ; '.join(fautes))


def c11_fluidite(page, octets):
    page.evaluate('() => { window.__hum.regler(6.0e4); window.__hum.lecture(true); }')
    page.wait_for_timeout(4000)
    e = page.evaluate('() => window.__hum.etat()')
    page.evaluate('() => window.__hum.lecture(false)')
    ms = e.get('msJS')
    mo = (octets['avant'] or 0) / 1e6
    ok = ms is not None and ms < 8 and octets['avant'] is not None and mo <= 10
    verdict('C11', ok, f'JS médian {ms} ms par image ; {mo:.2f} Mo avant la première image')


_derniere_image = {}


def taches(page, age, vue=(25, 15)):
    """Points isolés à l'écran : (éclat de crête, aire à mi-hauteur en pixels) médians."""
    from PIL import Image
    import io
    from scipy import ndimage
    page.evaluate('([a, lo, la]) => { window.__hum.isoler("sapiens"); window.__hum.regler(a); window.__hum.vue(lo, la); }', [age, vue[0], vue[1]])
    page.wait_for_timeout(400)
    g = page.evaluate('() => window.__hum.geometrie()')['globe']
    # éclat indépendant de la teinte (les points prennent la couleur de leur entité après −10 000) :
    # canal le plus fort de chaque pixel
    img = np.asarray(Image.open(io.BytesIO(page.locator('#scene').screenshot())).convert('RGB'), dtype=np.float64).max(axis=2)
    k = img.shape[1] / g['vw'] if 'vw' in g else 2.0
    fond = ndimage.median_filter(img, 9)
    x = img - fond
    mx = ndimage.maximum_filter(x, 13)
    yy, xx = np.mgrid[:img.shape[0], :img.shape[1]]
    kk = img.shape[1] / 390.0
    disque = np.hypot(xx - g['cx'] * kk, yy - g['cy'] * kk) < 0.97 * g['r'] * kk
    pics = np.argwhere((x == mx) & (x > 25) & disque)
    cretes, aires, positions = [], [], []
    for y0, x0 in pics:
        if y0 < 8 or x0 < 8 or y0 >= x.shape[0] - 8 or x0 >= x.shape[1] - 8:
            continue
        f = x[y0 - 7:y0 + 8, x0 - 7:x0 + 8]
        autres = (f > 0.5 * x[y0, x0]).sum()
        lab, n = ndimage.label(f > 0.5 * x[y0, x0])
        if n != 1:
            continue          # pas isolé
        cretes.append(x[y0, x0])
        aires.append(autres)
        positions.append((int(y0), int(x0)))
    _derniere_image['img'] = img
    _derniere_image.setdefault('pics', positions)
    if len(cretes) < 15:
        return None
    return float(np.median(cretes)), float(np.median(aires)), len(cretes)


def c12_points_intacts(page):
    """Points intacts : même rendu avant et après −10 000, et avec ou sans le fond teinté."""
    fautes, det = [], []
    a = taches(page, 12500)
    b = taches(page, 9000)
    page.evaluate('() => window.__hum.fond(false)')
    _derniere_image.clear()
    c = taches(page, 12500)
    off = _derniere_image['img'].copy()
    page.evaluate('() => window.__hum.fond(true)')
    taches(page, 12500)
    on = _derniere_image['img'].copy()
    page.evaluate('() => window.__hum.isoler(null)')
    # mêmes points, avec et sans fond : crête au-dessus du fond local, appariée point à point
    from scipy import ndimage
    xo = off - ndimage.median_filter(off, 9)
    xn = on - ndimage.median_filter(on, 9)
    pics = [tuple(p) for p in _derniere_image['pics']]
    if pics:
        po = np.array([xo[p] for p in pics]); pn = np.array([xn[p] for p in pics])
        ecart = float(np.median(pn / np.maximum(po, 1)) - 1)
        det.append(f'mêmes {len(pics)} points avec / sans fond : crête {ecart:+.1%}')
        # points composés PAR-DESSUS le fond (D-51) : l'éclat de crête est identique avec et sans
        # fond (≤ 2 %), et le contraste point/fond reste ≥ 80 % de celui sur sol nu
        cn = np.array([on[p] for p in pics]); co = np.array([off[p] for p in pics])
        ecart_abs = float(np.median(cn / np.maximum(co, 1)) - 1)
        det[-1] += f', éclat absolu {ecart_abs:+.1%}'
        if abs(ecart_abs) > 0.02:
            fautes.append(f'le fond altère l\'éclat des points ({ecart_abs:+.1%})')
        if ecart < -0.2:
            fautes.append(f'contraste point/fond trop réduit ({ecart:+.1%})')
    if a is None or b is None or c is None:
        fautes.append(f'trop peu de points isolés ({a}, {b}, {c})')
    else:
        det.append(f'éclat {a[0]:.0f} / {b[0]:.0f} / sans fond {c[0]:.0f}, aire {a[1]:.0f} / {b[1]:.0f} / {c[1]:.0f} px')
        if abs(a[0] - b[0]) > 0.15 * b[0] or abs(a[1] - b[1]) > 0.15 * max(b[1], 1) + 1:
            fautes.append('rendu des points différent avant et après 10 000 av. J.-C. : ' + det[-1])
        if abs(a[1] - c[1]) > 0.02 * c[1] + 0.5:
            fautes.append('le fond altère la taille des points : ' + det[-1])
    verdict('C12', not fautes, ' ; '.join(det) if not fautes else ' ; '.join(fautes))


def ecran(page):
    from PIL import Image
    import io
    return np.asarray(Image.open(io.BytesIO(page.locator('#scene').screenshot())).convert('RGB'), dtype=np.float64)


def c26_fond_leger(page):
    """Fond teinté très léger sous les points (≤ 8 % de luminance ajoutée), visible, et deux
    lignées superposées montrent leurs deux teintes."""
    from scipy import ndimage
    fautes, det = [], []
    for age, vue in [(1.0e6, (40, 10)), (4.6e4, (35, 40)), (age_de(100), (40, 30))]:
        page.evaluate('([a, lo, la]) => { window.__hum.regler(a); window.__hum.vue(lo, la); window.__hum.etiquettesVisibles(false); }', [age, vue[0], vue[1]])
        page.evaluate('() => window.__hum.fond(true)'); page.wait_for_timeout(300)
        on = ecran(page)
        page.evaluate('() => window.__hum.fond(false)'); page.wait_for_timeout(300)
        off = ecran(page)
        page.evaluate('() => { window.__hum.fond(true); window.__hum.etiquettesVisibles(true); }')
        lo_ = off.max(axis=2)
        pts = ndimage.binary_dilation((lo_ - ndimage.median_filter(lo_, 9)) > 12, iterations=3)
        d = (on - off).mean(axis=2)
        d = d[~pts]
        haut = float(np.percentile(d, 99.5))
        vis = float((d > 1.5).mean())
        det.append(f'{age:.0f} ans : + {haut:.1f}/255 au plus, {vis:.0%} du cadre teinté')
        if haut > 0.20 * 255:
            fautes.append(f'{age:.0f} ans : fond trop fort (+ {haut:.0f}/255)')
        if vis < 0.03:
            fautes.append(f'{age:.0f} ans : fond invisible')
    # superposition : sapiens et Néandertaliens à 46 000 ans
    z = np.load(os.path.join(INTER, 'lignees_0p5.npz'))
    age = 4.6e4
    def pres(c):
        A, D = z['A_' + c], z['D_' + c]
        p = (A >= age) & ((D == 0) | (age > D))
        return np.repeat(np.repeat(p, 2, 0), 2, 1)
    t = plan(page, age, 'teinte3')
    r, g, b = t[:720], t[720:1440], t[1440:]
    sel = ndimage.binary_erosion(pres('sapiens') & pres('neandertal'), iterations=2) & ((r + g + b) > 0)
    cols = page.evaluate('() => window.__hum.couleursLignees()')
    M = np.stack([np.array(cols['sapiens']), np.array(cols['neandertal'])], 1)
    X = np.stack([r[sel], g[sel], b[sel]], 0)
    coef = np.linalg.lstsq(M, X, rcond=None)[0]
    part = np.median(coef[1] / np.maximum(coef.sum(axis=0), 1e-12)) if sel.any() else 0
    det.append(f'superposition sapiens/Néandertaliens : part néandertalienne {part:.0%} ({int(sel.sum())} px)')
    if not (0.2 <= part <= 0.8):
        fautes.append(f'superposition : une seule teinte lisible (part {part:.0%})')
    verdict('C26', not fautes, ' ; '.join(det) if not fautes else ' ; '.join(fautes))


def c27_frontiere(page):
    """Frontière diffuse partout, nettement plus marquée sur le front qui avance, découpée en lichen."""
    from scipy import ndimage
    z = np.load(os.path.join(INTER, 'lignees_0p5.npz'))
    fautes, det = [], []
    for carte, age in [('sapiens', 5.5e4), ('neandertal', 2.5e5), ('sapiens', 2.0e4)]:
        page.evaluate('l => window.__hum.isoler(l)', 'sapiens' if carte == 'sapiens' else carte)
        t = plan(page, age, 'teinte')
        page.evaluate('() => window.__hum.isoler(null)')
        A, D = z['A_' + carte].astype(np.float64), z['D_' + carte].astype(np.float64)
        p05 = (A >= age) & ((D == 0) | (age > D))
        p = np.repeat(np.repeat(p05, 2, 0), 2, 1)
        A2 = np.repeat(np.repeat(A, 2, 0), 2, 1)
        tau = max(150, 0.05 * age)
        terre = np.repeat(np.repeat(plan(page, age, 'terre') > 0.5, 2, 0), 2, 1)
        # frontières terrestres seulement (le rivage n'est pas un front)
        bord = p & ~ndimage.binary_erosion(p, iterations=2) & ndimage.binary_dilation(terre & ~p, iterations=2)
        interieur = ndimage.binary_erosion(p, iterations=6) & terre
        avance = bord & (A2 - age < 2 * tau)
        immobile = bord & (A2 - age > 10 * tau)
        dehors = ndimage.binary_dilation(p, iterations=2) & ~p & terre
        mi = float(np.median(t[interieur])) if interieur.any() else 0
        if avance.sum() < 20 or immobile.sum() < 20 or mi <= 0:
            fautes.append(f'{carte} : pas assez de bords ({int(avance.sum())} / {int(immobile.sum())} px)')
            continue
        ratio = float(t[avance].mean() / max(t[immobile].mean(), 1e-12))
        diffus = float(t[dehors].mean() / mi)
        seuil = t > 0.5 * mi
        rugo = float((seuil ^ ndimage.binary_erosion(seuil)).sum() /
                     max((lambda m: (m ^ ndimage.binary_erosion(m)).sum())(ndimage.gaussian_filter(seuil.astype(float), 3) > 0.5), 1))
        det.append(f'{carte} {age:.0f} ans : front/bord immobile × {ratio:.1f}, débord {diffus:.0%}, découpe {rugo:.2f}')
        if ratio < 2:
            fautes.append(f'{carte} : front pas assez marqué (× {ratio:.1f})')
        if diffus < 0.15:
            fautes.append(f'{carte} : frontière nette, pas diffuse ({diffus:.0%})')
        if rugo < 1.15:
            fautes.append(f'{carte} : contour trop lisse ({rugo:.2f}), pas de lichen')
    verdict('C27', not fautes, ' ; '.join(det) if not fautes else ' ; '.join(fautes))


def c29_fond_percu(page):
    from scipy import ndimage
    z = np.load(os.path.join(INTER, 'lignees_0p5.npz'))
    fautes, det = [], []
    for age, vue in [(1.0e6, (40, 10)), (1.0e5, (45, 25)), (4.6e4, (35, 40))]:
        page.evaluate('([a, lo, la]) => { window.__hum.regler(a); window.__hum.vue(lo, la); window.__hum.etiquettesVisibles(false); }', [age, vue[0], vue[1]])
        page.evaluate('() => window.__hum.fond(true)'); page.wait_for_timeout(300)
        on = ecran(page)
        page.evaluate('() => window.__hum.fond(false)'); page.wait_for_timeout(300)
        off = ecran(page)
        page.evaluate('() => { window.__hum.fond(true); window.__hum.etiquettesVisibles(true); }')
        g = page.evaluate('() => window.__hum.geometrie()')['globe']
        v = page.evaluate('() => window.__hum.etat()')['vue']
        H_, W_ = on.shape[:2]
        k = W_ / 390.0
        yy, xx = np.mgrid[:H_, :W_]
        px, py = (xx / k - g['cx']) / g['r'], -(yy / k - g['cy']) / g['r']
        r2 = px ** 2 + py ** 2
        dedans = r2 < 0.9
        pz = np.sqrt(np.clip(1 - r2, 0, 1))
        lo0, la0 = math.radians(v['lon']), math.radians(v['lat'])
        X = np.array([math.cos(lo0), 0, -math.sin(lo0)])
        Z = np.array([math.cos(la0) * math.sin(lo0), math.sin(la0), math.cos(la0) * math.cos(lo0)])
        Y = np.cross(Z, X)
        w = px[..., None] * X + py[..., None] * Y + pz[..., None] * Z
        lat = np.degrees(np.arcsin(np.clip(w[..., 1], -1, 1)))
        lon = np.degrees(np.arctan2(w[..., 0], w[..., 2]))
        i = np.clip(((90 - lat) / 0.5).astype(int), 0, 359)
        j = np.clip(((lon + 180) / 0.5).astype(int), 0, 719)
        terre = plan(page, age, 'terre') > 0.5
        lo_ = off.max(axis=2)
        pts = ndimage.binary_dilation((lo_ - ndimage.median_filter(lo_, 9)) > 12, iterations=3)
        L_on = lab_img(on); L_off = lab_img(off)
        for carte in CARTES:
            if carte == 'sapiens1':
                continue
            A, D = z['A_' + carte], z['D_' + carte]
            pres = (A >= age) & ((D == 0) | (age > D)) & terre
            m = dedans & pres[i, j] & ~pts
            m = ndimage.binary_erosion(m, iterations=4)
            if m.sum() < 500:
                continue
            dE = float(np.linalg.norm(L_on[m] - L_off[m], axis=1).mean())
            det.append(f'{age:.0f} ans {carte} : ΔE {dE:.1f}')
            if dE < 6:
                fautes.append(f'{age:.0f} ans : territoire {carte} invisible (ΔE {dE:.1f})')
    verdict('C29', not fautes and det, ' ; '.join(det) if not fautes else ' ; '.join(fautes))


def lab_img(img):
    c = img / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]])
    xyz = xyz / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


MAUVAIS = re.compile(r"^(Histoire|Liste|Guerre|Bataille|Époque|Période|Âge|Siège|Conquête|Révolte|Ère|Testament)|\d{3,4}|\b(II|III|IV|VI|VII|VIII|IX)\b")


# mots anglais sans homographe français (« Horde », « Colonies », « Second », « Commonwealth » sont aussi français)
ANGLAIS_STRICT = re.compile(r"\b(Kingdom|Kingdoms|Dynasty|Empire of|Republic|Sultanate|Caliphate|Khanate|Khaganate|Emirate|"
                            r"Principality|Duchy|County|Confederation|States?|City|of|the|and|Western|Eastern|Northern|"
                            r"Southern|Later|Early|Great|Third|British|Spanish|Portuguese|Dutch|German|Italian|Russian|"
                            r"Islands|Shogunate|Mayans|Nationalists)\b")


def c33_noms_anciens(page):
    civ = page.evaluate('() => window.__hum.civ()')
    ids = {e['nom_en']: e['id'] for e in civ['entites']}
    fautes, n = [], 0
    for r in lire_csv(os.path.join(PREPA, 'reference_noms_avant1800.csv')):
        i = ids.get(r['nom_en'])
        nom = page.evaluate('([i, a]) => window.__hum.nomAffiche(i, a)', [i, int(r['annee'])]) if i else None
        n += 1
        if not nom or nom[0] != r['attendu']:
            fautes.append(f"{r['nom_en']} ({r['annee']}) : « {nom[0] if nom else '—'} » au lieu de « {r['attendu']} »")
    # tous les noms affichables avant 1800
    meta = json.load(open(os.path.join(ICI, 'donnees/civ/civ_meta.json')))
    mauvais = []
    for e in meta['entites']:
        if e['debut'] >= 1800:
            continue
        an = max(e['debut'], -10000)
        nom = page.evaluate('([i, a]) => window.__hum.nomAffiche(i, a)', [e['id'], min(an, 1799)])
        if nom and (MAUVAIS.search(nom[0]) or ANGLAIS_STRICT.search(nom[0].strip('()'))):
            mauvais.append(nom[0])
    if mauvais:
        fautes.append(f'{len(mauvais)} noms bruts ou anglais avant 1800 : ' + ', '.join(mauvais[:10]))
    verdict('C33', not fautes, f'{n} entités de référence au bon nom ; aucun libellé brut ni anglais avant 1800' if not fautes else ' ; '.join(fautes[:8]))


def c34_revue(page):
    fautes, det = [], []
    page.evaluate('async () => { await window.__hum.regler(2023 + 2500); window.__hum.vue(45, 28); window.__hum.zoom(1.6); }')
    page.wait_for_timeout(700)
    textes = [e['texte'] for e in page.evaluate('() => window.__hum.etiquettesCiv()') if e['visible']]
    for nom in ['Ancien Empire égyptien', 'Cités-États sumériennes', "Civilisation de l'Indus"]:
        if nom not in textes:
            fautes.append(f'−2500 : pas de « {nom} » ({", ".join(textes)})')
    det.append('−2500 : Égypte, Sumer, Indus nommés')
    # lisibilité de la légende quand le globe est zoomé
    page.evaluate('async () => { await window.__hum.regler(2023 - 1700); window.__hum.vue(20, 45); window.__hum.zoom(2.2); }')
    page.wait_for_timeout(500)
    page.evaluate("() => { document.getElementById('panneau').style.color = 'transparent'; for (const e of document.querySelectorAll('#panneau *')) e.style.visibility = 'hidden'; }")
    page.wait_for_timeout(200)
    b = page.evaluate("() => { const r = document.getElementById('panneau').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }")
    from PIL import Image
    import io
    img = np.asarray(Image.open(io.BytesIO(page.screenshot(clip={'x': b[0], 'y': b[1] + 20, 'width': b[2], 'height': b[3] - 20}))).convert('L'), dtype=np.float64)
    page.evaluate("() => { document.getElementById('panneau').style.color = ''; for (const e of document.querySelectorAll('#panneau *')) e.style.visibility = ''; }")
    page.evaluate('() => window.__hum.zoom(1)')
    det.append(f'sous la légende zoomée : {img.mean():.1f}/255')
    if img.mean() > 20:
        fautes.append(f'zoomé, le globe brouille la légende ({img.mean():.0f}/255)')
    verdict('C34', not fautes, ' ; '.join(det) if not fautes else ' ; '.join(fautes))


def c28_fond_entites(page):
    """Après −10 000, la teinte de fond devient celle de l'entité, toujours légère."""
    from scipy import ndimage
    fautes, det = [], []
    pal = {e['id']: np.array(e['couleur'], float) for e in page.evaluate('() => window.__hum.civ().entites')}
    for an in [-2500, 100, 1500]:
        ids = plan(page, age_de(an), 'entite').astype(np.int64)
        t = plan(page, age_de(an), 'teinte3')
        r, g, b = t[:720], t[720:1440], t[1440:]
        sel = ndimage.binary_erosion(ids > 0, iterations=3) & ((r + g + b) > 0)
        sel &= ndimage.maximum_filter(ids, 7) == ndimage.minimum_filter(ids, 7)
        if sel.sum() < 100:
            fautes.append(f'{an} : pas de fond dans les entités')
            continue
        obs = np.stack([r[sel], g[sel], b[sel]], 1)
        att = np.array([pal[int(i)] for i in ids[sel]])
        obs = 255 * obs / obs.max(axis=1, keepdims=True)
        att = 255 * att / att.max(axis=1, keepdims=True)
        dE = np.array([np.linalg.norm(lab(o) - lab(a)) for o, a in zip(obs[::50], att[::50])])
        det.append(f'{an} : ΔE médian {np.median(dE):.0f}')
        if np.median(dE) > 15:
            fautes.append(f'{an} : fond d\'une autre teinte que l\'entité (ΔE {np.median(dE):.0f})')
    verdict('C28', not fautes, ' ; '.join(det) if not fautes else ' ; '.join(fautes))


def clark_evans(pts, aire_km2):
    p = np.radians(np.array(pts))
    lon, lat = p[:, 0], p[:, 1]
    x = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], 1)
    d = np.arccos(np.clip(x @ x.T, -1, 1)) * 6371.0
    np.fill_diagonal(d, np.inf)
    nn = d.min(axis=1).mean()
    return nn / (0.5 * math.sqrt(aire_km2 / len(pts)))


def aire_lignee(m_bits, bits):
    lat = 90 - (np.arange(m_bits.shape[0]) + 0.5) * 0.5
    a = (55.6 ** 2) * np.cos(np.radians(lat))[:, None] * np.ones_like(m_bits)
    sel = (m_bits.astype(np.int64) & bits) > 0
    return float(a[sel].sum())


def sites_lignee(lig, age):
    out = []
    for r in sites_reference():
        l = 'sapiens' if r['lignee'] == 'sapiens1' else r['lignee']
        if l == lig and r['age'] >= age and r['role'] != 'refuge':
            out.append((r['lon'], r['lat']))
    for e in entrees_timmermann():
        if e['lignee'] and lig in e['lignee'] and len(e['lignee']) == 1 and e['max'] >= age >= 0.9 * e['min']:
            out.append((e['lon'], e['lat']))
    return out


def c13_densite(page):
    res, ok = [], True
    for lig, age in [('sapiens', 5.0e4), ('erectus', 1.0e6), ('neandertal', 6.0e4)]:
        pts = page.evaluate('([a, l]) => window.__hum.echantillon(a, l)', [age, lig])
        bits = (1 << CARTES.index('sapiens')) | (1 << CARTES.index('sapiens1')) if lig == 'sapiens' else 1 << CARTES.index(lig)
        m = plan(page, age, 'territoire').astype(np.int64)
        aire = aire_lignee(m, bits)
        if len(pts) < 10 or aire <= 0:
            ok = False
            res.append(f'{lig} {age:.0f} : {len(pts)} points')
            continue
        r = clark_evans(pts, aire)
        # densité près des sites (300 km) / ailleurs, sur le territoire de la lignée
        st = np.radians(np.array(sites_lignee(lig, age) or [(0, 0)]))
        def unit(a):
            return np.stack([np.cos(a[:, 1]) * np.cos(a[:, 0]), np.cos(a[:, 1]) * np.sin(a[:, 0]), np.sin(a[:, 1])], 1)
        us = unit(st)
        lat = 90 - (np.arange(360) + 0.5) * 0.5
        lon = -180 + (np.arange(720) + 0.5) * 0.5
        LO, LA = np.meshgrid(lon, lat)
        sel = (m & bits) > 0
        cel = unit(np.radians(np.stack([LO[sel], LA[sel]], 1)))
        pres = (np.arccos(np.clip(cel @ us.T, -1, 1)).min(axis=1) * 6371) < 300
        a_cel = (55.6 ** 2) * np.cos(np.radians(LA[sel]))
        up = unit(np.radians(np.array(pts)))
        p_pres = (np.arccos(np.clip(up @ us.T, -1, 1)).min(axis=1) * 6371) < 300
        a1, a0 = a_cel[pres].sum(), a_cel[~pres].sum()
        ratio = (p_pres.sum() / max(a1, 1)) / max((~p_pres).sum() / max(a0, 1), 1e-12) if a1 > 0 and a0 > 0 else 0
        ok &= r >= 0.5 and ratio >= 1.5
        res.append(f'{lig} {age:.0f} ans : R = {r:.2f}, près des sites × {ratio:.1f} ({len(pts)} points)')
    verdict('C13', ok, ' ; '.join(res) + ' (R ≥ 0,5 ; × ≥ 1,5)')


def c14_contact(page):
    n = 0
    det = []
    for age in np.linspace(60000, 30000, 16):
        def cases(lig):
            p = page.evaluate('([a, l]) => window.__hum.echantillon(a, l)', [float(age), lig])
            return {(int((lo + 180) // 5), int((la + 90) // 5)) for lo, la in p}
        s = cases('sapiens')
        a = cases('neandertal') | cases('denisova')
        k = len(s & a)
        n += k > 0
        det.append(f'{age / 1000:.0f}:{k}')
    verdict('C14', n >= 6, f'{n}/16 instants de contact (≥ 6) ; mailles de 5° partagées : ' + ' '.join(det))


ESPECES = {'Homo sapiens': 'sapiens', 'Homo neanderthalensis': 'neandertal', 'Homo erectus': 'erectus',
           'Homo heidelbergensis': 'erectus', 'Homo ergaster': 'erectus', 'Homo habilis': 'erectus',
           'early African Homo': 'erectus'}


def entrees_timmermann():
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(INTER, 'timmermann2022_S1.xlsx'), read_only=True)
    rows = list(wb['raw data'].iter_rows(values_only=True))
    h = rows[0]
    out = []
    for r in rows[1:]:
        d = dict(zip(h, r))
        if d.get('species') is None or d.get('lat') is None:
            continue
        sp = str(d['species']).strip()
        ligs = sorted({v for part in sp.split('/') for k, v in ESPECES.items() if part.strip().lower() == k.lower()})
        lig = ligs or None
        try:
            out.append({'espece': sp, 'lignee': lig, 'lon': float(d['long']), 'lat': float(d['lat']),
                        'min': float(d['min.age']), 'max': float(d['max.age']), 'site': d.get('site')})
        except (TypeError, ValueError):
            continue
    return out


def c15_timmermann(page):
    ent = entrees_timmermann()
    grille = np.unique(np.round(np.geomspace(2.5e4, 2.2e6, 150), -2))
    caches = {}

    def bits(a):
        if a not in caches:
            caches[a] = plan(page, float(a), 'territoire').astype(np.int64)
        return caches[a]
    par = {}
    for e in ent:
        sp = e['espece']
        par.setdefault(sp, [0, 0])
        par[sp][1] += 1
        if e['lignee'] is None:
            continue
        msk = 0
        for l in e['lignee']:
            msk |= ((1 << CARTES.index('sapiens')) | (1 << CARTES.index('sapiens1'))) if l == 'sapiens' else 1 << CARTES.index(l)
        lo, hi = 0.9 * e['min'], max(e['max'], e['min'])
        ages = [a for a in grille if lo <= a <= hi] or [min(grille, key=lambda a: abs(a - 0.5 * (lo + hi)))]
        y, x = pixel(e['lat'], e['lon'])
        bon = False
        for a in ages:
            b = bits(a)[max(0, y - 1):y + 2, :]
            cols = [(x + d) % 720 for d in (-1, 0, 1)]
            if np.any(b[:, cols] & msk):
                bon = True
                break
        par[sp][0] += bon
    tot = sum(v[0] for v in par.values()), sum(v[1] for v in par.values())
    frac = tot[0] / max(tot[1], 1)
    ok = frac >= 0.95 and all(v[0] / v[1] >= 0.9 for v in par.values() if v[1] >= 20)
    verdict('C15', ok and tot[1] > 3000, f'{tot[0]}/{tot[1]} entrées ({frac:.1%}) ; ' +
            ' ; '.join(f'{k} {v[0]}/{v[1]}' for k, v in sorted(par.items(), key=lambda kv: -kv[1][1])))


NOMS_ETIQ = {'hominines': 'Australopithèques', 'erectus': 'erectus', 'neandertal': 'Néandertal',
             'denisova': 'Dénisov', 'insulaires': 'Florès', 'sapiens': 'sapiens'}


_ZL = None


def territoire_visible(page, lig, age):
    global _ZL
    if _ZL is None:
        _ZL = np.load(os.path.join(INTER, 'lignees_0p5.npz'))
    v = page.evaluate('() => window.__hum.etat()')['vue']
    lo0, la0 = math.radians(v['lon']), math.radians(v['lat'])
    Z = np.array([math.cos(la0) * math.sin(lo0), math.sin(la0), math.cos(la0) * math.cos(lo0)])
    for c in (['sapiens', 'sapiens1'] if lig == 'sapiens' else [lig]):
        A, D = _ZL['A_' + c], _ZL['D_' + c]
        p = (A >= age) & ((D == 0) | (age > D))
        ii, jj = np.nonzero(p)
        if not len(ii):
            continue
        la, lo = np.radians(90 - (ii + 0.5) * 0.5), np.radians(-180 + (jj + 0.5) * 0.5)
        ez = np.cos(la) * np.sin(lo) * Z[0] + np.sin(la) * Z[1] + np.cos(la) * np.cos(lo) * Z[2]
        if (ez > 0.25).sum() >= 2:
            return True
    return False


def c16_etiquettes(page):
    eff = effectifs_reference()
    fautes, n = [], 0
    debut = {l: max(a for a, e in eff[l] if e > 0) for l in eff}
    fin = {l: min(a for a, e in eff[l] if True) for l in eff}
    for age in [2.0e6, 1.1e6, 7.0e5, 4.0e5, 2.5e5, 1.0e5, 6.0e4, 4.6e4, 4.2e4, 3.0e4, 1.0e4, 0]:
        page.evaluate('a => window.__hum.regler(a)', age)
        page.wait_for_timeout(600)
        et = page.evaluate('() => window.__hum.etiquettes()')
        g = page.evaluate('() => window.__hum.geometrie()')
        par = {e['lignee']: e for e in et if e['visible']}
        for lig in LIGNEES:
            p = interp_effectif(eff.get(lig, []), age) + (interp_effectif(eff.get('sapiens1', []), age) if lig == 'sapiens' else 0)
            if lig == 'sapiens' and age <= 12023:
                p = 0          # les cultures et les États prennent le relais : plus de nom de lignée
            if p > 0 and not territoire_visible(page, lig, age):
                p = 0          # territoire sur la face cachée : pas de nom sans objet (C32)
            e = par.get(lig)
            if p > 0:
                n += 1
                if not e:
                    fautes.append(f'{age:.0f} ans : {lig} sans étiquette')
                    continue
                if NOMS_ETIQ[lig].lower() not in e['texte'].lower():
                    fautes.append(f'{age:.0f} ans : étiquette « {e["texte"]} » pour {lig}')
                if e['taille'] < 11 or e['opacite'] < 0.6:
                    fautes.append(f'{age:.0f} ans : {lig} illisible')
                if e['x'] < 0 or e['y'] < 0 or e['x'] + e['w'] > g['vw'] or e['y'] + e['h'] > g['vh']:
                    fautes.append(f'{age:.0f} ans : {lig} hors du cadre')
                d0 = debut.get(lig, 0) if lig != 'sapiens' else 315000
                f0 = fin.get(lig, 0)
                if lig != 'sapiens' and f0 > 0 and f0 < age <= 1.15 * f0 and "s'efface" not in e['texte']:
                    fautes.append(f'{age:.0f} ans : {lig} sans « s\'efface »')
                if d0 >= age > 0.85 * d0 and 'arrive' not in e['texte']:
                    fautes.append(f'{age:.0f} ans : {lig} sans « arrive »')
            elif e:
                fautes.append(f'{age:.0f} ans : étiquette de {lig}, absente')
        boites = [e for e in et if e['visible']] + [dict(g['compteur'], lignee='cadran')]
        for a in range(len(boites)):
            for b in range(a + 1, len(boites)):
                A, B = boites[a], boites[b]
                if not (A['x'] + A['w'] <= B['x'] or B['x'] + B['w'] <= A['x'] or A['y'] + A['h'] <= B['y'] or B['y'] + B['h'] <= A['y']):
                    fautes.append(f'{age:.0f} ans : {A["lignee"]} chevauche {B["lignee"]}')
    verdict('C16', not fautes, f'{n} étiquettes attendues, toutes posées' if not fautes else ' ; '.join(fautes[:8]))


def lab(rgb):
    c = np.asarray(rgb, dtype=np.float64) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]])
    xyz /= np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def c17_couleurs(page):
    """Couleur dessinée de chaque lignée : médiane des pixels de points isolés, chaque lignée
    seule à l'écran (mode d'isolement de la page)."""
    from PIL import Image
    import io
    from scipy import ndimage
    cols = {}
    for lig, age, vue in [('hominines', 2.0e6, (30, 0)), ('erectus', 1.0e6, (60, 20)), ('neandertal', 1.0e5, (20, 45)),
                          ('denisova', 1.0e5, (100, 40)), ('insulaires', 3.0e5, (121, 0)), ('sapiens', 1.0e5, (25, 0))]:
        page.evaluate('([a, l, lo, la]) => { window.__hum.isoler(l); window.__hum.regler(a); window.__hum.vue(lo, la); }',
                      [age, lig, vue[0], vue[1]])
        page.wait_for_timeout(400)
        im = np.asarray(Image.open(io.BytesIO(page.locator('#scene').screenshot())).convert('RGB'), dtype=np.float64)
        lum = im.mean(axis=2)
        fond = ndimage.median_filter(lum, 9)
        x = lum - fond
        g = page.evaluate('() => window.__hum.geometrie()')['globe']
        k = im.shape[1] / 390.0
        yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]
        disque = np.hypot(xx - g['cx'] * k, yy - g['cy'] * k) < 0.97 * g['r'] * k
        pics = (x == ndimage.maximum_filter(x, 9)) & (x > 30) & disque     # crêtes des points du globe
        if pics.sum() < 1:
            continue
        cols[lig] = np.median(im[pics], axis=0)
    page.evaluate('() => window.__hum.isoler(null)')
    fautes = []
    ks = list(cols)
    dmin = 999
    for a in range(len(ks)):
        for b in range(a + 1, len(ks)):
            d = float(np.linalg.norm(lab(cols[ks[a]]) - lab(cols[ks[b]])))
            dmin = min(dmin, d)
            if d < 30:
                fautes.append(f'{ks[a]}/{ks[b]} ΔE {d:.0f}')
    if len(cols) < 6:
        fautes.append(f'couleurs mesurées pour {len(cols)} lignées seulement')
    verdict('C17', not fautes, f'ΔE minimal {dmin:.0f} entre 6 lignées' if not fautes else ' ; '.join(fautes[:6]))


TEMOINS = [-9000, -5000, -2500, -500, 100, 800, 1279, 1500, 1900, 2024]
_CLIO = None


def cliopatria():
    global _CLIO
    if _CLIO is None:
        import zipfile
        zp = '/home/claude/seshat-global-history-databank/cliopatria/cliopatria.geojson.zip'
        if not os.path.exists(zp):
            import subprocess
            subprocess.run(['git', 'clone', '-q', '--depth', '1', '--branch', 'v0.2.1',  # référence figée sur la version des données (0.2.1, 5f43337)
                            'https://github.com/Seshat-Global-History-Databank/cliopatria',
                            os.path.dirname(zp)], check=True, env=dict(os.environ, GIT_LFS_SKIP_SMUDGE='1'))
        with zipfile.ZipFile(zp) as z:
            gj = json.loads(z.read([n for n in z.namelist() if n.endswith('.geojson')][0]))
        _CLIO = [f for f in gj['features'] if f.get('geometry') and f['properties'].get('Type', 'POLITY') == 'POLITY']
    return _CLIO


def reference_entites(annee, noms_page):
    """Carte de référence (1440 × 720) des identifiants de la page, d'après les sources."""
    import shapely
    from shapely.geometry import shape
    W2, H2 = 1440, 720
    lon = -180 + (np.arange(W2) + 0.5) * 0.25
    lat = 90 - (np.arange(H2) + 0.5) * 0.25
    LO, LA = np.meshgrid(lon, lat)
    m = np.zeros((H2, W2), np.int32)
    # foyers néolithiques (disques), du plus grand au plus petit
    neo = lire_csv(os.path.join(PREPA, 'neolithique.csv'))
    for r in sorted(neo, key=lambda r: -float(r['rayon_km'])):
        if int(r['debut']) <= annee <= int(r['fin']):
            la0, lo0 = math.radians(float(r['lat'])), math.radians(float(r['lon']))
            d = 6371 * np.arccos(np.clip(np.sin(la0) * np.sin(np.radians(LA)) + np.cos(la0) * np.cos(np.radians(LA)) * np.cos(np.radians(LO) - lo0), -1, 1))
            m[d <= float(r['rayon_km'])] = noms_page.get(r['nom'], -1)
    act = [f for f in cliopatria() if int(f['properties']['FromYear']) <= annee <= int(f['properties']['ToYear'])]
    act.sort(key=lambda f: (-float(f['properties'].get('Area') or 0), f['properties']['Name']))
    for f in act:
        g = shape(f['geometry'])
        x0, y0, x1, y1 = g.bounds
        j0, j1 = max(0, int((x0 + 180) / 0.25)), min(W2, int((x1 + 180) / 0.25) + 1)
        i0, i1 = max(0, int((90 - y1) / 0.25)), min(H2, int((90 - y0) / 0.25) + 1)
        if j1 <= j0 or i1 <= i0:
            continue
        sub = shapely.contains_xy(g, LO[i0:i1, j0:j1], LA[i0:i1, j0:j1])
        m[i0:i1, j0:j1][sub] = noms_page.get(f['properties']['Name'], -1)
    return m


def aire_025():
    lat = 90 - (np.arange(720) + 0.5) * 0.25
    return (27.83 ** 2) * np.cos(np.radians(lat))[:, None] * np.ones((1, 1440))


def age_de(annee):
    return 2023 - annee


def c18_entites(page):
    civ = page.evaluate('() => window.__hum.civ ? window.__hum.civ() : null')
    if not civ:
        verdict('C18', False, 'pas de carte des entités dans la page')
        return
    noms_page = {}
    for e in civ['entites']:
        noms_page[e['nom_en']] = e['id']
    nom_id = {}
    for e in civ['entites']:
        nom_id.setdefault(e['nom'], set()).add(e['id'])
    A = aire_025()
    # S6b : les populations sans entité des sources (culture, groupe de langues, mode de vie ; prepa/s6b/populations.csv)
    # ne comblent que les vides des sources ; elles sont jugées à part (jamais posées sur une entité des sources)
    cm = json.load(open(os.path.join(ICI, 'donnees', 'civ', 'civ_meta.json')))
    base = cm.get('id_base_s6b', 10 ** 9)
    pops = lire_csv(os.path.join(PREPA, 's6b', 'populations.csv'))
    modes = {e['id'] for e in cm['entites'] if e['id'] > base and e.get('niveau') == 'mode de vie'}
    fautes, det = [], []
    for an in TEMOINS:
        pg = plan(page, age_de(an), 'entite').astype(np.int64)
        ref = reference_entites(an, noms_page)
        s6 = pg > base
        u = (ref != 0) | ((pg != 0) & ~s6)
        acc = float(A[u & (ref == pg)].sum() / max(A[u].sum(), 1))
        sur = float(A[s6 & (ref != 0)].sum() / max(A[ref != 0].sum(), 1))
        det.append(f'{an} : {acc:.1%}')
        if acc < 0.95:
            fautes.append(f'{an} : {acc:.1%} en surface')
        if sur > 0.01:
            fautes.append(f'{an} : {sur:.1%} des entités des sources recouvertes par une zone d\'hypothèse')
        page.evaluate('a => window.__hum.regler(a)', age_de(an))
        page.wait_for_timeout(500)
        et = [e for e in page.evaluate('() => window.__hum.etiquettesCiv()') if e['visible']]
        for e in et:
            ids = {e['id']}
            actifs = {noms_page.get(f['properties']['Name']) for f in cliopatria()
                      if int(f['properties']['FromYear']) <= an <= int(f['properties']['ToYear'])}
            actifs |= {noms_page.get(r['nom']) for r in lire_csv(os.path.join(PREPA, 'neolithique.csv'))
                       if int(r['debut']) <= an <= int(r['fin'])}
            actifs |= {noms_page.get(r['nom']) for r in pops if int(r['debut']) <= an <= int(r['fin'])} | modes
            if not ids or not (ids & actifs):
                fautes.append(f'{an} : « {e["texte"]} » absente des données')
            elif e.get('ancre') is not None:
                la, lo = e['ancre']
                y, x = int((90 - la) / 0.25), int((lo + 180) / 0.25) % 1440
                if np.isin(ref, list(ids)).any() and not np.isin(ref[max(0, y - 2):y + 3, max(0, x - 2):x + 3], list(ids)).any():
                    fautes.append(f'{an} : « {e["texte"]} » posée hors de sa zone')
        ids_vus = {e['id'] for e in et}
        from scipy import ndimage
        for e in civ['entites']:
            sel = ref == e['id']
            if A[sel].sum() >= 2.0e6 and e['id'] not in ids_vus and len(ids_vus) < 12:   # au-delà de 12 noms, C25 décide
                # visible : le centre de sa plus grande partie d'un seul tenant fait face à l'observateur
                labm, nb = ndimage.label(sel)
                k = int(np.argmax(ndimage.sum(A, labm, index=np.arange(1, nb + 1)))) + 1
                yy, xx = np.nonzero(labm == k)
                vis = page.evaluate('([lo, la]) => window.__hum.visible(lo, la)',
                                    [float(xx.mean() * 0.25 - 180), float(90 - yy.mean() * 0.25)])
                if vis:
                    fautes.append(f'{an} : {e["nom"]} ({A[sel].sum() / 1e6:.1f} M km²) sans nom')
    verdict('C18', not fautes, ' ; '.join(det) if not fautes else ' ; '.join(fautes[:8]))


def c19_couleurs_civ(page):
    from scipy import ndimage
    fautes, det = [], []
    for an in TEMOINS:
        ids = plan(page, age_de(an), 'entite').astype(np.int64)
        rgb = plan(page, age_de(an), 'couleur3')         # 1440 × 2160 : R, G, B empilés
        r, g, b = rgb[:720], rgb[720:1440], rgb[1440:]
        pts = (r + g + b) > 0
        homog = (ndimage.maximum_filter(ids, 3) == ndimage.minimum_filter(ids, 3))
        sel = pts & homog & (ids > 0)
        pal = {e['id']: np.array(e['couleur'], float) / 255 for e in page.evaluate('() => window.__hum.civ().entites')}
        f = part_lumiere(an)
        attendu = np.array([pal.get(int(i), np.zeros(3)) * (1 - f) + f * LUMIERE for i in ids[sel]]).reshape(-1, 3)
        obs = np.stack([r[sel], g[sel], b[sel]], 1)
        bon = np.abs(obs - attendu).max(axis=1) < 0.02
        frac = float(bon.mean()) if sel.any() else 0
        det.append(f'{an} : {frac:.1%}')
        if frac < 0.99:
            fautes.append(f'{an} : {frac:.1%} des points à la couleur de leur entité')
        # voisines (couleurs d'appartenance, avant le glissement vers la lumière des villes)
        if an > 1950:
            continue
        for a_, b_ in [(ids[:, :-1], ids[:, 1:]), (ids[:-1, :], ids[1:, :])]:
            d = (a_ != b_) & (a_ > 0) & (b_ > 0)
            for x, y in set(zip(a_[d].tolist(), b_[d].tolist())):
                dE = float(np.linalg.norm(lab(255 * pal[x]) - lab(255 * pal[y])))
                if dE < 30:
                    fautes.append(f'{an} : voisines {x}/{y} ΔE {dE:.0f}')
    verdict('C19', not fautes, ' ; '.join(det) if not fautes else ' ; '.join(fautes[:8]) + f' (+{max(0, len(fautes) - 8)})')


LUMIERE = np.array([1.0, 0.90, 0.75])     # lumière blanche-dorée des villes (shader des points)


def part_lumiere(annee):
    """Part de la lumière des villes dans la couleur des points : 0 jusqu'en 1950, 0,9 en 2010."""
    w = min(1.0, max(0.0, (annee - 1950) / 60.0))
    return 0.9 * w * w * (3 - 2 * w)


ANGLAIS = re.compile(r"\b(Kingdom|Kingdoms|Empire of|Dynasty|Republic|Sultanate|Caliphate|Khanate|Emirate|Principality|"
                     r"Duchy|County|Confederation|Federation|States?|City|Colonies|Colony|Union of|of|the|and|Western|Eastern|"
                     r"Northern|Southern|Later|Early|Great|First|Second|Third|French|British|Spanish|Portuguese|Dutch|German|"
                     r"Italian|Russian|Islands|Commonwealth|Horde|Shogunate|Mayans|Nationalists)\b")


def table_noms():
    t = {}
    for r in lire_csv(os.path.join(PREPA, 'noms_fr.csv')):
        t[r['nom_fr']] = r
        for part in re.split(r'>-?\d+:', r.get('nom_courant') or ''):
            if part:
                t[part] = dict(r, statut=r['statut'] if part == r['nom_en'] else 'courant')
    return t


def c23_francais(page):
    tab = table_noms()
    fautes, n = [], 0
    for an in TEMOINS:
        page.evaluate('a => window.__hum.regler(a)', age_de(an))
        page.wait_for_timeout(400)
        for e in page.evaluate('() => window.__hum.etiquettesCiv()'):
            if not e['visible']:
                continue
            n += 1
            t = e['texte']
            r = tab.get(t)
            if r is None:
                fautes.append(f'{an} : « {t} » hors de la table')
            elif r['statut'] != 'invariant' and ANGLAIS.search(t.strip('()')):
                fautes.append(f'{an} : « {t} » en anglais')
            if not t.strip('(')[:1].isupper() and not t.strip('(')[:1].isdigit():
                fautes.append(f'{an} : « {t} » sans majuscule')
    verdict('C23', not fautes and n > 0, f'{n} noms affichés, tous en français' if not fautes else ' ; '.join(fautes[:8]))


def c24_nuit(page):
    from PIL import Image
    fautes = []
    bm = np.asarray(Image.open(os.path.join(INTER, 'blackmarble_2016_01deg.jpg')).convert('RGB'), dtype=np.float64)
    lum = bm.max(axis=2)
    ref = np.median(bm[lum > 150], axis=0)
    ref = 255 * ref / ref.max()
    rgb = plan(page, 0, 'couleur3')
    r, g, b = rgb[:720], rgb[720:1440], rgb[1440:]
    sel = (r + g + b) > 0
    obs = np.median(np.stack([r[sel], g[sel], b[sel]], 1), axis=0)
    obs = 255 * obs / obs.max()
    d = float(np.linalg.norm(lab(obs) - lab(ref)))
    if d > 15:
        fautes.append(f'aujourd\'hui : teinte {obs.round()} contre Black Marble {ref.round()} (ΔE {d:.0f})')
    ids = plan(page, age_de(1950), 'entite').astype(np.int64)
    rgb = plan(page, age_de(1950), 'couleur3')
    r, g, b = rgb[:720], rgb[720:1440], rgb[1440:]
    from scipy import ndimage
    sel = ((r + g + b) > 0) & (ids > 0) & (ndimage.maximum_filter(ids, 3) == ndimage.minimum_filter(ids, 3))
    pal = {e['id']: np.array(e['couleur'], float) / 255 for e in page.evaluate('() => window.__hum.civ().entites')}
    att = np.array([pal.get(int(i), np.zeros(3)) for i in ids[sel]]).reshape(-1, 3)
    frac = float((np.abs(np.stack([r[sel], g[sel], b[sel]], 1) - att).max(axis=1) < 0.02).mean())
    if frac < 0.99:
        fautes.append(f'1950 : {frac:.1%} des points à la couleur de leur entité')
    verdict('C24', not fautes, f'aujourd\'hui ΔE {d:.0f} avec Black Marble ; 1950 : {frac:.1%} à la couleur de l\'entité'
            if not fautes else ' ; '.join(fautes))


def projection_ecran(page, pas=9):
    """Échantillons de l'écran (x, y css) → (lat, lon) sur le globe, dans la zone des noms."""
    g = page.evaluate('() => window.__hum.geometrie()')
    v = page.evaluate('() => window.__hum.etat()')['vue']
    gl_ = g['globe']
    haut = [t for t in g['textes'] if t['nom'] == 'titre' or t['nom'] == 'récit']
    y0 = max(t['y'] + t['h'] for t in haut) + 4
    y1 = [t for t in g['textes'] if t['nom'] == 'panneau'][0]['y'] - 4
    xs, ys = np.meshgrid(np.arange(6, g['vw'] - 6, pas), np.arange(y0, y1, pas))
    px, py = (xs - gl_['cx']) / gl_['r'], -(ys - gl_['cy']) / gl_['r']
    r2 = px ** 2 + py ** 2
    ok = r2 < 0.96
    pz = np.sqrt(np.clip(1 - r2, 0, 1))
    lo0, la0 = math.radians(v['lon']), math.radians(v['lat'])
    X = np.array([math.cos(lo0), 0, -math.sin(lo0)])
    Z = np.array([math.cos(la0) * math.sin(lo0), math.sin(la0), math.cos(la0) * math.cos(lo0)])
    Y = np.cross(Z, X)
    w = px[..., None] * X + py[..., None] * Y + pz[..., None] * Z
    lat = np.degrees(np.arcsin(np.clip(w[..., 1], -1, 1)))
    lon = np.degrees(np.arctan2(w[..., 0], w[..., 2]))
    return lat[ok], lon[ok], g


def c25_noms_choisis(page):
    civ = page.evaluate('() => window.__hum.civ()')
    noms_page = {e['nom_en']: e['id'] for e in civ['entites']}
    duree = {}
    for f in cliopatria():
        i = noms_page.get(f['properties']['Name'])
        a0, a1 = int(f['properties']['FromYear']), int(f['properties']['ToYear'])
        d0, d1 = duree.get(i, (a0, a1))
        duree[i] = (min(d0, a0), max(d1, a1))
    for r in lire_csv(os.path.join(PREPA, 'neolithique.csv')):
        duree[noms_page.get(r['nom'])] = (int(r['debut']), int(r['fin']))
    fautes = []
    page.evaluate('() => { window.__hum.vue(25, 12); window.__hum.zoom(1); }')     # vue de référence du contrôle
    for an in TEMOINS:
        page.evaluate('a => window.__hum.regler(a)', age_de(an))
        page.wait_for_timeout(400)
        et = [e for e in page.evaluate('() => window.__hum.etiquettesCiv()') if e['visible']]
        lat, lon, g = projection_ecran(page)
        if len(et) > 12:
            fautes.append(f'{an} : {len(et)} noms')
        for e in et:
            if e['x'] < 10 or e['y'] < 10 or e['x'] + e['w'] > g['vw'] - 10 or e['y'] + e['h'] > g['vh'] - 10:
                fautes.append(f'{an} : « {e["texte"]} » collé au bord')
            if e.get('tronque'):
                fautes.append(f'{an} : « {e["texte"]} » tronqué')
        ref = reference_entites(an, noms_page)
        ids = ref[np.clip(((90 - lat) / 0.25).astype(int), 0, 719), np.clip(((lon + 180) / 0.25).astype(int), 0, 1439)]
        v, n = np.unique(ids[ids > 0], return_counts=True)
        scores = sorted(((c * math.log10(10 + max(0, duree.get(int(i), (an, an))[1] - duree.get(int(i), (an, an))[0])), int(i))
                         for i, c in zip(v, n) if c >= 6), reverse=True)
        vus = {e['id'] for e in et}
        for sc, i in scores[:3]:
            if i not in vus:
                nom = next((x['nom'] for x in civ['entites'] if x['id'] == i), i)
                fautes.append(f'{an} : {nom} (parmi les 3 plus visibles) sans nom')
    verdict('C25', not fautes, '≤ 12 noms, loin des bords, entiers, les 3 plus visibles à l\'écran nommés' if not fautes else ' ; '.join(fautes[:8]))


ATTENDUS_2023 = {'Royaume-Uni': (-1.5, 53.0), 'France': (2.3, 46.6), 'Italie': (12.6, 42.8), 'Japon': (138.5, 36.5),
                 'Allemagne': (10.4, 51.0), 'Espagne': (-3.7, 40.2), 'Russie': (40.0, 56.0), 'Chine': (105.0, 34.0),
                 'États-Unis': (-98.0, 39.0), 'Inde': (79.0, 22.0), 'Brésil': (-52.0, -10.0)}
REGIMES = re.compile(r"^(République|Royaume|Empire|Cinquième|Quatrième|Troisième|Ve |IVe |IIIe |Fédération|Union|État\b|Commonwealth|Principauté|Sultanat|Émirat)")


def c30_zoom_pays(page):
    """Zoomé sur un pays d'aujourd'hui, on lit son nom courant ; aucun nom de régime en titre."""
    fautes, det = [], []
    page.evaluate('a => window.__hum.regler(a)', 0)
    for nom, (lo, la) in ATTENDUS_2023.items():
        page.evaluate('([lo, la]) => { window.__hum.vue(lo, la); window.__hum.zoom(4); }', [lo, la])
        page.wait_for_timeout(700)
        et = [e for e in page.evaluate('() => window.__hum.etiquettesCiv()') if e['visible']]
        textes = [e['texte'] for e in et]
        if nom not in textes:
            fautes.append(f'zoom sur {nom} : pas de nom « {nom} » ({", ".join(textes[:5])})')
        for t in textes:
            if REGIMES.match(t) and t not in ('Empire ottoman', 'Empire russe', 'Empire britannique', 'Royaume-Uni'):
                fautes.append(f'zoom sur {nom} : nom de régime « {t} »')
        det.append(nom)
    # revue d'usage (30/11) : l'Europe d'aujourd'hui vue d'ensemble porte les noms attendus
    page.evaluate('() => { window.__hum.vue(8, 49); window.__hum.zoom(3.2); }')
    page.wait_for_timeout(700)
    textes = [e['texte'] for e in page.evaluate('() => window.__hum.etiquettesCiv()') if e['visible']]
    for nom in ['Royaume-Uni', 'France', 'Allemagne', 'Italie', 'Espagne']:
        if nom not in textes:
            fautes.append(f'vue de l\'Europe : pas de « {nom} » ({", ".join(textes[:12])})')
    det.append('vue de l\'Europe : Royaume-Uni, France, Allemagne, Italie, Espagne')
    page.evaluate('() => window.__hum.zoom(1)')
    verdict('C30', not fautes, 'zoomé sur ' + ', '.join(det[:-1]) + ' : chacun porte son nom courant ; ' + det[-1] if not fautes else ' ; '.join(fautes[:8]))


def c31_geste(page):
    """Les noms suivent le geste (moins d'une seconde après l'arrêt) ; le zoom garde le point sous le doigt."""
    fautes, det = [], []
    page.evaluate('a => window.__hum.regler(a)', 0)
    page.evaluate('() => { window.__hum.vue(10, 48); window.__hum.zoom(1); }')
    page.wait_for_timeout(500)
    tg = page.evaluate('() => window.__hum.tourner(138.5, 36.5)')          # comme un glissement du doigt
    page.wait_for_timeout(1500)
    tp = page.evaluate('() => window.__hum.instantNoms()')                    # horloge de la page
    et = [e for e in page.evaluate('() => window.__hum.etiquettesCiv()') if e['visible']]
    vu = any(e['texte'] == 'Japon' for e in et)
    delai = (tp - tg) / 1000
    det.append(f'noms replacés {delai:.2f} s après le geste, « Japon » {"nommé" if vu else "absent"}')
    if not vu or not (0 <= delai < 1.0):
        fautes.append(f'les noms ne suivent pas le déplacement en moins d\'une seconde ({delai:.2f} s, Japon {vu})')
    et = [e for e in page.evaluate('() => window.__hum.etiquettesCiv()') if e['visible']]
    for e in et:
        if e['ancre'] and not page.evaluate('([lo, la]) => window.__hum.visible(lo, la)', [e['ancre'][1], e['ancre'][0]]):
            fautes.append(f'« {e["texte"]} » ancré sur la face cachée')
    # zoom vers le doigt
    page.evaluate('() => { window.__hum.vue(10, 48); window.__hum.zoom(1); }')
    avant = page.evaluate('() => window.__hum.ecranVersTerre(250, 380)')
    page.evaluate('() => window.__hum.zoomEn(250, 380, 2.5)')
    page.wait_for_timeout(200)
    apres = page.evaluate('() => window.__hum.ecranVersTerre(250, 380)')
    g = page.evaluate('() => window.__hum.geometrie()')['globe']
    d = 6371 * math.radians(math.hypot((apres[0] - avant[0]) * math.cos(math.radians(avant[1])), apres[1] - avant[1]))
    px = d / (6371 * math.pi / 2) * g['r'] / 1.0
    det.append(f'zoom × 2,5 : le point sous le doigt bouge de {px:.0f} px')
    if px > 15:
        fautes.append(f'le zoom ne garde pas le point sous le doigt ({px:.0f} px)')
    page.evaluate('() => window.__hum.zoom(1)')
    verdict('C31', not fautes, ' ; '.join(det) if not fautes else ' ; '.join(fautes))


def c32_sans_objet(page):
    """Aucune étiquette sans objet : chaque nom d'entité est posé sur son entité ; chaque nom de
    lignée sur son territoire (± 4 mailles) ; plus de nom de lignée sapiens après −10 000."""
    z = np.load(os.path.join(INTER, 'lignees_0p5.npz'))
    fautes, n = [], 0
    for age, vue in [(1.0e6, (40, 10)), (4.6e4, (35, 40)), (age_de(-5000), (40, 30)), (age_de(1500), (20, 30)), (0, (100, 40))]:
        page.evaluate('([a, lo, la]) => { window.__hum.regler(a); window.__hum.vue(lo, la); }', [age, vue[0], vue[1]])
        page.wait_for_timeout(500)
        ids = plan(page, age, 'entite').astype(np.int64) if age <= 12023 else None
        for e in page.evaluate('() => window.__hum.etiquettesCiv()'):
            if not e['visible']:
                continue
            n += 1
            la, lo = e['ancre']
            y, x = int((90 - la) / 0.25), int((lo + 180) / 0.25) % 1440
            if ids is None or not (ids[max(0, y - 1):y + 2, max(0, x - 1):x + 2] == e['id']).any():
                fautes.append(f'{age:.0f} : « {e["texte"]} » hors de son entité')
        for e in page.evaluate('() => window.__hum.etiquettes()'):
            if not e['visible']:
                continue
            n += 1
            if age <= 12023 and e['lignee'] == 'sapiens':
                fautes.append(f'{age:.0f} : « Homo sapiens » reste affiché')
            pt = page.evaluate('([x, y]) => window.__hum.ecranVersTerre(x, y)', [e['x'] + e['w'] / 2, e['y'] + e['h'] / 2])
            if pt is None:
                fautes.append(f'{age:.0f} : « {e["texte"]} » hors du globe')
                continue
            cartes = ['sapiens', 'sapiens1'] if e['lignee'] == 'sapiens' else [e['lignee']]
            i, j = int((90 - pt[1]) / 0.5), int((pt[0] + 180) / 0.5) % 720
            gr = page.evaluate('() => window.__hum.geometrie()')['globe']['r']
            tol = int(math.ceil(math.degrees(40.0 / gr) / 0.5))          # 40 px à l'écran
            ok = False
            for c in cartes:
                A, D = z['A_' + c], z['D_' + c]
                p = (A >= age) & ((D == 0) | (age > D))
                ok |= bool(p[max(0, i - tol):i + tol + 1, :].take(range(j - tol, j + tol + 1), axis=1, mode='wrap').any())
            if not ok:
                fautes.append(f'{age:.0f} : « {e["texte"]} » loin de son territoire')
    verdict('C32', not fautes and n > 0, f'{n} étiquettes, chacune sur son objet' if not fautes else ' ; '.join(fautes[:8]))


def c20_noms(page):
    fautes = []
    for an in TEMOINS:
        page.evaluate('a => window.__hum.regler(a)', age_de(an))
        page.wait_for_timeout(500)
        et = [e for e in page.evaluate('() => window.__hum.etiquettesCiv()') if e['visible']]
        et += [e for e in page.evaluate('() => window.__hum.etiquettes()') if e['visible']]
        g = page.evaluate('() => window.__hum.geometrie()')
        et.append(dict(g['compteur'], texte='cadran'))
        for a in range(len(et)):
            for b in range(a + 1, len(et)):
                A_, B = et[a], et[b]
                if not (A_['x'] + A_['w'] <= B['x'] or B['x'] + B['w'] <= A_['x'] or A_['y'] + A_['h'] <= B['y'] or B['y'] + B['h'] <= A_['y']):
                    fautes.append(f'{an} : « {A_["texte"]} » chevauche « {B["texte"]} »')
        if not all(e.get('fondu') for e in et if e['texte'] != 'cadran' and 'fondu' in e):
            fautes.append(f'{an} : étiquette sans fondu')
    verdict('C20', not fautes, 'aucun chevauchement aux 10 dates, fondus' if not fautes else ' ; '.join(fautes[:6]))


def c21_etats_actuels(page):
    p = os.path.join(INTER, 'etats_actuels_ne50m.npz')
    if not os.path.exists(p):
        verdict('C21', False, 'référence Natural Earth absente')
        return
    ne = np.load(p)['id'].astype(np.int64)
    pg = plan(page, 0, 'entite').astype(np.int64)
    A = aire_025()
    bon, tot, maj = 0.0, 0.0, {}
    for c in np.unique(ne[ne > 0]):
        sel = ne == c
        v, n = np.unique(pg[sel], return_counts=True)
        k = v[np.argmax(n)]
        maj[c] = (k, A[sel].sum())
        bon += A[sel & (pg == k)].sum()
        tot += A[sel].sum()
    grands = [(c, k) for c, (k, a) in maj.items() if a > 5e4]
    from collections import Counter
    cpt = Counter(k for _, k in grands)
    partages = sum(1 for _, k in grands if cpt[k] > 1 or k == 0)
    frac = bon / max(tot, 1)
    ok = frac >= 0.9 and partages <= 0.05 * len(grands)
    verdict('C21', ok, f'{frac:.1%} de la surface des pays à leur entité ; {partages}/{len(grands)} grands pays partagés ou sans entité')


def c22_temps(page):
    fautes = []
    def vitesse(age):
        page.evaluate('a => { window.__hum.regler(a); window.__hum.lecture(true); }', age)
        page.wait_for_timeout(300)
        a0 = page.evaluate('() => window.__hum.etat()')
        page.wait_for_timeout(400)
        a1 = page.evaluate('() => window.__hum.etat()')
        page.evaluate('() => window.__hum.lecture(false)')
        return (a0['age'] - a1['age']) / ((a1['horloge'] - a0['horloge']) / 1000), a1['age']
    v1, x1 = vitesse(age_de(-4300))
    v2, x2 = vitesse(age_de(-2800))
    if not (x1 > age_de(-3000) and x2 < age_de(-3000)):
        fautes.append(f'mesures mal placées ({2023 - x1:.0f}, {2023 - x2:.0f})')
    if v2 <= 0 or v1 / v2 < 10:
        fautes.append(f'avant −3000 : {v1:.0f} an/s, après : {v2:.0f} an/s (rapport {v1 / max(v2, 1e-9):.1f})')
    b = page.locator('button:has-text("Époque historique")')
    if b.count() == 0:
        fautes.append('bouton « Époque historique » absent')
    else:
        b.first.click()
        page.wait_for_timeout(300)
        e = page.evaluate('() => window.__hum.etat()')
        page.evaluate('() => window.__hum.lecture(false)')
        if abs(2023 - e['age'] - (-3000)) > 60 or not e.get('jouer'):
            fautes.append(f'le bouton mène à {2023 - e["age"]:.0f} (lecture : {e.get("jouer")})')
    verdict('C22', not fautes, f'{v1:.0f} an/s avant −3000, {v2:.0f} an/s après (× {v1 / max(v2, 1e-9):.0f} plus lent) ; bouton conforme'
            if not fautes else ' ; '.join(fautes))


# ------------------------------------------------------------------ S6b : densité humaine (Marc, 14/12/2026)
#  C35 Proche-Orient : à −10 000, la densité régionale maximale est au Proche-Orient (Levant,
#      Mésopotamie, Anatolie), pas en Europe du Nord (points dessinés / terres émergées, hab./km²)
#  C36 front néolithique : la densité locale se multiplie au passage du front, au rendez-vous des
#      premières dates publiées (prepa/s6b/front_reference.csv ; Pinhasi, Fort, Ammerman 2005)
#  C37 nommés : aucune maille peuplée sans entité nommée, de −10 000 à aujourd'hui
#  C38 mots interdits : ni « tribu », ni « sauvage », ni « primitif », ni « barbare »
#  C39 même style : toutes les étiquettes d'entités ont le même style, ≤ 12 à l'écran
#  C40 jamais noir : le fond n'est jamais noir là où vivent des humains (écran, avec/sans fond)
#  C41 monotone : la luminosité du fond croît avec la densité (ρ de Spearman ≥ 0,8, médianes croissantes)
#  C42 centre de masse : Europe et Proche-Orient, −8000 → −4000 : ≥ 300 km vers l'ouest ou le
#      nord-ouest, ≥ 25 km sur toute fenêtre glissante de 1 000 ans (D-54, Marc, 14/12)
#  — passage 11 (planche humanite-8 ; règle 0 bis) —
#  C44 étiquettes libres : aucune étiquette (entités et lignées) ne chevauche le titre, la date, le
#      récit, les boutons, le curseur, le cadran ni une autre étiquette ; 3 écrans (téléphone debout,
#      couché, ordinateur) × 7 dates × 6 vues, dont des
#      vues zoomées où le bord du globe passe dans l'écran, posées par le geste (sans forçage)
#  C45 premières villes : parmi les 10 premières villes dessinées, ≥ 5 cités de Basse-Mésopotamie
#      (29,5–33,5° N, 43,5–47,5° E), Uruk parmi les 3 premières ; à −3000 la plus grande ville du monde
#      y est ; la maille d'Uruk porte au moins sa population (la ville compte dans la densité)
#  C46 plus grande ville : aux 13 dates clés, la plus grande ville dessinée est celle de la base
#      Stadestér 1.0 (tables de Reba et al. 2016 jusqu'à l'an 1000, base fusionnée ensuite ; lues ici
#      dans le dépôt Confoederatio/Stadester, ou dans prepa/s6b/villes_reference.csv qui en est tiré),
#      à 25 km et 2 % près ; et sa maille la compte (sans doubler : C43)
#  C43 totaux : population dessinée = HYDE 3.2.1 à 2 % près

S6B = os.path.join(PREPA, 's6b')
REGIONS = {   # boîtes (lon0, lon1, lat0, lat1) ; terres émergées de l'époque, aires en km²
    'Proche-Orient': [(34, 50, 29, 42), (26, 34, 36, 42)],
    'Europe du Nord': [(-10, 32, 52, 71)],
    'Europe de l\'Ouest': [(-10, 16, 36, 52)],
    'Europe centrale et orientale': [(16, 45, 42, 52)],
    'Afrique du Nord et Égypte': [(-17, 34, 15, 36)],
    'Afrique de l\'Ouest et centrale': [(-17, 30, -5, 15)],
    'Afrique de l\'Est': [(30, 52, -12, 15)],
    'Afrique australe': [(10, 41, -35, -12)],
    'Arabie': [(34, 60, 12, 29)],
    'Iran et Asie centrale': [(50, 66, 25, 50), (66, 75, 30, 50)],
    'Asie du Sud': [(66, 92, 6, 30)],
    'Chine': [(98, 123, 20, 42)],
    'Asie du Sud-Est': [(92, 125, -11, 20)],
    'Japon et Corée': [(124, 146, 30, 46)],
    'Sibérie': [(60, 180, 50, 75)],
    'Australie et Nouvelle-Guinée': [(112, 155, -44, 0)],
    'Amérique du Nord': [(-170, -52, 25, 72)],
    'Mésoamérique': [(-118, -77, 7, 25)],
    'Amérique du Sud': [(-82, -34, -56, 7)],
}
_LAT05 = 90 - (np.arange(360) + 0.5) * 0.5
_LON05 = -180 + (np.arange(720) + 0.5) * 0.5
AIRE05 = (55.66 ** 2) * np.cos(np.radians(_LAT05))[:, None] * np.ones((1, 720))
_cache_cpt = {}


def comptage(page, annee):
    """Points dessinés par maille de 0,5° (toutes lignées) à une date (année)."""
    if annee not in _cache_cpt:
        _cache_cpt[annee] = plan(page, age_de(annee), 'comptage')
    return _cache_cpt[annee]


def masque_region(boites):
    m = np.zeros((360, 720), bool)
    for lo0, lo1, la0, la1 in boites:
        m |= ((_LON05[None, :] >= lo0) & (_LON05[None, :] < lo1) & (_LAT05[:, None] >= la0) & (_LAT05[:, None] < la1))
    return m


def c35_proche_orient(page):
    K = page.evaluate('() => window.__hum.K')
    n = comptage(page, -10000)
    terre = plan(page, age_de(-10000), 'terre') > 0.5
    dens = {}
    for nom, b in REGIONS.items():
        m = masque_region(b) & terre
        dens[nom] = float(n[m].sum() * K / max(AIRE05[m].sum(), 1))
    ordre = sorted(dens, key=lambda k: -dens[k])
    ok = ordre[0] == 'Proche-Orient'
    verdict('C35', ok, '−10 000, densité régionale (hab./km²) : ' + ' ; '.join(f'{k} {dens[k]:.3f}' for k in ordre[:5])
            + f' ; Europe du Nord {dens["Europe du Nord"]:.3f}' + ('' if ok else f' → maximum : {ordre[0]}, pas le Proche-Orient'))


def c36_front(page):
    ref = lire_csv(os.path.join(S6B, 'front_reference.csv'))
    tot = lambda a: comptage(page, a).sum()
    fautes, bons = [], 0
    for r in ref:
        lon, lat, d = float(r['lon']), float(r['lat']), int(round(float(r['date']) / 100.0) * 100)
        m = masque_region([(lon - 1, lon + 1, lat - 1, lat + 1)])
        part = lambda a: comptage(page, a)[m].sum() / max(tot(a), 1)       # part de la population mondiale
        avant, juste_avant, apres = part(d - 2200), part(d - 1000), part(d + 600)
        arrive = apres >= 2.0 * max(juste_avant, 1e-12)
        pas_tot = juste_avant < 2.0 * avant if avant > 0 else True
        if arrive and pas_tot:
            bons += 1
        else:
            fautes.append(f"{r['nom']} ({d}) : " + ('pas de saut de densité avant +600 ans' if not arrive else 'saut plus de 1 000 ans trop tôt')
                          + f' [{avant:.1e} → {juste_avant:.1e} → {apres:.1e}]')
    verdict('C36', bons >= 0.85 * len(ref), f'{bons}/{len(ref)} régions au rendez-vous du front (≥ 85 %)'
            + ('' if not fautes else ' ; ' + ' ; '.join(fautes[:6])))


ANNEES_NOMS = [-10000, -8000, -6000, -4000, -2500, -1000, 0, 800, 1500, 1900, 2023]


def c37_tous_nommes(page):
    civ = page.evaluate('() => window.__hum.civ()')
    nommes = np.array(sorted(e['id'] for e in civ['entites'] if e.get('nom') and str(e['nom']).strip()))
    fautes, det = [], []
    for an in ANNEES_NOMS:
        n = comptage(page, an)
        ids = plan(page, age_de(an), 'entite').astype(np.int64)
        ok4 = np.isin(ids, nommes).reshape(360, 2, 720, 2).any(axis=(1, 3))
        sans = (n > 0) & ~ok4
        det.append(f'{an} : {int((n > 0).sum())}')
        if sans.any():
            fautes.append(f'{an} : {int(sans.sum())} mailles peuplées sans nom ({n[sans].sum() / max(n.sum(), 1):.1%} des humains)')
    verdict('C37', not fautes, 'toute maille peuplée porte une entité nommée (mailles : ' + ', '.join(det) + ')'
            if not fautes else ' ; '.join(fautes))


INTERDITS = re.compile(r'tribu|sauvage|primiti|barbare', re.I)


def c38_mots_interdits(page):
    civ = page.evaluate('() => window.__hum.civ()')
    fautes = []
    for e in civ['entites']:
        for an in (-10000, 0, 1500, 1900):
            r = page.evaluate('([i, a]) => window.__hum.nomAffiche(i, a)', [e['id'], an]) or []
            for t in [e.get('nom') or ''] + list(r):
                if t and INTERDITS.search(t):
                    fautes.append(t)
    for an in (-10000, -6000, -2500, 500):
        page.evaluate('a => window.__hum.regler(a)', age_de(an))
        page.wait_for_timeout(200)
        for t in page.evaluate('() => window.__hum.etiquettesCiv().filter(e => e.visible).map(e => e.texte + " " + e.sous)'):
            if INTERDITS.search(t):
                fautes.append(t)
    fautes = sorted(set(fautes))
    verdict('C38', not fautes, f'aucun mot interdit dans {len(civ["entites"])} noms ni dans les étiquettes affichées'
            if not fautes else f'{len(fautes)} libellés fautifs : ' + ', '.join(fautes[:8]))


def c39_meme_style(page):
    styles, fautes, det = {}, [], []
    js = """() => [...document.querySelectorAll('span.nom')].map(s => s.parentElement)
      .filter(el => el.style.display !== 'none' && +el.style.opacity > 0.05).map(el => { const c = getComputedStyle(el);
      return [el.firstChild.textContent, [c.fontFamily, c.fontWeight, c.fontStyle, (parseFloat(c.letterSpacing) / parseFloat(c.fontSize)).toFixed(3) + 'em', c.textTransform, c.textShadow].join(' | '),
              parseFloat(c.fontSize)]; })"""
    for an, vue in [(-10000, (35, 30)), (-10000, (120, 20)), (-7000, (20, 40)), (-4000, (-80, 20)), (-1500, (80, 25)), (500, (20, 30))]:
        page.evaluate('([a, lo, la]) => { window.__hum.regler(a); window.__hum.vue(lo, la); }', [age_de(an), vue[0], vue[1]])
        page.wait_for_timeout(700)
        et = page.evaluate(js)
        det.append(f'{an}@{vue[0]}° : {len(et)}')
        if len(et) > 12:
            fautes.append(f'{an} : {len(et)} étiquettes (> 12)')
        if an == -10000 and len(et) < 3:
            fautes.append(f'{an}@{vue[0]}° : {len(et)} population(s) nommée(s) à l\'écran (≥ 3)')
        for nom, st, taille in et:
            styles.setdefault(st, []).append(nom)
            if not (11 <= taille <= 15):
                fautes.append(f'{nom} : {taille:.0f} px')
    if len(styles) > 1:
        fautes.append('styles différents : ' + ' / '.join(f'{v[0]}… [{k.split(" | ")[2]}]' for k, v in styles.items()))
    page.evaluate('() => window.__hum.vue(25, 15)')
    verdict('C39', not fautes, 'un seul style, ≤ 12 noms (' + ', '.join(det) + ')' if not fautes else ' ; '.join(fautes[:5]))


def geo_ecran(page, forme):
    g = page.evaluate('() => window.__hum.geometrie()')['globe']
    v = page.evaluate('() => window.__hum.etat()')['vue']
    H_, W_ = forme[:2]
    k = W_ / 390.0
    yy, xx = np.mgrid[:H_, :W_]
    px, py = (xx / k - g['cx']) / g['r'], -(yy / k - g['cy']) / g['r']
    r2 = px ** 2 + py ** 2
    pz = np.sqrt(np.clip(1 - r2, 0, 1))
    lo0, la0 = math.radians(v['lon']), math.radians(v['lat'])
    X = np.array([math.cos(lo0), 0, -math.sin(lo0)])
    Z = np.array([math.cos(la0) * math.sin(lo0), math.sin(la0), math.cos(la0) * math.cos(lo0)])
    Y = np.cross(Z, X)
    w = px[..., None] * X + py[..., None] * Y + pz[..., None] * Z
    lat = np.degrees(np.arcsin(np.clip(w[..., 1], -1, 1)))
    lon = np.degrees(np.arctan2(w[..., 0], w[..., 2]))
    return r2 < 0.85, np.clip(((90 - lat) / 0.5).astype(int), 0, 359), np.clip(((lon + 180) / 0.5).astype(int), 0, 719)


def c40_jamais_noir(page):
    """Là où vivent des humains, l'écran n'est jamais le sol nu : le fond (ou la lueur d'un point) l'éclaire."""
    fautes, det = [], []
    for an, vue in [(-10000, (40, 30)), (-6000, (25, 40)), (-3000, (90, 25)), (0, (30, 30)), (1000, (100, 25)), (1800, (-70, 20))]:
        page.evaluate('([a, lo, la]) => { window.__hum.regler(a); window.__hum.vue(lo, la); window.__hum.etiquettesVisibles(false); }',
                      [age_de(an), vue[0], vue[1]])
        page.evaluate('() => window.__hum.fond(true)'); page.wait_for_timeout(300)
        on = ecran(page)
        page.evaluate('() => { window.__hum.fond(false); window.__hum.isoler("hominines"); }'); page.wait_for_timeout(300)
        nu = ecran(page)                                   # sol nu : ni fond ni points de sapiens
        page.evaluate('() => { window.__hum.isoler(null); window.__hum.fond(true); window.__hum.etiquettesVisibles(true); }')
        dedans, i, j = geo_ecran(page, on.shape)
        n = comptage(page, an)
        terre = plan(page, age_de(an), 'terre') > 0.5
        m = dedans & ((n > 0) & terre)[i, j]
        if m.sum() < 300:
            continue
        d = (on - nu).max(axis=2)[m]
        noir = float((d < 1.0).mean())
        det.append(f'{an} : {noir:.1%} noir')
        if noir > 0.01:
            fautes.append(f'{an} : {noir:.1%} des pixels peuplés au niveau du sol nu')
    verdict('C40', not fautes and det, ' ; '.join(det) if not fautes else ' ; '.join(fautes))


def c41_monotone(page):
    from scipy.stats import spearmanr
    K = page.evaluate('() => window.__hum.K')
    pal = {e['id']: np.array(e['couleur'], float) / 255 for e in page.evaluate('() => window.__hum.civ().entites')}
    fautes, det = [], []
    for an in (-6000, -2000, 1000):
        n = comptage(page, an)
        ids = plan(page, age_de(an), 'entite').astype(np.int64)
        t = plan(page, age_de(an), 'teinte3')
        L = 0.3 * t[:720] + 0.59 * t[720:1440] + 0.11 * t[1440:]
        Lp = np.zeros_like(L)
        for k in np.unique(ids):
            if k > 0 and k in pal:
                c = pal[k]
                Lp[ids == k] = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
        niv = np.where((Lp > 0.02) & (L > 0), L / np.maximum(Lp, 1e-6), np.nan)
        with np.errstate(all='ignore'):
            niv1 = np.nanmean(niv.reshape(180, 4, 360, 4), axis=(1, 3))
        nb = bloc(n, 2) * 4
        d1 = nb * K / (bloc(AIRE05, 2) * 4)
        sel = (nb >= 3) & np.isfinite(niv1)
        if sel.sum() < 50:
            fautes.append(f'{an} : trop peu de mailles ({int(sel.sum())})')
            continue
        rho = float(spearmanr(d1[sel], niv1[sel]).correlation)
        x, y = np.log10(d1[sel]), niv1[sel]
        bords = np.quantile(x, np.linspace(0, 1, 7))
        med = [float(np.median(y[(x >= a) & (x <= b)])) for a, b in zip(bords[:-1], bords[1:])]
        mono = all(b >= a * 0.97 for a, b in zip(med[:-1], med[1:]))
        det.append(f'{an} : ρ = {rho:.2f}, médianes ' + ' < '.join(f'{v * 1e3:.2f}' for v in med))
        if rho < 0.8 or not mono:
            fautes.append(f'{an} : luminosité du fond non monotone avec la densité (ρ = {rho:.2f}'
                          + ('' if mono else ', médianes décroissantes') + ')')
    verdict('C41', not fautes, ' ; '.join(det) if not fautes else ' ; '.join(fautes))


def centre_masse(n, boite):
    m = masque_region([boite])
    w = np.where(m, n, 0.0)
    la, lo = np.radians(_LAT05)[:, None], np.radians(_LON05)[None, :]
    v = np.array([(w * np.cos(la) * np.cos(lo)).sum(), (w * np.cos(la) * np.sin(lo)).sum(), (w * np.sin(la) * np.ones_like(lo)).sum()])
    v /= np.linalg.norm(v)
    return math.degrees(math.asin(v[2])), math.degrees(math.atan2(v[1], v[0]))


def dist_km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def c42_centre_masse(page):
    # D-54 (Marc, 14/12) : ≥ 25 km sur toute fenêtre glissante de 1 000 ans (glissée par pas de
    # 250 ans, le pas des tranches du modèle) ; la pause anatolienne (Brami 2015) tient dans 1 000 ans.
    boite = (-12, 50, 28, 62)          # Europe et Proche-Orient
    annees = list(range(-8000, -3999, 250))
    cm = {a: centre_masse(comptage(page, a), boite) for a in annees}
    fen = [(a, dist_km(cm[a], cm[a + 1000])) for a in annees if a + 1000 in cm]
    total = dist_km(cm[-8000], cm[-4000])
    cap = (math.degrees(math.atan2((cm[-4000][1] - cm[-8000][1]) * math.cos(math.radians(cm[-8000][0])), cm[-4000][0] - cm[-8000][0])) + 360) % 360
    fautes = []
    if total < 300:
        fautes.append(f'{total:.0f} km seulement (≥ 300)')
    if not (225 <= cap <= 360):
        fautes.append(f'cap {cap:.0f}° (attendu : ouest à nord)')
    a_min, d_min = min(fen, key=lambda x: x[1])
    if d_min < 25:
        fautes.append(f'fenêtre {a_min} → {a_min + 1000} presque immobile ({d_min:.0f} km < 25)')
    verdict('C42', not fautes, f'−8000 → −4000 : {total:.0f} km, cap {cap:.0f}°, fenêtres glissantes de 1 000 ans (km) '
            + ' '.join(f'{d:.0f}' for _, d in fen) + f' (min {d_min:.0f} à {a_min})'
            + ('' if not fautes else ' → ' + ' ; '.join(fautes)))


VUES_C44 = [(-40, 50, 1.0), (20, 45, 1.0), (-75, 62, 2.2), (-100, 35, 1.7), (35, 30, 3.0), (115, 40, 2.4)]
DATES_C44 = [-8000, -6500, -4500, -2500, -1000, 1279, 1900]


def rects_interface(page):
    return page.evaluate("""() => {
      const r = (n, el) => { if (!el) return null; const b = el.getBoundingClientRect();
        return b.width > 0 && b.height > 0 ? { texte: n, x: b.x, y: b.y, w: b.width, h: b.height } : null; };
      const texte = (n, el) => { if (!el || !el.textContent.trim()) return null; const g = document.createRange(); g.selectNodeContents(el);
        const b = g.getBoundingClientRect(); return b.width > 0 ? { texte: n, x: b.x, y: b.y, w: b.width, h: b.height } : null; };
      const o = [texte('titre', document.getElementById('titre')), texte('date', document.getElementById('date')),
        texte('récit', document.getElementById('recit')), r('lecture', document.getElementById('lecture')),
        r('curseur', document.getElementById('curseur'))];
      for (const b of document.querySelectorAll('#fenetres button')) o.push(r('bouton ' + b.textContent, b));
      const g = window.__hum.geometrie(); o.push(Object.assign({ texte: 'cadran' }, g.compteur));
      return o.filter(Boolean); }""")


def chevauche(a, b, marge=0.5):
    """Vrai si les boîtes se touchent à moins de `marge` px (marge négative : recouvrement toléré)."""
    return not (a['x'] + a['w'] + marge <= b['x'] or b['x'] + b['w'] + marge <= a['x'] or
                a['y'] + a['h'] + marge <= b['y'] or b['y'] + b['h'] + marge <= a['y'])


AIR_C44 = 6      # px d'écran : le halo des lettres (text-shadow 8 px) ne doit pas mordre sur la date ni les boutons


def c44_etiquettes_libres(page):
    fautes, n_vues, n_et = [], 0, 0
    taille0 = page.viewport_size
    for (lx, ly) in [(390, 844), (844, 390), (1280, 800)]:
      page.set_viewport_size({'width': lx, 'height': ly})
      page.wait_for_timeout(300)
      for an in DATES_C44:
          page.evaluate('a => window.__hum.regler(a)', age_de(an))
          for lon, lat, z in VUES_C44:
              page.evaluate('([lo, la, z]) => { window.__hum.zoom(z); window.__hum.vue(lo + 25, la - 10); }', [lon, lat, z])
              page.wait_for_timeout(250)
              page.evaluate('([lo, la]) => window.__hum.tourner(lo, la)', [lon, lat])     # comme un glissement du doigt
              page.wait_for_timeout(700)
              et = [e for e in page.evaluate('() => window.__hum.etiquettesCiv()') if e['visible']]
              et += [e for e in page.evaluate('() => window.__hum.etiquettes()') if e['visible']]
              ui = rects_interface(page)
              n_vues += 1; n_et += len(et)
              for i, a in enumerate(et):
                  for u in ui:
                      if chevauche(a, u, AIR_C44):
                          fautes.append(f'{lx}×{ly} {an} vue ({lon}, {lat}) × {z} : « {a["texte"]} » sur {u["texte"]}')
                  for b in et[i + 1:]:
                      if chevauche(a, b, 1):
                          fautes.append(f'{lx}×{ly} {an} vue ({lon}, {lat}) × {z} : « {a["texte"]} » sur « {b["texte"]} »')
    page.set_viewport_size(taille0)
    page.wait_for_timeout(300)
    page.evaluate('() => { window.__hum.zoom(1); window.__hum.vue(10, 48); }')
    verdict('C44', not fautes and n_et > 0, f'{n_vues} vues, {n_et} étiquettes, aucune à moins de {AIR_C44} px de la date, des boutons ni d\'une autre'
            if not fautes else f'{len(fautes)} chevauchements : ' + ' ; '.join(fautes[:8]))


BASSE_MESO = (29.5, 33.5, 43.5, 47.5)


def en_basse_meso(lat, lon):
    return BASSE_MESO[0] <= lat <= BASSE_MESO[1] and BASSE_MESO[2] <= lon <= BASSE_MESO[3]


def cellule_de(page, an, lon, lat):
    cpt = comptage(page, an)
    i, j = int((90 - lat) * 2), int((lon + 180) * 2)
    return cpt[max(0, i - 1):i + 2, max(0, j - 1):j + 2].max()


def c45_premieres_villes(page):
    fautes, det = [], []
    try:
        pre = page.evaluate('() => window.__hum.villesApparition(10)')
    except Exception:
        verdict('C45', False, 'la page ne dessine pas de villes (window.__hum.villesApparition absent)')
        return
    meso = [v for v in pre if en_basse_meso(v['lat'], v['lon'])]
    det.append('premières : ' + ', '.join(f'{v["nom"]} ({v["annee"]})' for v in pre))
    if len(meso) < 5:
        fautes.append(f'{len(meso)}/10 cités de Basse-Mésopotamie seulement')
    if not any(v['nom'] == 'Uruk' for v in pre[:3]):
        fautes.append('Uruk n\'est pas parmi les 3 premières')
    r = page.evaluate('a => window.__hum.villes(a, 1)', age_de(-3000))
    if not r['premieres'] or not en_basse_meso(r['premieres'][0]['lat'], r['premieres'][0]['lon']):
        fautes.append(f'à −3000 la plus grande ville n\'est pas en Basse-Mésopotamie ({r["premieres"][:1]})')
    else:
        v = r['premieres'][0]
        K = page.evaluate('() => window.__hum.K')
        n = cellule_de(page, -3000, v['lon'], v['lat'])
        det.append(f'−3000 : {v["nom"]} {v["pop"]:.0f} hab., sa maille en compte {n * K:.0f}')
        if n * K < 0.98 * v['pop']:
            fautes.append(f'la maille de {v["nom"]} ne compte que {n * K:.0f} humains pour {v["pop"]:.0f}')
    verdict('C45', not fautes, ' ; '.join(det) if not fautes else ' ; '.join(fautes + det[:1]))


DATES_VILLES = [-3000, -2500, -2000, -1000, 100, 500, 1000, 1500, 1800, 1900, 1950, 2000, 2020]
REF_VILLES = os.path.join(S6B, 'villes_reference.csv')


def reference_villes():
    """Plus grande ville de la base à chaque date clé, lue dans le dépôt Stadestér (sinon l'extrait gardé)."""
    depot = os.environ.get('STADESTER', '/home/claude/confoederatio/stadester')
    if not os.path.isdir(os.path.join(depot, 'input')):
        with open(REF_VILLES, encoding='utf-8') as f:
            return {int(l['annee']): l for l in csv.DictReader(f, delimiter=';')}

    def table(ch):
        with open(ch, encoding='latin-1') as f:
            r = list(csv.reader(f))
        col = {i: (-int(c[3:]) if c.startswith('BC_') else int(c[3:])) for i, c in enumerate(r[0]) if c[:3] in ('BC_', 'AD_')}
        out = []
        for l in r[1:]:
            if len(l) > 5 and l[3] and l[4]:
                v = {a: float(l[i]) for i, a in col.items() if i < len(l) and l[i].strip() and float(l[i]) > 0}
                out.append((l[0], float(l[3]), float(l[4]), v))
        return out
    mod = table(os.path.join(depot, 'input', 'modelski', 'modelskiAncientV2.csv'))
    cha = table(os.path.join(depot, 'input', 'chandler', 'chandlerV2.csv'))

    def proche(a, b):
        return a[0] == b[0] or dist_km((a[1], a[2]), (b[1], b[2])) < 10
    ref = {}
    for an in [d for d in DATES_VILLES if d <= 1000]:
        cand = [(v[3][an], v[0], v[1], v[2]) for v in mod if an in v[3]]
        cand += [(c[3][an], c[0], c[1], c[2]) for c in cha if an in c[3] and not any(proche(m, c) and an in m[3] for m in mod)]
        if cand:
            p, nom, la, lo = max(cand)
            ex = [c for c in cand if c[0] >= 0.995 * p]          # ex aequo de la base (Istanbul et Nankin en 500)
            ref[an] = {'annee': an, 'nom': '|'.join(c[1] for c in ex), 'lat': '|'.join(str(c[2]) for c in ex),
                       'lon': '|'.join(str(c[3]) for c in ex), 'pop': p, 'table': 'Reba et al. 2016'}
    d = json.load(open(os.path.join(depot, 'input', 'uud', 'processed_stadester_cities.json'), encoding='utf-8'))
    for an in [d_ for d_ in DATES_VILLES if d_ > 1000]:
        best = None
        for k, e in d.items():
            if not e.get('coords'):
                continue
            pts = sorted((int(y), float(x)) for y, x in (e.get('population') or {}).items()
                         if x and float(x) > 0 and 1000 <= int(y) <= 2025)
            av = [q for q in pts if q[0] <= an]
            ap = [q for q in pts if q[0] >= an]
            if not av or not ap:
                continue
            (y0, x0), (y1, x1) = av[-1], ap[0]
            x = x0 if y1 == y0 else math.exp(math.log(x0) + (math.log(x1) - math.log(x0)) * (an - y0) / (y1 - y0))   # interpolation log
            if best is None or x > best[0]:
                best = (x, e.get('name') or k, e['coords'][0], e['coords'][1])
        if best:
            ref[an] = {'annee': an, 'nom': best[1], 'lat': best[2], 'lon': best[3], 'pop': best[0], 'table': 'Stadestér (base fusionnée)'}
    with open(REF_VILLES, 'w', encoding='utf-8') as f:
        f.write('# plus grande ville de Stadestér 1.0 aux dates clés (tiré par controles.py du dépôt Confoederatio/Stadester)\n')
        w = csv.DictWriter(f, ['annee', 'nom', 'lat', 'lon', 'pop', 'table'], delimiter=';')
        w.writeheader()
        for an in sorted(ref):
            w.writerow(ref[an])
    return ref


def c46_plus_grande_ville(page):
    fautes, det = [], []
    try:
        ref = reference_villes()
    except Exception as e:
        verdict('C46', False, f'référence Stadestér illisible : {e}')
        return
    K = page.evaluate('() => window.__hum.K')
    for an in DATES_VILLES:
        if an not in ref:
            fautes.append(f'{an} : pas de référence'); continue
        R = ref[an]
        noms, las, los = str(R['nom']).split('|'), str(R['lat']).split('|'), str(R['lon']).split('|')
        try:
            v = page.evaluate('a => window.__hum.villes(a, 1)', age_de(an))['premieres'][0]
        except Exception:
            verdict('C46', False, 'la page ne dessine pas de villes (window.__hum.villes absent)')
            return
        d = min(dist_km((float(la), float(lo)), (v['lat'], v['lon'])) for la, lo in zip(las, los))
        e = v['pop'] / float(R['pop']) - 1
        det.append(f'{an} {v["nom"]} {v["pop"] / 1e3:.0f} k')
        if d > 25 or abs(e) > 0.02:
            fautes.append(f'{an} : la page dessine {v["nom"]} ({v["pop"]:.0f}), la base {R["nom"]} ({float(R["pop"]):.0f}) à {d:.0f} km')
        if an in (-2000, 1000, 1900, 2000):
            n = cellule_de(page, an, v['lon'], v['lat'])
            if n * K < 0.98 * v['pop']:
                fautes.append(f'{an} : la maille de {v["nom"]} ne compte que {n * K:.0f} humains')
    verdict('C46', not fautes, ' ; '.join(det) if not fautes else ' ; '.join(fautes[:8]))


def c43_totaux_hyde(page):
    K = page.evaluate('() => window.__hum.K')
    hy = {int(a): v for a, v in json.load(open(os.path.join(INTER, 'hyde_totaux_annees.json'))).items()}
    fautes, det = [], []
    for an in [-10000, -8000, -6000, -4000, -2000, 0, 1000, 1500, 1800, 1900, 1950, 2000]:
        if an not in hy:
            continue
        mes = comptage(page, an).sum() * K
        e = mes / hy[an] - 1
        det.append(f'{an} {e:+.1%}')
        if abs(e) > 0.02 + K / hy[an]:
            fautes.append(f'{an} : {mes / 1e6:.2f} M pour {hy[an] / 1e6:.2f} M ({e:+.1%})')
    verdict('C43', not fautes, 'écart à HYDE : ' + ', '.join(det) if not fautes else ' ; '.join(fautes))


# ------------------------------------------------------------------ passage 12 : jonction avec le globe de labo/terre
TERRE_MAIN = 'app/public/labo/terre/donnees/'


def fichier_terre_main(f):
    """Octets du fichier publié de labo/terre sur main (référence indépendante de la copie de la page)."""
    import subprocess
    import urllib.request
    try:
        return subprocess.run(['git', '-C', os.path.dirname(os.path.abspath(__file__)), 'show', 'origin/main:' + TERRE_MAIN + f],
                              capture_output=True, check=True).stdout
    except Exception:
        u = 'https://raw.githubusercontent.com/vernetmarc-glitch/lheure-de-senivrer/main/' + TERRE_MAIN + f
        return urllib.request.urlopen(u, timeout=60).read()


@functools.lru_cache(None)
def terres_labo_terre(w=2880, h=1440):
    """Terres de labo/terre aujourd'hui, selon sa règle : PaleoDEM 0 Ma (clé P0000, codage 8 bits du
    manifeste), interpolé en bilinéaire sur ses nœuds de 0,25°, > 0 m ; aux centres d'une grille w × h."""
    from PIL import Image
    import io
    from scipy.ndimage import map_coordinates
    c = np.asarray(Image.open(io.BytesIO(fichier_terre_main('cles/P0000.png'))))[..., 0].astype(np.float64)
    z = np.where(c >= 128, 10 + 7000 * ((c - 128) / 127) ** 2, -10 - 9000 * (np.clip(127 - c, 0, None) / 127) ** 1.5)
    H, W = z.shape
    j, i = np.mgrid[:h, :w]
    lat, lon = 90 - (j + .5) * 180 / h, -180 + (i + .5) * 360 / w
    return map_coordinates(z, [np.clip((90 - lat) / (180 / H) - .5, 0, H - 1), np.mod((lon + 180) / (360 / W) - .5, W)],
                           order=1, mode='grid-wrap') > 0


def cotes_xyz(t):
    """Pixels de côte (terre touchant la mer, 4-voisins) d'un plan équirectangulaire, en km sur la sphère."""
    from scipy import ndimage
    c = t & ~ndimage.binary_erosion(t, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]], border_value=1)
    h, w = t.shape
    j, i = np.nonzero(c)
    la, lo = np.radians(90 - (j + .5) * 180 / h), np.radians(-180 + (i + .5) * 360 / w)
    return 6371.0 * np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], 1), la


def c47_cotes_communes(page):
    """Aujourd'hui, les côtes de la page coïncident avec celles de labo/terre : distance de chaque
    pixel de côte (0,125°) de la page à la côte de labo/terre (et réciproquement), en km."""
    from scipy.spatial import cKDTree
    from scipy import ndimage
    t = plan(page, 0, 'terre4') > 0.5
    ref = terres_labo_terre(t.shape[1], t.shape[0])
    h, w = t.shape
    lat = 90 - (np.arange(h)[:, None] + .5) * 180 / h
    zone = (np.abs(lat) < 60) & np.ones((1, w), bool)   # Antarctique et Groenland : glace, sans humains, hors mesure
    poids = np.cos(np.radians(lat)) * np.ones((1, w)) * (6371.0 * math.radians(180 / h)) ** 2   # km² par pixel
    ajout = t & ~ref & zone                     # terres ajoutées sous les humains (îlots, presqu'îles absents à 0,25°)
    manque = ref & ~t & zone
    a_aj, a_ma, a_te = float((poids * ajout).sum()), float((poids * manque).sum()), float((poids * (ref & zone)).sum())
    pres = ndimage.binary_dilation(ajout, iterations=2)
    ca, laa = cotes_xyz(t); cb, lab_ = cotes_xyz(ref)
    def garde(t_, la_):     # pixels de côte hors zone glacée et hors voisinage des terres ajoutées
        c = t_ & ~ndimage.binary_erosion(t_, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]], border_value=1)
        return ~pres[c] & zone[c]
    ga, gb = garde(t, laa), garde(ref, lab_)
    d1 = cKDTree(cb).query(ca[ga])[0]
    d2 = cKDTree(ca).query(cb[gb])[0]
    m1, p1 = float(np.median(d1)), float(np.percentile(d1, 95))
    m2, p2 = float(np.median(d2)), float(np.percentile(d2, 95))
    ok = m1 <= 1.0 and p1 <= 10.0 and m2 <= 1.0 and p2 <= 10.0 and a_aj <= 0.005 * a_te and a_ma <= 1e-4 * a_te
    verdict('C47', ok, f'page → labo/terre : médiane {m1:.1f} km, 95 % à {p1:.1f} km ; labo/terre → page : médiane {m2:.1f} km, '
            f'95 % à {p2:.1f} km (seuils : médiane ≤ 1 km, 95 % ≤ 10 km) ; terres ajoutées sous les humains {a_aj:,.0f} km² '
            f'({a_aj / a_te:.2%} ≤ 0,5 %), terres de labo/terre absentes {a_ma:,.0f} km² (≤ 0,01 %)')


def c48_memes_sources(page):
    """Même globe : la page charge le relief (PaleoDEM 0 Ma) et la photographie de surface de labo/terre,
    identiques octet pour octet aux fichiers publiés de labo/terre ; la couleur des terres rendue
    aujourd'hui suit celle de la photographie (chromaticité, corrélation par pixel)."""
    import hashlib
    from PIL import Image
    import io
    fautes, det = [], []
    charges = page.evaluate("() => performance.getEntriesByType('resource').map(e => e.name)")
    for f_page, f_main in [('terre/P0000.png', 'cles/P0000.png'), ('terre/surface-juin.jpg', 'surface-juin.jpg')]:
        if not any(n.endswith('donnees/' + f_page) for n in charges):
            fautes.append(f'{f_page} non chargé par la page'); continue
        loc = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'donnees', f_page)
        h1 = hashlib.sha256(open(loc, 'rb').read()).hexdigest() if os.path.exists(loc) else '-'
        h2 = hashlib.sha256(fichier_terre_main(f_main)).hexdigest()
        if h1 != h2:
            fautes.append(f'{f_page} différent de labo/terre')
        else:
            det.append(f'{f_page} = labo/terre ({h1[:10]})')
    try:
        s = plan(page, 0, 'surface')                       # couleur de la surface rendue, 2W × 6H (r, g, b)
        n = s.shape[0] // 3
        r, g, b = s[:n], s[n:2 * n], s[2 * n:]
        ph = np.asarray(Image.open(io.BytesIO(fichier_terre_main('surface-juin.jpg'))).convert('RGB').resize((r.shape[1], n), Image.BILINEAR), dtype=np.float64) / 255
        ph = ph ** 2.2
        terre = terres_labo_terre(r.shape[1], n) & (np.abs(90 - (np.arange(n)[:, None] + .5) * 180 / n) < 60)
        som, sph = r + g + b, ph.sum(axis=2)
        sel = terre & (som > 0) & (sph > 0.02)
        cr = [float(np.corrcoef((x / som)[sel], (ph[..., k] / sph)[sel])[0, 1]) for k, x in [(0, r), (2, b)]]
        det.append(f'chromaticité rendue/photographie : r {cr[0]:.2f}, b {cr[1]:.2f} ({int(sel.sum())} px)')
        if min(cr) < 0.8:
            fautes.append(f'couleur des terres sans lien avec la photographie de labo/terre (r {cr[0]:.2f}, b {cr[1]:.2f} < 0,8)')
    except Exception as e:
        fautes.append(f'plan de surface indisponible ({str(e)[:80]})')
    verdict('C48', not fautes, ' ; '.join(det) if not fautes else ' ; '.join(fautes))


def c49_aucune_cellule_en_mer(page):
    """Aucune maille de 0,5° peuplée (points dessinés) sans terre dessinée (plan fin, 5'), à des
    époques de mers hautes et basses."""
    fautes, det = [], []
    for nom, age in [('2023', 0), ('1950', age_de(1950)), ('1500', age_de(1500)), ('an 1', age_de(1)), ('−3000', age_de(-3000)),
                     ('12 ka', 1.2e4), ('21 ka', 2.1e4), ('46 ka', 4.6e4), ('130 ka', 1.3e5)]:
        try:
            t = plan(page, age, 'terre6') > 0.5        # mailles de 5' : celles où les points se posent
        except Exception as e:
            fautes.append(f'plan fin des terres indisponible ({str(e)[:60]})'); break
        cpt = plan(page, age, 'comptage')
        terre = t.reshape(360, 6, 720, 6).any(axis=(1, 3))
        mer = (cpt > 0) & ~terre
        det.append(f'{nom} : {int(mer.sum())}/{int((cpt > 0).sum())}')
        if mer.any():
            fautes.append(f'{nom} : {int(mer.sum())} mailles peuplées en mer ({float(cpt[mer].sum() / max(cpt.sum(), 1)):.2%} des points)')
    verdict('C49', not fautes, 'mailles peuplées en mer / peuplées : ' + ' ; '.join(det) if not fautes else ' ; '.join(fautes))


def c50_camera(page):
    """Même caméra que labo/terre : projection orthographique, nord en haut, sans inclinaison (le
    méridien du centre est vertical à l'écran), quelle que soit la vue."""
    fautes, det = [], []
    for lo0, la0 in [(20, 10), (-100, 45), (140, -30)]:
        page.evaluate('([lo, la]) => window.__hum.vue(lo, la)', [lo0, la0])
        try:
            g = page.evaluate('() => window.__hum.geometrie()')['globe']
            pts = page.evaluate('(L) => L.map(([la, lo]) => window.__hum.projeter(la, lo))',
                                [[la0, lo0]] + [[la0 + d, lo0] for d in (-25, 25)] + [[la0, lo0 + 40]])
        except Exception as e:
            fautes.append(f'projection indisponible ({str(e)[:60]})'); break
        c, s, n, e = pts[0], pts[1], pts[2], pts[3]
        ex = max(abs(s['x'] - c['x']), abs(n['x'] - c['x']))
        rs = math.hypot(n['x'] - c['x'], n['y'] - c['y']) / g['r']
        # orthographique : un point à 25° du centre est à r·sin(25°) du centre
        if ex > 0.5 or not (n['y'] < c['y'] < s['y']) or abs(rs - math.sin(math.radians(25))) > 0.005 or not (e['x'] > c['x']):
            fautes.append(f'vue ({lo0}, {la0}) : écart du méridien {ex:.2f} px, rapport {rs:.3f}')
        det.append(f'({lo0}°, {la0}°) méridien vertical à {ex:.2f} px, ortho {rs:.3f}/{math.sin(math.radians(25)):.3f}')
    verdict('C50', not fautes, ' ; '.join(det) if not fautes else ' ; '.join(fautes))


def c51_ponts_fins(page):
    """Ponts de terre sur le plan fin (0,125°) : émergés au dernier maximum glaciaire (21 ka),
    submergés aujourd'hui — Béringie, Sonde, Sahul (mer d'Arafura), Doggerland."""
    fautes = []
    lieux = {'Béringie': (65.5, -169.0), 'Sonde': (2.0, 107.0), 'Sahul': (-10.0, 136.0), 'Doggerland': (54.5, 2.5)}
    try:
        t21, t0 = plan(page, 2.1e4, 'terre4') > 0.5, plan(page, 0, 'terre4') > 0.5
    except Exception as e:
        verdict('C51', False, f'plan fin des terres indisponible ({str(e)[:60]})'); return
    for nom, (la, lo) in lieux.items():
        y, x = pixel(la, lo, 2880, 1440)
        if not t21[y - 2:y + 3, x - 2:x + 3].all():
            fautes.append(f'{nom} sous la mer à 21 ka')
        if t0[y - 2:y + 3, x - 2:x + 3].any():
            fautes.append(f'{nom} émergé aujourd\'hui')
    verdict('C51', not fautes, 'Béringie, Sonde, Sahul, Doggerland émergés à 21 ka, submergés aujourd\'hui (plan 0,125°)'
            if not fautes else ' ; '.join(fautes))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=8860)
    ap.add_argument('--seul', default=None)
    args = ap.parse_args()
    port = port_libre(args.port)
    srv = serveur(port)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        nav, page, erreurs, octets = ouvrir(pw, port)
        pret = page.evaluate('() => !!(window.__hum && window.__hum.pret === true)')
        tous = [('C1', c1_donnees), ('C2', c2_sites), ('C3', c3_remplacement), ('C4', c4_densite),
                ('C5', c5_black_marble), ('C6', c6_compteur), ('C8', c8_lecture),
                ('C9', c9_generations), ('C10', c10_ponts), ('C11', lambda p: c11_fluidite(p, octets)),
                ('C12', c12_points_intacts), ('C13', c13_densite), ('C14', c14_contact), ('C15', c15_timmermann),
                ('C16', c16_etiquettes), ('C17', c17_couleurs), ('C18', c18_entites), ('C19', c19_couleurs_civ),
                ('C20', c20_noms), ('C21', c21_etats_actuels), ('C22', c22_temps),
                ('C23', c23_francais), ('C24', c24_nuit), ('C25', c25_noms_choisis),
                ('C26', c26_fond_leger), ('C27', c27_frontiere), ('C28', c28_fond_entites), ('C29', c29_fond_percu),
                ('C30', c30_zoom_pays), ('C31', c31_geste), ('C32', c32_sans_objet), ('C33', c33_noms_anciens), ('C34', c34_revue),
                ('C35', c35_proche_orient), ('C36', c36_front), ('C37', c37_tous_nommes), ('C38', c38_mots_interdits),
                ('C39', c39_meme_style), ('C40', c40_jamais_noir), ('C41', c41_monotone), ('C42', c42_centre_masse),
                ('C43', c43_totaux_hyde), ('C44', c44_etiquettes_libres),
                ('C45', c45_premieres_villes), ('C46', c46_plus_grande_ville),
                ('C47', c47_cotes_communes), ('C48', c48_memes_sources), ('C49', c49_aucune_cellule_en_mer),
                ('C50', c50_camera), ('C51', c51_ponts_fins)]
        for code, f in tous:
            if args.seul and code not in args.seul.split(','):
                continue
            if not pret and code != 'C1':
                verdict(code, False, 'page non prête (window.__hum absent)')
                continue
            try:
                f(page)
            except Exception as e:
                verdict(code, False, f'exception : {str(e)[:300]}')
        if not args.seul or 'C7' in args.seul:
            verdict('C7', not erreurs, 'aucune erreur' if not erreurs else ' | '.join(erreurs[:5]))
        nav.close()
    srv.shutdown()
    n_ok = sum(1 for _, ok, _ in resultats if ok)
    print(f'\n{n_ok}/{len(resultats)} contrôles passés')
    sys.exit(0 if n_ok == len(resultats) else 1)


if __name__ == '__main__':
    main()
