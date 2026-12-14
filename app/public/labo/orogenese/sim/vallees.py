"""Grandes vallées des derniers millions d'années : le Rhône (et sa ria pliocène), la Saône, l'Isère.

Les quatre coupes 2D (geodyn.py) et le raccord en plan (carte.py) n'ont pas de vallées : une coupe est
perpendiculaire à l'arc, la maille du calcul est de 10 km, et l'avant-pays européen y oscille de ± 1 km
(« marin ivre », paleogeo.py). À la fin du calcul, Grenoble, au fond de la cluse de l'Isère, se trouvait
ainsi à 2 480 m à −2 Ma, et Lyon, au confluent du Rhône et de la Saône, à 832 m (contrôle R26), et la
ria pliocène du Rhône n'apparaissait pas (contrôle R27).

Le fond d'une grande vallée est tenu par son niveau de base (la mer, au bout du fleuve) et non par la
surface de la chaîne qui l'entoure. On mène donc ces vallées, sur leur tracé d'aujourd'hui (données
géographiques publiées), par trois règles :

- fond de vallée : l'altitude d'aujourd'hui du fond (relief publié ETOPO1, minimum à moins de 2 km de
  l'axe, décroissant vers l'aval), plus une incision restant à faire de 80 m par million d'années
  (terrasses étagées du Rhône et de l'Isère, ordre de grandeur, hypothèse) ; versants à pente fixe
  (avant-pays : 100 m/km ; Grésivaudan et cluses de l'Isère : 250 m/km) au-delà d'un fond plat
  (12 km de large pour le Rhône, 6 km pour l'Isère et la Saône) ; la vallée ne fait que plafonner
  l'altitude du calcul (minimum adouci sur 50 m), elle n'élève jamais rien ;
- ces vallées sont en place depuis la fin du Miocène : avant −5,5 Ma la règle s'efface en ≈ 1 Ma ;
- ria pliocène du Rhône (Clauzon 1982, Bull. Soc. géol. France 24, 597 ; Clauzon et al. 1995) : à la
  fin de la crise messinienne (5,33 Ma), la mer envahit le canyon creusé par le Rhône pendant
  l'assèchement de la Méditerranée et remonte jusqu'à Lyon ; profondeur d'eau de 150 m à Lyon à 450 m
  à la côte (canyon inondé, ordre de grandeur, hypothèse). Les deltas de Gilbert la comblent ensuite de
  l'amont vers l'aval : le front de comblement quitte Lyon vers −4,7 Ma et atteint la côte vers
  −3,6 Ma (hypothèse, d'après la fin de la ria ≈ 3,6 Ma) ; la plaine deltaïque est au niveau de la mer
  (+ 10 m) puis rejoint en 1 Ma le fond de vallée ci-dessus.
"""
import numpy as np

KM_LON, KM_LAT = 111.32, 110.57
A_TAUX = 80.0            # m/Ma : incision restant à faire
T_ON, FADE = -5.5, 2500.0  # avant T_ON, l'allocation croît de FADE m/Ma (la règle s'efface)
FERME = 500.0            # m/km : fermeture de la vallée au-delà de son bout amont
SMIN = 50.0              # m : largeur du minimum adouci
# avant-pays molassique (Bresse, Dombes, Bas-Dauphiné, Valentinois, Tricastin, Comtat, Genevois, plateau suisse) : surface
# d'aujourd'hui + dénudation restant à faire, B_TAUX m/Ma ; domaine : terres basses d'aujourd'hui (relief lissé sur
# SIG_AP_KM < SEUIL_AP_M) du côté européen, au-delà du front externe (n < N_AP_KM)
B_TAUX = 50.0
SIG_AP_KM, SEUIL_AP_M, N_AP_KM, BORD_AP = 10.0, 650.0, -75.0, 3.0
Y_SUD_AP_KM = -150.0     # au nord de la Durance (≈ 43,85° N) : la Basse-Provence n'est pas un avant-pays molassique
RIA = dict(t_inonde=(-5.45, -5.25), t_comble=(-4.7, -3.6), d_lyon=150.0, d_cote=450.0, plaine=10.0, rejoint=1.0, front=0.15)

# tracés d'aujourd'hui (lon, lat), de l'amont vers l'aval ; w0 : demi-largeur du fond (km) ; G : pente des versants (m/km)
FLEUVES = {
    "Rhône": dict(w0=6.0, G=100.0, ria=True, trace=[
        (4.818, 45.730), (4.830, 45.700), (4.790, 45.640), (4.770, 45.590), (4.865, 45.525), (4.810, 45.480),
        (4.770, 45.455), (4.790, 45.380), (4.805, 45.300), (4.820, 45.180), (4.830, 45.070), (4.880, 44.930),
        (4.830, 44.860), (4.780, 44.800), (4.750, 44.745), (4.760, 44.660), (4.700, 44.555), (4.690, 44.480),
        (4.660, 44.370), (4.650, 44.260), (4.700, 44.130), (4.780, 44.050), (4.810, 43.950), (4.700, 43.860),
        (4.640, 43.810), (4.630, 43.680), (4.700, 43.550), (4.800, 43.420), (4.840, 43.330), (4.860, 43.250)]),
    "Saône": dict(w0=3.0, G=100.0, ria=False, trace=[
        (4.750, 45.990), (4.770, 45.940), (4.840, 45.880), (4.850, 45.800), (4.818, 45.730)]),
    "Isère": dict(w0=3.0, G=250.0, ria=False, trace=[
        (6.390, 45.670), (6.250, 45.600), (6.150, 45.560), (6.050, 45.500), (6.020, 45.430), (5.980, 45.340),
        (5.920, 45.260), (5.840, 45.200), (5.760, 45.195), (5.720, 45.190), (5.680, 45.230), (5.620, 45.290),
        (5.550, 45.280), (5.480, 45.300), (5.320, 45.150), (5.250, 45.060), (5.050, 45.040), (4.870, 44.980)]),
}


def lisse01(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def smin(a, b, s=SMIN):
    """Minimum adouci (log-somme-exp) : sans arête où le plafond rencontre la surface."""
    m = np.minimum(a, b)
    return m - s * np.log1p(np.exp(-np.abs(a - b) / s))


# grands affluents alpins (reseau.py : chemin de moindre altitude sur ETOPO1 entre des lieux connus de chaque vallée),
# pour le relief fin seulement (grille de 2 km : relief_fin.py) — à la maille de 4 km de la carte, une vallée de 1 à 3 km
# de fond ne se dessine pas sans facettes (R4)
W0_AFF, G_AFF = 1.0, 300.0


def fleuves(affluents=False):
    import json, os
    F = dict(FLEUVES)
    f_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reel", "reseau.json")
    if affluents and os.path.exists(f_):
        for nom, v in json.load(open(f_)).items():
            F[nom] = dict(w0=W0_AFF, G=G_AFF, ria=False, trace=[tuple(p) for p in v["trace"]])
    return F


class Vallees:
    def __init__(self, X, Y, o, reel, affluents=False):
        from scipy.spatial import cKDTree
        lat, lon, z = reel["lat"], reel["lon"], reel["z"].astype(float)
        kx = KM_LON * np.cos(np.radians(o[1]))
        self.riv = []
        for nom, f in fleuves(affluents).items():
            p = np.array(f["trace"], float)
            px, py = (p[:, 0] - o[0]) * kx, (p[:, 1] - o[1]) * KM_LAT
            L = np.r_[0, np.cumsum(np.hypot(np.diff(px), np.diff(py)))]
            s = np.arange(0, L[-1] + 0.25, 0.5)
            ax, ay = np.interp(s, L, px), np.interp(s, L, py)
            # fond d'aujourd'hui : minimum du relief publié à moins de 2 km de l'axe, décroissant vers l'aval
            alo, ala = o[0] + ax / kx, o[1] + ay / KM_LAT
            zf = np.empty(s.size)
            for q in range(s.size):
                mi = np.abs(lat - ala[q]) <= 2.0 / KM_LAT
                mj = np.abs(lon - alo[q]) <= 2.0 / kx
                zf[q] = z[np.ix_(mi, mj)].min()
            zf = np.minimum.accumulate(zf)
            zf = np.convolve(np.pad(zf, 3, mode="edge"), np.ones(7) / 7, "valid")       # ± 1,5 km le long de l'axe
            zf = np.maximum(zf, 2.0)
            # nœud de la carte → point d'axe le plus proche
            d, q = cKDTree(np.c_[ax, ay]).query(np.c_[X.ravel(), Y.ravel()])
            d, q = d.reshape(X.shape), q.reshape(X.shape)
            # au-delà du bout amont, la vallée se ferme (pente de 500 m/km le long de l'axe) : pas de cuvette
            # circulaire autour de sa tête
            ux, uy = ax[1] - ax[0], ay[1] - ay[0]
            nu = np.hypot(ux, uy)
            au_dela = np.maximum(0.0, -((X - ax[0]) * ux + (Y - ay[0]) * uy) / nu)
            bout = np.where(q == 0, au_dela, 0.0)
            sig = s[q] / s[-1]                                                         # 0 amont, 1 embouchure
            self.riv.append(dict(nom=nom, d=d, zf=zf[q], sig=sig, w0=f["w0"], G=f["G"], ria=f["ria"],
                                 bout=bout, axe=(ax, ay, zf)))

    @staticmethod
    def allocation(t):
        """Incision restant à faire (m) au-dessus du fond d'aujourd'hui ; grande avant T_ON (règle effacée)."""
        return A_TAUX * (-t) + FADE * max(0.0, T_ON - t)

    def fond(self, r, t):
        """Altitude du fond de la vallée r à l'instant t, aux nœuds de la carte."""
        F = r["zf"] + self.allocation(t)
        if not r["ria"]:
            return F
        o_ = lisse01((t - RIA["t_inonde"][0]) / (RIA["t_inonde"][1] - RIA["t_inonde"][0]))
        if o_ <= 0:
            return F
        c0, c1 = RIA["t_comble"]
        D = RIA["d_lyon"] + (RIA["d_cote"] - RIA["d_lyon"]) * r["sig"]
        front = (t - c0) / (c1 - c0)                                                  # 0 à Lyon, 1 à la côte
        phi = lisse01((front - r["sig"]) / RIA["front"])
        post = RIA["plaine"] + (F - RIA["plaine"]) * lisse01((t - c1) / RIA["rejoint"])
        return (1 - o_) * F + o_ * ((1 - phi) * (-D) + phi * post)

    def plafond(self, t):
        P = None
        for r in self.riv:
            c = self.fond(r, t) + r["G"] * np.maximum(0.0, r["d"] - r["w0"]) + FERME * r["bout"]
            P = c if P is None else np.minimum(P, c)
        return P

    def appliquer(self, h, t):
        if self.allocation(t) > 6000:
            return h
        return smin(h, self.plafond(t))


def allocation_ap(t):
    """Dénudation restant à faire (m) sur les surfaces de l'avant-pays ; grande avant T_ON (règle effacée)."""
    return B_TAUX * (-t) + FADE * max(0.0, T_ON - t)


class AvantPays:
    """Avant-pays molassique : la carte y est plafonnée par la surface d'aujourd'hui (ETOPO1 à la maille) plus la
    dénudation restant à faire. Poids lissé (σ = BORD_AP nœuds) : sans marche au bord du domaine."""

    def __init__(self, R, Narc, pas, Y):
        from scipy import ndimage
        Rl = ndimage.gaussian_filter(R, SIG_AP_KM / pas)
        m = (Rl < SEUIL_AP_M) & (R >= 0) & (Narc < N_AP_KM) & (Y > Y_SUD_AP_KM)
        m = ndimage.binary_opening(m, iterations=1)
        self.masque = m
        self.w = np.clip(ndimage.gaussian_filter(m.astype(float), BORD_AP), 0, 1) * (R > -50)
        self.R = np.maximum(R, 2.0)

    def appliquer(self, h, t):
        a = allocation_ap(t)
        if a > 6000:
            return h
        return h * (1 - self.w) + smin(h, self.R + a) * self.w


HYPOTHESE = (
    "Grandes vallées des derniers millions d'années (Rhône, Saône, Isère), sur leur tracé d'aujourd'hui : les coupes "
    "2D n'en ont pas. Le fond d'une vallée est tenu par son niveau de base : altitude du fond d'aujourd'hui (ETOPO1) "
    "plus une incision restant à faire de 80 m par million d'années (terrasses, ordre de grandeur), versants de 100 m/km "
    "dans l'avant-pays et de 250 m/km dans le Grésivaudan et les cluses ; la vallée plafonne l'altitude du calcul, "
    "en place depuis la fin du Miocène (effacée avant −5,5 Ma). Ria pliocène du Rhône (Clauzon 1982) : la mer envahit "
    "le canyon messinien jusqu'à Lyon à 5,33 Ma (150 m d'eau à Lyon, 450 m à la côte, ordre de grandeur), puis les "
    "deltas la comblent de l'amont vers l'aval, de −4,7 à −3,6 Ma (hypothèse).")

HYPOTHESE_AP = (
    "Avant-pays molassique (Bresse, Dombes, Lyonnais, Bas-Dauphiné, Valentinois, Tricastin, Comtat, Genevois, plateau "
    "suisse) : les coupes 2D, sans Massif central ni fossé bressan, y prolongent la chaîne trop loin (Bas-Dauphiné à "
    "2 000 m aujourd'hui). Ses surfaces sont des comblements pliocènes et quaternaires (lac bressan, cailloutis de "
    "Chambaran, Dombes) au-dessus de la ria pliocène (Clauzon 1982 ; Mandier 1988) : depuis la fin du Miocène, la "
    "carte y est plafonnée par la surface d'aujourd'hui (ETOPO1) plus une dénudation restant à faire de 50 m par "
    "million d'années (hypothèse) ; domaine : terres d'aujourd'hui de moins de 650 m (relief lissé sur 10 km), au-delà "
    "du front externe de la chaîne, au nord de la Durance ; la règle s'efface avant −5,5 Ma.")
