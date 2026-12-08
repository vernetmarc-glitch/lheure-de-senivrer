"""Assemble les coupes calculées (geodyn.py) en paquet publié pour la page : carte des Alpes
(≈ 800 km) et coupes, une image par million d'années.

La carte est faite des coupes : chaque point de la carte est rapporté à l'arc alpin actuel
(front pennique simplifié) par sa position le long de l'arc (s) et sa distance à l'arc (n,
positive côté Adria) ; son altitude et son fragment sont lus dans les coupes voisines à
l'abscisse x_front + n, interpolées linéairement le long de l'arc. Cadre lié à l'Europe.
Hypothèse signalée : la géométrie en plan de l'arc est celle d'aujourd'hui à tous les instants
(la rotation de l'Adria et le déplacement de la Corse-Sardaigne viendront avec les fichiers
GPlates de van Hinsbergen et al. 2020).

Usage : python3 carte.py coupes.json <dossier des .npz> <dossier donnees>
"""
import gzip, json, os, sys
import numpy as np

FRAGMENTS = [
    {"id": 1, "nom": "Europe", "couleur": "#b9a48a"},
    {"id": 2, "nom": "Valais", "couleur": "#8fa3ad"},
    {"id": 3, "nom": "Briançonnais", "couleur": "#c98f6b"},
    {"id": 4, "nom": "océan liguro-piémontais", "couleur": "#4f7f6a"},
    {"id": 5, "nom": "Adria", "couleur": "#d7b26c"},
    {"id": 6, "nom": "sédiments de la chaîne", "couleur": "#c9b791"},
    {"id": 7, "nom": "ophiolites", "couleur": "#6f8f7c"},
]
VOILE_KM = 2.0
PREPARE = None          # cache des coupes préparées (choisir.py)
BASSINS = True          # bassins hors des coupes (paleogeo.py) ; False : carte des seules coupes
LITHOLOGIES = [
    {"id": 1, "nom": "sédiments", "couleur": "#e8d49a"},
    {"id": 2, "nom": "croûte supérieure", "couleur": "#c47f5a"},
    {"id": 3, "nom": "croûte inférieure", "couleur": "#8c5a6e"},
    {"id": 4, "nom": "manteau lithosphérique", "couleur": "#4e6b52"},
    {"id": 5, "nom": "asthénosphère", "couleur": "#2f3d48"},
    {"id": 6, "nom": "croûte océanique", "couleur": "#2c8c86"},
    {"id": 7, "nom": "serpentinites", "couleur": "#9fd3a0"},
]


def km_local(lon, lat, o):
    return ((np.asarray(lon) - o[0]) * 111.32 * np.cos(np.radians(o[1])), (np.asarray(lat) - o[1]) * 110.57)


def projette(px, py, ax, ay):
    """Abscisse curviligne s et distance signée n (positive à droite du sens de l'arc) au plus proche point."""
    best = np.full(px.shape, np.inf)
    S = np.zeros(px.shape)
    Nn = np.zeros(px.shape)
    s0 = 0.0
    for k in range(len(ax) - 1):
        dx, dy = ax[k + 1] - ax[k], ay[k + 1] - ay[k]
        L = np.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        u = (px - ax[k]) * ux + (py - ay[k]) * uy
        premier, dernier = k == 0, k == len(ax) - 2
        uc = np.clip(u, -np.inf if premier else 0, np.inf if dernier else L)
        qx, qy = ax[k] + uc * ux, ay[k] + uc * uy
        d = np.hypot(px - qx, py - qy)
        n = (px - ax[k]) * uy - (py - ay[k]) * ux          # à droite du sens de parcours
        m = d < best
        best[m], S[m], Nn[m] = d[m], s0 + uc[m], np.sign(n[m]) * d[m]
        s0 += L
    return S, Nn


def lisse(A, sig):
    """Flou gaussien séparable (sig en pixels), bords répétés."""
    r = int(3 * sig) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum()
    B = np.pad(A, r, mode="edge")
    B = np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 0, B)
    return np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 1, B)


def realisations(configs):
    """Hypothèse signalée : quelle réalisation du modèle est publiée pour chaque coupe, et pourquoi."""
    def un(nom, c):
        kf = c.get("Kf", 4e-6)
        dep = "érodé déposé dans les bassins de son versant" if c.get("depot_bassins") else "érodé réparti dans les bassins marins"
        if c.get("kd_mer"):
            dep += f", transport sous la mer {c['kd_mer']:g} m²/an"
        if c.get("apport_m_an"):
            dep += (f", apport axial de sédiments {c['apport_m_an'] * 1000:g} mm/an dans les bassins"
                    + (f" à partir de {-c['apport_debut_ma']:g} Ma" if c.get("apport_debut_ma") is not None else ""))
        if c.get("plaine_europe_m"):
            dep += (f", avant-pays européen comblé jusqu'à {c['plaine_europe_m']:g} m (niveau de base du fleuve axial) "
                    f"après {-c.get('plaine_debut_ma', 0):g} Ma (hypothèse)")
        if c.get("phi_sed") and c["phi_sed"][1] < 10:
            dep += f", décollement faible dans la couverture ({c['phi_sed'][0]:g}° → {c['phi_sed'][1]:g}°)"
        if c.get("rupture2_ma") is not None:
            dep += (f", second détachement du panneau européen sous la chaîne à {-c['rupture2_ma']:g} Ma, dès "
                    f"{c.get('rupture2_prof_km', 80):g} km de profondeur (Lippitsch et al. 2003 ; Fox et al. 2015 ; hypothèse)")
        return f"{nom} : Kf {kf * 1e6:.2f} × 10⁻⁶ m^0,2/an, graine {c.get('graine', 0)}, {dep}".replace(".", ",")
    return ("Réalisations publiées : à 10 km de maille, le calcul dépend fortement du bruit initial des marqueurs (la "
            "même physique donne des chaînes de 2 à 8 km selon le tirage). Pour chaque coupe, on publie, parmi les "
            "tirages calculés (plusieurs graines et plusieurs valeurs de l'érodabilité Kf), celui qui respecte le mieux la convergence, la fermeture de "
            "l'océan et les altitudes publiées — un choix, pas une prédiction. " + " ; ".join(un(n, c) for n, c in configs.items()) + ".")


def main(cfgf, dsim, dout):
    cfg = json.load(open(cfgf))
    o = cfg["carte"]["origine"]
    ax, ay = km_local(*np.array(cfg["arc"]).T, o)
    c = cfg["carte"]
    nx, ny, pas = c["nx"], c["ny"], c["pas_km"]
    X, Y = np.meshgrid(c["x0_km"] + np.arange(nx) * pas, c["y0_km"] + np.arange(ny) * pas)
    S, Nn = projette(X, Y, ax, ay)
    coupes, meta_coupes, suivi, configs = [], [], {}, {}
    for cp in cfg["coupes"]:
        if PREPARE is not None and cp["nom"] in PREPARE:        # choisir.py : coupe déjà préparée
            cc_, mc_, su_, co_ = PREPARE[cp["nom"]]
            coupes.append(cc_); meta_coupes.append(dict(mc_)); suivi[cp["nom"]] = su_; configs[cp["nom"]] = co_
            continue
        d = np.load(os.path.join(dsim, cp["nom"] + ".npz"))
        img, topo, T = d["image"].copy(), d["topo"], d["t"]
        # demi-mailles d'affichage sans marqueur : matériau dominant de la maille du modèle qui les contient
        nt_, nz_, nx_ = img.shape
        bl = img[:, : nz_ // 2 * 2, : nx_ // 2 * 2].reshape(nt_, nz_ // 2, 2, nx_ // 2, 2).transpose(0, 1, 3, 2, 4).reshape(nt_, nz_ // 2, nx_ // 2, 4)
        dom_ = np.zeros(bl.shape[:3], np.uint8) + 255
        for q4 in range(4):
            v = bl[..., q4]
            dom_ = np.where((dom_ == 255) & (v != 255), v, dom_)
        rempli = np.repeat(np.repeat(dom_, 2, axis=1), 2, axis=2)
        sub = img[:, : nz_ // 2 * 2, : nx_ // 2 * 2]
        img[:, : nz_ // 2 * 2, : nx_ // 2 * 2] = np.where(sub == 255, rempli, sub)
        pas_s = float(d["pas_km"])
        p_r = pas_s / 2
        nxr = img.shape[2]
        xr = (np.arange(nxr) + 0.5) * p_r
        xs = np.arange(topo.shape[1]) * pas_s
        topo_r = np.array([np.interp(xr, xs, z) for z in topo])
        dom = img // 8
        roche = (img % 8) != 0
        itop = np.argmax(roche, axis=1)                          # (nt, nxr)
        dsurf = np.take_along_axis(dom, itop[:, None, :], 1)[:, 0, :]
        # fragment d'une colonne : celui de la roche sous un voile de sédiments de la chaîne de moins
        # de 2 km (une plaque recouverte de quelques centaines de mètres de dépôts reste cette plaque)
        socle = roche & (dom != 6)
        isoc = np.argmax(socle, axis=1)
        voile = socle.any(axis=1) & ((isoc - itop) * p_r <= VOILE_KM)
        dsoc = np.take_along_axis(dom, isoc[:, None, :], 1)[:, 0, :]
        dsurf = np.where(voile, dsoc, dsurf)
        # Téthys ouverte : fond à plus de 1 000 m sous la mer sur un socle océanique, quelle que soit
        # l'épaisseur des sédiments qui le couvrent (un océan drapé de boues reste un océan)
        dsurf = np.where(socle.any(axis=1) & (dsoc == 4) & (topo_r < -1000), 4, dsurf)
        # plancher océanique à moins de 1 000 m sous la mer, ou émergé : ce n'est plus l'océan ouvert mais ses
        # restes charriés sur les marges, les ophiolites (Chenaillet, Viso, Zermatt) ; fragment à part
        dsurf = np.where((dsurf == 4) & (topo_r >= -1000), 7, dsurf)
        # front de la chaîne aujourd'hui : bord européen des unités penniques affleurantes, cherché
        # entre l'Europe suivie et le Briançonnais suivi (à défaut : Briançonnais suivi)
        su0 = json.loads(str(d["suivi"]))
        xb = su0.get("Briançonnais", [np.nan])[-1]
        xe = su0.get("Europe", [np.nan])[-1]
        lo = xe if np.isfinite(xe) else 0.0
        penn = np.isin(dsurf[-1], (2, 3, 4, 7)) & (xr >= lo) & (xr <= (xb + 50 if np.isfinite(xb) else xr[-1]))
        xf = float(xr[np.argmax(penn)]) if penn.any() else (float(xb) if np.isfinite(xb) else float(xr[np.argmax(topo_r[-1])]))
        # Ancre mobile (07/12) : le front pennique d'aujourd'hui porte n = 0 ; aux instants passés, la coupe est
        # lue à x_front(t) + n, où x_front suit le marqueur Briançonnais — point matériel de la zone interne, qui
        # porte l'arc d'aujourd'hui. Sans cela, la coupe était lue au même x à tous les instants dans un cadre lié
        # à l'Europe : la chaîne du modèle, qui migre de ≈ 80 km vers l'Europe depuis l'Oligocène, passait à côté
        # du cadre et la carte montrait, à la place des Alpes, l'avant-fosse qui les précède (mer à −5 Ma dans
        # Belledonne). Le déplacement imposé reste celui de la reconstruction (D1) : seul le repère de lecture suit.
        anc = su0.get("Briançonnais") or su0.get("Europe")
        a_ = np.array([np.nan if v is None else float(v) for v in anc], float)
        ii_ = np.arange(a_.size)
        bons = np.isfinite(a_)
        a_ = np.interp(ii_, ii_[bons], a_[bons]) if bons.any() else np.zeros(a_.size)
        a_ = np.convolve(np.pad(a_, 2, mode="edge"), np.ones(5) / 5, "valid")      # lissage ±2 Ma
        xf_t = xf + (a_ - a_[-1])
        sx, sy = km_local(*cp["point_arc"], o)
        sk, _ = projette(np.array([sx]), np.array([sy]), ax, ay)
        # trace : normale à l'arc au point de la coupe, de n = −200 à +200 km
        k = int(np.searchsorted(np.cumsum(np.r_[0, np.hypot(np.diff(ax), np.diff(ay))]), sk[0]) - 1)
        k = min(max(k, 0), len(ax) - 2)
        ux, uy = ax[k + 1] - ax[k], ay[k + 1] - ay[k]
        L = np.hypot(ux, uy)
        nxv, nyv = uy / L, -ux / L
        trace = [[float(sx - 200 * nxv), float(sy - 200 * nyv)], [float(sx + 200 * nxv), float(sy + 200 * nyv)]]
        coupes.append(dict(s=float(sk[0]), xf=xf, xf_t=xf_t, xr=xr, topo=topo_r, dsurf=dsurf, img=img, T=T))
        meta_coupes.append(dict(nom=cp["nom"], fichier=f"coupe_{len(meta_coupes)}.bin.gz", nx=int(nxr), nz=int(img.shape[1]),
                                pas_km=p_r, z_haut_km=(20000.0 - float(d["mer_m"]) if "mer_m" in d else 19900.0) / 1000, x_front_km=xf,
                                x_front_t_km=[round(float(v), 2) for v in xf_t], s_km=float(sk[0]), trace=trace,
                                facteur_35=cp.get("facteur_35", 1.0), largeur_km=float(nxr * p_r)))
        configs[cp["nom"]] = json.loads(str(d["config"])) if "config" in d else dict(cp)
        su = json.loads(str(d["suivi"]))
        suivi[cp["nom"]] = {kk: [None if not np.isfinite(v) else round(float(v), 2) for v in vv] for kk, vv in su.items()}
        if PREPARE is not None:
            PREPARE[cp["nom"]] = (coupes[-1], dict(meta_coupes[-1]), suivi[cp["nom"]], configs[cp["nom"]])
    if dout is False:                                            # choisir.py : préparation seule
        return None
    T = coupes[0]["T"]
    nt = len(T)
    ordre = np.argsort([cc["s"] for cc in coupes])
    coupes = [coupes[i] for i in ordre]
    meta_coupes = [meta_coupes[i] for i in ordre]
    for i, m in enumerate(meta_coupes):
        m["fichier"] = f"coupe_{i}.bin.gz"
    # Raccord en plan par les traces : chaque point de la carte est rapporté à la droite de trace de
    # chaque coupe (abscisse n le long de la trace, distance d à la droite) ; l'altitude est la
    # moyenne des deux coupes dont les traces sont les plus proches, pondérée par 1/d² (exacte sur
    # chaque trace), le fragment celui de la trace la plus proche.
    Ns, Ds = [], []
    for m_ in meta_coupes:
        (xa, ya), (xb_, yb) = m_["trace"]
        ox, oy = 0.5 * (xa + xb_), 0.5 * (ya + yb)
        L_ = np.hypot(xb_ - xa, yb - ya)
        ux, uy = (xb_ - xa) / L_, (yb - ya) / L_
        Ns.append((X - ox) * ux + (Y - oy) * uy)
        Ds.append(np.abs(-(X - ox) * uy + (Y - oy) * ux) + 2.0 * np.maximum(np.abs(Ns[-1]) - 450, 0))
    Ns, Ds = np.array(Ns), np.array(Ds)
    if c.get("raccord", "arc") == "arc":
        # Raccord le long de l'arc (bandes en éventail) : chaque point est rapporté à l'arc actuel par son abscisse
        # curviligne s (lissée sur 40 km : à l'intérieur de l'arc, au-delà de son centre de courbure, le point le
        # plus proche saute d'un segment à l'autre) et sa distance signée n ; l'altitude est interpolée
        # linéairement en s entre les deux coupes voisines, chacune lue à n de son front. Les traces se croisent
        # dans la plaine du Pô : une pondération par distance aux traces y dessinait des étoiles.
        sk = np.array([m_["s_km"] for m_ in meta_coupes])
        Sl = lisse(S, 40.0 / pas)
        Wt = np.zeros((len(sk),) + S.shape)
        u = np.interp(Sl, sk, np.arange(len(sk)))
        i0 = np.clip(np.floor(u).astype(int), 0, len(sk) - 1); i1 = np.minimum(i0 + 1, len(sk) - 1); fr = u - i0
        for k_ in range(len(sk)):
            Wt[k_] = np.where(i0 == k_, 1 - fr, 0) + np.where((i1 == k_) & (i1 != i0), fr, 0)
        Wt /= Wt.sum(axis=0)
        # sur chaque trace et à moins de ~20 km d'elle, la coupe elle-même, lue le long de sa trace (la carte y est
        # exactement la coupe calculée) ; fondu gaussien vers le raccord en éventail
        Na = np.repeat(Nn[None], len(meta_coupes), axis=0)
        # (fondu doux aux extrémités de la trace : une coupure franche à ±230 km dessinait une couture)
        n_bas, n_haut = c.get("trace_n_km", [-230, 230])
        tau = np.clip(np.minimum(Ns - n_bas, n_haut - Ns) / 30.0, 0, 1)
        g = np.exp(-(Ds / 10.0) ** 2) * tau * tau * (3 - 2 * tau)
        reste = np.maximum(0.0, 1.0 - g.sum(axis=0))
        Wt = np.concatenate([Wt * reste, g]); Wt /= Wt.sum(axis=0)
        Ns = np.concatenate([Na, Ns])
    else:
        # pondération de Shepard sur toutes les traces (1/d³) : continue partout, exacte sur chaque trace
        Wt = 1.0 / np.maximum(Ds, 0.5) ** 3
        Wt /= Wt.sum(axis=0)
    c1 = np.argmax(Wt, axis=0)
    ii, jj = np.indices(S.shape)
    H = np.zeros((nt, ny, nx), np.int16)
    F = np.zeros((nt, ny, nx), np.uint8)
    for t in range(nt):
        hz, fz = [], []
        for k_, cc in enumerate(coupes + coupes if len(Ns) == 2 * len(coupes) else coupes):
            xq = cc["xf_t"][t] + Ns[k_]
            hz.append(np.interp(xq, cc["xr"], cc["topo"][t]))
            col = np.clip(np.round(xq / (cc["xr"][1] - cc["xr"][0]) - 0.5).astype(int), 0, len(cc["xr"]) - 1)
            fz.append(cc["dsurf"][t][col])
        hz, fz = np.array(hz), np.array(fz)
        h = (Wt * hz).sum(axis=0)
        f = fz[c1, ii, jj]
        H[t] = np.round(np.clip(h, -12000, 12000)).astype(np.int16)
        F[t] = f
    # bassins hors des coupes (mer liguro-provençale, golfe du Pô, Adriatique, Apennins) : paleogeo.py
    hyp_bassins, DOMAINES = [], None
    f_reel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reel", "etopo1_cadre.npz")
    if os.path.exists(f_reel) and BASSINS:
        import paleogeo
        H, F, hyp_bassins, dom_ = paleogeo.appliquer(T, H, F, dict(c, origine=o), np.load(f_reel), np.c_[ax, ay])
        DOMAINES = dom_["code"]
    if dout is None:                                             # choisir.py : paquet en mémoire, sans écriture
        return T, H, F, meta_coupes, coupes, suivi
    os.makedirs(dout, exist_ok=True)
    with gzip.open(os.path.join(dout, "carte.bin.gz"), "wb", 9) as g:
        g.write(H.astype("<i2").tobytes() + F.tobytes())
    if DOMAINES is not None:
        with gzip.open(os.path.join(dout, "domaines.bin.gz"), "wb", 9) as g:
            g.write(DOMAINES.tobytes())
    for m, cc in zip(meta_coupes, coupes):
        with gzip.open(os.path.join(dout, m["fichier"]), "wb", 9) as g:
            g.write(cc["img"].astype(np.uint8).tobytes() + np.round(cc["topo"]).astype("<i2").tobytes())
    meta = dict(
        titre="L'orogenèse géodynamique des Alpes, 84 Ma → aujourd'hui",
        temps_ma=[round(float(t), 3) for t in T],
        carte=dict(fichier="carte.bin.gz", nx=nx, ny=ny, pas_km=pas, x0_km=c["x0_km"], y0_km=c["y0_km"],
                   origine_lonlat=o, niveau_mer_m=0,
                   anti_repliement=(int(paleogeo.ANTI_REPLIEMENT) if DOMAINES is not None else 0),
                   domaines=(dict(fichier="domaines.bin.gz", codes={"0": "coupes", "1": "bassin liguro-provençal", "2": "golfe du Pô",
                                                                    "3": "Adriatique", "4": "Apennins", "5": "avant-pays européen", "6": "raccord"})
                             if DOMAINES is not None else None),
                   arc_km=[[round(float(a), 1), round(float(b), 1)] for a, b in zip(ax, ay)]),
        coupes=meta_coupes, suivi=suivi, fragments=FRAGMENTS, lithologies=LITHOLOGIES,
        glaciaire_m=[0.0] * nt,
        # événements brusques du calcul, signalés (la part de mer de la carte peut y changer vite)
        evenements=([[-29.0, -27.0, "Émersion de la chaîne après la rupture du panneau plongeant (imposée à −32 Ma dans "
                      "le calcul ; von Blanckenburg et Davies 1995, Tectonics 14, 120) : délestée, la chaîne remonte en "
                      "1 à 2 Ma et sort de la mer."]] if DOMAINES is not None else []),
        modele=dict(code="geodyn.py : Stokes visco-plastique 2D, différences finies décalées, marqueurs, air collant + FSSA, "
                         "chaleur implicite, érosion FastScape (fastscapelib SPL, m = 0,4, n = 1) + sédimentation marine",
                    pas_km=float(coupes[0]["xr"][1] - coupes[0]["xr"][0]) * 2,
                    convergence="Le Breton et al. 2021 : 420 km (84→35 Ma) puis 260 km (35→0 Ma), Europe fixe",
                    hypotheses=[cfg["source"], cfg["arc_source"],
                                "Géométrie en plan de l'arc fixe (celle d'aujourd'hui) ; convergence normale à l'arc partout égale ; entre deux coupes, altitude interpolée le long de l'arc (bandes en éventail), chaque coupe lue à la même distance de son front ; sur chaque trace et à moins de 20 km, la coupe elle-même.",
                                "Repère de lecture : l'arc d'aujourd'hui porte, à chaque instant, le front de la chaîne de ce moment-là — la coupe est lue à x_front(t) + n, où x_front suit le marqueur Briançonnais (zone interne). La chaîne du modèle migre vers l'Europe de quelques dizaines de kilomètres depuis l'Oligocène : ce repère la garde à sa place géographique, au lieu de la faire traverser la carte.",
                                "Fragment affiché : la plaque sous un voile de sédiments de la chaîne de moins de 2 km.",
                                "Niveau de la mer 200 m sous la surface d'un continent de référence de 35 km de croûte (les plaines continentales émergent).",
                                realisations(configs)] + hyp_bassins
                               + (["Événement signalé, −29 à −27 Ma : émersion rapide de la chaîne après la rupture du "
                                   "panneau plongeant (imposée à −32 Ma ; von Blanckenburg et Davies 1995) — la part de mer "
                                   "de la carte y baisse de plus de 5 points en 0,5 Ma."] if DOMAINES is not None else [])))
    json.dump(meta, open(os.path.join(dout, "meta.json"), "w"), ensure_ascii=False)
    print("paquet :", {f: os.path.getsize(os.path.join(dout, f)) for f in os.listdir(dout)})


if __name__ == "__main__":
    main(*sys.argv[1:4])
