"""La Terre avant 1,8 Ga (chantier S3b, passage 9) : HYPOTHÈSE, signalée comme telle sur la page.

Le modèle de plaques de Cao et al. 2024 commence à 1,8 Ga. Avant, aucune reconstruction globale
publiée ne fait consensus ; on construit une hypothèse cinématique simple, contrainte par :
  - la croûte : les morceaux de croûte présents à 1,8 Ga dans la page (mêmes points, mêmes
    positions à 1,8 Ga : aucun saut au raccord) ;
  - leur âge : les cratons archéens sont les polygones publiés de Hasterok et al. 2022 (Earth-Science
    Reviews 231, 104069 ; dépôt dhasterok/global_tectonics, rastérisés par le workflow
    chantier-terre-archeen) ; l'âge du noyau de chaque craton (table AGES) et quelques noyaux
    très anciens (NOYAUX : Isua 3,81 Ga, Anshan 3,8 Ga, Narryer 3,7 Ga, gneiss ancien du Swaziland
    3,66 Ga, Barberton 3,55 Ga) d'après les compilations classiques (Bleeker 2003 ; Van Kranendonk
    et al. 2007) ; un craton grandit de son cœur vers ses bords (≈ 0,35 de son âge au-delà de
    1,84 Ga, 500 Ma au plus) ; la croûte paléoprotérozoïque hors cratons naît de 2,25 à 1,84 Ga,
    d'autant plus tard qu'elle est loin d'un craton (accrétion) ;
  - les réunions publiées : Vaalbara (Kaapvaal + Pilbara, ≈ 3,6–2,8 Ga ; de Kock et al. 2009,
    Zegers et al. 1998), Ur (Kaapvaal, Pilbara, Inde, ≈ 3 Ga ; Rogers 1996), Kenorland (cratons
    laurentiens et baltiques, ≈ 2,7–2,1 Ga ; Williams et al. 1991, Aspler & Chiarenzelli 1998) ;
    hors des réunions, chaque bloc dérive lentement (1–2 cm/an) autour d'un pôle fixe ;
  - le relief : continents surtout immergés à l'Archéen (manteau plus chaud, croûte plus mince :
    Flament et al. 2008, Earth Planet. Sci. Lett. 275, 326) : plates-formes de -100 à -600 m,
    fondues dans le relief mécanique de 1,8 Ga de 2,1 à 1,8 Ga ; chaînes de collision là où deux
    blocs se rapprochent et se touchent (croissance 40 m/Ma, relaxation 60 Ma, 2 800 m au plus :
    croûte archéenne chaude et molle, Rey & Coltice 2008).

Le Supérieur, les Esclaves, le Rae et les cratons antarctiques ne sont pas dans la page avant
1,07 Ga (polygones de Cao rastérisés : voir ÉTAT, question au maître) : ils manquent aussi ici.

Sorties (dossier donnees/) :
  C-points-1.png (canal G : âge de naissance avant 1,8 Ga, 1 800 + 12 × G Ma), C-points-2.png
  (rangées scindées par bloc), rot-C.bin (rangées ajoutées : copies exactes jusqu'à 1,8 Ga),
  rot-A.bin (rotations de 1 800 à 4 500 Ma, pas de 10 Ma), A-h-NN.png (élévation, 3 instants
  par image, tous les 50 Ma), manifeste.json (segments.C.archeen, publie).

Usage : python3 archeen.py <donnees> [graine]
"""
import sys, json, pathlib, shutil, time
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage

ICI = pathlib.Path(__file__).resolve().parent
PREPA = ICI.parent
sys.path.insert(0, str(PREPA))
from cuire import xyz, qmul, qconj, qrot, coder, decoder, Grille, bruit_spherique

OUT = pathlib.Path(sys.argv[1])
T0 = time.time()
TA, TFIN, PAS_ROT, PAS_H, PAS_NAISS = 1800, 4500, 10, 50, 12
R_KM = 6371.0


def log(*a): print(f"[archéen {time.time()-T0:6.1f} s]", *a, flush=True)


# âge du noyau de chaque polygone de craton (Ma) ; absent : croûte paléoprotérozoïque (hors cratons)
AGES = {
    "Kaapvaal Craton": 3600, "Zimbabwe Craton": 3500, "Limpopo Belt": 2700, "Pilbara Craton": 3500,
    "Western Yilgarn Craton": 3000, "Eastern Yilgarn Craton": 2750,
    "Eastern Dharwar Craton": 2700, "Western Dharwar Craton": 3350, "Closepet Batholith": 2550, "Chuddapah Basin": 2600,
    "Bastar Craton": 3000, "Singhbhum Craton": 3450, "Bundelkhand Craton": 3300, "Southern Granulite Terrane": 2600,
    "Antongil Block": 3200, "Antenanarivo Block": 2550, "Himalayan Foreland Basin": 2500,
    "Wyoming Craton": 3300, "Medicine Hat Terrane": 2800, "North Atlantic Craton": 3750, "East Rae": 2900,
    "Nagssugtoqidian Mobile Belt": 2700, "Hearne Province": 2700, "Wawa-Abitibi Terrane": 2750,
    "Minnesota River Valley Terrane": 3500, "Grouse Creek Terrane": 2500,
    "Karelia Craton": 3100, "Kola Craton": 2900, "Volgo-Uralia Craton": 3000, "Ukranian Craton": 3300,
    "Voronezh Massif": 3000,
    "Tungus Province": 2600, "Magan Terrane": 2900, "Aldan Shield": 3300, "Stanovoi Belt": 2800,
    "Longgang Block": 3500, "Yinshan Block": 2700, "Nangrim Block": 2500, "Yanshan Fold Belt": 2500,
    "Eastern Yangtze Craton": 2900, "Sichuan Basin": 2400,
    "Tanzania Craton": 2800, "Uganda Craton": 2700, "Rwenzori Block": 2600, "Gabon Craton": 3000,
    "Angolan Shield": 2900, "Kasai Craton": 3300, "Cuvette Centrale": 2600, "Embomou Craton": 2900,
    "Reguibat Rise": 3000, "Kenema-Man Craton": 3500,
    "Saõ Francisco Craton": 3300, "Central Amazonian Belt": 2800, "Gawler Craton": 2550, "Pine Creek Inlier": 2500,
    "LATEA Metacraton": 2500, "Murzuq Craton": 2400,
}
# noyaux les plus anciens (lat, lon actuels, rayon km, âge Ma)
NOYAUX = [(65.1, -50.0, 130, 3810, "Isua"), (41.1, 123.0, 120, 3800, "Anshan"), (-26.5, 116.0, 150, 3700, "Narryer"),
          (-26.5, 31.3, 110, 3660, "gneiss ancien du Swaziland"), (-25.9, 31.0, 90, 3550, "Barberton")]
# blocs : déplacés d'un seul tenant avant 1,8 Ga
BLOCS = {
    "KAAP": ["Kaapvaal Craton", "Zimbabwe Craton", "Limpopo Belt"], "PILB": ["Pilbara Craton"],
    "YILG": ["Western Yilgarn Craton", "Eastern Yilgarn Craton"],
    "DHAR": ["Eastern Dharwar Craton", "Western Dharwar Craton", "Closepet Batholith", "Chuddapah Basin",
             "Southern Granulite Terrane", "Antongil Block", "Antenanarivo Block"],
    "SING": ["Singhbhum Craton", "Bastar Craton", "Bundelkhand Craton", "Himalayan Foreland Basin"],
    "WYOM": ["Wyoming Craton", "Medicine Hat Terrane", "Grouse Creek Terrane"],
    "NATL": ["North Atlantic Craton", "Nagssugtoqidian Mobile Belt"],
    "RAEO": ["East Rae", "Hearne Province", "Wawa-Abitibi Terrane", "Minnesota River Valley Terrane"],
    "BALT": ["Karelia Craton", "Kola Craton"], "SARM": ["Volgo-Uralia Craton", "Ukranian Craton", "Voronezh Massif"],
    "SIBE": ["Tungus Province", "Magan Terrane", "Aldan Shield", "Stanovoi Belt"],
    "NCHI": ["Longgang Block", "Yinshan Block", "Nangrim Block", "Yanshan Fold Belt"],
    "YANG": ["Eastern Yangtze Craton", "Sichuan Basin"],
    "CONG": ["Tanzania Craton", "Uganda Craton", "Rwenzori Block", "Gabon Craton", "Angolan Shield", "Kasai Craton",
             "Cuvette Centrale", "Embomou Craton"],
    "WAFR": ["Reguibat Rise", "Kenema-Man Craton"], "SFRA": ["Saõ Francisco Craton"], "AMAZ": ["Central Amazonian Belt"],
    "GAWL": ["Gawler Craton", "Pine Creek Inlier"], "SAHA": ["LATEA Metacraton", "Murzuq Craton"],
}
# réunions : (nom, ancre, membres, début, fin) — fenêtre où le bloc est assemblé (Ma) ; rampes de 150 Ma
REUNIONS = [("Vaalbara", "KAAP", ["PILB"], 3500, 2800), ("Ur", "KAAP", ["DHAR", "SING"], 3150, 2800),
            ("Kenorland", "RAEO", ["NATL", "BALT", "WYOM"], 2650, 2150)]
RAMPE = 150.0


def ss(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)


def q_axe(e, ang):
    e = np.asarray(e, float); e = e / np.linalg.norm(e)
    return np.concatenate([e * np.sin(ang / 2), [np.cos(ang / 2)]])


def q_entre(a, b):
    """Rotation la plus courte qui porte le vecteur unitaire a sur b."""
    c = np.cross(a, b); s = np.linalg.norm(c); d = float(np.dot(a, b))
    if s < 1e-12: return np.array([0, 0, 0, 1.0])
    return q_axe(c / s, np.arctan2(s, d))


def slerp_id(q, w):
    """slerp de l'identité (w = 0) vers q (w = 1)."""
    q = q if q[3] >= 0 else -q
    ang = 2 * np.arccos(np.clip(q[3], -1, 1))
    if ang < 1e-9: return np.array([0, 0, 0, 1.0])
    return q_axe(q[:3] / np.linalg.norm(q[:3]), ang * w)


def main():
    graine = int(sys.argv[2]) if len(sys.argv) > 2 else 7
    man = json.loads((OUT / "manifeste.json").read_text()); S = man["segments"]["C"]
    orig = ICI / "origine"; orig.mkdir(exist_ok=True)
    for f in ("C-points-1.png", "C-points-2.png"):
        if not (orig / f).exists(): shutil.copy(OUT / f, orig / f)
    nC = S.get("archeen", {}).get("rangeesCao", S["rangees"])
    p1 = np.asarray(Image.open(orig / "C-points-1.png")).astype(np.int64).copy()
    p2 = np.asarray(Image.open(orig / "C-points-2.png")).astype(np.int64).copy()
    QC = np.fromfile(OUT / "rot-C.bin", "<i2").reshape(-1, S["cols"], 4)[:nC].copy()
    g = Grille(1440); Hh, Ww = g.H, g.W
    lat0 = np.concatenate([g.lat, g.lat]).ravel(); lon0 = np.concatenate([g.lon, g.lon]).ravel()
    drap = p1[..., 2].ravel(); code = p2[..., 2].ravel(); row = (p2[..., 0] + 256 * p2[..., 1]).ravel()
    vivant = ((drap & 2) > 0) & (code == 255)
    I = np.where(vivant)[0]; n = len(I); log(f"{n} morceaux de croûte présents à 1,8 Ga, {len(np.unique(row[I]))} rangées")
    V0 = xyz(lat0[I], lon0[I])

    # ---------------------------------------------------------------- âges
    ci = np.asarray(Image.open(ICI / "provinces" / "cratons-index.png")).astype(np.int64)
    tab = json.loads((ICI / "provinces" / "cratons-table.json").read_text()); noms = [l[1] for l in tab["lignes"]]
    jj = np.clip(((90 - lat0[I]) * 4).astype(int), 0, Hh - 1); ii = np.clip(((lon0[I] + 180) * 4).astype(int), 0, Ww - 1)
    kpoly = ci[jj, ii]
    nomP = np.array([noms[k - 1] if k > 0 else "" for k in kpoly])
    ageC = np.array([AGES.get(x, 0) for x in nomP], float)
    estC = ageC > 0
    nz = bruit_spherique(V0, graine=31).astype(float)
    nz2 = bruit_spherique(V0, graine=47).astype(float)
    # distance au bord de son craton (km), sur la grille actuelle
    lab = np.zeros((Hh, Ww), np.int64); lab[jj[estC], ii[estC]] = kpoly[estC]
    dbord = np.zeros(n)
    for k in np.unique(kpoly[estC]):
        m = lab == k
        dt = ndimage.distance_transform_edt(m) * 0.25 * 111.0
        sel = estC & (kpoly == k); dbord[sel] = dt[jj[sel], ii[sel]]
    # cœur au plein âge : distance au bord rapportée à la plus grande du craton (petits cratons compris)
    dmax = np.zeros(n)
    for k in np.unique(kpoly[estC]):
        sel = estC & (kpoly == k); dmax[sel] = dbord[sel].max()
    s = np.clip(dbord / np.clip(0.7 * dmax, 30, 250) + 0.2 * nz, 0, 1)
    delta = np.minimum(0.35 * (ageC - 1840), 500)
    naiss = np.where(estC, ageC - delta * (1 - s), 0.0)
    for la, lo, r, a, nm in NOYAUX:
        d = np.degrees(np.arccos(np.clip(V0 @ xyz(la, lo), -1, 1))) * 111.2
        m = estC & (d < r * (1 + 0.25 * nz2)); naiss[m] = np.maximum(naiss[m], a - 60 * d[m] / r)
        log(f"noyau {nm} : {int(m.sum())} points, {a} Ma")
    # hors cratons : accrétion paléoprotérozoïque, de 2 250 Ma au contact d'un craton à 1 840 Ma loin
    arbreC = cKDTree(V0[estC]); dC, kC = arbreC.query(V0[~estC], workers=-1)
    dCk = 2 * np.arcsin(np.clip(dC / 2, 0, 1)) * R_KM
    naiss[~estC] = np.clip(2250 - 0.45 * dCk + 90 * nz[~estC], 1840, 2250)
    naiss = np.maximum(naiss, 1840)
    log(f"âges : cratons {int(estC.sum())} points ; plus vieux {naiss.max():.0f} Ma ; "
        f"présents à 3 Ga {int((naiss >= 3000).sum())}, à 2,5 Ga {int((naiss >= 2500).sum())}")

    # ---------------------------------------------------------------- blocs
    bnoms = list(BLOCS); nom2b = {x: b for b, L in BLOCS.items() for x in L}
    bloc = np.full(n, -1)
    for k_, x in enumerate(nomP):
        if x in nom2b: bloc[k_] = bnoms.index(nom2b[x])
    a_ = bloc >= 0
    # le reste suit le craton le plus proche (même rangée de préférence)
    arbre = cKDTree(V0[a_]); _, kk = arbre.query(V0[~a_], workers=-1)
    bloc[~a_] = bloc[a_][kk]
    rI = row[I]
    for r in np.unique(rI):
        m = (rI == r) & ~a_
        if not m.any(): continue
        mr = (rI == r) & a_
        if mr.any():
            t_ = cKDTree(V0[mr]); d_, k2 = t_.query(V0[m], workers=-1)
            proche = d_ < 0.25            # ≈ 1 600 km
            idx = np.where(m)[0]; bloc[idx[proche]] = bloc[mr][k2[proche]]
    NB = len(bnoms)
    log("blocs : " + ", ".join(f"{b} {int((bloc == k).sum())}" for k, b in enumerate(bnoms)))

    # positions à 1,8 Ga
    q1800 = QC[rI, -1].astype(np.float64) / 32767
    X18 = qrot(q1800, V0); X18 /= np.linalg.norm(X18, axis=1, keepdims=True)

    # ---------------------------------------------------------------- cinématique (hypothèse)
    TT = np.arange(TA, TFIN + 1, PAS_ROT, dtype=float)
    rng = np.random.default_rng(graine)
    # en remontant le temps, les blocs de Nuna en cours d'assemblage (2,0–1,8 Ga) s'écartent : dilatation
    # depuis le barycentre de la croûte de 1,8 Ga (chaque bloc s'en éloigne de 0,6 fois sa distance
    # angulaire, en ≈ 250 Ma : les voisins ne se traversent pas), puis une lente errance (0,03–0,06°/Ma)
    cg = X18.mean(0); cg /= np.linalg.norm(cg)
    poles = np.zeros((NB, 3)); theta = np.zeros(NB)
    for b in range(NB):
        cb_ = X18[bloc == b].mean(0); cb_ /= np.linalg.norm(cb_)
        ax = np.cross(cg, cb_); sn = np.linalg.norm(ax)
        poles[b] = ax / sn if sn > 1e-9 else [1, 0, 0]; theta[b] = 0.6 * np.arctan2(sn, cg @ cb_)
    poles2 = rng.normal(size=(NB, 3)); poles2 /= np.linalg.norm(poles2, axis=1, keepdims=True)
    omega2 = np.radians(rng.uniform(0.03, 0.06, NB)) * rng.choice([-1, 1], NB)

    def derive(b, t):
        u = t - TA
        return qmul(q_axe(poles2[b], omega2[b] * max(u - 250, 0) ** 1.0 if u > 250 else 0.0),
                    q_axe(poles[b], theta[b] * (1 - np.exp(-u / 250.0))))

    # assemblage : chaque membre est porté contre les cratons-clés déjà posés (repère de 1,8 Ga) : le
    # craton qui donne son nom à la réunion touche franchement (3 % de ses points à moins de 30 km)
    CLES = {"KAAP": ["Kaapvaal Craton"], "PILB": ["Pilbara Craton"], "DHAR": ["Western Dharwar Craton", "Eastern Dharwar Craton"],
            "SING": ["Singhbhum Craton"], "RAEO": ["East Rae"], "NATL": ["North Atlantic Craton"],
            "BALT": ["Karelia Craton", "Kola Craton"], "WYOM": ["Wyoming Craton"]}
    def cle(b, tm):
        # cœur du craton-clé : ses points à moins de 300 km de son centre actuel
        m = (bloc == b) & np.isin(nomP, CLES.get(bnoms[b], list(BLOCS[bnoms[b]])))
        c = V0[m].mean(0); c /= np.linalg.norm(c)
        return m & (naiss >= tm) & (V0 @ c > np.cos(300 / R_KM))
    P = {}
    for nom, ancre, membres, deb, fin in REUNIONS:
        ia = bnoms.index(ancre); tm = 0.5 * (deb + fin)
        place = X18[cle(ia, tm)]
        for nr, an, ms, *_ in REUNIONS:
            if an != ancre or nr == nom: continue
            for mb in ms:
                if (ancre, mb) in P:
                    ib = bnoms.index(mb); k_ = cle(ib, tm)
                    place = np.vstack([place, qrot(np.broadcast_to(P[(ancre, mb)], (int(k_.sum()), 4)), X18[k_])])
        for mb in membres:
            ib = bnoms.index(mb); pts = X18[cle(ib, tm)]
            ca = place.mean(0); ca /= np.linalg.norm(ca)
            cb = pts.mean(0); cb /= np.linalg.norm(cb)
            # direction des cratons posés vers le membre (son cap à 1,8 Ga), distance cherchée par dichotomie
            axe = np.cross(ca, cb); axe /= np.linalg.norm(axe)
            arbreP = cKDTree(place)
            def poser(delta):
                tgt = qrot(q_axe(axe, delta), ca)
                q = q_entre(cb, tgt)
                return q, qrot(np.broadcast_to(q, (len(pts), 4)), pts)
            lo_, hi_ = 0.0, np.pi * 0.9
            for _ in range(40):
                mid = 0.5 * (lo_ + hi_); q, x = poser(mid)
                d = arbreP.query(x, workers=-1)[0] * R_KM
                if (d < 30).mean() >= 0.03: lo_ = mid
                else: hi_ = mid
            q, x = poser(lo_)
            P[(ancre, mb)] = q; place = np.vstack([place, x])
            log(f"{nom} : {mb} posé contre {ancre} (rotation {np.degrees(2*np.arccos(min(abs(q[3]),1))):.0f}°)")

    def poids(t, deb, fin):
        return float(ss(deb + RAMPE, deb, t) * ss(fin - RAMPE, fin, t))

    D = np.zeros((NB, len(TT), 4))
    for b in range(NB):
        for k, t in enumerate(TT):
            q = derive(b, t)
            for nom, ancre, membres, deb, fin in REUNIONS:
                w = poids(t, deb, fin)
                if bnoms[b] in membres and w > 0:
                    # hors de la fenêtre, le membre dérive seul ; dedans, il est porté contre l'ancre
                    q1 = qmul(derive(bnoms.index(ancre), t), P[(ancre, bnoms[b])])
                    q = qmul(q, slerp_id(qmul(qconj(q), q1), w))
            D[b, k] = q
    # continuité d'orientation des quaternions
    for b in range(NB):
        for k in range(1, len(TT)):
            if np.dot(D[b, k], D[b, k - 1]) < 0: D[b, k] = -D[b, k]

    # chevauchements hors réunions (diagnostic)
    def positions(t):
        k = int(round((t - TA) / PAS_ROT)); return qrot(D[bloc, k], X18)
    sous = np.arange(n)[::3]
    chev = []
    for t in np.arange(1850, 3851, 50):
        al = sous[naiss[sous] >= t]
        if len(al) < 10: continue
        x = positions(t)[al]; tr = cKDTree(x); pr = tr.query_pairs(40 / R_KM, output_type="ndarray")
        if len(pr) == 0: chev.append((t, 0)); continue
        diff = bloc[al][pr[:, 0]] != bloc[al][pr[:, 1]]
        chev.append((t, int(diff.sum())))
    log("paires de points de blocs différents à moins de 40 km : " + ", ".join(f"{t:.0f}:{c}" for t, c in chev if c))


    # ---------------------------------------------------------------- vérification (approchée) des réunions (C35)
    def verifier():
        from scipy import ndimage as nd
        REF = {"Kaapvaal": (-26.8, 26.7), "Pilbara": (-21.8, 118.1), "Dharwar": (16.5, 76.0), "Singhbhum": (21.8, 85.7),
               "Wyoming": (44.6, -107.7), "Carélie": (64.2, 31.8), "Atlantique Nord": (64.0, -44.0), "Rae oriental": (79.3, -35.9)}
        dref = {k: np.degrees(np.arccos(np.clip(V0 @ xyz(*v), -1, 1))) * 111.2 for k, v in REF.items()}
        def blocs(t, noms):
            x = positions(t); al = naiss >= t + 10
            jx, ix = g.indices(x[al]); m = np.zeros((Hh, Ww), bool); m[jx, ix] = True
            m = nd.binary_closing(m, iterations=1)
            lab_, _ = nd.label(m, structure=np.ones((3, 3)))
            out = {}
            for k in noms:
                sel = al & (dref[k] < 250)
                if sel.sum() < 20: out[k] = None; continue
                jj_, ii_ = g.indices(x[sel]); ids, nb = np.unique(lab_[jj_, ii_], return_counts=True)
                c = x[sel].mean(0); out[k] = (int(ids[np.argmax(nb)]), c / np.linalg.norm(c))
            return out
        ens = lambda b: all(v is not None for v in b.values()) and len({v[0] for v in b.values()}) == 1
        def ecart(b, a, c):
            if b[a] is None or b[c] is None: return np.inf
            return np.degrees(np.arccos(np.clip(b[a][1] @ b[c][1], -1, 1))) * 111.2
        for nom, noms, a_, b_, av, ap in (("Vaalbara", ("Kaapvaal", "Pilbara"), 3600, 2800, 3900, (2200, "Kaapvaal", "Pilbara")),
                                          ("Ur", ("Kaapvaal", "Pilbara", "Dharwar", "Singhbhum"), 3200, 2800, 3500, None),
                                          ("Kenorland", ("Wyoming", "Carélie", "Atlantique Nord", "Rae oriental"), 2700, 2100, 2900, (1900, "Wyoming", "Carélie"))):
            vus = [int(t) for t in np.arange(a_, b_ - 1, -50.0) if ens(blocs(t, noms))]
            d_ = f"{nom} : réunie {vus[:1]}..{vus[-1:]} ({len(vus)}) ; avant {av} : {'ensemble ✗' if ens(blocs(av, noms)) else 'non'}"
            if ap: d_ += f" ; {ap[1]}–{ap[2]} à {ap[0]} : {ecart(blocs(ap[0], ap[1:]), ap[1], ap[2]):.0f} km"
            b3 = blocs(0.5 * (a_ + b_), noms); d_ += " ; milieu : " + ", ".join(f"{k} {'absent' if v is None else v[0]}" for k, v in b3.items())
            log(d_)
    verifier()
    import os
    if os.environ.get("ARCH_VERIF"): return

    # ---------------------------------------------------------------- rangées scindées par bloc
    rows_new = rI.copy(); ajout = []          # (rangée d'origine, bloc)
    prim = {}
    for r in np.unique(rI):
        m = rI == r; bc = np.bincount(bloc[m], minlength=NB); prim[r] = int(np.argmax(bc))
        for b in np.where(bc > 0)[0]:
            if b == prim[r]: continue
            ajout.append((r, b)); rows_new[m & (bloc == b)] = nC + len(ajout) - 1
    nR = nC + len(ajout)
    log(f"rangées : {nC} + {len(ajout)} scindées par bloc")
    QCx = np.concatenate([QC, np.stack([QC[r] for r, _ in ajout])]) if ajout else QC
    blocR = np.full(nR, -1); src = np.arange(nR)
    for r, b in prim.items(): blocR[r] = b
    for k, (r, b) in enumerate(ajout): blocR[nC + k] = b; src[nC + k] = r
    QA = np.zeros((nR, len(TT), 4), np.int16); QA[:, :, 3] = 32767
    for r in range(nR):
        q0 = QCx[r, -1].astype(np.float64) / 32767
        if blocR[r] < 0:
            QA[r] = np.broadcast_to(QCx[r, -1], QA[r].shape); continue
        q = qmul(D[blocR[r]], np.broadcast_to(q0, (len(TT), 4)))
        q = np.where(q[:, 3:4] < 0, -q, q)
        QA[r] = np.round(np.clip(q, -1, 1) * 32767).astype(np.int16)
        QA[r, 0] = QCx[r, -1]                                   # raccord exact à 1,8 Ga
    QCx.astype("<i2").tofile(OUT / "rot-C.bin"); QA.astype("<i2").tofile(OUT / "rot-A.bin")

    # ---------------------------------------------------------------- relief (hypothèse)
    h18 = decoder(np.asarray(Image.open(OUT / S["meca"]["fichiers"][-1]))[..., (S["meca"]["n"] - 1) % 3].astype(np.int64)).ravel()
    cle18 = np.asarray(Image.open(OUT / S["meca"]["fichiers"][-1]))[..., (S["meca"]["n"] - 1) % 3].copy()
    harch = -210 + 200 * nz2 + 110 * bruit_spherique(V0, graine=53)
    # chaînes de collision : simulation vers le présent, pas de 10 Ma, sur un point sur trois
    Hor = np.zeros(n); dprec = np.full(n, np.inf); hist = {}
    temps = np.arange(3900, TA - 1, -10, dtype=float)
    for t in temps:
        al = np.where(naiss >= t)[0]
        if len(al) < 10: continue
        su = al[::3]
        x = positions(t)
        dmin = np.full(n, np.inf)
        for b in np.unique(bloc[su]):
            mine = su[bloc[su] == b]; autres = su[bloc[su] != b]
            if len(autres) == 0: continue
            d_, _ = cKDTree(x[autres]).query(x[mine], workers=-1); dmin[mine] = 2 * np.arcsin(np.clip(d_ / 2, 0, 1)) * R_KM
        # au contact et en rapprochement (ou au contact depuis moins de 30 Ma)
        rap = dmin < dprec - 0.5
        pousse = np.where(rap & np.isfinite(dmin), np.exp(-(dmin / 280.0) ** 2), 0.0)
        Hor[su] = Hor[su] * np.exp(-10 / 60.0) + 60 * 10 * pousse[su]
        Hor = np.minimum(Hor, 2800); dprec[su] = dmin[su]
        if (t - TA) % PAS_H == 0:
            # lissage : moyenne sur ≈ 120 km des points du même bloc, étendue à tous les points
            hs = np.zeros(n)
            for b in np.unique(bloc[al]):
                mb = al[bloc[al] == b]; sb = su[bloc[su] == b]
                if len(sb) == 0: continue
                kq = min(16, len(sb)); d_, v_ = cKDTree(x[sb]).query(x[mb], k=kq, workers=-1)
                if kq == 1: d_, v_ = d_[:, None], v_[:, None]
                wq = np.exp(-(d_ * R_KM / 80.0) ** 2) + 1e-9
                hs[mb] = (Hor[sb][v_] * wq).sum(1) / wq.sum(1)
            hist[int(t)] = hs
    imgs = []; ts = list(range(TA, TFIN + 1, PAS_H)); N2 = len(lat0)
    for t in ts:
        w = ss(TA, 2100, t)
        hor = hist.get(t, np.zeros(n))
        h = (1 - w) * h18[I] + w * (harch + hor)
        el = np.full(N2, -9000.0); el[I] = h
        c = coder(el)
        if t == TA: c = cle18.ravel().copy()                     # raccord exact avec la mécanique
        imgs.append(c.reshape(2 * Hh, Ww))
        if t % 500 == 0 or t in (1800, 1850, 2700, 3000, 3500):
            vis = naiss >= t; e_ = decoder(c.ravel()[I][vis].astype(np.int64))
            ww = np.cos(np.radians(lat0[I][vis])) * (np.radians(0.25) * R_KM) ** 2
            log(f"{t} Ma : croûte {ww.sum()/(4*np.pi*R_KM**2)*100:.1f} % du globe, émergée {ww[e_ > 0].sum()/(4*np.pi*R_KM**2)*100:.2f} %, "
                f"max {e_.max() if len(e_) else 0:.0f} m")
    fichiers = []
    for f in (OUT).glob("A-h-*.png"): f.unlink()
    for k in range(0, len(imgs), 3):
        trio = imgs[k:k + 3] + [imgs[-1]] * (3 - len(imgs[k:k + 3]))
        nom = f"A-h-{k // 3:02d}.png"; fichiers.append(nom)
        Image.fromarray(np.stack(trio, -1), "RGB").save(OUT / nom, optimize=True)

    # ---------------------------------------------------------------- points
    p1f = p1.reshape(-1, 3); p2f = p2.reshape(-1, 3)
    p1f[I, 1] = np.clip(np.round((naiss - TA) / PAS_NAISS), 1, 255)
    p2f[I, 0] = rows_new & 255; p2f[I, 1] = rows_new >> 8
    Image.fromarray(p1f.reshape(p1.shape).astype(np.uint8), "RGB").save(OUT / "C-points-1.png", optimize=True)
    Image.fromarray(p2f.reshape(p2.shape).astype(np.uint8), "RGB").save(OUT / "C-points-2.png", optimize=True)
    S["rangees"] = int(nR)
    S["archeen"] = {"t0": TA, "t1": TFIN, "rot": "rot-A.bin", "pasRot": PAS_ROT, "cols": len(TT), "rangeesCao": int(nC),
                    "pasNaissance": PAS_NAISS, "graine": graine,
                    "meca": {"t0": TA, "pas": PAS_H, "n": len(ts), "fichiers": fichiers},
                    "reunions": [[a, b, c] for a, _, _, b, c in REUNIONS]}
    src_ = "Hasterok et al. 2022, Earth-Science Reviews 231, 104069 (cratons) ; avant 1,8 Ga : hypothèse"
    if src_ not in man["sources"]: man["sources"].append(src_)
    man["publie"] = TFIN
    (OUT / "manifeste.json").write_text(json.dumps(man, ensure_ascii=False, indent=0))
    log("fin")


if __name__ == "__main__":
    main()
