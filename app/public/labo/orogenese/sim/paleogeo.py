"""Bassins hors des coupes : la mer liguro-provençale, le golfe du Pô et l'Adriatique, les Apennins.

Les quatre coupes thermo-mécaniques (geodyn.py) ne contiennent ni l'ouverture du bassin liguro-provençal (rotation
du bloc corso-sarde) ni la charge des Apennins qui creuse le bassin du Pô : lue loin de l'arc, la carte montrait à
leur place le prolongement des coupes (plateau adriatique à + 1 300 m, Nice dans les terres). Ces domaines sont
donc des domaines du modèle à part entière, définis sur la géographie d'aujourd'hui (relief et bathymétrie publiés,
ETOPO1) et menés dans le temps par une loi physique et des âges publiés :

- bassin liguro-provençal (et marge du golfe du Lion) : subsidence d'une lithosphère étirée, McKenzie (1978, Earth
  Planet. Sci. Lett. 40, 25) — subsidence initiale pendant l'étirement (rifting dès 30 Ma, Séranne 1999 ; accrétion
  océanique 21–16 Ma pendant la rotation corso-sarde, Gattacceca et al. 2007), puis subsidence thermique
  (τ = 62,8 Ma) ; la profondeur d'aujourd'hui (ETOPO1) est atteinte au présent. Avant le rifting, le bloc
  corso-sarde est contre la Provence : terre basse.
- golfe du Pô et Adriatique : avant-fosse marine (plateau puis talus jusqu'à 600 m) jusqu'à l'émersion, datée
  en quelques lieux (Piémont ≈ 3,1 Ma, Carraro 1996 ; plaine lombarde ≈ 0,9 Ma, Muttoni et al. 2003), interpolée en
  longitude (progradation vers l'est, Ghielmi et al. 2013) ; la profondeur suit la distance au rivage du moment.
- Apennins du Nord et Toscane : émersion progressive de −11 à −4 Ma (hypothèse ; Molli 2008), relief d'aujourd'hui
  atteint au présent.
Puis : une dépression sous le niveau de la mer close (sans communication avec la mer ouverte) entre deux coupes est
un artefact de l'interpolation en plan ; elle est comblée jusqu'au niveau de la mer + 5 m (sédiments, hypothèse).
"""
import numpy as np
from scipy import ndimage
import vallees as VAL
VALLEES = True

KM_LON = 111.32
KM_LAT = 110.57

# McKenzie (1978) pour un étirement fort (β → ∞) : subsidence initiale (sous l'eau) et amplitude thermique, en km
S_I, E0, TAU = 3.07, 3.17, 62.8
RIFT_DEBUT, DERIVE_FIN, EMERGE_FIN = -30.0, -16.0, -20.0
ALT_AVANT_RIFT = 150.0        # m : terre basse corso-provençale avant le rifting (≈ avant-pays européen des coupes)

# âge d'émersion du golfe du Pô (Ma, négatif) en fonction de la longitude (°E)
EMERSION_PO = [(6.5, -3.3), (7.3, -3.3), (8.2, -3.15), (9.19, -1.05), (9.7, -1.0), (10.6, -0.8), (11.5, -0.6), (12.5, -0.45)]
PLATEAU_KM, PLATEAU_M, TALUS_KM, FOND_M = 25.0, 100.0, 30.0, 600.0
APENNINS = (-11.0, -4.0)

# Avant-pays européen (domaine E) : au-delà du front externe de la chaîne (n < n_E(s), distance signée à l'arc
# pennique d'aujourd'hui ; front subalpin du Dauphiné à −110 km, front helvétique de Suisse et de Bavière à −50 km).
# Le calcul 2D y oscille (instabilité de « marin ivre » d'une plaque rigide sur l'asthénosphère, Kaus et al. 2010,
# documentée dans geodyn.py) : ± 1 km d'un million d'années à l'autre, ce que la stratigraphie de la molasse
# n'enregistre pas. On y lit l'altitude du calcul lissée dans le temps (σ = 1,5 Ma), bornée par la plaine alluviale
# (comblement de l'avant-fosse jusqu'au niveau de base, pente de 0,4 m/km vers la mer la plus proche) ; la mer n'y
# entre qu'aux transgressions publiées (Sinclair 1997, GSA Bull. 109, 324 ; Kuhlemann et Kempf 2002, Sediment. Geol.
# 152, 45 ; ria pliocène du Rhône, Clauzon 1982).
SIGMA_EU_MA = 1.5
PLAINE_M, PLAINE_PENTE = 20.0, 0.4          # m, m/km
PLAFOND_AVANT_PAYS = 800.0
# transgressions de l'avant-fosse : (début, mer pleine, début du retrait, fin, profondeur près de la chaîne en m, zone,
# avancée de la mer, retrait de la mer, nom). Avancée et retrait progressifs, d'après le sens publié :
# « n » de la chaîne vers l'avant-pays (migration de l'avant-fosse, Sinclair 1997), « so-ne » retrait du sud-ouest vers
# la Paratéthys, « bouts » depuis/vers les deux débouchés (Rhône et Paratéthys), « sud » depuis le golfe du Lion.
TRANSGRESSIONS = [
    (-95.0, -90.0, -73.0, -62.0, 250.0, "fosse", "n", "n", "mer du Crétacé supérieur sur la marge européenne"),
    (-48.0, -37.0, -33.0, -27.5, 700.0, "fosse", "n", "so-ne",
     "transgression nummulitique et avant-fosse sous-alimentée (flysch nord-helvétique, molasse marine inférieure)"),
    (-23.5, -19.5, -18.5, -14.0, 150.0, "molasse+rhone", "bouts", "bouts", "molasse marine supérieure (mer burdigalienne, du Rhône à la Paratéthys)"),
    # ria pliocène du Rhône : menée avec les grandes vallées (vallees.py), dans le canyon messinien
]
RAMPE_MA = 3.0
LISSAGE_PLAN = 1.5           # nœuds (σ = 6 km) : lissage en plan hors du domaine des coupes
ANTI_REPLIEMENT = 1           # passes du filtre temporel 1-2-1 sur la carte des coupes
FOSSE_KM = 50.0
FOND_APENNINS_M = -300.0


def phi_mckenzie(t):
    """Part de la subsidence d'aujourd'hui atteinte à l'instant t (0 avant le rifting, 1 aujourd'hui)."""
    tot = S_I + E0 * (1 - np.exp(-(0 - DERIVE_FIN) / TAU))
    if t <= RIFT_DEBUT:
        return 0.0
    if t <= DERIVE_FIN:
        return S_I * (t - RIFT_DEBUT) / (DERIVE_FIN - RIFT_DEBUT) / tot
    return (S_I + E0 * (1 - np.exp(-(t - DERIVE_FIN) / TAU))) / tot


def lisse01(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def profil_mer(d_km):
    """Profondeur (m, négative) à la distance d du rivage : plateau puis talus jusqu'au fond du bassin."""
    d = np.asarray(d_km, float)
    z = -PLATEAU_M * np.minimum(d, PLATEAU_KM) / PLATEAU_KM
    return z - (FOND_M - PLATEAU_M) * lisse01((d - PLATEAU_KM) / TALUS_KM)


def reel_sur_grille(reel, X, Y, o):
    """Relief réel (ETOPO1) lissé à l'échelle de la maille (σ ≈ 4–5 km) et lu aux nœuds de la carte."""
    lat, lon, z = reel["lat"], reel["lon"], reel["z"].astype(float)
    z = ndimage.gaussian_filter(z, 3.0)                           # ≈ 4–5 km : à la maille de la carte (4 km)
    lo = o[0] + X / (KM_LON * np.cos(np.radians(o[1])))
    la = o[1] + Y / KM_LAT
    fi = (la - lat[0]) / (lat[1] - lat[0]); fj = (lo - lon[0]) / (lon[1] - lon[0])
    return ndimage.map_coordinates(z, [fi, fj], order=1, mode="nearest"), lo, la


def domaines(R, X, Y, lo, la):
    mer = R < 0
    lab, n = ndimage.label(mer & (X < 450))
    bas = set(np.unique(lab[0])) - {0}
    L = np.isin(lab, list(bas))
    ADR = mer & (X >= 450) & (Y < 120)
    seuil = np.where(lo < 8.6, 380.0, 250.0)                      # plaine piémontaise plus haute (cônes alpins)
    plaine = (R >= 0) & (R < seuil) & (X > 100) & (Y > -110) & (Y < 90)
    lab, n = ndimage.label(plaine)
    i, j = np.unravel_index(np.argmin((lo - 9.19) ** 2 + (la - 45.46) ** 2), R.shape)
    P = lab == lab[i, j]
    P = ndimage.binary_closing(P, iterations=1) & ~mer
    A = (R >= 0) & ~P & (X > 240) & (Y < -40)
    return L, P, ADR, A


def n_externe(S):
    """Limite de l'avant-pays européen (km, distance signée à l'arc) en fonction de l'abscisse le long de l'arc."""
    return np.interp(S, [180.0, 230.0], [-110.0, -50.0])


def projette(px, py, ax, ay):
    """Abscisse curviligne s et distance signée n au plus proche point de l'arc (comme carte.projette)."""
    best = np.full(px.shape, np.inf); S = np.zeros(px.shape); Nn = np.zeros(px.shape); s0 = 0.0
    for k in range(len(ax) - 1):
        dx, dy = ax[k + 1] - ax[k], ay[k + 1] - ay[k]
        L = np.hypot(dx, dy); ux, uy = dx / L, dy / L
        u = (px - ax[k]) * ux + (py - ay[k]) * uy
        uc = np.clip(u, -np.inf if k == 0 else 0, np.inf if k == len(ax) - 2 else L)
        d = np.hypot(px - (ax[k] + uc * ux), py - (ay[k] + uc * uy))
        n = (px - ax[k]) * uy - (py - ay[k]) * ux
        m = d < best
        best[m], S[m], Nn[m] = d[m], s0 + uc[m], np.sign(n[m]) * d[m]
        s0 += L
    return S, Nn


def fenetres_mer(t, avec_index=False):
    """Transgressions actives à t : (zone, profondeur, avancée 0–1, mode, pas d'avancée par Ma, retrait 0–1, mode, pas)."""
    out, idx = [], []
    for q, (a0, a1, b0, b1, prof, zone, m_av, m_re, _) in enumerate(TRANSGRESSIONS):
        if a0 <= t <= b1:
            av = 1.0 if t >= a1 else float(np.clip((t - a0) / (a1 - a0), 0, 1))
            re = 1.0 if t <= b0 else float(np.clip((b1 - t) / (b1 - b0), 0, 1))
            out.append((zone, prof, av, m_av, 1.5 / (a1 - a0), re, m_re, 1.5 / (b1 - b0)))
            idx.append(q)
    return (out, idx) if avec_index else out


def mers_closes(h):
    """Nœuds sous le niveau de la mer qui ne communiquent pas (par les côtés) avec le bord de la carte."""
    lab, n = ndimage.label(h < 0)
    if not n:
        return np.zeros(h.shape, bool)
    ouv = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist()) - {0}
    return (lab > 0) & ~np.isin(lab, list(ouv))


def appliquer(T, H, F, carte, reel, arc_km=None):
    """H (nt, ny, nx) altitudes des coupes, F fragments ; renvoie H, F avec les bassins, et les hypothèses."""
    o = carte["origine"]
    nx, ny, pas = carte["nx"], carte["ny"], carte["pas_km"]
    X, Y = np.meshgrid(carte["x0_km"] + np.arange(nx) * pas, carte["y0_km"] + np.arange(ny) * pas)
    R, lo, la = reel_sur_grille(reel, X, Y, o)
    L, P, ADR, A = domaines(R, X, Y, lo, la)
    # poids lissés (σ = une maille) : raccord sans couture avec la carte des coupes
    # raccords : étroit sur les côtes d'aujourd'hui (mer ligure, Adriatique : le rivage reste à sa place), large
    # au pied des reliefs (Pô, Apennins)
    # Le poids des coupes (reste) est lissé depuis le complément de l'union des bassins : là où deux bassins se
    # touchent (golfe du Pô et Adriatique), les coupes n'ont aucun poids — des poids lissés bassin par bassin y
    # laissaient passer 15 % du plateau adriatique des coupes (+ 1 300 m) et dessinaient une crête de 400 m le long
    # de la côte, en escalier sur les nœuds du masque (R25). Les bassins se partagent le reste selon leurs masques
    # lissés d'une maille.
    U_ = (L | P | ADR | A)
    a_ = ndimage.gaussian_filter((L | ADR).astype(float), 3.0) / np.maximum(ndimage.gaussian_filter(U_.astype(float), 3.0), 1e-6)
    hors = (~U_).astype(float)
    reste = np.clip(a_ * ndimage.gaussian_filter(hors, 1.5) + (1 - a_) * ndimage.gaussian_filter(hors, 2.0), 0, 1)
    g_ = {k: ndimage.gaussian_filter(m.astype(float), 1.0) + 1e-6 for k, m in (("L", L), ("P", P), ("ADR", ADR), ("A", A))}
    sg_ = sum(g_.values())
    w = {k: (1 - reste) * g / sg_ for k, g in g_.items()}
    tot = sum(w.values())
    H = H.astype(float)
    te = np.interp(lo, *zip(*EMERSION_PO))                       # âge d'émersion du golfe du Pô
    # avant-pays européen
    ax, ay = np.array(arc_km, float).T
    Sarc, Narc = projette(X, Y, ax, ay)
    nE = n_externe(Sarc)
    bassins = L | P | ADR | A
    E = (Narc < nE) & ~bassins
    # côté européen de la chaîne (n < −30 km) : la mer n'y entre qu'aux transgressions publiées
    regle = (Narc < -30.0) & ~bassins
    wE = ndimage.gaussian_filter(lisse01((-30.0 - Narc) / 25.0) * ~bassins, 2.0)
    weu = lisse01((nE + 20.0 - Narc) / 30.0)                      # avant-pays européen : mode numérique retiré
    # poids du domaine « coupes » (la carte y est la coupe calculée, instant par instant : D8) ; ailleurs, filtre
    # d'anti-repliement en temps et lissage en plan (voir plus bas)
    purw = np.clip(reste, 0, 1) * (1 - np.clip(wE, 0, 1)) * (1 - weu)
    # anti-repliement : la carte publie un instant par million d'années ; la surface calculée y est moyennée sur
    # ± 1 Ma (filtre binomial 1-2-1, nul à la fréquence de Nyquist de l'échantillonnage), partout (déclaré dans
    # meta.carte.anti_repliement : D8 compare la carte aux coupes passées au même filtre) ; les coupes montrent
    # l'instant calculé
    for _ in range(ANTI_REPLIEMENT):
        H[1:-1] = 0.25 * H[:-2] + 0.5 * H[1:-1] + 0.25 * H[2:]
    wEc = ndimage.gaussian_filter(E.astype(float), 1.5)
    # lissage en plan : hors du domaine des coupes et hors des bassins (dont la géographie, lue sur ETOPO1, est déjà lisse)
    lisw = (1 - purw) * (1 - np.clip(tot, 0, 1))            # plafond de l'avant-pays, sans bord de maille
    Hl = ndimage.gaussian_filter1d(H.astype(float), SIGMA_EU_MA / float(np.median(np.diff(T))), axis=0, mode="nearest")
    H = H.astype(float) * (1 - weu) + Hl * weu
    # zones des transgressions : l'avant-fosse (bande de 80 km au pied de la chaîne), le couloir rhodanien
    fosse = regle & (Narc > nE - FOSSE_KM)
    # mer de la molasse (Burdigalien) : au-delà des massifs subalpins et helvétiques (n < −60 km), jusqu'à 60 km dans
    # l'avant-pays — synclinaux du Vercors et de la Chartreuse, Bas-Dauphiné, plateau suisse, Bavière
    molasse = regle & (Narc < -60.0) & (Narc > nE - 60.0)
    xl, yl = -69.0, 63.0                                           # Lyon (km)
    # couloir rhodanien : basses terres d'aujourd'hui (< 250 m) à l'ouest de Grenoble (x < −40 km), reliées au golfe du Lion
    bas_ = (R < 250) & (X < -40) & (Y < 70) & ~(L | P | ADR | A)
    lab_, _ = ndimage.label(bas_ | L)
    rhone = bas_ & np.isin(lab_, list(set(np.unique(lab_[L])) - {0}))
    ria = rhone & (Y < yl - 25)
    E = E | rhone
    regle = regle | rhone
    wE = np.maximum(wE, ndimage.gaussian_filter(rhone.astype(float), 2.0))
    # coordonnées (0–1) de la progression des transgressions, par fonction de répartition sur la zone de chaque
    # transgression : l'aire inondée croît comme l'avancée (vitesse constante), dans le sens publié
    s_deb = np.minimum(np.abs(Sarc - Sarc.min()), np.abs(Sarc.max() - Sarc))
    brut = {"n": -Narc, "so-ne": -Sarc, "bouts": np.where(rhone & ~fosse, (Y - Y.min()) * 0.5, s_deb), "sud": Y}

    def zone_de(nom):
        zm = np.zeros(R.shape, bool)
        for cle, m_ in (("fosse", fosse), ("molasse", molasse), ("rhone", rhone)):
            if cle in nom:
                zm |= m_
        return zm | (ria if nom == "ria" else False)

    def repartition(v, zm):
        out = np.ones(v.shape)
        if zm.any():
            vz = np.sort(v[zm])
            out = np.searchsorted(vz, v, side="right") / vz.size
        return out
    coord_tr = []
    for a0, a1, b0, b1, prof, zone, m_av, m_re, _ in TRANSGRESSIONS:
        zm = zone_de(zone)
        coord_tr.append((zm, repartition(brut[m_av], zm), repartition(brut[m_re], zm)))
    val = VAL.Vallees(X, Y, o, reel) if VALLEES else None
    ap = VAL.AvantPays(R, Narc, pas, Y) if VALLEES else None
    prof_rel = lisse01((Narc - (nE - FOSSE_KM)) / np.maximum(-30.0 - (nE - FOSSE_KM), 1.0))   # plus profond au pied de la chaîne
    H2 = np.empty_like(H, dtype=np.float32)
    F2 = F.copy()
    d0 = None
    for k, t in enumerate(T):
        t = float(t)
        hs = H[k].astype(float)
        # bassin liguro-provençal
        r = float(np.clip((t - RIFT_DEBUT) / (EMERGE_FIN - RIFT_DEBUT), 0, 1))
        hL = ALT_AVANT_RIFT * (1 - r) + np.minimum(R, 0) * phi_mckenzie(t)
        # Apennins
        g = lisse01((t - APENNINS[0]) / (APENNINS[1] - APENNINS[0]))
        hA = np.maximum(R, 0) * g + FOND_APENNINS_M * (1 - g)
        # golfe du Pô : terres du moment, puis distance au rivage
        emerge = P & (t >= te)
        sec = (~(P | L | ADR | A) & (hs >= 0)) | (A & (hA >= 0)) | (L & (hL >= 0)) | emerge
        d = ndimage.distance_transform_edt(~sec) * pas
        if d0 is None:
            sec0 = (~(P | L | ADR | A) & (H[-1] >= 0)) | A | P
            d0 = ndimage.distance_transform_edt(~sec0) * pas
        rampe = np.clip((t - te) / 0.5, 0, 1)
        # terres émergées du golfe : le relief d'aujourd'hui (≥ 0 dans P), sans plancher à 2 m qui dessinait le rivage
        # adriatique sur les nœuds du masque (R25)
        hP = np.where(emerge, 2 * (1 - rampe) + np.maximum(R, 0) * rampe, profil_mer(d))
        hADR = R + np.minimum(0, profil_mer(d) - profil_mer(d0))
        h = hs * reste + w["L"] * hL + w["P"] * hP + w["ADR"] * hADR + w["A"] * hA
        h = h / np.maximum(reste + tot, 1e-6)
        # avant-pays européen : plaine alluviale (pas de mer) sauf transgressions publiées
        wm = np.zeros(h.shape); hmer = np.zeros(h.shape)
        fen, idx = fenetres_mer(t, avec_index=True)
        for (zone, prof, av, m_av, pa, re, m_re, pr), (zm, c_av, c_re) in zip(fen, [coord_tr[q] for q in idx]):
            # derrière le front de la mer, la profondeur croît sur la distance que le front parcourt en ≈ 1,5 Ma : le
            # rivage avance d'un instant publié à l'autre au lieu de basculer d'un coup
            prog = lisse01((av - c_av) / pa) * lisse01((re - c_re) / pr)
            # zone de la transgression adoucie à l'échelle de la maille (σ = 6 km) : le rivage suit l'avancée de la mer,
            # pas les nœuds du masque (R25)
            wz = ndimage.gaussian_filter(zm.astype(float), LISSAGE_PLAN) * prog
            zp = -np.maximum(20.0, prof * (prof_rel if zone != "ria" else 1.0))
            zp = np.minimum(zp, np.maximum(h, -1500.0))             # avant-fosse plus profonde dans le calcul
            z = -2.0 + (zp + 2.0) * prog
            hmer = np.where((wz > 0.01) & (z < hmer), z, hmer); wm = np.maximum(wm, wz)
        mer_t = wm > 0.5
        dmer = ndimage.distance_transform_edt(~(((h < 0) & ~regle) | mer_t)) * pas
        plaine = PLAINE_M + PLAINE_PENTE * dmer
        # plafond doux de l'avant-pays (au-dessus de 600 m, l'altitude tend vers 800 m) : un écrêtage net dessinait un
        # plateau à 800 m exactement, bordé par les nœuds du masque (R25)
        hp = np.maximum(h, plaine)
        c0 = PLAFOND_AVANT_PAYS - 200.0
        doux = np.where(hp > c0, c0 + 200.0 * np.tanh((hp - c0) / 200.0) + 0.1 * (hp - c0), hp)   # sans palier plat
        terre_E = hp * (1 - wEc) + doux * wEc
        hE = terre_E * (1 - wm) + hmer * wm
        h = h * (1 - wE) + hE * wE
        # hors du domaine des coupes, lissage en plan à l'échelle de la maille (σ = 6 km) : les masques des bassins et
        # des transgressions sont posés nœud par nœud ; sans lui, rivages et paliers en escalier (R25)
        h = h * (1 - lisw) + ndimage.gaussian_filter(h, LISSAGE_PLAN, mode="nearest") * lisw
        # grandes vallées (Rhône et sa ria pliocène, Saône, Isère) : le fond tenu par le niveau de base (vallees.py)
        if ap is not None:
            h = ap.appliquer(h, t)
        if val is not None:
            h = val.appliquer(h, t)
        H2[k] = h
        # fragments des terres des bassins : Europe (bloc corso-provençal), Adria (Pô, Apennins)
        F2[k] = np.where(L & (h >= 0), 1, F2[k])
        F2[k] = np.where((P | A) & (h >= 0), 5, F2[k])
        F2[k] = np.where((wE > 0.5) & (h >= 0), 1, F2[k])
    hyp = [
        "Bassins hors des coupes, définis sur la géographie d'aujourd'hui (ETOPO1, NOAA) : mer liguro-provençale, golfe "
        "du Pô et Adriatique, Apennins. Les coupes ne contiennent ni l'ouverture du bassin liguro-provençal ni la charge "
        "des Apennins, qui creuse le bassin du Pô.",
        "Bassin liguro-provençal : subsidence d'une lithosphère étirée (McKenzie 1978) — rifting dès 30 Ma (Séranne 1999), "
        "croûte océanique 21–16 Ma pendant la rotation du bloc corso-sarde (Gattacceca et al. 2007), puis subsidence "
        "thermique (τ = 62,8 Ma) jusqu'à la profondeur d'aujourd'hui. Avant le rifting, terre basse (bloc corso-sarde "
        "contre la Provence).",
        "Golfe du Pô : avant-fosse marine (plateau de 25 km jusqu'à 100 m, talus jusqu'à 600 m, selon la distance au "
        "rivage) jusqu'à son émersion, datée au Piémont (≈ 3,1 Ma, Carraro 1996) et en Lombardie (≈ 0,9 Ma, Muttoni et "
        "al. 2003) et interpolée en longitude (progradation vers l'est, Ghielmi et al. 2013). La crise messinienne "
        "(5,97–5,33 Ma), où la Méditerranée s'est en partie vidée, n'est pas représentée.",
        "Apennins du Nord et Toscane : émersion progressive de 11 à 4 Ma (hypothèse, d'après Molli 2008), mer de 300 m "
        "avant ; relief d'aujourd'hui atteint au présent.",
        "Avant-pays européen (au-delà du front subalpin et helvétique) : le calcul 2D y oscille de ± 1 km d'un million "
        "d'années à l'autre (instabilité numérique de la surface d'une plaque rigide, « marin ivre », Kaus et al. 2010) ; "
        "on y lit l'altitude lissée sur ± 1,5 Ma (de même pour tout le côté européen), bornée par une plaine alluviale "
        "comblée jusqu'au niveau de base (pente 0,4 m/km vers la mer). La mer n'y entre qu'aux transgressions publiées : "
        "Crétacé supérieur, avant-fosse sous-alimentée 40–30 Ma (Sinclair 1997), molasse marine supérieure 20,5–16,5 Ma "
        "(Kuhlemann et Kempf 2002), ria pliocène du Rhône 5,3–3,6 Ma.",
        *([VAL.HYPOTHESE, VAL.HYPOTHESE_AP] if VALLEES else []),
        "Une dépression sous le niveau de la mer sans communication avec la mer ouverte, entre deux coupes, est un "
        "artefact de l'interpolation en plan : elle est comblée jusqu'au niveau de la mer (hypothèse).",
        "Rendu de la carte : un instant par million d'années, surface moyenne sur ± 1 Ma (filtre 1-2-1, anti-repliement) ; "
        "hors du domaine des coupes et des bassins, altitude lissée en plan à l'échelle de la maille (σ = 6 km), "
        "transgressions et comblements adoucis d'une maille, plafond de l'avant-pays progressif au-dessus de 600 m : les "
        "masques posés nœud par nœud dessinaient des rivages en escalier.",
    ]
    # mer close : comblée jusqu'au niveau de la mer + 5 m, aux instants publiés et entre eux (la page interpole
    # linéairement deux instants : une mer ouverte à chaque instant peut se fermer entre les deux)
    H2 = np.round(np.clip(H2, -12000, 12000))                    # valeurs publiées (entiers) : la connexité y est mesurée
    for _ in range(60):
        change = False
        for k in range(len(T)):
            for w_ in ((0.0,) if k == len(T) - 1 else (0.0, 0.25, 0.5, 0.75)):
                hk = H2[k] if w_ == 0 else H2[k] * (1 - w_) + H2[k + 1] * w_
                cl = mers_closes(hk)
                if cl.any():
                    change = True
                    for kk in ((k,) if w_ == 0 else (k, k + 1)):
                        # comblement adouci sur une maille autour de la mer close : un comblement nœud par nœud
                        # laissait des marches d'escalier là où elle touchait la mer ouverte (R25)
                        lift = ndimage.gaussian_filter(ndimage.maximum_filter(np.where(cl, np.maximum(5.0 - H2[kk], 0), 0), size=3), 1.0)
                        H2[kk] = np.where(H2[kk] < 5.0, np.minimum(H2[kk] + lift, 5.0), H2[kk])
                        H2[kk][cl] = np.maximum(H2[kk][cl], 5.0)
                        H2[kk] = np.round(H2[kk])
        if not change:
            break
    # domaines publiés (contrôles) : 0 carte des coupes telle quelle, 1 bassin liguro-provençal, 2 golfe du Pô,
    # 3 Adriatique, 4 Apennins, 5 avant-pays européen, 6 raccord (poids des coupes entre 1 % et 99 %, ou lissage)
    code = np.zeros(R.shape, np.uint8)
    for v, m in ((1, L), (2, P), (3, ADR), (4, A), (5, E | ((ap.w > 0.5) if ap is not None else False))):
        code[m] = v
    pur = (reste >= 0.99) & (wE <= 0.01) & (weu <= 0.01) & ((ap.w <= 0.01) if ap is not None else True)
    code[(code == 0) & ~pur] = 6
    return np.round(np.clip(H2, -12000, 12000)).astype(np.int16), F2, hyp, dict(L=L, P=P, ADR=ADR, A=A, E=E, R=R, code=code)
