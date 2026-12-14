"""Contrôles de la page labo « La Terre vue de l'espace : continents » (chantier S3).

Mesure la page SERVIE (app/public/labo/terre/index.html, données publiées comprises),
pas un aperçu. Chaque mesure passe par le même shader que le globe : l'état du relief
à l'instant t est lu dans la texture d'état que le globe échantillonne.

  C1  aucune erreur JavaScript ; WebGL2 disponible
  C2  aujourd'hui : terres et mers coïncident à 95 % (en aire) avec le relief actuel
      (référence indépendante : Natural Earth 1:50 m, controles/terres-actuelles-ne50m.png)
  C3  Pangée : entre 320 et 200 Ma, au moins 80 % du bloc continental (croûte au-dessus de
      -200 m) d'un seul tenant (D-46, 23/11) ; la part des terres émergées d'un seul tenant
      reste affichée, indicateur non bloquant
  Plage : les contrôles portent sur toute la plage que la page affiche (terre.plage(),
  [T_PUB, 0]) ; la page ne doit permettre d'atteindre aucun instant hors de cette plage
  (vérifié en C6). Décision du maître, 23/11 : on publie moins, on ne restreint aucun contrôle.
  C4  pas de fantôme : pendant une dérive, aucun pixel du globe plus sombre que ses deux
      états voisins (tolérance : 0,2 % des pixels du disque, écart de luminance > 0,05) ;
      rejoué 5 fois, aucun échec toléré (demande du maître, 23/11). Disque géométrique du
      globe (30/11 : le masque de luminance comptait le texte changeant du compteur)
  C5  pas de saut : la surface émergée varie continûment (aucun saut > 1 % des terres
      entre deux instants distants de 0,5 Ma), raccord des deux modèles à 540 Ma compris
  C6  frise : la plage publiée T_PUB -> 0 occupe T_PUB/4540 de la frise (à 1 % près) ;
      avant, segment hachuré « à venir » ou « hypothèse » ; curseur et glissière bornés à
      T_PUB ; bande Pangée + chaîne hercynienne à sa proportion ;
      curseur à sa place
  C7  Soleil de juin, fixe : point subsolaire à 23,44° N à tout instant ; au terminateur,
      la calotte nord est éclairée et la calotte sud dans la nuit
  C8  liseré d'atmosphère : un mince anneau bleu hors du disque, côté jour
  C9  interaction : le doigt fait tourner le globe ; lecture fait avancer le temps
  C10 signature de la référence visuelle (N25, NASA Blue Marble NG, juin 2004, sans nuages) :
      aujourd'hui, sur le globe rendu (zone éclairée à moins de 32° du point subsolaire),
      couleur médiane des terres et des mers à ΔE ≤ 10 du composite de juin aux mêmes
      lieux ; mers plus sombres que terres
  C11 compteur de vitesse du temps (N28) : présent, lisible (≥ 56 px), hors du globe, à l'arrêt
      et en lecture (revue d'usage du 01/12 : la vitesse en clair, sur quatre lignes, mordait de
      19 px sur le globe) ;
      aiguille sur la butée à l'arrêt ; en lecture, angle = vitesse réelle du curseur
      (échelle log, à 1° près après amortissement) ; lecture chiffrée en clair
  C12 caméra : la vue par défaut montre des continents éclairés à toutes les époques — au
      moins 60 % des terres visibles du côté jour (Soleil de juin), à 0, 66, 250, 540, 700
      et 1000 Ma (relecture du maître, 23/11)

  C13 réunions continentales (S3b, N36) : à chaque réunion du modèle, au moins 70 % du bloc
      continental (> -200 m) d'un seul tenant à un instant de sa fenêtre : Nuna 1650–1450 Ma,
      Rodinia 950–750 Ma, Gondwana 540–460 Ma, Pangée 320–200 Ma
  C14 montagnes (S3b, N35) : à chaque collision majeure, la croûte qui est aujourd'hui dans la
      chaîne porte un relief ≥ 2 000 m (point le plus haut à moins de 400 km, au plus haut des
      instants à ±40 Ma de l'âge nominal) ; 150 Ma après ce pic, ce relief s'est abaissé d'au
      moins 800 m (90e centile) : Nuna (1,6 Ga, n'importe où : chaînes de l'assemblage),
      Grenville (1,05 Ga), panafricain (600 Ma), calédonien (420 Ma), hercynien (300 Ma) ;
      aujourd'hui Himalaya, Andes, Alpes
  C15 couleur de la vie (S3b, N37) : terres éclairées vertes (a* < -4) ≤ 1 % jusqu'à 470 Ma ;
      verdissement net entre 420 et 300 Ma (+15 points au moins de la surface éclairée)
  C16 frise des réunions et ruban de la vie : Vaalbara, Ur, Kenorland (« hypothèse »), Nuna,
      Rodinia, Pannotia (« débattue »), Pangée, chacune à son âge (à 1 % de la frise) ; sous la
      frise, le ruban de la vie (genres d'animaux marins, Paleobiology Database), à la même
      échelle de temps, explosion cambrienne visible (≥ 5 fois plus de genres à 520 qu'à 545 Ma)
  C17 Archéen (Zhou et al. 2026) : terres émergées < 15 % de la surface du globe à 3,5, 3,0
      et 2,7 Ga

  Option --visee <Ma> : mesure la page comme si elle devait couvrir <Ma> -> aujourd'hui
  (pour montrer en échec les contrôles d'une plage pas encore publiée).

  Retour de Marc du 30/11 (« couleurs du sol et finesse des détails du même ordre que la Terre
  actuelle ») — mesurés sur la page servie, comparés à la page à aujourd'hui (Blue Marble) :
  C18 côtes : dimension fractale du trait de côte (méthode des boîtes, 1 à 64 px de l'état,
      0,25° à 16°, latitudes ±70°) dans [1,12 ; 1,30] à toutes les époques : les côtes réelles,
      mesurées de même sur la page à aujourd'hui, donnent 1,17 à cette résolution (≈ 1,2–1,3
      aux échelles plus fines) ; une côte lisse donne ≈ 1,0–1,05
  C19 relief : vue rapprochée (1 px = 1 km au sol, terres éclairées), énergie spectrale de la
      luminance aux longueurs d'onde de 2 à 20 km ≥ 60 % de celle d'aujourd'hui, à toutes les
      époques (relief de plaine, de chaîne : trois lieux par époque)
  C20 couleur du sol nu : réflectance des terres éclairées (μ > 0,3) sans végétation (avant
      470 Ma) : ΔE médian ≤ 10 avec les déserts et roches nus d'aujourd'hui (Blue Marble :
      terres non vertes, non glacées). Réflectance = couleur linéaire / éclairement de la page
  C21 végétation (après le Carbonifère) : finesse de la Blue Marble — écart type local du vert
      (a*, fenêtres 3 × 3 px de l'écran) ≥ 60 % de celui d'aujourd'hui à 300, 200, 100 Ma
  C22 neige et glace : terres éclairées (μ > 0,06) de réflectance blanche (L* > 78, chroma
      < 12 : la lumière rasante de juin n'éteint pas le blanc) ≥ 50 % au-delà de
      la latitude des glaces pendant les grandes glaciations (Sturtien 690 Ma et Marinoen
      645 Ma jusqu'à l'équateur ; Hirnantien 444 Ma au-delà de 55° ; fin du Paléozoïque
      300 Ma au-delà de 50°) ; ≤ 2 % hors glaciation (500, 400, 200, 100 Ma)
  C23 revue d'usage (30/11) : aucun texte de la frise n'en chevauche un autre (repères, réunions)
      ; le récit ne donne jamais une date différente de celle affichée ; (01/12) chaque récit tient
      entier dans l'en-tête, tous les 5 Ma

  Revue d'usage sur téléphone (390 × 844), 30/11–01/12, montrée en échec sur 9017d5e
  (controles/echec-usage-0112-avant.txt) :
  C24 vue rapprochée : zoomé au plus près (≈ 1 km par point), la vue ne s'en va pas d'elle-même
      (10 s sans toucher : centre déplacé de moins de 2 km) ; en lecture, elle suit le morceau
      de croûte qu'elle regarde (après la vue glissée du doigt ; en lecture, la croûte au centre
      de l'écran, repérée par sa position actuelle, glisse de moins de 1 km par Ma ; une plaque
      va à 20–100 km par Ma)
  C25 compteur lisible sur la neige : en vue rapprochée sur l'inlandsis du Groenland, le texte
      sous le cadran contraste avec ce qui est derrière lui (WCAG ≥ 4,5 entre le texte et le
      fond médian de sa boîte)
  C26 finesse de la Terre réelle : à ≈ 1 km par point, énergie du contraste (logarithme de la
      luminance de la réflectance, fenêtre centrale de 256 km : une forêt sombre et un désert
      clair se comparent à contraste égal) aux longueurs d'onde de 2 à 20 km, rapportée à celle de Blue Marble
      NG à 500 m aux mêmes lieux (controles/fin-ref, référence indépendante) : aujourd'hui
      entre 0,6 et 3 (plaine de la Volga, Ontario, Hoggar, Alpes) ; à 300, 445 et 540 Ma, au
      moins 0,6 fois la médiane de la roche nue réelle (Tibesti, Arabie, Australie : le grain du
      passé est pris ailleurs, au Hoggar et au miombo), au plus 3 fois la médiane de tous les lieux
      réels (« du même ordre », Marc, 30/11)

  Revue d'usage sur téléphone du 07/12, montrée en échec sur 7188601 (controles/echec-usage-0712-avant.txt) :
  C27 pas d'éventail : sur le globe (caméra automatique), le grain des couleurs portées par la
      croûte qui est aujourd'hui au-delà de 60° de latitude, sous les glaces (couleurs tissées
      d'autres lieux, pas photographie du lieu), ne s'aligne pas sur les méridiens
      actuels (une fenêtre équirectangulaire posée près du pôle s'étirait en rayons) : alignement
      moyen (cohérence du tenseur de structure × cos 2Δθ avec la direction du méridien actuel,
      > 0 : traits le long des méridiens, 0 : grain sans direction) ≤ +0,05, à 540, 445, 300 et
      250 Ma ; la croûte aujourd'hui sous 45° est affichée pour mémoire (non bloquant : elle porte
      elle-même un biais de -0,02 à -0,11 selon l'époque, une première forme du contrôle qui s'y
      rapportait était donc mal posée)
  C28 vue rapprochée du passé sans grille : zoomé au doigt au plus près (≈ 1 km par point), les fonds marins ne se lisent pas en carreaux (grille de l'état à
      0,25°, relief source à ≈ 1°) : sur la mer à plus de 12 points des terres, part de l'énergie du
      gradient de couleur (L*a*b*, tenseur de structure) orientée à moins de 10° des axes nord-sud et
      est-ouest, au lieu de mer éclairé où le fond varie le plus (lieu_mer), comptée deux fois sur le moins chargé des deux axes (les carreaux ont des bords dans les
      deux directions, une côte est-ouest dans une seule) ≤ 0,27 (une image sans direction donne 0,22), à 66, 150, 250, 300, 445 et 540 Ma
      (≥ 5 000 points de mer). Premières formes écartées : sur toute l'image rapportée à la vue
      d'aujourd'hui, ou au centre de la caméra automatique (lieu qui dépendait de l'ordre des mesures)

  Revue d'usage du 07/12 (suite), montrée en échec sur 46ada17 (controles/echec-usage-0712b-avant.txt) :
  C29 mers peu profondes sans carreaux : en vue rapprochée (8, 4 et 2 km par point), au lieu éclairé le plus
      entouré de mers peu profondes (-250 à -1 m), la courbure de la couleur (|laplacien| de L*a*b*) sur les
      lignes de la grille de l'état (lieu où le relief est lu, déplacement fractal compris) n'excède pas 1,2
      fois celle du cœur des mailles (une interpolation bilinéaire plie la couleur sur ces lignes : carreaux
      pâles ; sans grille : 1 ; mer d'aujourd'hui, photographie : 1,02–1,06), à 66, 150, 250, 300, 445, 540 Ma
  C30 pas de fenêtre rouge répétée : dans les couleurs de sol que la page charge (sol-nu, sol-vert), part des
      blocs rouges de 3,5° (a* > 10, texturés) qui ont une copie presque identique (corrélation de la
      luminance ≥ 0,9, à tout décalage, quarts de tour et retournements compris) à moins de 3 000 km ≤ 5 %
      (Blue Marble de juin : 2 %)
  C31 pas de brume blanchâtre dans les verts : en vue rapprochée (8 et 2 km par point), sur la croûte qui
      porte aujourd'hui neige ou glace partielle en juin (Norvège, Alpes, Rocheuses, Alaska), à 66, 100 et
      200 Ma, au cœur des terres vertes (médiane locale a* < -3, à 2 points de leur lisière), part des points gris-blanc (réflectance
      L* > 35 et b* < 0,3 L*) ≤ 4 % (verts réels d'aujourd'hui, plaines et forêts tempérées et tropicales :
      0–3 %)

  Revue d'usage du 08/12 (1,6 Ga, 1 Ga, 750 Ma, 600 Ma, téléphone), montrée en échec sur 981839a
  (controles/echec-usage-0812-avant.txt) :
  C32 terres face au jour : à 1,6 Ga, « Nuna, le premier grand continent » était dans la nuit du
      solstice de juin, le globe montrait un océan vide et deux continents au limbe. Dans la vue
      par défaut, part des terres émergées du globe vues de jour (face visible, μ > 0,12) ≥ 80 %
      de la meilleure part que permettent la longitude libre du paléomagnétisme (rotation des terres
      autour de l'axe des pôles) et une vue à moins de 60° du point subsolaire, à 1600, 1400, 1200,
      1000, 900, 800, 700, 600 et 450 Ma
  C33 pas de plateaux blancs hors glaciation : à 600 et 750 Ma, des plaques entières de plateau
      (croûte de 75 km, 5 925 m par isostasie, au-dessus de la limite des neiges) s'affichaient en
      polygones blancs. Dans la vue par défaut, terres éclairées (μ > 0,06) blanches (critère de C22)
      ≤ 2 % à 1600, 1400, 1000, 900, 750 et 600 Ma (hors des glaciations sturtienne et marinoenne)

  Revue d'usage du 08/12 (suite, maître de secours), montrée en échec sur 0d3d6cb (essai 1,8 Ga,
  controles/echec-usage-0812b-avant.txt) :
  C34 pas de polygones : de 1,6 à 1 Ga, des océans profonds aux bords rectilignes (polygones de
      croûte du modèle de plaques) se lisaient en trapèzes sombres au milieu des continents. Part
      des bords de la croûte (contour -1 000 m, latitudes ±70°) qui appartiennent à un segment droit
      (à 15 km près sur au moins 500 km, tangente lue à 120 km près à 15° près) ≤ 2 fois celle
      d'aujourd'hui (même mesure sur la page à aujourd'hui), à 1600, 1400, 1200 et 1000 Ma ; 540 et
      250 Ma affichés pour mémoire (bords des plates-formes du PaleoDEM, lisses à grande échelle)

  Avant 1,8 Ga (passage 9, 14/12, maître de secours) : hypothèses publiées, montrées en échec sur 6c73418
  (controles/echec-s3b-1412b-avant.txt) :
  C17 (renforcé) : la mesure est prise à l'instant demandé (la page ne s'arrête pas à une borne plus jeune)
  C35 réunions hypothétiques sur le globe : les cratons de chaque réunion (repérés par leur position
      actuelle, à 250 km près de leur centre) sont dans un même bloc de croûte (> -1 500 m, d'un seul
      tenant) à un instant de sa fenêtre — Vaalbara (Kaapvaal, Pilbara) 3 600–2 800 Ma ; Ur (Kaapvaal,
      Pilbara, Dharwar, Singhbhum) 3 200–2 800 Ma ; Kenorland (Wyoming, Carélie, Atlantique Nord, Rae
      oriental ; le Supérieur et les Esclaves manquent au modèle de 1,8 Ga tel que rendu, voir ÉTAT)
      2 700–2 100 Ma — et pas avant (Vaalbara 3 900, Ur 3 500, Kenorland 2 900 Ma : un craton absent ou
      dans un autre bloc) ; Vaalbara et Kenorland défaits après (Kaapvaal et Pilbara à plus de 1 500 km
      à 2 200 Ma, Wyoming et Carélie à 1 900 Ma)
  C36 raccord de 1,8 Ga sans saut : de 1 812 à 1 788 Ma par pas de 0,5 Ma, surface émergée et surface de
      croûte (> -1 500 m) sans saut de plus de 1 % ; la croûte sous chaque point glisse de moins de 50 km
      par pas (médiane, 10 cm/an)
  C37 hypothèse signalée : sur la frise, la bande avant 1,8 Ga est hachurée et dite « hypothèse », à sa
      proportion ((T_PUB - 1800)/4540 à 1 % près) ; tous les 25 Ma avant 1,8 Ga, le texte (date et récit)
      dit « hypothèse »
  C15 (étendu) : aucune terre verte aussi à 3 500, 2 700 et 2 000 Ma ; C4 (étendu) : 1 795,5, 2 505 et 3 005 Ma

Usage : python3 app/public/labo/terre/controles.py   (code de sortie 0 si tout passe)
"""
import asyncio, base64, functools, http.server, json, math, socket, sys, threading, pathlib
import numpy as np
from PIL import Image

ICI = pathlib.Path(__file__).resolve().parent
RACINE = ICI.parent.parent            # app/public
URL_PAGE = "/labo/terre/index.html?test=1"
RES = []


def port_libre():
    for p in range(8830, 8840):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", p)); return p
            except OSError:
                pass
    raise SystemExit("aucun port libre entre 8830 et 8839")


def servir(port):
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(H, directory=str(RACINE))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def note(code, ok, detail):
    RES.append((code, bool(ok), detail))
    print(f"{'OK   ' if ok else 'ÉCHEC'} {code}  {detail}", flush=True)


def poids_aire(h, w):
    lat = 90 - (np.arange(h) + .5) * 180 / h
    return np.cos(np.radians(lat))[:, None] * np.ones((1, w))


def composantes(masque):
    """Étiquetage 8-connexe sur la sphère équirectangulaire (raccord en longitude)."""
    from scipy import ndimage
    h, w = masque.shape
    lab, n = ndimage.label(masque, structure=np.ones((3, 3)))
    # raccord du méridien 180° : union des étiquettes des colonnes 0 et w-1
    parent = list(range(n + 1))
    def f(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for j in range(h):
        for dj in (-1, 0, 1):
            jj = j + dj
            if 0 <= jj < h and lab[j, 0] and lab[jj, w - 1]:
                a, b = f(lab[j, 0]), f(lab[jj, w - 1])
                if a != b: parent[a] = b
    # pôles : une rangée polaire entière est d'un seul tenant
    for j in (0, h - 1):
        ids = [f(x) for x in np.unique(lab[j]) if x]
        for x in ids[1:]: parent[f(x)] = f(ids[0])
    racines = np.array([f(i) for i in range(n + 1)])
    return racines[lab], n


async def etat(pg, t):
    """Élévation (m) de la texture d'état à l'instant t, telle que le globe l'échantillonne."""
    r = await pg.evaluate("async t => { await terre.regler({t}); return terre.etatEquirect(); }", t)
    brut = np.frombuffer(base64.b64decode(r["rgba"]), np.uint8).reshape(r["h"], r["w"], 4)
    code = brut[..., 0].astype(np.float64) * 256 + brut[..., 1]
    elev = code / 65535.0 * (r["hmax"] - r["hmin"]) + r["hmin"]
    return elev[::-1] if r.get("basEnHaut") else elev


async def actuel(pg):
    """Position actuelle (lat, lon en degrés) du morceau de croûte de chaque pixel de l'état."""
    r = await pg.evaluate("terre.actuelEquirect()")
    brut = np.frombuffer(base64.b64decode(r["rgba"]), np.uint8).reshape(r["h"], r["w"], 4).astype(np.float64)
    lon = (brut[..., 0] * 256 + brut[..., 1]) / 65535 * 360 - 180
    lat = (brut[..., 2] * 256 + brut[..., 3]) / 65535 * 180 - 90
    a = np.stack([lat, lon], -1)
    return a[::-1] if r.get("basEnHaut") else a


def dist_km(act, lat, lon):
    la1, lo1 = np.radians(act[..., 0]), np.radians(act[..., 1]); la2, lo2 = np.radians(lat), np.radians(lon)
    c = np.sin(la1) * np.sin(la2) + np.cos(la1) * np.cos(la2) * np.cos(lo1 - lo2)
    return 6371 * np.arccos(np.clip(c, -1, 1))


async def part_verte(pg):
    """Part des terres éclairées (μ > 0,3) du globe rendu dont la couleur est verte (a* < -4)."""
    rgb = await ecran(pg); geo = await pg.evaluate("terre.disque()"); v = await pg.evaluate("terre.etat()")
    s0 = await pg.evaluate("terre.soleil()"); e = await etat(pg, v["t"])
    H, W = rgb.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
    x = (xx + .5 - geo["cx"]) / geo["r"]; y = -(yy + .5 - geo["cy"]) / geo["r"]; r2 = x * x + y * y
    z = np.sqrt(np.clip(1 - r2, 0, 1)); la, lo = np.radians(v["lat"]), np.radians(v["lon"])
    ee = np.array([-np.sin(lo), np.cos(lo), 0]); nn = np.array([-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)])
    cc = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    P = x[..., None] * ee + y[..., None] * nn + z[..., None] * cc
    sl, so = np.radians(s0["lat"]), np.radians(s0["lon"])
    S = np.array([np.cos(sl) * np.cos(so), np.cos(sl) * np.sin(so), np.sin(sl)])
    lat = np.degrees(np.arcsin(np.clip(P[..., 2], -1, 1))); lon = np.degrees(np.arctan2(P[..., 1], P[..., 0]))
    he, we = e.shape
    terre_ = e[np.clip(((90 - lat) / 180 * he).astype(int), 0, he - 1), np.clip(((lon + 180) / 360 * we).astype(int), 0, we - 1)] > 50
    sel = (r2 < 0.9) & terre_ & (P @ S > 0.3)
    if sel.sum() < 200: return float("nan")
    L = lab(rgb[sel])
    return float((L[:, 1] < -4).mean())


def segments_droits(e, seuil=-1000., r_dir=120., R=600., tol=15., dtheta=15., etendue=500., latmax=70.):
    """Part du contour e = seuil (bord de la croûte) qui appartient à un segment droit : contour à
    moins de `tol` km de la tangente, sur au moins `etendue` km d'un seul tenant (trous < 60 km),
    tangentes voisines à `dtheta` degrés près (tangente : axe principal du contour à `r_dir` km)."""
    from scipy.spatial import cKDTree
    from scipy import ndimage
    h, w = e.shape; m = e > seuil
    bord = m & ~ndimage.binary_erosion(m, structure=np.ones((3, 3)), border_value=1)
    j, i = np.where(bord)
    lat = 90 - (j + .5) * 180 / h; lon = -180 + (i + .5) * 360 / w
    ok = np.abs(lat) < latmax; la, lo = np.radians(lat[ok]), np.radians(lon[ok])
    P = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
    if len(P) < 50: return 0.0, 0
    arbre = cKDTree(P)
    E1 = np.stack([-np.sin(lo), np.cos(lo), np.zeros_like(lo)], -1); E2 = np.cross(P, E1)
    th = np.full(len(P), np.nan)
    for k, v in enumerate(arbre.query_ball_point(P, r_dir / 6371.)):
        if len(v) < 5: continue
        X = np.stack([P[v] @ E1[k], P[v] @ E2[k]], -1); X -= X.mean(0)
        _, vec = np.linalg.eigh(X.T @ X); th[k] = np.arctan2(vec[1, 1], vec[0, 1])
    droit = np.zeros(len(P), bool); vu = np.isfinite(th)
    for k, v in enumerate(arbre.query_ball_point(P, R / 6371.)):
        if not vu[k]: continue
        v = np.array(v); X = np.stack([P[v] @ E1[k], P[v] @ E2[k]], -1) * 6371.
        X -= np.array([P[k] @ E1[k], P[k] @ E2[k]]) * 6371.
        d = np.array([np.cos(th[k]), np.sin(th[k])])
        along = X @ d; perp = np.abs(X @ np.array([-d[1], d[0]]))
        dth = np.abs(((th[v] - th[k]) + np.pi / 2) % np.pi - np.pi / 2)
        sel = (perp < tol) & (np.nan_to_num(dth, nan=9.) < np.radians(dtheta))
        if sel.sum() < 5: continue
        a = np.sort(along[sel])
        for b in np.split(a, np.where(np.diff(a) > 60.)[0] + 1):
            if b[0] <= 0 <= b[-1] and b[-1] - b[0] >= etendue: droit[k] = True; break
    return float(droit[vu].mean()), int(vu.sum())


def dim_fractale(m):
    """Dimension de boîtes du trait de côte d'un masque terre/mer équirectangulaire (±70°)."""
    h, w = m.shape; j0, j1 = int(h * 20 / 180), int(h * 160 / 180)
    m = m[j0:j1]
    bord = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    bord[0] = bord[-1] = False
    tailles, N = [1, 2, 4, 8, 16, 32, 64], []
    for s in tailles:
        hh, ww = (bord.shape[0] // s) * s, (bord.shape[1] // s) * s
        b = bord[:hh, :ww].reshape(hh // s, s, ww // s, s).any((1, 3))
        N.append(max(int(b.sum()), 1))
    return float(-np.polyfit(np.log(tailles), np.log(N), 1)[0])


def energie_bande(img, l0, l1):
    """Énergie spectrale (moyenne du carré du module, fenêtre de Hann) entre les longueurs
    d'onde l0 et l1, en pixels."""
    h, w = img.shape; f = (img - img.mean()) * np.outer(np.hanning(h), np.hanning(w))
    P = np.abs(np.fft.fft2(f)) ** 2
    fy, fx = np.meshgrid(np.fft.fftfreq(h), np.fft.fftfreq(w), indexing="ij"); k = np.hypot(fx, fy)
    sel = (k >= 1 / l1) & (k <= 1 / l0)
    return float(P[sel].sum() / (h * w) ** 2)


async def masque_terres(pg, mu=0.3, avec_lat=False):
    geo = await pg.evaluate("terre.disque()"); v = await pg.evaluate("terre.etat()")
    s0 = await pg.evaluate("terre.soleil()"); e = await etat(pg, v["t"])
    b = await pg.locator("#globe").bounding_box(); H, W = int(round(b["height"])), int(round(b["width"]))
    yy, xx = np.mgrid[0:H, 0:W]
    x = (xx + .5 - geo["cx"]) / geo["r"]; y = -(yy + .5 - geo["cy"]) / geo["r"]; r2 = x * x + y * y
    z = np.sqrt(np.clip(1 - r2, 0, 1)); la, lo = np.radians(v["lat"]), np.radians(v["lon"])
    ee = np.array([-np.sin(lo), np.cos(lo), 0]); nn = np.array([-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)])
    cc = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    P = x[..., None] * ee + y[..., None] * nn + z[..., None] * cc
    sl, so = np.radians(s0["lat"]), np.radians(s0["lon"])
    S = np.array([np.cos(sl) * np.cos(so), np.cos(sl) * np.sin(so), np.sin(sl)])
    lat = np.degrees(np.arcsin(np.clip(P[..., 2], -1, 1))); lon = np.degrees(np.arctan2(P[..., 1], P[..., 0]))
    he, we = e.shape
    terre_ = e[np.clip(((90 - lat) / 180 * he).astype(int), 0, he - 1), np.clip(((lon + 180) / 360 * we).astype(int), 0, we - 1)] > 50
    m = (r2 < 0.6) & terre_ & (P @ S > mu)          # loin du limbe (voile d'atmosphère)
    return (m, lat, P @ S) if avec_lat else m


async def pixels_terres(pg, mu=0.3, avec_lat=False):
    rgb = await ecran(pg); m, lat, mus = await masque_terres(pg, mu, True)
    if m.shape != rgb.shape[:2] or m.sum() < 200: return (None, None) if avec_lat else None
    # réflectance estimée (couleur linéaire divisée par l'éclairement de Lambert de la page,
    # 1,1 μ + 0,015) : comparable à la Blue Marble, quel que soit l'angle du Soleil
    li = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    refl = np.clip(li[m] / (1.1 * mus[m][:, None] + 0.015), 0, 1)
    refl = np.where(refl <= 0.0031308, refl * 12.92, 1.055 * refl ** (1 / 2.4) - 0.055)
    return (refl, lat[m]) if avec_lat else refl



def km_entre(la1, lo1, la2, lo2):
    return float(dist_km(np.array([la1, lo1]), la2, lo2))


async def km_par_px(pg):
    return float(await pg.evaluate("6371 / terre.disque().r"))


async def zoom_doigt(pg, t, lieu):
    """Comme un utilisateur : instant t, globe tourné vers lieu (lat, lon) s'il est donné (sinon
    la caméra automatique), puis zoom à la molette jusqu'au plus près, au centre du globe."""
    await pg.evaluate("t => terre.regler({t, auto: true})", float(t))
    if lieu: await pg.evaluate("o => terre.regler(o)", {"lat": float(lieu[0]), "lon": float(lieu[1])})
    bb = await pg.locator("#globe").bounding_box(); geo = await pg.evaluate("terre.disque()")
    await pg.mouse.move(bb["x"] + geo["cx"], bb["y"] + geo["cy"])
    for _ in range(8):
        await pg.mouse.wheel(0, -500); await pg.wait_for_timeout(60)
    await pg.wait_for_timeout(400)
    await pg.evaluate("terre.regler({})")


async def dezoom(pg):
    bb = await pg.locator("#globe").bounding_box()
    await pg.mouse.move(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
    for _ in range(10):
        await pg.mouse.wheel(0, 600); await pg.wait_for_timeout(40)
    await pg.evaluate("terre.regler({auto: true})")


async def croute_centre(pg):
    """Position actuelle (lat, lon) du morceau de croûte au centre de l'écran (bilinéaire)."""
    v = await pg.evaluate("terre.etat()"); a = await actuel(pg); h, w = a.shape[:2]
    x = (v["lon"] + 180) / 360 * w - .5; y = (90 - v["lat"]) / 180 * h - .5
    i0, j0 = int(np.floor(x)), int(np.floor(y)); fx, fy = x - i0, y - j0
    s = np.zeros(3)
    for dj, di, wt in ((0, 0, (1 - fx) * (1 - fy)), (0, 1, fx * (1 - fy)), (1, 0, (1 - fx) * fy), (1, 1, fx * fy)):
        la, lo = np.radians(a[min(max(j0 + dj, 0), h - 1), (i0 + di) % w])
        s += wt * np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    s /= np.linalg.norm(s)
    return float(np.degrees(np.arcsin(s[2]))), float(np.degrees(np.arctan2(s[1], s[0])))


async def lieu_mer(pg, t):
    """C28 : un lieu de mer éclairé (μ > 0,5, |lat| < 60°) entouré de mer à 80 % sur ± 4°, où le fond
    varie le plus (écart type du relief sur ± 1°) : là où des carreaux se verraient. Déterministe."""
    from scipy import ndimage as ndi
    e = await etat(pg, float(t)); s0 = await pg.evaluate("terre.soleil()"); h, w = e.shape
    lat = 90 - (np.arange(h) + .5) * 180 / h; lon = -180 + (np.arange(w) + .5) * 360 / w
    LA, LO = np.radians(lat)[:, None], np.radians(lon)[None, :]
    sl, so = np.radians(s0["lat"]), np.radians(s0["lon"])
    mu = np.cos(LA) * np.cos(LO) * np.cos(sl) * np.cos(so) + np.cos(LA) * np.sin(LO) * np.cos(sl) * np.sin(so) + np.sin(LA) * np.sin(sl)
    mer = e < -50; k = int(round(h / 180 * 8)) + 1; k1 = int(round(h / 180 * 2)) + 1
    part = ndi.uniform_filter(mer * 1., k, mode="wrap")
    m1 = ndi.uniform_filter(e, k1, mode="wrap"); sd = np.sqrt(np.clip(ndi.uniform_filter(e * e, k1, mode="wrap") - m1 * m1, 0, None))
    ok = mer & (part >= .8) & (mu > .5) & (np.abs(lat)[:, None] < 60)
    if not ok.any(): return None
    j, i = np.unravel_index(np.argmax(np.where(ok, sd, -1)), e.shape)
    return float(lat[j]), float(lon[i])


async def mer_ecran(pg, marge=12):
    """Masque des points du globe rendu sur la mer (état < -50 m) à plus de marge points des terres."""
    from scipy import ndimage as ndi
    geo = await pg.evaluate("terre.disque()"); v = await pg.evaluate("terre.etat()"); e = await etat(pg, v["t"])
    b = await pg.locator("#globe").bounding_box(); H, W = int(round(b["height"])), int(round(b["width"]))
    yy, xx = np.mgrid[0:H, 0:W]
    x = (xx + .5 - geo["cx"]) / geo["r"]; y = -(yy + .5 - geo["cy"]) / geo["r"]; r2 = x * x + y * y
    z = np.sqrt(np.clip(1 - r2, 0, 1)); la, lo = np.radians(v["lat"]), np.radians(v["lon"])
    ee = np.array([-np.sin(lo), np.cos(lo), 0]); nn = np.array([-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)])
    cc = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    P = x[..., None] * ee + y[..., None] * nn + z[..., None] * cc
    lat = np.degrees(np.arcsin(np.clip(P[..., 2], -1, 1))); lon = np.degrees(np.arctan2(P[..., 1], P[..., 0]))
    he, we = e.shape
    zz = e[np.clip(((90 - lat) / 180 * he).astype(int), 0, he - 1), np.clip(((lon + 180) / 360 * we).astype(int), 0, we - 1)]
    return ndi.binary_erosion((zz < -50) & (r2 < 1), iterations=marge, border_value=1)


async def alignement_meridiens(pg):
    """C27 : alignement du grain de luminance du globe rendu sur les méridiens ACTUELS de la croûte,
    pour la croûte aujourd'hui au-delà de 60° et pour celle aujourd'hui sous 45° (référence)."""
    from scipy import ndimage as ndi
    rgb = await ecran(pg); geo = await pg.evaluate("terre.disque()"); v = await pg.evaluate("terre.etat()")
    s0 = await pg.evaluate("terre.soleil()"); e = await etat(pg, v["t"]); act = await actuel(pg)
    H, W = rgb.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
    x = (xx + .5 - geo["cx"]) / geo["r"]; y = -(yy + .5 - geo["cy"]) / geo["r"]; r2 = x * x + y * y
    z = np.sqrt(np.clip(1 - r2, 0, 1)); la, lo = np.radians(v["lat"]), np.radians(v["lon"])
    ee = np.array([-np.sin(lo), np.cos(lo), 0]); nn = np.array([-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)])
    cc = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    P = x[..., None] * ee + y[..., None] * nn + z[..., None] * cc
    sl, so = np.radians(s0["lat"]), np.radians(s0["lon"])
    S = np.array([np.cos(sl) * np.cos(so), np.cos(sl) * np.sin(so), np.sin(sl)])
    lat = np.degrees(np.arcsin(np.clip(P[..., 2], -1, 1))); lon = np.degrees(np.arctan2(P[..., 1], P[..., 0]))
    he, we = e.shape
    jj = np.clip(((90 - lat) / 180 * he).astype(int), 0, he - 1); ii = np.clip(((lon + 180) / 360 * we).astype(int), 0, we - 1)
    m = ndi.binary_erosion((r2 < 0.75) & (e[jj, ii] > 50) & (P @ S > 0.2), iterations=4)    # loin des côtes et du limbe
    A = act[..., 0][jj, ii]
    L = np.log(lum(np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)) + 0.004)
    L = ndi.gaussian_filter(L, 0.7); gx, gy = ndi.sobel(L, 1), ndi.sobel(L, 0)
    Jxx, Jyy, Jxy = (ndi.gaussian_filter(a, 3.0) for a in (gx * gx, gy * gy, gx * gy))
    coh = ((Jxx - Jyy) ** 2 + 4 * Jxy ** 2) / np.maximum((Jxx + Jyy) ** 2, 1e-12)
    As = ndi.gaussian_filter(np.where(m, A, 0.), 4) / np.maximum(ndi.gaussian_filter(m * 1., 4), 1e-6)
    thA = np.arctan2(ndi.sobel(As, 0), ndi.sobel(As, 1)); thJ = 0.5 * np.arctan2(2 * Jxy, Jxx - Jyy)
    al = -coh * np.cos(2 * (thJ - thA))       # > 0 : traits le long des méridiens actuels
    # croûte polaire dont la couleur portée n'est pas une photographie du lieu : aujourd'hui sous
    # la glace (Blue Marble de juin : L* > 72 et chroma < 14, ou au-delà de 60° S), comme dans prepa/sols.py
    bm = np.asarray(Image.open(ICI / "controles" / "blue-marble-juin-2004.png").convert("RGB")) / 255; hb, wb = bm.shape[:2]
    Lb = lab(bm[np.clip(((90 - A) / 180 * hb).astype(int), 0, hb - 1), np.clip(((act[..., 1][jj, ii] + 180) / 360 * wb).astype(int), 0, wb - 1)])
    glace = ((Lb[..., 0] > 72) & (np.hypot(Lb[..., 1], Lb[..., 2]) < 14)) | (A < -60)
    pol, bas = m & (np.abs(A) > 60) & glace, m & (np.abs(A) < 45)
    f = lambda k: (float(np.mean(al[k])), int(k.sum())) if k.sum() > 150 else (None, int(k.sum()))
    return f(pol), f(bas)


def part_axes(rgb, masque):
    """C28 : part de l'énergie du gradient de couleur (L*a*b*) orientée à moins de 10° des axes de l'écran."""
    from scipy import ndimage as ndi
    L = lab(rgb); Jxx = Jyy = Jxy = 0
    for k in range(3):
        c = ndi.gaussian_filter(L[..., k], 1.0); gx, gy = ndi.sobel(c, 1), ndi.sobel(c, 0)
        Jxx = Jxx + gx * gx; Jyy = Jyy + gy * gy; Jxy = Jxy + gx * gy
    th = 0.5 * np.arctan2(2 * Jxy, Jxx - Jyy); e = Jxx + Jyy
    # deux axes pris séparément : des carreaux ont des bords dans les deux directions ; une côte, un
    # talus continental réellement orientés est-ouest n'en ont qu'une -> 2 × la plus faible des deux
    m = masque & (e > 0); thd = np.degrees(th[m]) % 180; em = e[m]
    pres = lambda a: em[np.abs(((thd - a + 90) % 180) - 90) < 10].sum()
    return float(2 * min(pres(0), pres(90)) / em.sum())


def srgb(x):
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - 0.055)


# ---- C29 : le bruit de valeur et le champ fractal du shader, refaits à l'identique (float32), pour
# savoir en quel lieu chaque point de l'écran lit le relief (C28 : lieu déplacé d'un champ fractal)
_f32 = np.float32


def _hash3(p):
    p = (p * _f32(.1031)); p = (p - np.floor(p)).astype(_f32)
    p = (p + (p * (p[..., ::-1] + _f32(31.32))).sum(-1, keepdims=True)).astype(_f32)
    x = (p[..., 0] + p[..., 1]) * p[..., 2]
    return (x - np.floor(x)).astype(_f32)


def _bruit(x):
    i = np.floor(x).astype(_f32); f = (x - i).astype(_f32); f = f * f * (3 - 2 * f)
    h = lambda a, b, c: _hash3(i + np.array([a, b, c], _f32))
    L = lambda a, b, t: a + (b - a) * t
    fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]
    n = L(L(L(h(0, 0, 0), h(1, 0, 0), fx), L(h(0, 1, 0), h(1, 1, 0), fx), fy),
          L(L(h(0, 0, 1), h(1, 0, 1), fx), L(h(0, 1, 1), h(1, 1, 1), fx), fy), fz)
    return n * 2 - 1


def _fbm(p):
    a, s, p = .5, 0., p.astype(_f32)
    for _ in range(6):
        s = s + a * _bruit(p); p = (p * _f32(2.03) + _f32(1.7)).astype(_f32); a *= .616
    return s


async def lieu_relief(pg):
    """Pour chaque point de l'écran : (lat, lon) du relief lu par le globe (lieu vrai + déplacement
    fractal de la vue rapprochée du passé, comme le shader), r² au centre du disque, instant."""
    geo = await pg.evaluate("terre.disque()"); v = await pg.evaluate("terre.etat()")
    b = await pg.locator("#globe").bounding_box(); H, W = int(round(b["height"])), int(round(b["width"]))
    yy, xx = np.mgrid[0:H, 0:W]
    x = (xx + .5 - geo["cx"]) / geo["r"]; y = -(yy + .5 - geo["cy"]) / geo["r"]; r2 = x * x + y * y
    z = np.sqrt(np.clip(1 - r2, 0, 1)); la, lo = np.radians(v["lat"]), np.radians(v["lon"])
    ee = np.array([-np.sin(lo), np.cos(lo), 0]); nn = np.array([-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)])
    cc = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    P = x[..., None] * ee + y[..., None] * nn + z[..., None] * cc
    lat = np.degrees(np.arcsin(np.clip(P[..., 2], -1, 1))); lon = np.degrees(np.arctan2(P[..., 1], P[..., 0]))
    zoom = geo["r"] / min(W * .37, H * .36)
    kW = min(max((zoom - 3) / 10, 0), 1) * (1 - math.exp(-v["t"] / 10))
    if kW > 0:
        Pw = (P * (6371 / 150)).astype(_f32)
        dla = _fbm(Pw + _f32(11.3)) * .30 * kW
        lon = lon + _fbm(Pw + _f32(27.9)) * .30 * kW / np.maximum(np.cos(np.radians(lat)), .05)
        lat = lat + dla
    return lat, lon, r2, v["t"]


async def lieu_peu_profond(pg, t):
    """C29 : le lieu éclairé (μ > 0,5, |lat| < 60°) le plus entouré de mers peu profondes (-250 à -1 m,
    part sur ± 4°). Déterministe."""
    from scipy import ndimage as ndi
    e = await etat(pg, float(t)); s0 = await pg.evaluate("terre.soleil()"); h, w = e.shape
    lat = 90 - (np.arange(h) + .5) * 180 / h; lon = -180 + (np.arange(w) + .5) * 360 / w
    LA, LO = np.radians(lat)[:, None], np.radians(lon)[None, :]; sl, so = np.radians(s0["lat"]), np.radians(s0["lon"])
    mu = np.cos(LA) * np.cos(LO) * np.cos(sl) * np.cos(so) + np.cos(LA) * np.sin(LO) * np.cos(sl) * np.sin(so) + np.sin(LA) * np.sin(sl)
    peu = (e < -1) & (e > -250); k = int(round(h / 180 * 4)) * 2 + 1
    part = ndi.uniform_filter(peu * 1., k, mode="wrap")
    s = np.where((mu > .5) & (np.abs(lat)[:, None] < 60) & peu, part, -1)
    j, i = np.unravel_index(np.argmax(s), s.shape)
    return float(lat[j]), float(lon[i])


async def plis_grille(pg, rgb, boite=None):
    """C29 : courbure de la couleur (|laplacien| de L*a*b*, σ 0,8 point) sur les lignes de la grille de
    l'état (à moins de 0,1 maille, au lieu où le relief est lu), rapportée à celle du cœur des mailles
    (à moins de 0,25 maille du centre), sur la mer peu profonde (-250 à -1 m) à plus de 4 points des
    terres. Une interpolation bilinéaire plie la couleur sur ces lignes (carreaux) ; sans grille : 1."""
    from scipy import ndimage as ndi
    lat, lon, r2, t = await lieu_relief(pg)
    e = await etat(pg, t); he, we = e.shape
    X = (lon + 180) / 360 * we - .5; Y = (90 - lat) / 180 * he - .5
    # relief bilinéaire au lieu lu, comme le globe : le masque suit la côte rendue
    ee = np.concatenate([e, e[:, :1]], 1)
    zz = ndi.map_coordinates(ee, [np.clip(Y, 0, he - 1), np.mod(X, we)], order=1)
    mer = ndi.binary_erosion((zz < -1) & (r2 < .95), iterations=4, border_value=1) & (zz > -250)
    if boite: mer[max(int(boite[1]) - 4, 0):int(boite[3]) + 4, max(int(boite[0]) - 4, 0):int(boite[2]) + 4] = False   # compteur
    L = lab(rgb); c = 0
    for k in range(3): c = c + np.abs(ndi.gaussian_laplace(L[..., k], 0.8))
    fx, fy = np.abs(X - np.floor(X) - .5), np.abs(Y - np.floor(Y) - .5)
    ligne = mer & ((fx > .4) | (fy > .4)); coeur = mer & (fx < .25) & (fy < .25)
    if coeur.sum() < 300: return None, int(mer.sum())
    return float(c[ligne].mean() / max(c[coeur].mean(), 1e-9)), int(mer.sum())


def fenetres_repetees(img, rayon_deg=27.0, B=14, pas=7, seuil=.9):
    """C30 : blocs rouges (B × B texels, a* moyen > 10, texturés) d'une couleur de sol équirectangulaire
    qui ont une copie presque identique (corrélation normalisée de la luminance ≥ seuil, à tout
    décalage, rotations d'un quart de tour et retournements compris) à moins de rayon_deg (≈ 3 000 km)."""
    from scipy.signal import fftconvolve
    Lb = lab(img); Y, A = Lb[..., 0], Lb[..., 1]; H, W = Y.shape; ppd = H / 180
    blocs = [(j, i) for j in range(int(20 * ppd), H - int(20 * ppd) - B, pas) for i in range(0, W - B, pas)
             if A[j:j + B, i:i + B].mean() > 10 and Y[j:j + B, i:i + B].std() > 2]
    doubles = 0
    for j, i in blocs:
        lat = 90 - (j + B / 2) / ppd; rj = int(rayon_deg * ppd); ri = min(int(rayon_deg * ppd / max(math.cos(math.radians(lat)), .2)), W // 2 - B)
        j0, j1 = max(j - rj, 0), min(j + B + rj, H)
        cols = np.arange(i - ri, i + B + ri) % W; R = Y[j0:j1][:, cols]
        ones = np.ones((B, B)); s1 = fftconvolve(R, ones, mode="valid"); s2 = fftconvolve(R * R, ones, mode="valid")
        var = np.maximum(s2 - s1 * s1 / B / B, 1e-9)
        oj, oi = np.mgrid[0:var.shape[0], 0:var.shape[1]]; soi = (np.abs(oj + j0 - j) < B) & (np.abs(oi - ri) < B)
        best = -1.
        tpl0 = Y[j:j + B, i:i + B]
        for k in range(8):
            tpl = np.rot90(tpl0, k % 4); tpl = tpl[:, ::-1] if k >= 4 else tpl
            tc = tpl - tpl.mean(); tc /= max(np.linalg.norm(tc), 1e-9)
            M = fftconvolve(R, tc[::-1, ::-1], mode="valid") / np.sqrt(var); M[soi] = -1
            best = max(best, float(M.max()))
        doubles += best >= seuil
    return doubles, len(blocs)


async def refl_lab(pg, mu_min=0.2):
    """L*a*b* de la réflectance estimée de chaque point du globe rendu, et masque des terres éclairées."""
    rgb = await ecran(pg); m, lat, mus = await masque_terres(pg, mu_min, True)
    li = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    refl = np.clip(li / (1.1 * np.clip(mus, .05, 1)[..., None] + 0.015), 0, 1)
    return lab(srgb(refl)), m


def part_brume(L, m):
    """C31 : parmi les terres vertes (médiane locale de a*, 9 × 9 points, < -3, à 2 points de leur lisière), part des points
    gris-blanc (réflectance L* > 35 et b* < 0,3 L* : un vert voilé de blanc, neige ou nuage mêlés)."""
    from scipy import ndimage as ndi
    vert = ndi.binary_erosion(m & (ndi.median_filter(L[..., 1], 9) < -3), iterations=2)   # au cœur des verts, pas à leur lisière
    g = (L[..., 0] > 35) & (L[..., 2] < 0.3 * L[..., 0])
    return (float(g[vert].mean()) if vert.sum() >= 2000 else None), int(vert.sum())


async def lieu_de_croute(pg, t, la0, lo0):
    """Lieu (lat, lon) à l'instant t du morceau de croûte émergé qui est aujourd'hui en (la0, lo0)."""
    await pg.evaluate("t => terre.regler({t})", float(t))
    a = await actuel(pg); e = await etat(pg, float(t)); h, w = e.shape
    d = dist_km(a, la0, lo0); d[e < 0] = 1e9
    j, i = np.unravel_index(np.argmin(d), d.shape)
    return 90 - (j + .5) * 180 / h, -180 + (i + .5) * 360 / w, float(d[j, i])


async def energie_fine(pg, demi=128):
    """Énergie 2–20 km de ln(luminance linéaire de la réflectance) dans la fenêtre centrale de 2·demi
    points du globe, vu à ≈ 1 km par point. Réflectance = couleur linéaire / (1,1 μ + 0,015)."""
    rgb = await ecran(pg); geo = await pg.evaluate("terre.disque()"); v = await pg.evaluate("terre.etat()")
    s0 = await pg.evaluate("terre.soleil()")
    cx, cy = int(geo["cx"]), int(geo["cy"]); win = rgb[cy - demi:cy + demi, cx - demi:cx + demi]
    yy, xx = np.mgrid[cy - demi:cy + demi, cx - demi:cx + demi]
    x = (xx + .5 - geo["cx"]) / geo["r"]; y = -(yy + .5 - geo["cy"]) / geo["r"]
    z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1)); la, lo = np.radians(v["lat"]), np.radians(v["lon"])
    ee = np.array([-np.sin(lo), np.cos(lo), 0]); nn = np.array([-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)])
    cc = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    P = x[..., None] * ee + y[..., None] * nn + z[..., None] * cc
    sl, so = np.radians(s0["lat"]), np.radians(s0["lon"])
    mu = P @ np.array([np.cos(sl) * np.cos(so), np.cos(sl) * np.sin(so), np.sin(sl)])
    li = np.where(win <= 0.04045, win / 12.92, ((win + 0.055) / 1.055) ** 2.4)
    refl = np.clip(li / (1.1 * np.clip(mu, 0.05, 1)[..., None] + 0.015), 0, 1)
    return energie_bande(np.log(lum(refl) + 0.004), 2.0, 20.0), float(mu.mean())


def energie_ref(f, info, L, demi=128):
    """Même mesure sur Blue Marble NG à 15″ (≈ 463 m), moyenné sur des points de 1 km, autour
    du lieu L (est vers la droite, nord vers le haut, comme la vue de la page)."""
    from scipy import ndimage as ndi
    im = np.asarray(Image.open(f).convert("RGB")).astype(np.float64) / 255
    Y = lum(np.where(im <= 0.04045, im / 12.92, ((im + 0.055) / 1.055) ** 2.4)); n = info["pxParDegre"]
    km_px = 111.195 / n                                   # en latitude
    Y = ndi.uniform_filter(Y, size=max(1, int(round(1.0 / km_px))))
    k = np.arange(-demi, demi) + .5
    lat = L["lat"] - k[:, None] / 111.195 * np.ones((1, 2 * demi))
    lon = L["lon"] + k[None, :] / (111.195 * np.cos(np.radians(L["lat"]))) * np.ones((2 * demi, 1))
    r = (L["lat"] + info["demiLat"] - lat) * n - .5; c = (lon - (L["lon"] - L["demiLon"])) * n - .5
    return energie_bande(np.log(ndi.map_coordinates(Y, [r, c], order=1) + 0.004), 2.0, 20.0)

cielab = lambda x: lab(x)


def terres_au_jour(e, v, s0, pas=4):
    """C32 : part des terres émergées du globe (aire) que la caméra montre éclairées (face visible
    z > 0,05, Soleil μ > 0,12), et la meilleure part possible quand on choisit librement la
    longitude des terres (rotation autour de l'axe des pôles : le paléomagnétisme ne donne pas la
    longitude) et une vue à moins de 60° du point subsolaire (celles que la page s'autorise)."""
    h, w = e.shape
    la = np.radians(90 - (np.arange(0, h, pas) + .5) * 180 / h); lo = np.radians(-180 + (np.arange(0, w, pas) + .5) * 360 / w)
    LA, LO = np.meshgrid(la, lo, indexing="ij")
    m = e[::pas, ::pas] > 0; W = np.cos(LA)[m]
    P = np.stack([np.cos(LA) * np.cos(LO), np.cos(LA) * np.sin(LO), np.sin(LA)], -1)[m]
    if W.sum() <= 0: return False, 0.0, 0.0
    u = lambda a, b: np.array([np.cos(np.radians(a)) * np.cos(np.radians(b)), np.cos(np.radians(a)) * np.sin(np.radians(b)), np.sin(np.radians(a))])
    S = u(s0["lat"], s0["lon"]); c = u(v["lat"], v["lon"])
    f_cam = float(W[(P @ c > 0.05) & (P @ S > 0.12)].sum() / W.sum())
    best = 0.0
    for ls in np.arange(0, 360, 10.0):                     # longitude libre : on tourne le Soleil
        Sx = u(s0["lat"], ls); jour = P @ Sx > 0.12
        for cl in np.arange(-60, 85, 8.0):
            for cg in np.arange(ls - 60, ls + 61, 10.0):
                cc = u(cl, cg)
                if cc @ Sx < 0.5: continue
                best = max(best, float(W[jour & (P @ cc > 0.05)].sum() / W.sum()))
    return f_cam >= 0.8 * best, f_cam, best


async def ecran(pg):
    b = await pg.locator("#globe").screenshot()
    import io
    return np.asarray(Image.open(io.BytesIO(b)).convert("RGB")).astype(np.float64) / 255


def lum(img):
    return img @ np.array([0.2126, 0.7152, 0.0722])


def lab(rgb):
    """sRGB (0–1) -> CIELAB D65."""
    c = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def ciel_bm(rgb, geo, sol, bm, ne):
    """Compare, pixel à pixel sur le globe rendu, aux mêmes lieux, la couleur médiane des terres
    et des mers à celle de Blue Marble (zone μ > 0,85, soit < 32° du point subsolaire)."""
    H, W = rgb.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    x = (xx + .5 - geo["cx"]) / geo["r"]; y = -(yy + .5 - geo["cy"]) / geo["r"]
    r2 = x * x + y * y; d = r2 < 0.97
    z = np.sqrt(np.clip(1 - r2, 0, 1))
    la, lo = np.radians(sol["lat"]), np.radians(sol["lon"])
    e = np.array([-np.sin(lo), np.cos(lo), 0]); n = np.array([-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)])
    c = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    P = x[..., None] * e + y[..., None] * n + z[..., None] * c
    mu = P @ c
    sel = d & (mu > 0.85)
    lat = np.degrees(np.arcsin(np.clip(P[..., 2], -1, 1)))[sel]; lon = np.degrees(np.arctan2(P[..., 1], P[..., 0]))[sel]
    def prend(img):
        h, w = img.shape[:2]
        j = np.clip(((90 - lat) / 180 * h).astype(int), 0, h - 1); i = np.clip(((lon + 180) / 360 * w).astype(int), 0, w - 1)
        return img[j, i]
    terre = prend(ne)
    Lr, Lb = lab(rgb[sel]), lab(prend(bm))
    res, ok = [], True
    for nom, m in (("terres", terre), ("mers", ~terre)):
        if m.sum() < 200: ok = False; res.append(f"{nom} : trop peu de pixels"); continue
        a, b = np.median(Lr[m], 0), np.median(Lb[m], 0)
        dE = float(np.linalg.norm(a - b)); ok &= dE <= 10
        res.append(f"{nom} ΔE {dE:.1f} (rendu L*a*b* {np.round(a, 1).tolist()}, Blue Marble {np.round(b, 1).tolist()})")
    Lt, Lm = np.median(Lr[terre][:, 0]), np.median(Lr[~terre][:, 0])
    ok &= Lm < Lt; res.append(f"L* mers {Lm:.1f} < terres {Lt:.1f}")
    return ok, " ; ".join(res)


async def main():
    from playwright.async_api import async_playwright
    port = port_libre(); srv = servir(port)
    base = f"http://127.0.0.1:{port}"
    erreurs = []
    async with async_playwright() as p:
        nav = await p.chromium.launch(executable_path="/usr/bin/google-chrome",
                                    args=["--no-sandbox", "--ignore-gpu-blocklist"])
        ctx = await nav.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1,
                                  has_touch=True)
        pg = await ctx.new_page()
        pg.on("pageerror", lambda e: erreurs.append(f"pageerror: {e}"))
        pg.on("console", lambda m: erreurs.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
        rep = await pg.goto(base + URL_PAGE)
        try:
            if rep is None or rep.status != 200:
                raise RuntimeError(f"page absente (HTTP {rep.status if rep else '—'})")
            await pg.wait_for_function("window.terre && window.terre.pret === true", timeout=120000)
        except Exception as e:
            note("C1", False, f"page non chargée : {e}".splitlines()[0])
            for c in ("C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "C11", "C12", "C13", "C14", "C15", "C16", "C17",
                      "C18", "C19", "C20", "C21", "C22", "C23", "C24", "C25", "C26", "C27", "C28", "C29", "C30", "C31", "C32", "C33", "C34", "C35", "C36", "C37"):
                note(c, False, "page non chargée")
            await nav.close(); srv.shutdown(); return 1

        SEUL = sys.argv[sys.argv.index("--seulement") + 1].split(",") if "--seulement" in sys.argv else None
        veut = lambda c: SEUL is None or c in SEUL
        TPUB = float((await pg.evaluate("terre.plage ? terre.plage() : [1000, 0]"))[0])
        if "--visee" in sys.argv: TPUB = float(sys.argv[sys.argv.index("--visee") + 1])
        print(f"plage publiée : {TPUB:g} Ma -> aujourd'hui", flush=True)
        dans = lambda t: t <= TPUB + 1e-9

        # ---- C2 aujourd'hui
        if veut("C2"):
            e0 = await etat(pg, 0.0)
            ref = np.asarray(Image.open(ICI / "controles" / "terres-actuelles-ne50m.png")) > 127
            h, w = e0.shape
            if ref.shape != (h, w):
                ref = np.asarray(Image.open(ICI / "controles" / "terres-actuelles-ne50m.png")
                                 .resize((w, h), Image.BOX)) > 127
            W = poids_aire(h, w)
            acc = (W * ((e0 > 0) == ref)).sum() / W.sum()
            note("C2", acc >= 0.95, f"accord terres/mers aujourd'hui = {acc*100:.2f} % (seuil 95 %)")

        # ---- C3 Pangée
        if veut("C3"):
            pires = []
            for t in (320, 300, 280, 260, 240, 220, 200):
                e = await etat(pg, float(t))
                m = e > 0
                lab, n = composantes(m)
                ww = poids_aire(*m.shape)
                aires = np.bincount(lab[m].ravel(), weights=ww[m].ravel())
                part = aires.max() / aires.sum() if aires.sum() > 0 else 0
                mc_ = e > -200
                labc, _ = composantes(mc_)
                ac = np.bincount(labc[mc_].ravel(), weights=ww[mc_].ravel())
                pires.append((t, part, ac.max() / ac.sum() if ac.sum() > 0 else 0))
            mini = min(q for _, _, q in pires)
            note("C3", mini >= 0.80, "bloc continental (> -200 m) d'un seul tenant : " +
                 ", ".join(f"{t} Ma {q*100:.0f} %" for t, _, q in pires) + " (seuil 80 %) ; indicateur, "
                 "terres émergées : " + ", ".join(f"{t} Ma {p*100:.0f} %" for t, p, _ in pires))

        # ---- C4 pas de fantôme (sur l'écran, globe tel que vu), rejoué 5 fois
        if veut("C4"):
            await pg.evaluate("terre.regler({lon: 10, lat: 15})")
            pires4 = []
            # disque géométrique du globe (30/11) : le masque de luminance d'avant comptait aussi
            # le texte du compteur (« le temps remonte », vitesse en clair), qui change d'une
            # image à l'autre quand le curseur saute, et n'est pas le globe
            geo4 = await pg.evaluate("terre.disque()")
            for passe in range(5):
                pire = (0, None)
                for t in [x for x in (2.5, 52.5, 252.5, 302.5, 537.5, 541.0, 545.0, 552.0, 575.0, 755.0, 995.0,
                                      1205.0, 1505.0, 1795.5, 2505.0, 3005.0, TPUB - 0.5) if dans(x + 0.5)]:
                    ims = []
                    for tt in (t - 0.5, t, t + 0.5):
                        await pg.evaluate("t => terre.regler({t})", tt)
                        ims.append(lum(await ecran(pg)))
                    a_, m_, c_ = ims
                    yy4, xx4 = np.mgrid[0:a_.shape[0], 0:a_.shape[1]]
                    disque = ((xx4 + .5 - geo4["cx"]) ** 2 + (yy4 + .5 - geo4["cy"]) ** 2) < geo4["r"] ** 2
                    sombre = (m_ < np.minimum(a_, c_) - 0.05) & disque
                    frac = sombre.sum() / max(disque.sum(), 1)
                    if frac >= pire[0]: pire = (frac, t)
                pires4.append(pire)
            pp4 = max(pires4, key=lambda x: x[0])
            note("C4", all(p[0] < 0.002 for p in pires4), "pixels plus sombres que leurs deux voisins, 5 passes : " +
                 ", ".join(f"{p[0]*100:.3f} %" for p in pires4) + f" (pire à {pp4[1]} Ma ; seuil 0,2 %)")

        # ---- C5 pas de saut
        if veut("C5"):
            r = await pg.evaluate("""async T => {
                const out = [];
                for (let [a, b] of [[0, 12], [245, 257], [528, 562], [985, 1000], [T - 12, T]]) {
                  b = Math.min(b, T); if (a >= b) continue;
                  const s = [];
                  for (let t = a; t <= b + 1e-9; t += 0.5) { await terre.regler({t}); s.push([t, terre.aireTerres()]); }
                  out.push(s); }
                return out; }""", TPUB)
            sauts = [(s[i][0], abs(s[i][1] - s[i-1][1]) / max(s[i][1], s[i-1][1], 1e-9))
                     for s in r for i in range(1, len(s))]
            smax = max(sauts, key=lambda x: x[1])
            note("C5", smax[1] < 0.01, f"plus grand saut de surface émergée : {smax[1]*100:.2f} % "
                 f"(vers {smax[0]} Ma ; seuil 1 %)")

        # ---- C6 frise
        if veut("C6"):
            fr = await pg.evaluate("""async T => {
                const box = s => { const e = document.querySelector(s); if (!e) return null;
                                   const r = e.getBoundingClientRect(); return [r.left, r.width]; };
                const res = {frise: box('#frise'), publie: box('#frise .publie'),
                             avant: [...document.querySelectorAll('#frise .hypothese, #frise .avenir')].map(e => {
                                const r = e.getBoundingClientRect();
                                return [r.left, r.width, e.textContent, getComputedStyle(e).backgroundImage]; }),
                             pangee: box('#frise .pangee'),
                             glissiere: (() => { const e = document.querySelector('#temps');
                                         return e ? [Number(e.min), Number(e.max)] : null; })(),
                             curseurs: [], bornes: terre.bornesPangee ? terre.bornesPangee() : null};
                await terre.regler({t: 4540}); res.auDela = terre.etat().t;
                for (const t of [0, 250, 540, 1000].filter(t => t <= T)) { await terre.regler({t});
                  const c = document.querySelector('#frise .curseur'); const r = c ? c.getBoundingClientRect() : null;
                  res.curseurs.push([t, r ? r.left + r.width / 2 : null]); }
                return res; }""", TPUB)
            ok6, det = True, []
            if not fr["frise"] or not fr["publie"] or not fr["avant"]:
                ok6 = False; det.append("frise incomplète")
            else:
                L0, LW = fr["frise"]
                rp = fr["publie"][1] / LW; ok = abs(rp - TPUB / 4540) <= 0.01 * (TPUB / 4540)
                ok6 &= ok; det.append(f"{TPUB:g} Ma→0 = {rp*100:.2f} % (attendu {TPUB/4540*100:.2f} %)")
                rh = sum(a[1] for a in fr["avant"]) / LW; att = (4540 - TPUB) / 4540
                ok = abs(rh - att) <= 0.01 * att and all(
                    ("hypoth" in a[2].lower() or "à venir" in a[2].lower()) and "gradient" in a[3] for a in fr["avant"])
                ok6 &= ok; det.append(f"avant {TPUB:g} Ma hachuré = {rh*100:.2f} % (attendu {att*100:.2f} %), "
                                      "« " + " / ".join(a[2].strip() for a in fr["avant"]) + " »")
                ok = abs(fr["auDela"] - TPUB) < 1e-6 and fr["glissiere"] is not None and fr["glissiere"][1] - fr["glissiere"][0] == TPUB
                ok6 &= ok; det.append(f"borne : t demandé 4540 -> {fr['auDela']:g} Ma, glissière {fr['glissiere']}")
                if fr["pangee"] and fr["bornes"]:
                    a_, b_ = fr["bornes"]; att = (a_ - b_) / 4540
                    rg = fr["pangee"][1] / LW; ok = abs(rg - att) <= 0.01 * att
                    ok6 &= ok; det.append(f"Pangée+hercynien = {rg*100:.2f} % (attendu {att*100:.2f} %)")
                else:
                    ok6 = False; det.append("bande Pangée absente")
                for t, x in fr["curseurs"]:
                    if x is None: ok6 = False; det.append("curseur absent"); break
                    att = L0 + LW * (4540 - t) / 4540
                    if abs(x - att) > 0.01 * LW: ok6 = False; det.append(f"curseur à {t} Ma décalé de {x-att:.1f} px")
            note("C6", ok6, " ; ".join(det))

        # ---- C7 Soleil de juin, fixe
        if veut("C7"):
            sols = []
            for t in (0, 250, 700):
                s = await pg.evaluate("async t => { await terre.regler({t}); return terre.soleil(); }", t)
                sols.append(s["lat"])
            ok_lat = all(abs(x - 23.44) < 0.05 for x in sols)
            s = await pg.evaluate("terre.soleil()")
            await pg.evaluate("o => terre.regler(o)", {"t": 0, "lat": 0, "lon": s["lon"] + 90})
            im = lum(await ecran(pg)); geo = await pg.evaluate("terre.disque()")
            cx, cy, R = geo["cx"], geo["cy"], geo["r"]
            def zone(dy):
                y0 = int(cy + dy * R); return im[max(y0 - 3, 0):y0 + 3, int(cx - 0.25 * R):int(cx + 0.25 * R)].mean()
            nord, sud = zone(-0.9), zone(0.9)
            note("C7", ok_lat and nord > 3 * sud + 0.02,
                 f"lat. subsolaire {sols} ; calotte nord {nord:.3f}, sud {sud:.3f} au terminateur")

        # ---- C8 liseré d'atmosphère côté jour
        if veut("C8"):
            await pg.evaluate("o => terre.regler(o)", {"t": 0, "lat": s["lat"], "lon": s["lon"] + 40})
            rgb = await ecran(pg); geo = await pg.evaluate("terre.disque()")
            cx, cy, R = geo["cx"], geo["cy"], geo["r"]
            yy, xx = np.mgrid[0:rgb.shape[0], 0:rgb.shape[1]]
            rr = np.hypot(xx - cx, yy - cy)
            anneau = (rr > R * 1.003) & (rr < R * 1.02) & (xx < cx)        # côté jour (soleil à l'ouest de la vue)
            loin = (rr > R * 1.08) & (rr < R * 1.12)
            bleu = rgb[anneau].mean(0); fond = rgb[loin].mean(0)
            ok8 = bleu[2] > bleu[0] + 0.05 and bleu[2] > fond[2] + 0.08 and lum(rgb[loin]).mean() < 0.08
            note("C8", ok8, f"anneau RVB {np.round(bleu, 3).tolist()} ; au-delà {np.round(fond, 3).tolist()}")

        # ---- C9 interaction
        if veut("C9"):
            v0 = await pg.evaluate("terre.etat()")
            bb = await pg.locator("#globe").bounding_box()
            x, y = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] * 0.35
            await pg.mouse.move(x, y); await pg.mouse.down()
            for k in range(1, 11): await pg.mouse.move(x + 8 * k, y)
            await pg.mouse.up()
            v1 = await pg.evaluate("terre.etat()")
            t9 = min(600.0, TPUB)
            await pg.evaluate("t => terre.regler({t})", t9)
            await pg.click("#lecture"); await pg.wait_for_timeout(1500)
            v2 = await pg.evaluate("terre.etat()")
            await pg.click("#lecture")
            ok9 = abs(v1["lon"] - v0["lon"]) > 5 and v2["t"] < t9 - 1
            note("C9", ok9, f"glisser : lon {v0['lon']:.1f}→{v1['lon']:.1f} ; lecture : {t9:g}→{v2['t']:.1f} Ma")

        # ---- C10 signature Blue Marble de juin
        if veut("C10"):
            refbm = ICI / "controles" / "blue-marble-juin-2004.png"
            if not refbm.exists():
                note("C10", False, "référence Blue Marble absente (controles/blue-marble-juin-2004.png)")
            else:
                s0 = await pg.evaluate("terre.soleil()")
                await pg.evaluate("o => terre.regler(o)", {"t": 0, "lat": s0["lat"], "lon": s0["lon"]})
                rgb = await ecran(pg); geo = await pg.evaluate("terre.disque()")
                ok10, det10 = ciel_bm(rgb, geo, s0, np.asarray(Image.open(refbm).convert("RGB")) / 255,
                                      np.asarray(Image.open(ICI / "controles" / "terres-actuelles-ne50m.png")) > 127)
                note("C10", ok10, det10)

        # ---- C11 compteur de vitesse du temps
        if veut("C11"):
            det11, ok11 = [], True
            # page neuve : l'aiguille n'hérite pas des centaines de rendus des contrôles précédents
            p2 = await ctx.new_page()
            p2.on("pageerror", lambda e: erreurs.append(f"pageerror: {e}"))
            await p2.goto(base + URL_PAGE)
            await p2.wait_for_function("window.terre && window.terre.pret === true", timeout=120000)
            bc = await p2.evaluate("""() => { const e = document.querySelector('.compteur-temps');
                if (!e) return null; const r = e.getBoundingClientRect();
                return {x: r.left, y: r.top, w: r.width, h: r.height, txt: e.textContent}; }""")
            if not bc:
                note("C11", False, "compteur absent")
            else:
                gb = await p2.locator("#globe").bounding_box(); geo = await p2.evaluate("terre.disque()")
                cx, cy, R = gb["x"] + geo["cx"], gb["y"] + geo["cy"], geo["r"] * 1.03
                nx = min(max(cx, bc["x"]), bc["x"] + bc["w"]); ny = min(max(cy, bc["y"]), bc["y"] + bc["h"])
                hors = np.hypot(nx - cx, ny - cy) > R
                dedans = bc["x"] >= 0 and bc["y"] >= 0 and bc["x"] + bc["w"] <= 390 and bc["y"] + bc["h"] <= 844
                ok11 &= hors and dedans and bc["w"] >= 56
                det11.append(f"{bc['w']:.0f} px, hors du globe {hors}, dans l'écran {dedans}")
                await p2.evaluate("terre.regler({t: 1000})"); await p2.wait_for_timeout(1500)
                c = await p2.evaluate("terre.compteur()")
                ok11 &= abs(c["angle"] - c["butee"]) <= 1
                det11.append(f"arrêt : aiguille {c['angle']:.1f}° (butée {c['butee']}°)")
                await p2.click("#lecture"); await p2.wait_for_timeout(1000)
                # « après amortissement » : on attend que l'aiguille soit au repos (à faible cadence
                # d'images, le ressort du compteur commun avance d'au plus 50 ms par image)
                try:
                    await p2.wait_for_function("(() => { const c = terre.compteur(); return c.v > 0 && Math.abs(c.angle - c.cible) < 0.5; })()", timeout=25000, polling=200)
                except Exception:
                    pass
                m = await p2.evaluate("""async () => { const a = [performance.now(), terre.etat().t];
                    await new Promise(r => setTimeout(r, 600)); const b = [performance.now(), terre.etat().t];
                    const c = terre.compteur(); return {v: (a[1] - b[1]) * 1e6 / ((b[0] - a[0]) / 1000), ...c,
                    attendu: terre.angleVitesse((a[1] - b[1]) * 1e6 / ((b[0] - a[0]) / 1000)),
                    txt: document.querySelector('.compteur-temps').textContent,
                    boite: (r => [r.left, r.top, r.width, r.height])(document.querySelector('.compteur-temps').getBoundingClientRect()),
                    geo: terre.disque()}; }""")
                await p2.click("#lecture")
                ok11 &= abs(m["angle"] - m["attendu"]) <= 1 and "par seconde" in m["txt"]
                det11.append(f"lecture : {m['v']:.3g} ans/s -> attendu {m['attendu']:.1f}°, aiguille {m['angle']:.1f}° ; « {m['txt'].strip()[-45:]} »")
                # revue d'usage (01/12) : en lecture, la vitesse s'écrit sur plusieurs lignes ; la
                # boîte du compteur ne doit pas davantage mordre sur le globe
                bx, gl_ = m["boite"], m["geo"]; cx2, cy2, R2 = gb["x"] + gl_["cx"], gb["y"] + gl_["cy"], gl_["r"] * 1.03
                nx = min(max(cx2, bx[0]), bx[0] + bx[2]); ny = min(max(cy2, bx[1]), bx[1] + bx[3])
                marge = float(np.hypot(nx - cx2, ny - cy2) - R2); ok11 &= marge > 0
                det11.append(f"en lecture, boîte de {bx[3]:.0f} px de haut, à {marge:.1f} px du globe" + ("" if marge > 0 else " ✗"))
                note("C11", ok11, " ; ".join(det11))
            await p2.close()

        # ---- C12 caméra automatique : terres visibles éclairées
        if veut("C12"):
            res12, ok12 = [], True
            for t in [x for x in (0, 66, 250, 540, 700, 1000, 1600, 2700) if dans(x)]:
                await pg.evaluate("t => terre.regler({t, auto: true})", float(t))
                e = await etat(pg, float(t)); v = await pg.evaluate("terre.etat()"); s0 = await pg.evaluate("terre.soleil()")
                geo = await pg.evaluate("terre.disque()")
                n = 160; yy, xx = np.mgrid[0:n, 0:n]
                x = (xx + .5) / n * 2 - 1; y = 1 - (yy + .5) / n * 2; r2 = x * x + y * y; d = r2 < 1
                z = np.sqrt(np.clip(1 - r2, 0, 1))
                la, lo = np.radians(v["lat"]), np.radians(v["lon"])
                ee = np.array([-np.sin(lo), np.cos(lo), 0]); nn = np.array([-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)])
                cc = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
                P = x[..., None] * ee + y[..., None] * nn + z[..., None] * cc
                lat = np.degrees(np.arcsin(np.clip(P[..., 2], -1, 1))); lon = np.degrees(np.arctan2(P[..., 1], P[..., 0]))
                H, W = e.shape
                terre_ = e[np.clip(((90 - lat) / 180 * H).astype(int), 0, H - 1), np.clip(((lon + 180) / 360 * W).astype(int), 0, W - 1)] > 0
                sl, so = np.radians(s0["lat"]), np.radians(s0["lon"])
                S = np.array([np.cos(sl) * np.cos(so), np.cos(sl) * np.sin(so), np.sin(sl)])
                w = z                                                    # poids : aire apparente
                vis = d & terre_
                frac = (w * (vis & (P @ S > 0.05))).sum() / max((w * vis).sum(), 1e-9)
                ok12 &= frac >= 0.60; res12.append(f"{t} Ma {frac*100:.0f} %")
            note("C12", ok12, "terres visibles éclairées : " + ", ".join(res12) + " (seuil 60 %)")

        # ---- C13 réunions continentales
        if veut("C13"):
            det13, ok13 = [], True
            for nom, a_, b_ in (("Nuna", 1650, 1450), ("Rodinia", 950, 750), ("Gondwana", 540, 460), ("Pangée", 320, 200)):
                ts = [t for t in np.arange(a_, b_ - 1, -20.0) if dans(t)]
                if not ts: continue
                best = (0, None)
                for t in ts:
                    e = await etat(pg, float(t)); m = e > -200
                    labc, _ = composantes(m); ww = poids_aire(*m.shape)
                    ac = np.bincount(labc[m].ravel(), weights=ww[m].ravel())
                    q = ac.max() / ac.sum() if ac.sum() > 0 else 0
                    if q > best[0]: best = (q, t)
                ok13 &= best[0] >= 0.70; det13.append(f"{nom} {best[0]*100:.0f} % (à {best[1]:g} Ma)")
            note("C13", ok13, "plus grand bloc continental : " + ", ".join(det13) + " (seuil 70 %)")

        # ---- C14 montagnes aux collisions
        if veut("C14"):
            det14, ok14 = [], True
            for nom, lat_, lon_, tp in (("Nuna", None, None, 1600), ("Grenville", 46, -76, 1050),
                                        ("panafricain", -5, 37, 600), ("calédonien", 62, 8, 420),
                                        ("hercynien", 37, -81, 300), ("Himalaya", 30, 85, 0),
                                        ("Andes", -20, -68, 0), ("Alpes", 46.5, 10, 0)):
                if not dans(tp): continue
                if not await pg.evaluate("!!terre.actuelEquirect"):
                    ok14 = False; det14.append("la page ne donne pas la position actuelle de la croûte (terre.actuelEquirect)"); break
                res = []
                # pic : le plus haut des instants à ±40 Ma de l'âge nominal (une collision dure des
                # dizaines de Ma, et son âge varie d'un modèle à l'autre) ; puis 150 Ma après le pic
                pics = [x for x in ((tp - 40, tp - 20, tp, tp + 20, tp + 40) if tp >= 40 else (tp,)) if dans(x)]
                for t in pics:
                    e = await etat(pg, float(t))
                    if lat_ is None: zone = e.ravel()               # Nuna : n'importe où sur le globe
                    else: zone = e[dist_km(await actuel(pg), lat_, lon_) < 400]
                    r_ = (t, float(zone.max()) if zone.size else -1e4, float(np.percentile(zone, 90)) if zone.size else -1e4)
                    if not res or r_[1] > res[0][1]: res = [r_]
                if res[0][0] >= 150 and lat_ is not None:
                    t = res[0][0] - 150; e = await etat(pg, float(t))
                    zone = e[dist_km(await actuel(pg), lat_, lon_) < 400]
                    res.append((t, float(zone.max()) if zone.size else -1e4, float(np.percentile(zone, 90)) if zone.size else -1e4))
                ok = res[0][1] >= 2000 and (len(res) == 1 or res[0][2] - res[1][2] >= 800)
                ok14 &= ok
                det14.append(f"{nom} {res[0][0]:g} Ma max {res[0][1]:.0f} m" +
                             (f", 90e c. {res[0][2]:.0f} -> {res[1][2]:.0f} m à {res[1][0]:g} Ma" if len(res) > 1 else "") +
                             ("" if ok else " ✗"))
            note("C14", ok14, " ; ".join(det14))

        # ---- C15 couleur de la vie
        if veut("C15"):
            verts = {}
            for t in [x for x in (3500, 2700, 2000, 540, 500, 470, 420, 380, 340, 300) if dans(x)]:
                await pg.evaluate("t => terre.regler({t, auto: true})", float(t))
                verts[t] = await part_verte(pg)
            nus = [t for t in verts if t >= 470]
            ok15 = all(verts[t] <= 0.01 for t in nus)
            if 420 in verts and 300 in verts: ok15 &= verts[300] - verts[420] >= 0.15
            note("C15", ok15, "terres éclairées vertes : " + ", ".join(f"{t} Ma {v*100:.1f} %" for t, v in verts.items()) +
                 " (≤ 1 % jusqu'à 470 Ma ; +15 points de 420 à 300 Ma)")

        # ---- C16 frise des réunions et ruban de la vie
        if veut("C16"):
            fr16 = await pg.evaluate("""() => {
                const f = document.querySelector('#frise'); if (!f) return null; const R = f.getBoundingClientRect();
                const reu = [...document.querySelectorAll('[data-reunion]')].map(e => { const r = e.getBoundingClientRect();
                  return [e.dataset.reunion, Number(e.dataset.t), r.left + r.width / 2, e.dataset.statut || '', e.textContent]; });
                const rb = document.querySelector('#ruban-vie'); const rr = rb ? rb.getBoundingClientRect() : null;
                const vie = window.terre.rubanVie ? window.terre.rubanVie() : null;
                return {L: R.left, W: R.width, bas: R.bottom, reu, ruban: rr ? [rr.left, rr.width, rr.top] : null, vie,
                        source: rb ? (rb.getAttribute('title') || '') + ' ' + rb.textContent : ''}; }""")
            ok16, det16 = True, []
            attendu = {"Vaalbara": (3300, "hypoth"), "Ur": (3000, "hypoth"), "Kenorland": (2500, "hypoth"),
                       "Nuna": (1600, ""), "Rodinia": (900, ""), "Pannotia": (600, "débattu"), "Pangée": (300, "")}
            if not fr16:
                ok16 = False; det16.append("frise absente")
            else:
                vus = {r[0]: r for r in fr16["reu"]}
                for n_, (age, statut) in attendu.items():
                    r = vus.get(n_)
                    if not r: ok16 = False; det16.append(f"{n_} absente"); continue
                    x_att = fr16["L"] + fr16["W"] * (4540 - r[1]) / 4540
                    ok = abs(r[2] - x_att) <= 0.01 * fr16["W"] and abs(r[1] - age) <= 0.25 * age and statut in r[3].lower()
                    ok16 &= ok
                    if not ok: det16.append(f"{n_} mal placée ou mal signalée ({r[1]} Ma, « {r[3]} »)")
                if not fr16["ruban"] or not fr16["vie"]:
                    ok16 = False; det16.append("ruban de la vie absent")
                else:
                    L_, W_, top = fr16["ruban"]
                    ok = abs(L_ - fr16["L"]) < 2 and abs(W_ - fr16["W"]) < 2 and top >= fr16["bas"] - 1
                    vie = np.array(fr16["vie"], float)
                    g = lambda t: float(np.interp(t, vie[::-1, 0], vie[::-1, 1]))
                    ok &= g(520) >= 5 * max(g(545), 1) and "paleobiology" in fr16["source"].lower()
                    ok16 &= ok
                    det16.append(f"ruban : {len(vie)} étages, genres à 545 Ma {g(545):.0f}, à 520 Ma {g(520):.0f}" + ("" if ok else " ✗"))
                if ok16: det16.insert(0, "7 réunions à leur âge, statuts signalés")
            note("C16", ok16, " ; ".join(det16))

        # ---- C17 Archéen : continents surtout immergés
        if veut("C17"):
            det17, ok17 = [], True
            for t in [x for x in (3500, 3000, 2700) if dans(x)]:
                e = await etat(pg, float(t)); ww = poids_aire(*e.shape)
                tv = float((await pg.evaluate("terre.etat()"))["t"])
                if abs(tv - t) > 1e-6:
                    ok17 = False; det17.append(f"{t} Ma non atteint (la page montre {tv:g} Ma)"); continue
                f_ = (ww * (e > 0)).sum() / ww.sum(); ok17 &= f_ < 0.15; det17.append(f"{t} Ma {f_*100:.1f} %")
            note("C17", ok17, ("terres émergées : " + ", ".join(det17) + " (seuil 15 %)") if det17 else "hors de la plage affichée")

        # ---- C18 côtes fractales
        if veut("C18"):
            det18, ok18 = [], True
            for t in [x for x in (0, 66, 300, 445, 540, 650, 900, 1600) if dans(x)]:
                e = await etat(pg, float(t)); D = dim_fractale(e > 0)
                ok = 1.12 <= D <= 1.30; ok18 &= ok if t > 0 else True
                det18.append(f"{t} Ma D = {D:.3f}" + ("" if ok else " ✗"))
            note("C18", ok18, "trait de côte, méthode des boîtes 1–64 px : " + ", ".join(det18) + " (fourchette 1,12–1,30 ; côtes réelles mesurées de même aujourd'hui)")

        # ---- C19 relief à 2–20 km
        if veut("C19"):
            if not await pg.evaluate("!!(terre.vueRapprochee)"):
                note("C19", False, "la page n'a pas de vue rapprochée (terre.vueRapprochee) : aucun relief de 2 à 20 km visible")
            else:
                async def energie(t):
                    vals = []
                    for k in range(3):
                        r = await pg.evaluate("o => terre.vueRapprochee(o)", {"t": float(t), "kmParPx": 1.0, "rang": k})
                        img = lum(await ecran(pg)); vals.append(energie_bande(img, 2, 20))
                    return float(np.median(vals))
                e0 = await energie(0); det19, ok19 = [f"aujourd'hui {e0:.3g}"], True
                for t in [x for x in (66, 300, 445, 540, 650, 900, 1600) if dans(x)]:
                    v = await energie(t); ok = v >= 0.6 * e0; ok19 &= ok
                    det19.append(f"{t} Ma {v / max(e0, 1e-12) * 100:.0f} %" + ("" if ok else " ✗"))
                await pg.evaluate("terre.vueRapprochee(null)")
                note("C19", ok19, "énergie de l'ombrage, 2–20 km : " + ", ".join(det19) + " (seuil 60 % d'aujourd'hui)")

        # ---- C20 couleur du sol nu
        if veut("C20"):
            bm = np.asarray(Image.open(ICI / "controles" / "blue-marble-juin-2004.png").convert("RGB")) / 255
            ne = np.asarray(Image.open(ICI / "controles" / "terres-actuelles-ne50m.png").resize((bm.shape[1], bm.shape[0]))) > 127
            Lb = cielab(bm[ne]); nu = (Lb[:, 1] > -1) & (Lb[:, 2] > 8) & (Lb[:, 0] < 80) & (Lb[:, 0] > 30)
            ref = np.median(Lb[nu], 0); det20, ok20 = [f"déserts d'aujourd'hui L*a*b* {np.round(ref, 1).tolist()}"], True
            for t in [x for x in (480, 540, 650, 900, 1600) if dans(x)]:
                await pg.evaluate("t => terre.regler({t, auto: true})", float(t))
                px = await pixels_terres(pg, mu=0.3)
                if px is None: ok20 = False; det20.append(f"{t} Ma : trop peu de terres éclairées"); continue
                L = cielab(px); L = L[(L[:, 0] < 85) & (L[:, 0] > 15)]
                dE = float(np.linalg.norm(np.median(L, 0) - ref)); ok20 &= dE <= 10
                det20.append(f"{t} Ma ΔE {dE:.1f} ({np.round(np.median(L, 0), 1).tolist()})")
            note("C20", ok20, " ; ".join(det20) + " (seuil 10)")

        # ---- C21 finesse de la végétation
        if veut("C21"):
            async def finesse(t):
                await pg.evaluate("t => terre.regler({t, auto: true})", float(t))
                rgb = await ecran(pg); m = await masque_terres(pg, mu=0.3)
                a = cielab(rgb)[..., 1]
                from scipy import ndimage as ndi
                moy = ndi.uniform_filter(a, 3); sd = np.sqrt(np.clip(ndi.uniform_filter(a * a, 3) - moy * moy, 0, None))
                ve = m & (moy < -2) & ndi.binary_erosion(m, iterations=2)
                return (float(np.mean(sd[ve])) if ve.sum() > 200 else 0.0), int(ve.sum())
            f0, n0 = await finesse(0); det21, ok21 = [f"aujourd'hui {f0:.2f} ({n0} px verts)"], True
            for t in [x for x in (300, 200, 100) if dans(x)]:
                f, n_ = await finesse(t); ok = f >= 0.6 * f0; ok21 &= ok
                det21.append(f"{t} Ma {f:.2f} ({n_} px)" + ("" if ok else " ✗"))
            note("C21", ok21, "écart type local de a* sur les terres vertes : " + ", ".join(det21) + " (seuil 60 % d'aujourd'hui)")

        # ---- C22 neige et glace
        if veut("C22"):
            det22, ok22 = [], True
            for nom, t, lim, glace in (("Sturtien", 690, 0, True), ("Marinoen", 645, 0, True), ("Hirnantien", 444, 55, True),
                                       ("fin du Paléozoïque", 300, 50, True), ("", 500, 0, False), ("", 400, 0, False),
                                       ("", 200, 0, False), ("", 100, 0, False)):
                if not dans(t): continue
                s0 = await pg.evaluate("terre.soleil()")
                vlat = 0 if lim == 0 else -min(lim + 10, 66)
                await pg.evaluate("o => terre.regler(o)", {"t": float(t), "lat": float(vlat), "lon": s0["lon"]})
                px, plat = await pixels_terres(pg, mu=0.06, avec_lat=True)
                if px is None: ok22 = False; det22.append(f"{t} Ma : pas de terres visibles"); continue
                L = cielab(px); blanc = (L[:, 0] > 78) & (np.hypot(L[:, 1], L[:, 2]) < 12)
                if glace:
                    sel = np.abs(plat) >= lim
                    f_ = float(blanc[sel].mean()) if sel.sum() > 100 else 0.0; ok = f_ >= 0.5
                    det22.append(f"{nom} {t} Ma : {f_*100:.0f} % blanc au-delà de {lim}° ({int(sel.sum())} px)" + ("" if ok else " ✗"))
                else:
                    f_ = float(blanc.mean()); ok = f_ <= 0.02
                    det22.append(f"{t} Ma : {f_*100:.1f} % blanc" + ("" if ok else " ✗"))
                ok22 &= ok
            note("C22", ok22, " ; ".join(det22))

        # ---- C23 revue d'usage : textes
        if veut("C23"):
            det23, ok23 = [], True
            for t in [x for x in (0, 300, 480, 540, 900, 1600) if dans(x)]:
                r = await pg.evaluate("""async t => { await terre.regler({t}); const boites = s => [...document.querySelectorAll(s)]
                    .filter(e => e.offsetParent && e.textContent.trim()).map(e => { const rg = document.createRange(); rg.selectNodeContents(e); const b = rg.getBoundingClientRect(); return [e.textContent.trim(), b.left, b.right, b.top, b.bottom]; });
                    return {rep: boites('.reperes span'), reu: boites('.reunions span'), recit: document.querySelector('#recit').textContent,
                            quand: document.querySelector('#quand').textContent}; }""", float(t))
                for nomg, g in (("repères", r["rep"]), ("réunions", r["reu"])):
                    for i in range(len(g)):
                        for j in range(i + 1, len(g)):
                            a, b = g[i], g[j]
                            if a[1] < b[2] - 1 and b[1] < a[2] - 1 and a[3] < b[4] - 1 and b[3] < a[4] - 1:
                                ok23 = False; det23.append(f"{t} Ma : « {a[0]} » chevauche « {b[0]} » ({nomg})")
                import re as _re
                for m_ in _re.findall(r"Il y a ([\d ,]+) (millions|milliards?)", r["recit"]):
                    ok23 = False; det23.append(f"{t} Ma : le récit date « {m_[0]} {m_[1]} » (affiché : {r['quand']})")
            # chaque récit tient entier dans l'en-tête (rien de coupé sur un téléphone de 390 points)
            coupes = await pg.evaluate("""async T => { const out = [];
                for (let t = 0; t <= T + 1e-9; t += 5) { await terre.regler({t}); const h = document.querySelector('header'),
                  r = document.querySelector('#recit'), rg = document.createRange(); rg.selectNodeContents(r);
                  const b = rg.getBoundingClientRect(), hb = h.getBoundingClientRect();
                  if (b.bottom > hb.bottom + 0.5 || b.right > hb.right + 0.5) out.push([t, r.textContent.trim().slice(0, 40)]); }
                return out; }""", TPUB)
            for t_, txt in coupes:
                ok23 = False; det23.append(f"{t_:g} Ma : récit coupé (« {txt}… »)")
            note("C23", ok23, " ; ".join(sorted(set(det23))) if det23 else "aucun chevauchement, aucune date contradictoire, aucun récit coupé")

        # ---- C24 vue rapprochée stable, qui suit la croûte en lecture
        if veut("C24"):
            det24, ok24 = [], True
            await zoom_doigt(pg, 300.0, None)                    # caméra automatique, puis zoom au doigt
            bb = await pg.locator("#globe").bounding_box()       # on fait glisser la vue (60 points)
            x0, y0 = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
            await pg.mouse.move(x0, y0); await pg.mouse.down()
            for k in range(1, 7): await pg.mouse.move(x0 - 10 * k, y0)
            await pg.mouse.up()
            v0 = await pg.evaluate("terre.etat()"); await pg.wait_for_timeout(10000)
            v1 = await pg.evaluate("terre.etat()")
            d = km_entre(v0["lat"], v0["lon"], v1["lat"], v1["lon"]); ok24 &= d < 2
            det24.append(f"zoomé {await km_par_px(pg):.2f} km/point, 10 s sans toucher : centre déplacé de {d:.1f} km" + ("" if d < 2 else " ✗"))
            await dezoom(pg)
            terre300 = await pg.evaluate("async () => { const r = await terre.vueRapprochee({t: 300, kmParPx: 1, rang: 2}); await terre.vueRapprochee(null); return r; }")
            await zoom_doigt(pg, 300.0, (terre300["lat"], terre300["lon"]))   # une terre de 300 Ma, au doigt
            a0 = await croute_centre(pg); v1 = await pg.evaluate("terre.etat()")
            await pg.click("#lecture"); await pg.wait_for_timeout(1000); await pg.click("#lecture")
            await pg.evaluate("terre.regler({})"); a1 = await croute_centre(pg); v2 = await pg.evaluate("terre.etat()")
            d = km_entre(a0[0], a0[1], a1[0], a1[1]); dt = max(v1["t"] - v2["t"], 1e-3); ok24 &= d / dt < 1 and dt > 1
            det24.append(f"lecture de {v1['t']:.0f} à {v2['t']:.0f} Ma : la croûte au centre a glissé de {d:.0f} km ({d/dt:.1f} km/Ma)"
                         + ("" if d / dt < 1 and dt > 1 else " ✗"))
            await dezoom(pg)
            note("C24", ok24, " ; ".join(det24))

        # ---- C25 compteur lisible sur un fond clair
        if veut("C25"):
            await zoom_doigt(pg, 0.0, (72.6, -38.5))           # inlandsis du Groenland, aujourd'hui
            await pg.wait_for_timeout(300)
            bx = await pg.evaluate("""() => { const e = document.querySelector('.compteur-temps .lecture'); if (!e) return null;
                const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height, e.textContent]; }""")
            if not bx or bx[2] < 4:
                note("C25", False, "texte du compteur absent")
            else:
                import io
                b = await pg.screenshot(clip={"x": bx[0], "y": bx[1], "width": bx[2], "height": bx[3]})
                im = np.asarray(Image.open(io.BytesIO(b)).convert("RGB")).astype(np.float64) / 255
                li = np.where(im <= 0.04045, im / 12.92, ((im + 0.055) / 1.055) ** 2.4) @ np.array([0.2126, 0.7152, 0.0722])
                Lt, Lf = float(np.percentile(li, 97)), float(np.median(li))
                cr = (max(Lt, Lf) + 0.05) / (min(Lt, Lf) + 0.05)
                note("C25", cr >= 4.5, f"« {bx[4].strip()} » sur la neige : texte {Lt:.2f}, fond médian {Lf:.2f}, contraste {cr:.1f} (seuil 4,5)")
            await dezoom(pg)

        # ---- C26 finesse de la Terre réelle (Blue Marble 500 m)
        if veut("C26"):
            idx = ICI / "controles" / "fin-ref" / "index.json"
            if not idx.exists():
                note("C26", False, "référence Blue Marble 500 m absente (controles/fin-ref)")
            else:
                info = json.loads(idx.read_text()); det26, ok26, reels = [], True, []
                for nom in ("volga", "ontario", "hoggar", "alpes"):
                    L = info["lieux"][nom]
                    await zoom_doigt(pg, 0.0, (L["lat"], L["lon"]))
                    ep, _ = await energie_fine(pg); er = energie_ref(ICI / "controles" / "fin-ref" / f"{nom}.jpg", info, L)
                    reels.append(er); q = ep / er; ok = 0.6 <= q <= 3; ok26 &= ok
                    det26.append(f"{nom} {q:.2f}" + ("" if ok else " ✗"))
                    await dezoom(pg)
                nus = [energie_ref(ICI / "controles" / "fin-ref" / f"{n_}.jpg", info, info["lieux"][n_]) for n_ in ("tibesti", "arabie", "australie")]
                bas, haut = 0.6 * float(np.median(nus)), 3 * float(np.median(reels + nus))
                det26 = ["aujourd'hui (même lieu) : " + ", ".join(det26)]
                for t in [x for x in (300, 445, 540) if dans(x)]:
                    qs = []
                    for k in (2, 0):
                        await pg.evaluate("o => terre.vueRapprochee(o)", {"t": float(t), "kmParPx": 1.0, "rang": k})
                        ep, _ = await energie_fine(pg); qs.append(ep)
                    ok = all(bas <= q <= haut for q in qs); ok26 &= ok
                    det26.append(f"{t} Ma " + " / ".join(f"{q / (bas / 0.6):.2f}" for q in qs) + ("" if ok else " ✗"))
                    await pg.evaluate("terre.vueRapprochee(null)")
                note("C26", ok26, "énergie 2–20 km rapportée à la Terre réelle (Blue Marble 500 m) : " + " ; ".join(det26) +
                     f" (fourchette 0,6–3 ; passé rapporté à la roche nue réelle, Tibesti, Arabie, Australie : 0,6 à {haut / (bas / 0.6):.1f})")

        # ---- C27 pas d'éventail polaire
        if veut("C27"):
            det27, ok27 = [], True
            for t in [x for x in (540, 445, 300, 250) if dans(x)]:
                await pg.evaluate("t => terre.regler({t, auto: true})", float(t))
                (ap, np_), (ab, nb) = await alignement_meridiens(pg)
                if ap is None: det27.append(f"{t} Ma : {np_} px de croûte polaire visibles, non mesuré"); continue
                ok = ap <= 0.05; ok27 &= ok
                det27.append(f"{t} Ma {ap:+.3f} ({np_} px ; sous 45° : {ab if ab is None else round(ab, 3):+})" + ("" if ok else " ✗"))
            note("C27", ok27, "alignement sur les méridiens actuels de la croûte aujourd'hui > 60° sous les glaces : " + " ; ".join(det27) + " (seuil +0,05)")

        # ---- C28 vue rapprochée du passé sans grille
        if veut("C28"):
            det28, ok28, ref28 = [], True, None
            for t in [x for x in (0, 66, 150, 250, 300, 445, 540) if dans(x)]:
                lieu = await lieu_mer(pg, t)
                if lieu is None: det28.append(f"{t} Ma : pas de mer éclairée"); continue
                await zoom_doigt(pg, float(t), lieu); await pg.wait_for_timeout(800)
                rgb = await ecran(pg); H, W = rgb.shape[:2]
                cb = await pg.evaluate("""() => { const g = document.querySelector('#globe').getBoundingClientRect(),
                    r = document.querySelector('.compteur-temps').getBoundingClientRect();
                    return [r.left - g.left, r.top - g.top, r.right - g.left, r.bottom - g.top]; }""")
                m = await mer_ecran(pg); m[max(int(cb[1]) - 4, 0):int(cb[3]) + 4, max(int(cb[0]) - 4, 0):int(cb[2]) + 4] = False
                kp = await km_par_px(pg)
                if m.sum() < 5000: det28.append(f"{t} Ma : {int(m.sum())} points de mer, non mesuré"); await dezoom(pg); continue
                q = part_axes(rgb, m)
                ok = q <= 0.27 or t == 0; ok28 &= ok
                det28.append(f"{'aujourd’hui' if t == 0 else f'{t} Ma'} {q:.3f} ({int(m.sum())} pts)" + ("" if ok else " ✗"))
                await dezoom(pg)
            note("C28", ok28, f"mer en vue rapprochée ({kp:.2f} km/point), part de l'énergie du gradient alignée sur la grille (à 10° des axes, 2 × l'axe le moins chargé) : " + ", ".join(det28) +
                 " (seuil 0,27 ; sans direction : 0,222 ; aujourd'hui pour mémoire)")

        # ---- C29 mers peu profondes sans carreaux (revue d'usage du 07/12, 445 Ma)
        if veut("C29"):
            det29, ok29 = [], True
            for t in [x for x in (66, 150, 250, 300, 445, 540) if dans(x)]:
                lieu = await lieu_peu_profond(pg, t); qs = []
                for kp in (8.0, 4.0, 2.0):
                    await pg.evaluate("terre.zoomer(0)")
                    await pg.evaluate("o => terre.regler(o)", {"t": float(t), "lat": lieu[0], "lon": lieu[1]})
                    await pg.evaluate("k => terre.zoomer(k)", kp)
                    cb = await pg.evaluate("""() => { const g = document.querySelector('#globe').getBoundingClientRect(),
                        r = document.querySelector('.compteur-temps').getBoundingClientRect();
                        return [r.left - g.left, r.top - g.top, r.right - g.left, r.bottom - g.top]; }""")
                    q, n = await plis_grille(pg, await ecran(pg), cb)
                    if q is None: qs.append(f"{kp:g} km : {n} pts, non mesuré"); continue
                    ok = q <= 1.2; ok29 &= ok; qs.append(f"{kp:g} km {q:.2f}" + ("" if ok else " ✗"))
                det29.append(f"{t} Ma (" + ", ".join(qs) + ")")
            await pg.evaluate("terre.zoomer(0)"); await pg.evaluate("terre.regler({auto: true})")
            note("C29", ok29, "mers peu profondes, courbure de la couleur sur les lignes de la grille de l'état / au cœur des mailles : "
                 + " ; ".join(det29) + " (seuil 1,2 ; sans grille : 1 ; mer d'aujourd'hui, photographie : 1,02–1,06)")

        # ---- C30 pas de fenêtre rouge répétée dans les couleurs de sol
        if veut("C30"):
            import io, urllib.request
            det30, ok30 = [], True
            for nom in ("sol-nu.jpg", "sol-vert.jpg"):
                img = np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f"{base}/labo/terre/donnees/{nom}").read())).convert("RGB")) / 255
                d, n = fenetres_repetees(img); q = d / max(n, 1); ok = q <= 0.05; ok30 &= ok
                det30.append(f"{nom} {d}/{n} blocs rouges doublés ({q*100:.0f} %)" + ("" if ok else " ✗"))
            note("C30", ok30, "copies presque identiques (corrélation ≥ 0,9, quarts de tour et retournements compris) à moins de 3 000 km : "
                 + " ; ".join(det30) + " (seuil 5 % ; Blue Marble de juin : 2/87, 2 %)")

        # ---- C31 pas de brume blanchâtre dans les verts
        if veut("C31"):
            det31, ok31 = [], True
            for t in [x for x in (66, 100, 200) if dans(x)]:
                for nom, (a0, b0) in (("Norvège", (61.5, 8.5)), ("Alpes", (46.5, 9.5)), ("Rocheuses", (51.5, -117.0)), ("Alaska", (61.5, -147.0))):
                    la, lo, dk = await lieu_de_croute(pg, t, a0, b0)
                    for kp in (8.0, 2.0):
                        await pg.evaluate("terre.zoomer(0)")
                        await pg.evaluate("o => terre.regler(o)", {"t": float(t), "lat": la, "lon": lo})
                        await pg.evaluate("k => terre.zoomer(k)", kp)
                        q, n = part_brume(*(await refl_lab(pg)))
                        if q is None: continue
                        ok = q <= 0.04; ok31 &= ok
                        if not ok or kp == 2.0: det31.append(f"{t} Ma {nom} {kp:g} km {q*100:.1f} %" + ("" if ok else " ✗"))
            await pg.evaluate("terre.zoomer(0)"); await pg.evaluate("terre.regler({auto: true})")
            note("C31", ok31, "verts voilés de gris-blanc sur la croûte aujourd'hui enneigée en juin, vue rapprochée (8 et 2 km par point) : "
                 + ", ".join(det31) + " (seuil 4 % ; verts réels aujourd'hui, plaines et forêts tempérées et tropicales : 0–3 %)")

        # ---- C32 terres face au jour (revue d'usage du 08/12 : à 1,6 Ga, Nuna dans la nuit)
        if veut("C32"):
            det32, ok32 = [], True
            for t in [x for x in (1600, 1400, 1200, 1000, 900, 800, 700, 600, 450) if dans(x)]:
                await pg.evaluate("t => terre.regler({t, auto: true})", float(t))
                e = await etat(pg, float(t)); v = await pg.evaluate("terre.etat()"); s0 = await pg.evaluate("terre.soleil()")
                ok, f_cam, f_opt = terres_au_jour(e, v, s0)
                ok32 &= ok; det32.append(f"{t} Ma {f_cam*100:.0f} % (meilleure longitude {f_opt*100:.0f} %)" + ("" if ok else " ✗"))
            note("C32", ok32, "part des terres émergées du globe que la vue par défaut montre de jour : " + ", ".join(det32)
                 + " (seuil 80 % de ce que permettent la longitude libre du paléomagnétisme et une vue à moins de 60° du point subsolaire)")

        # ---- C33 pas de plateaux blancs hors glaciation (revue d'usage du 08/12 : 600 et 750 Ma)
        if veut("C33"):
            det33, ok33 = [], True
            for t in [x for x in (1600, 1400, 1000, 900, 750, 600) if dans(x)]:
                await pg.evaluate("t => terre.regler({t, auto: true})", float(t))
                px = await pixels_terres(pg, mu=0.06)
                if px is None: ok33 = False; det33.append(f"{t} Ma : pas de terres visibles"); continue
                L = cielab(px); f_ = float(((L[:, 0] > 78) & (np.hypot(L[:, 1], L[:, 2]) < 12)).mean())
                ok = f_ <= 0.02; ok33 &= ok; det33.append(f"{t} Ma {f_*100:.1f} %" + ("" if ok else " ✗"))
            note("C33", ok33, "terres éclairées blanches dans la vue par défaut, hors glaciation : " + ", ".join(det33) + " (seuil 2 %, comme C22)")

        # ---- C34 pas de polygones (revue d'usage du 08/12, suite : trapèzes d'océan à 1,6–1 Ga)
        if veut("C34"):
            ts34 = [x for x in (1600, 1400, 1200, 1000) if dans(x)]
            if not ts34:
                note("C34", True, "hors de la plage affichée")
            else:
                f0, n0 = segments_droits(await etat(pg, 0.0)); det34, ok34 = [f"aujourd'hui {f0*100:.1f} % ({n0} pts)"], True
                for t in ts34:
                    f_, n_ = segments_droits(await etat(pg, float(t))); ok = f_ <= 2 * f0; ok34 &= ok
                    det34.append(f"{t} Ma {f_*100:.1f} %" + ("" if ok else " ✗"))
                for t in (540, 250):
                    f_, _ = segments_droits(await etat(pg, float(t))); det34.append(f"pour mémoire {t} Ma {f_*100:.1f} %")
                note("C34", ok34, "bords de croûte (-1 000 m) en segments droits de 500 km ou plus : " + ", ".join(det34)
                     + " (seuil : 2 fois aujourd'hui)")


        # ---- C35 réunions hypothétiques sur le globe (avant 1,8 Ga)
        # centres actuels des cratons (Hasterok et al. 2022). Le Supérieur, les Esclaves et le Rae occidental
        # ne sont pas dans le modèle de Cao avant 1,07 Ga tel que la page le rend (voir ÉTAT) : Kenorland est
        # mesurée sur ses cratons présents à 1,8 Ga (Wyoming, Carélie, Atlantique Nord, Rae oriental)
        CRATONS = {"Kaapvaal": (-26.8, 26.7), "Pilbara": (-21.8, 118.1), "Dharwar": (16.5, 76.0), "Singhbhum": (21.8, 85.7),
                   "Wyoming": (44.6, -107.7), "Carélie": (64.2, 31.8), "Atlantique Nord": (64.0, -44.0), "Rae oriental": (79.3, -35.9)}

        async def blocs_cratons(t, noms):
            """Bloc de croûte (> -1 500 m) de chaque craton à t : étiquette majoritaire de ses points, centre (lat, lon)."""
            e = await etat(pg, float(t)); tv = float((await pg.evaluate("terre.etat()"))["t"])
            if abs(tv - t) > 1e-6: return None
            act = await actuel(pg); m = e > -1500; lab, _ = composantes(m)
            H_, W_ = e.shape; la = 90 - (np.arange(H_) + .5) * 180 / H_; lo = -180 + (np.arange(W_) + .5) * 360 / W_
            LA, LO = np.meshgrid(la, lo, indexing="ij"); out = {}
            for n_ in noms:
                c = m & (dist_km(act, *CRATONS[n_]) < 250)
                if c.sum() < 20: out[n_] = None; continue
                ids, nb = np.unique(lab[c], return_counts=True)
                v = np.stack([np.cos(np.radians(LA[c])) * np.cos(np.radians(LO[c])), np.cos(np.radians(LA[c])) * np.sin(np.radians(LO[c])),
                              np.sin(np.radians(LA[c]))], -1).mean(0)
                out[n_] = (int(ids[np.argmax(nb)]), float(np.degrees(np.arcsin(v[2] / np.linalg.norm(v)))), float(np.degrees(np.arctan2(v[1], v[0]))))
            return out

        def ensemble(b):
            return b is not None and all(b[n_] is not None for n_ in b) and len({b[n_][0] for n_ in b}) == 1

        def ecart_km(b, x, y):
            if b is None: return float("nan")                        # instant non atteint : échec
            if b[x] is None or b[y] is None: return float("inf")      # un craton absent : séparés
            return float(km_entre(b[x][1], b[x][2], b[y][1], b[y][2]))

        if veut("C35"):
            det35, ok35 = [], True
            REU = (("Vaalbara", ("Kaapvaal", "Pilbara"), 3600, 2800, 3900, (2200, "Kaapvaal", "Pilbara")),
                   ("Ur", ("Kaapvaal", "Pilbara", "Dharwar", "Singhbhum"), 3200, 2800, 3500, None),
                   ("Kenorland", ("Wyoming", "Carélie", "Atlantique Nord", "Rae oriental"), 2700, 2100, 2900, (1900, "Wyoming", "Carélie")))
            for nom, noms, a_, b_, avant, apres in REU:
                if not dans(a_):
                    ok35 = False; det35.append(f"{nom} : fenêtre {a_}–{b_} Ma hors de la plage affichée ✗"); continue
                vus = []
                for t in np.arange(a_, b_ - 1, -50.0):
                    if ensemble(await blocs_cratons(t, noms)): vus.append(int(t))
                ok = bool(vus); ok35 &= ok
                d_ = f"{nom} réunie à " + (f"{vus[0]}–{vus[-1]} Ma ({len(vus)} instants)" if vus else "aucun instant ✗")
                if dans(avant):
                    b0 = await blocs_cratons(avant, noms); pas_avant = b0 is not None and not ensemble(b0); ok35 &= pas_avant
                    d_ += f", pas à {avant} Ma" + ("" if pas_avant else " ✗")
                if apres:
                    ta, x, y = apres; ec = ecart_km(await blocs_cratons(ta, (x, y)), x, y); ok = ec > 1500; ok35 &= ok
                    d_ += f", {x}–{y} à {ec:.0f} km à {ta} Ma" + ("" if ok else " ✗")
                det35.append(d_)
            note("C35", ok35, " ; ".join(det35))

        # ---- C36 raccord de 1,8 Ga sans saut
        if veut("C36"):
            if not dans(1812):
                note("C36", False, "raccord de 1,8 Ga hors de la plage affichée ✗")
            else:
                prec, pires = None, {"terres": (0, 0), "croute": (0, 0), "glisse": (0, 0)}; atteint = True
                for t in np.arange(1812.0, 1787.9, -0.5):
                    e = await etat(pg, float(t)); tv = float((await pg.evaluate("terre.etat()"))["t"])
                    atteint &= abs(tv - t) < 1e-6
                    act = await actuel(pg); ww = poids_aire(*e.shape)
                    cur = ((ww * (e > 0)).sum(), (ww * (e > -1500)).sum(), e > -1500, act)
                    if prec is not None:
                        for k, i in (("terres", 0), ("croute", 1)):
                            j_ = abs(cur[i] - prec[i]) / max(cur[i], prec[i], 1e-9)
                            if j_ > pires[k][0]: pires[k] = (j_, t)
                        both = cur[2] & prec[2]
                        if both.sum() > 100:
                            la1, lo1 = prec[3][..., 0][both], prec[3][..., 1][both]
                            g = float(np.median(dist_km(np.stack([la1, lo1], -1), cur[3][..., 0][both], cur[3][..., 1][both])))
                            if g > pires["glisse"][0]: pires["glisse"] = (g, t)
                    prec = cur
                ok36 = atteint and pires["terres"][0] < 0.01 and pires["croute"][0] < 0.01 and pires["glisse"][0] < 50
                note("C36", ok36, ("" if atteint else "instants non atteints ✗ ; ") +
                     f"plus grand saut de 1 812 à 1 788 Ma : terres émergées {pires['terres'][0]*100:.2f} % (vers {pires['terres'][1]:g} Ma), "
                     f"croûte {pires['croute'][0]*100:.2f} % (vers {pires['croute'][1]:g} Ma) (seuil 1 %) ; glissement médian de la croûte "
                     f"{pires['glisse'][0]:.1f} km par 0,5 Ma (vers {pires['glisse'][1]:g} Ma ; seuil 50 km)")

        # ---- C37 hypothèse signalée (frise et texte) avant 1,8 Ga
        if veut("C37"):
            if not dans(1805):
                note("C37", False, "avant 1,8 Ga hors de la plage affichée ✗")
            else:
                r37 = await pg.evaluate("""async T => {
                    const f = document.querySelector('#frise'), h = document.querySelector('#frise .publie-hypothese');
                    const R = f.getBoundingClientRect(); const out = {W: R.width, bande: null, textes: []};
                    if (h) { const r = h.getBoundingClientRect();
                      out.bande = [r.width, (h.textContent + ' ' + (h.title || '')).toLowerCase(), getComputedStyle(h).backgroundImage]; }
                    for (let t = T; t >= 1805; t -= 25) { await terre.regler({t});
                      out.textes.push([t, (document.querySelector('#quand').textContent + ' ' + document.querySelector('#recit').textContent)]); }
                    return out; }""", TPUB)
                ok37, det37 = True, []
                att = (min(TPUB, 4540) - 1800) / 4540
                if not r37["bande"]:
                    ok37 = False; det37.append("bande « hypothèse » absente de la frise ✗")
                else:
                    w_, txt, fond = r37["bande"]; rw = w_ / r37["W"]
                    ok = abs(rw - att) <= 0.01 * att and "hypoth" in txt and "gradient" in fond; ok37 &= ok
                    det37.append(f"bande hachurée avant 1,8 Ga = {rw*100:.2f} % de la frise (attendu {att*100:.2f} %)" + ("" if ok else " ✗"))
                manque = [t for t, x in r37["textes"] if "hypoth" not in x.lower()]
                ok37 &= not manque
                det37.append(f"texte « hypothèse » à {len(r37['textes']) - len(manque)}/{len(r37['textes'])} instants" +
                             (f" (absent à {', '.join(f'{t:g}' for t in manque[:6])} Ma ✗)" if manque else ""))
                note("C37", ok37, " ; ".join(det37))

        # ---- C1 (en dernier : couvre toute la session)
        gl2 = await pg.evaluate("!!document.createElement('canvas').getContext('webgl2')")
        note("C1", gl2 and not erreurs, f"WebGL2 {gl2} ; {len(erreurs)} erreur(s) " + " | ".join(erreurs[:3]))
        await nav.close()
    srv.shutdown()
    n_ok = sum(ok for _, ok, _ in RES)
    print(f"\n{n_ok}/{len(RES)} contrôles passés")
    if "--seulement" not in sys.argv and "--visee" not in sys.argv: (ICI / "controles" / "dernier-resultat.json").write_text(
        json.dumps([{"code": c, "ok": o, "detail": d} for c, o, d in RES], ensure_ascii=False, indent=1))
    return 0 if n_ok == len(RES) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
