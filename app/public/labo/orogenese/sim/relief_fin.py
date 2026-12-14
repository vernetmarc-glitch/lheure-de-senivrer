"""Relief fin de la carte (vallées et crêtes de 2 à 20 km) : érosion fluviale en plan sur une grille de 2 km.

La carte publiée est faite de quatre coupes 2D raccordées le long de l'arc (carte.py) : à 4 km de maille, elle n'a
ni vallées transverses ni crêtes, et le cadre resserré de la fin (≈ 200 km sur Grenoble) montrait un beige presque
uni (revue du maître, 08/12 ; contrôle R23). Ce script fait pousser, sur ce relief, le réseau de vallées que l'érosion
y creuse :

- grille de 2 km calée sur les nœuds de la carte ; la surface suit, à grande longueur d'onde, l'altitude publiée de
  la carte (linéaire dans le temps, comme la page l'interpole) : à chaque pas, elle reçoit la variation de la carte,
  et l'écart lissé (σ = 4 km) entre elle et la carte est résorbé en 0,5 Ma ;
- soulèvement des roches qui compense la dénudation, croissant avec l'altitude moyenne (0,4 mm/an par kilomètre
  d'altitude, au plus 1,2 mm/an : ordre de grandeur des taux de dénudation alpins, Montgomery et Brandon 2002, Earth
  Planet. Sci. Lett. 201, 481 ; Wittmann et al. 2007, J. Geophys. Res. 112, F04010) — hypothèse ;
- grandes vallées et grands affluents alpins (vallees.py, avec les tracés de reseau.py) : à la grille de 2 km, le fond
  des vallées est tenu par son niveau de base (fond d'aujourd'hui + incision restant à faire, versants de 300 m/km
  au-delà d'un fond de 2 km), en place depuis la fin du Miocène ; la surface suit la carte ainsi creusée, et l'érosion
  y ramifie les vallons qui descendent vers ces vallées ;
- incision fluviale par la loi de puissance du courant, mêmes paramètres que les coupes (Kf = 7 × 10⁻⁶ m^0,2/an,
  m = 0,4, n = 1 ; fastscapelib, Braun et Willett 2013), érodabilité hétérogène (± 50 %, corrélée sur ≈ 3 km : la
  lithologie), diffusion des versants 0,1 m²/an ; la mer de la carte est le niveau de base.

Publié : l'écart de cette surface à la carte (le relief fin), aux instants de la carte, sur les terres seulement et
nul au rivage (le rivage reste celui de la carte), en pas de 12 m. La page l'ajoute à l'altitude pour l'ombrage.

Usage : python3 relief_fin.py <dossier donnees>
"""
import gzip, json, os, sys, time
import numpy as np
from scipy import ndimage

K_F, M_EXP, N_EXP = 7e-6, 0.4, 1.0
KD = 0.1                 # m²/an
U_PAR_KM = 0.4e-3        # m/an par km d'altitude
U_MAX = 1.2e-3           # m/an
DT = 2e4                 # ans
TAU_RAPPEL = 5e5         # ans
SIGMA_RAPPEL_KM = 4.0
VALLEES_FINES = True     # grandes vallées et affluents alpins creusés à 2 km (vallees.py, reseau.py)
HETERO = 0.5            # écart type du logarithme de l'érodabilité
BRUIT_M = 0.5            # m par pas : petites perturbations de surface (glissements, chablis) qui brisent la symétrie
PAS_M = 6.0              # quantification publiée (int16)
FONDU_RIVAGE_M = 300.0   # le relief fin s'efface vers le rivage (sur 300 m d'altitude)


def main(dd):
    import fastscapelib as fs
    meta = json.load(open(os.path.join(dd, "meta.json")))
    c = meta["carte"]; T = np.array(meta["temps_ma"], float); nt = len(T)
    nx, ny, pas = c["nx"], c["ny"], c["pas_km"]
    brut = gzip.decompress(open(os.path.join(dd, c["fichier"]), "rb").read())
    H = np.frombuffer(brut[: 2 * nx * ny * nt], "<i2").reshape(nt, ny, nx).astype(np.float64)
    f = 2                                   # grille fine : pas / 2
    NXf, NYf, pf = (nx - 1) * f + 1, (ny - 1) * f + 1, pas / f
    fin = lambda A: ndimage.zoom(A, ((NYf) / ny, (NXf) / nx), order=1, mode="nearest", grid_mode=False)
    import vallees as VAL
    Xf, Yf = np.meshgrid(c["x0_km"] + np.arange(NXf) * pf, c["y0_km"] + np.arange(NYf) * pf)
    reel = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "reel", "etopo1_cadre.npz"))
    VF = VAL.Vallees(Xf, Yf, c["origine_lonlat"], reel, affluents=True) if VALLEES_FINES else None

    def cible(t):
        """Surface que suit le relief fin : la carte (linéaire dans le temps), creusée de ses vallées à 2 km."""
        hc_ = carte_t(t)
        if VF is None:
            return hc_, hc_
        return VF.appliquer(hc_, t), hc_

    def carte_t(t):
        tt = min(T[-1], max(T[0], t)); k = 0
        while k < nt - 2 and T[k + 1] <= tt:
            k += 1
        w = min(1.0, max(0.0, (tt - T[k]) / (T[k + 1] - T[k])))
        return fin(H[k] * (1 - w) + H[k + 1] * w)

    g = fs.RasterGrid([NYf, NXf], [pf * 1000, pf * 1000], fs.NodeStatus.FIXED_VALUE)
    fg = fs.FlowGraph(g, [fs.SingleFlowRouter(), fs.MSTSinkResolver()])
    rng = np.random.default_rng(7)
    # érodabilité hétérogène (lithologie, fracturation) : ± 50 % corrélé sur ≈ 3 km, fixe ; sans elle, l'écoulement
    # D8 sur des pentes planes trace des vallées droites et parallèles, alignées sur la grille
    nk = ndimage.gaussian_filter(rng.normal(0, 1, (NYf, NXf)), 1.5)
    kf = K_F * np.exp(HETERO * nk / nk.std())
    spl = fs.SPLEroder(fg, kf, M_EXP, N_EXP)
    dif = fs.DiffusionADIEroder(g, KD)
    t = T[0] - 2.0                          # mise en route : 2 Ma sur la carte du premier instant
    hc, hcarte = cible(t)
    z = hc + rng.normal(0, 1.0, hc.shape)
    sortie = np.zeros((nt, NYf, NXf), np.int16)
    k_pub, t0 = 0, time.time()
    sig = SIGMA_RAPPEL_KM / pf
    while k_pub < nt:
        t1 = t + DT / 1e6
        hc1, hcarte = cible(t1)
        z += hc1 - hc
        terre = hc1 > 0
        U = np.clip(U_PAR_KM * hc1 / 1000.0, 0, U_MAX)
        z = np.where(terre, z + U * DT + rng.normal(0, BRUIT_M, z.shape), hc1)
        fg.base_levels = np.flatnonzero(~terre)
        fg.update_routes(z)
        A = fg.accumulate(1.0)
        z = z - spl.erode(z, A, DT)
        z = z - dif.erode(z, DT)
        z = np.where(terre, z, hc1)
        z += (DT / TAU_RAPPEL) * ndimage.gaussian_filter(hc1 - z, sig, mode="nearest")
        # dans les vallées creusées, la surface ne dépasse pas le profil de la vallée (fond tenu par le niveau de base)
        z = np.where(hc1 < hcarte - 1.0, np.minimum(z, hc1), z)
        t, hc = t1, hc1
        while k_pub < nt and t >= T[k_pub] - 1e-9:
            # publié : écart à la carte (la page l'ajoute à la carte), effacé vers le rivage de la carte
            d = (z - hcarte) * np.clip(hcarte / FONDU_RIVAGE_M, 0, 1)
            sortie[k_pub] = np.clip(np.round(d / PAS_M), -32767, 32767).astype(np.int16)
            if k_pub % 10 == 0:
                print(f"{T[k_pub]:g} Ma : relief fin P1–P99 {np.percentile(d[hc > 500], 1) if (hc > 500).any() else 0:.0f}"
                      f" à {np.percentile(d[hc > 500], 99) if (hc > 500).any() else 0:.0f} m ({time.time() - t0:.0f} s)", flush=True)
            k_pub += 1
    with gzip.open(os.path.join(dd, "relief_fin.bin.gz"), "wb", 9) as gz:
        gz.write(sortie.astype("<i2").tobytes())
    meta["relief_fin"] = dict(fichier="relief_fin.bin.gz", nx=NXf, ny=NYf, pas_km=pf, x0_km=c["x0_km"], y0_km=c["y0_km"],
                              pas_m=PAS_M, type="int16")
    hyp = ("Relief fin (vallées et crêtes de 2 à 20 km, sous la maille de la carte) : érosion fluviale en plan sur une "
           "grille de 2 km (fastscapelib, mêmes Kf, m, n que les coupes), sur un soulèvement qui compense la dénudation "
           "et croît avec l'altitude (0,4 mm/an par km, au plus 1,2 mm/an ; Montgomery et Brandon 2002 — hypothèse) ; "
           "à plus de ≈ 20 km, la surface est rappelée à l'altitude de la carte. Les grandes vallées et les grands affluents "
           "alpins (Rhône du Valais, Arve, Fier, lac du Bourget, cluse de Chambéry, Tarentaise, Arc, Romanche, Drac, "
           "Drôme, Durance, Doires) y sont creusés à 2 km sur leur tracé d'aujourd'hui (fond tenu par le niveau de base, "
           "comme dans la carte ; versants de 300 m/km ; en place depuis la fin du Miocène, hypothèse) : la carte, à 4 km, "
           "ne peut pas les dessiner. Il fait la teinte et l'ombrage ; rivages et contrôles d'altitude restent ceux de la "
           "carte, sauf R30 (fonds de vallée, sur le relief dessiné).")
    hs = meta["modele"]["hypotheses"]
    meta["modele"]["hypotheses"] = [h for h in hs if not h.startswith("Relief fin")] + [hyp]
    json.dump(meta, open(os.path.join(dd, "meta.json"), "w"), ensure_ascii=False)
    print("relief fin :", sortie.shape, os.path.getsize(os.path.join(dd, "relief_fin.bin.gz")) / 1e6, "Mo")


if __name__ == "__main__":
    main(sys.argv[1])
