"""Choix des réalisations publiées : pour chaque combinaison (une réalisation par coupe, parmi les balayages
déposés dans essais_coupes/), assemble la carte en mémoire (carte.py) et lui applique les contrôles de données
de la page (mêmes formules que controles.py : D1–D5b, D8, D9, R1, R4, R9 en carte). Classe les combinaisons par
nombre de contrôles verts, puis par écart à la fermeture de la Téthys à −35 Ma.

Usage : python3 choisir.py [motif …]   (motifs de préfixes de balayage, ex. S9 S10 ; défaut : tous)
Sortie : choix_classement.json (les 40 meilleures) ; le choix retenu s'écrit à la main dans choix.json.
"""
import glob, itertools, json, os, sys, tempfile
from multiprocessing import Pool
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import carte  # noqa: E402

SECTIONS = {"Argentera": "Argentera–Ligurie", "Grenoble": "Grenoble–Turin", "Valais": "Valais–Ossola", "Grisons": "Grisons"}
CONVERGENCE = {(-84, 0): 680.0, (-84, -35): 420.0, (-35, 0): 260.0}
VILLES = {"Lyon": (4.84, 45.76), "Grenoble": (5.72, 45.19), "Turin": (7.68, 45.07), "Milan": (9.19, 45.46), "Zurich": (8.54, 47.37)}
# R14 : la chaîne émergée depuis −12 Ma (massifs cristallins externes et zone interne)
CHAINE = {"Belledonne": (5.989, 45.166), "Pelvoux": (6.360, 44.922), "Beaufortain": (6.589, 45.636),
          "Mont-Blanc": (6.865, 45.833), "Vanoise": (6.828, 45.405), "Briançonnais": (6.643, 44.899),
          "Viso": (7.090, 44.667), "Grand Paradis": (7.266, 45.517)}
# R17 : chaînes subalpines émergées depuis −6 Ma
SUBALPINS = {"Chartreuse": (5.787, 45.288), "Vercors": (5.524, 44.867), "Bauges": (6.207, 45.677), "Dévoluy": (5.857, 44.765)}
POINTS = {**VILLES, **CHAINE, **SUBALPINS}
CFG = json.load(open(os.path.join(ICI, "coupes.json")))
CACHE = {}


def preparer(nom_real, chemin):
    """Coupe préparée par carte.py (une fois par réalisation)."""
    sec = SECTIONS[nom_real.split("_")[1]]
    with tempfile.TemporaryDirectory() as d:
        os.symlink(os.path.abspath(chemin), os.path.join(d, sec + ".npz"))
        cfg = dict(CFG); cfg["coupes"] = [next(c for c in CFG["coupes"] if c["nom"] == sec)]
        carte.PREPARE = {}
        _assemble(cfg, d, False)
        return carte.PREPARE[sec]


def _assemble(cfg, dsim, dout=None):
    f = os.path.join(tempfile.gettempdir(), f"cfg_{os.getpid()}.json")
    json.dump(cfg, open(f, "w"), ensure_ascii=False)
    return carte.main(f, dsim, dout)


def evaluer(combo):
    carte.PREPARE = {SECTIONS[n.split("_")[1]]: CACHE[n] for n in combo}
    T, H, F, mc, coupes, suivi = _assemble(CFG, "/nonexistent")
    H = H.astype(np.float32)
    it = lambda t: int(np.argmin(abs(T - t)))
    c = CFG["carte"]; pas = c["pas_km"]
    r = {}
    # D1
    pire = 0.0
    for nom, s in suivi.items():
        d = np.array(s["Adria"], float) - np.array(s["Europe"], float)
        for (a, b), ref in CONVERGENCE.items():
            pire = max(pire, abs((d[it(a)] - d[it(b)]) / ref - 1))
    r["D1"] = pire <= 0.10
    # D2
    oc = np.array([(F[k] == 4).sum() * pas * pas for k in range(len(T))])
    ferme = next((T[k] for k in range(len(T)) if oc[k] < 0.05 * oc[0]), None)
    r["D2"] = bool(oc[0] >= 2e4 and ferme is not None and -42 <= ferme <= -30 and (oc[T >= -30] < 0.05 * oc[0]).all())
    r["_ferme"] = None if ferme is None else float(ferme)
    # D3
    okd3 = True
    for nom, s in suivi.items():
        a = {k: np.array([np.nan if v is None else v for v in vv], float) for k, vv in s.items()}
        rel = [abs((a[k][-1] - a["Europe"][-1]) - (a[k][it(-35)] - a["Europe"][it(-35)])) for k in a if k != "Europe"]
        okd3 &= sum((v >= 50) for v in rel if np.isfinite(v)) >= 2
    r["D3"] = bool(okd3)
    # D4
    r["D4"] = bool(np.corrcoef(H[it(-20)].ravel(), H[-1].ravel())[0, 1] < 0.3)
    # D5, D5b
    moy, som = [], []
    for k in np.nonzero((T >= -23) & (T <= -5.3))[0]:
        for m_, cc in zip(mc, coupes):
            z = np.round(cc["topo"][k])
            w = max(1, int(round(100 / m_["pas_km"])))
            moy.append(np.convolve(z, np.ones(w) / w, "valid").max()); som.append(z.max())
    mm, sm = float(np.mean(moy)), float(np.max(som))
    r["D5"] = bool(1900 <= mm <= 2850 and 2500 <= sm <= 6500)
    r["_moy"], r["_som"] = round(mm), round(sm)
    r["D5b"] = bool(H.max() <= 7000)
    # D8
    err = []
    for m_, cc in zip(mc, coupes):
        (xa, ya), (xb, yb) = m_["trace"]
        for k in (it(-60), it(-30), it(-10), len(T) - 1):
            z = np.round(cc["topo"][k])
            xfk = m_.get("x_front_t_km", [m_["x_front_km"]] * len(T))[k]
            xs = xfk + np.linspace(-200, 200, 41)
            u = (xs - xfk + 200) / 400
            X, Y = xa + u * (xb - xa), ya + u * (yb - ya)
            i = np.round((Y - c["y0_km"]) / pas).astype(int); j = np.round((X - c["x0_km"]) / pas).astype(int)
            dd = (i >= 0) & (i < c["ny"]) & (j >= 0) & (j < c["nx"])
            zc = np.interp(xs, (np.arange(cc["img"].shape[2]) + 0.5) * m_["pas_km"], z)
            err += list(np.abs(H[k][i[dd], j[dd]] - zc[dd]))
    r["D8"] = bool(np.percentile(err, 90) <= 300)
    # D9
    chg = [float((cc["img"][it(-60)] != cc["img"][-1]).mean()) for cc in coupes]
    mx = H.reshape(len(T), -1).max(1); km = int(np.argmax(mx))
    r["D9"] = bool(min(chg) > 0.10 and mx[km] > mx[0] + 1500 and any((H[k] - H[k + 1] > 200).any() for k in range(len(T) - 1)))
    # R1, R9 (carte)
    o = c["origine"]
    def alt(v, k, table=VILLES):
        lo, la = table[v]
        x = (lo - o[0]) * 111.32 * np.cos(np.radians(o[1])); y = (la - o[1]) * 110.57
        return float(H[k][int(round((y - c["y0_km"]) / pas)), int(round((x - c["x0_km"]) / pas))])
    r1 = {v: alt(v, len(T) - 1) for v in VILLES}
    r["R1"] = all(a > 0 for a in r1.values())
    r9 = {t: (alt("Grenoble", it(t)), alt("Lyon", it(t))) for t in (-6, -4, -2)}
    r["R9"] = all(min(a) > 0 for a in r9.values())
    r["_villes"] = {k: round(v) for k, v in r1.items()}
    r["_r9"] = {str(t): [round(x) for x in v] for t, v in r9.items()}
    # R4
    fr, p99 = [], []
    for k in (it(-60), it(-30), len(T) - 1):
        a_ = H[k]
        d2 = np.r_[np.abs(a_[:, 2:] - 2 * a_[:, 1:-1] + a_[:, :-2]).ravel(), np.abs(a_[2:] - 2 * a_[1:-1] + a_[:-2]).ravel()]
        fr.append(float((d2 > 300).mean())); p99.append(float(np.percentile(d2, 99)))
    r["R4"] = bool(max(fr) <= 0.02 and max(p99) <= 400)
    # R14 : la chaîne (massifs externes, zone interne) et le sud-est de Grenoble émergés de −12 Ma à aujourd'hui.
    # La page interpole linéairement entre deux instants : positif aux instants du paquet ⇒ positif entre eux.
    ks = [it(t) for t in range(-12, 1)]
    mch = min(alt(v, k, CHAINE) for v in CHAINE for k in ks)
    jse = [int(round((x - c["x0_km"]) / pas)) for x in np.arange(4, 61, pas)]
    ise = [int(round((y - c["y0_km"]) / pas)) for y in np.arange(-60, 0, pas)]
    mse = float(min(H[k][np.ix_(ise, jse)].min() for k in ks))
    r["R14"] = bool(mch > 0 and mse > 0)
    r["_chaine"], r["_se"] = round(mch), round(mse)
    # R17 : chaînes subalpines et sud de Grenoble (−30 à +60 km, 60 km au sud) émergés de −6 Ma à aujourd'hui
    ks6 = [it(t) for t in range(-6, 1)]
    msa = min(alt(v, k, SUBALPINS) for v in SUBALPINS for k in ks6)
    js = [int(round((x - c["x0_km"]) / pas)) for x in np.arange(-28, 61, pas)]
    msu = float(min(H[k][np.ix_(ise, js)].min() for k in ks6))
    r["R17"] = bool(msa > 0 and msu > 0)
    r["_subalpins"], r["_sud"] = round(msa), round(msu)
    n = sum(v for k, v in r.items() if not k.startswith("_"))
    return dict(combo=list(combo), verts=int(n), total=sum(1 for k in r if not k.startswith("_")),
                rouges=[k for k, v in r.items() if not k.startswith("_") and not v], **{k: v for k, v in r.items() if k.startswith("_")})


def H_ville(H, v, table=None):
    """Valeur de la carte (dernier instant) au nœud du point v."""
    c = CFG["carte"]; o = c["origine"]; lo, la = (table or VILLES)[v]
    x = (lo - o[0]) * 111.32 * np.cos(np.radians(o[1])); y = (la - o[1]) * 110.57
    return float(H[-1][int(round((y - c["y0_km"]) / c["pas_km"])), int(round((x - c["x0_km"]) / c["pas_km"]))])


def init(cache):
    CACHE.update(cache)


def main():
    motifs = sys.argv[1:] or [""]
    reals = sorted(p for p in glob.glob(os.path.join(ICI, "essais_coupes", "*.npz"))
                   if any(os.path.basename(p).startswith(m) for m in motifs))
    par = {s: [] for s in SECTIONS}
    for p in reals:
        n = os.path.basename(p)[:-4]
        CACHE[n] = preparer(n, p)
        cc = CACHE[n][0]
        topo = cc["topo"]; T = cc["T"]
        if topo.max() > 7000:                       # D5b ne peut pas passer
            continue
        # tri préalable : océan de la coupe fermé entre −44 et −27 Ma
        it = lambda t: int(np.argmin(abs(T - t)))
        oc = ((cc["dsurf"] == 4).sum(1)).astype(float)
        fe = next((T[k] for k in range(len(T)) if oc[k] < 0.05 * oc[0]), 0)
        if not -44 <= fe <= -27:
            continue
        par[n.split("_")[1]].append(n)
    print({k: len(v) for k, v in par.items()}, flush=True)
    combos = list(itertools.product(*[par[s] for s in SECTIONS]))
    print(len(combos), "combinaisons", flush=True)
    # tri des combinaisons par les villes (R1, R9) : altitude estimée de chaque ville = somme des coupes lues à sa
    # distance n à l'arc, pondérées par leur poids dans la carte en ce point (mesuré en assemblant des coupes
    # d'altitude constante) ; écartée si une ville est sous −150 m
    un = [par[s][0] for s in SECTIONS]
    W = {}
    for s_ in un:
        P = {}
        for n in un:
            cc, mc, su, co = CACHE[n]; cc = dict(cc); cc["topo"] = np.full_like(cc["topo"], 1000.0 if n == s_ else 0.0)
            P[SECTIONS[n.split("_")[1]]] = (cc, mc, su, co)
        carte.PREPARE = P
        T, H, *_ = _assemble(CFG, "/nonexistent")
        W[s_.split("_")[1]] = {v: H_ville(H, v, POINTS) for v in POINTS}
    c = CFG["carte"]; o = c["origine"]
    ax, ay = carte.km_local(*np.array(CFG["arc"]).T, o)
    nv = {}
    for v, (lo, la) in POINTS.items():
        x, y = carte.km_local(lo, la, o)
        nv[v] = float(carte.projette(np.array([x]), np.array([y]), ax, ay)[1][0])
    T = CACHE[un[0]][0]["T"]; it = lambda t: int(np.argmin(abs(T - t)))
    besoins = ([(v, len(T) - 1) for v in VILLES] + [(v, it(t)) for t in (-6, -4, -2) for v in ("Grenoble", "Lyon")]
               + [(v, it(t)) for t in range(-12, 1) for v in CHAINE]           # R14
               + [(v, it(t)) for t in range(-6, 1) for v in SUBALPINS])        # R17
    alt = {n: {(v, k): float(np.interp(CACHE[n][0]["xf_t"][k] + nv[v], CACHE[n][0]["xr"], CACHE[n][0]["topo"][k])) for v, k in besoins}
           for s in SECTIONS for n in par[s]}
    garde = lambda cb: all(sum(W[n.split("_")[1]][v] / 1000.0 * alt[n][(v, k)] for n in cb) > -150 for v, k in besoins)
    combos = [cb for cb in combos if garde(cb)]
    print(len(combos), "après le tri des villes et de la chaîne", flush=True)
    if os.environ.get("TRI_SEUL"):
        return
    with Pool(os.cpu_count(), initializer=init, initargs=(CACHE,)) as pool:
        res = pool.map(evaluer, combos, chunksize=16)
    res.sort(key=lambda x: (-x["verts"], abs((x["_ferme"] or 0) + 35)))
    json.dump(res[:40], open(os.path.join(ICI, "choix_classement.json"), "w"), ensure_ascii=False, indent=1)
    for x in res[:15]:
        print(x["verts"], "/", x["total"], x["combo"], x["rouges"], x["_ferme"], x["_moy"], x["_som"], x["_villes"], x["_r9"])
    from collections import Counter
    print(Counter(x["verts"] for x in res))
    print("D2 vert :", sum("D2" not in x["rouges"] for x in res), "; R1 :", sum("R1" not in x["rouges"] for x in res),
          "; R9 :", sum("R9" not in x["rouges"] for x in res))


if __name__ == "__main__":
    main()
