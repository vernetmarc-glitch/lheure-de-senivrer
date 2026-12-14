"""Contrôles de la page labo S7b — L'orogenèse géodynamique.

Usage : python3 app/public/labo/orogenese/controles.py
Sert app/public sur un port libre (8830–8839), mesure le paquet PUBLIÉ (donnees/) tel que
la page le lit, puis la page elle-même dans Chrome (Playwright, 390 × 844).

Exigences servies : N30–N34, D-48 (fragments qui se déplacent et se heurtent, couches
réelles du modèle, érosion, altitudes confrontées aux estimations publiées), N28 (compteur).
"""
import gzip, http.server, io, json, os, re, socket, sys, threading
from functools import partial
from math import log10
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.abspath(os.path.join(ICI, "..", ".."))   # app/public
CHEMIN = "/labo/orogenese/"
resultats = []

# Références publiées
CONVERGENCE = {(-84, 0): 680.0, (-84, -35): 420.0, (-35, 0): 260.0}   # Le Breton et al. 2021
MIOCENE = (-23.0, -5.3)
MOYENNE_MIOCENE = (1900.0, 2850.0)       # Krsnik et al. 2021 et réf.
SOMMETS_MIOCENE = (2500.0, 6500.0)       # « de 2 500 m à plus de 5 000 m »
LITHO = {"sédiments": 1, "croûte supérieure": 2, "croûte inférieure": 3,
         "manteau lithosphérique": 4, "croûte océanique": 6}


def ok(nom, cond, detail=""):
    resultats.append((nom, bool(cond), detail))
    print(("  OK   " if cond else "  ÉCHEC ") + nom + (f" — {detail}" if detail else ""), flush=True)


def port_libre():
    for p in range(8830, 8840):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", p))
                return p
            except OSError:
                pass
    raise SystemExit("aucun port libre entre 8830 et 8839")


class Silencieux(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def servir():
    port = port_libre()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), partial(Silencieux, directory=RACINE))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{port}{CHEMIN}"


def lire(url):
    import urllib.request
    return urllib.request.urlopen(url, timeout=60).read()


# ---------------------------------------------------------------- paquet publié
def decoder(base, meta):
    """Décode la carte et les coupes exactement comme la page (orogenese.js, charger)."""
    nt = len(meta["temps_ma"])
    c = meta["carte"]
    n = c["nx"] * c["ny"]
    brut = gzip.decompress(lire(base + "donnees/" + c["fichier"]))
    h = np.frombuffer(brut[: 2 * n * nt], "<i2").reshape(nt, c["ny"], c["nx"]).astype(np.float32)
    f = np.frombuffer(brut[2 * n * nt: 3 * n * nt], np.uint8).reshape(nt, c["ny"], c["nx"])
    coupes = []
    for cp in meta["coupes"]:
        b = gzip.decompress(lire(base + "donnees/" + cp["fichier"]))
        k = nt * cp["nz"] * cp["nx"]
        coupes.append((np.frombuffer(b[:k], np.uint8).reshape(nt, cp["nz"], cp["nx"]),
                       np.frombuffer(b[k:k + 2 * nt * cp["nx"]], "<i2").reshape(nt, cp["nx"]).astype(np.float32)))
    return h, f, coupes


def domaines_paquet(base, meta):
    """Domaines du modèle publiés avec la carte (0 coupes, 1 bassin liguro-provençal, 2 golfe du Pô, 3 Adriatique,
    4 Apennins, 5 avant-pays européen, 6 raccord), ou None."""
    d = (meta["carte"].get("domaines") or {}).get("fichier")
    if not d:
        return None
    c = meta["carte"]
    return np.frombuffer(gzip.decompress(lire(base + "donnees/" + d)), np.uint8)[: c["nx"] * c["ny"]].reshape(c["ny"], c["nx"])


def surface_coupe(c, k):
    """Altitude publiée (m) et code du premier matériau rocheux de chaque colonne d'une coupe, à l'instant k."""
    m, topo = c
    i = np.argmax((m[k] % 8) != 0, axis=0)
    return topo[k], m[k][i, np.arange(m.shape[2])]


def controles_donnees(base):
    try:
        meta = json.loads(lire(base + "donnees/meta.json"))
        h, f, coupes = decoder(base, meta)
    except Exception as e:
        ok("D0 paquet publié lisible (meta.json, carte, coupes)", False, repr(e)[:160])
        return None
    T = np.array(meta["temps_ma"], float)
    ok("D0 paquet publié lisible (meta.json, carte, coupes)", True,
       f"{len(T)} instants de {T[0]:g} à {T[-1]:g} Ma, carte {meta['carte']['nx']}×{meta['carte']['ny']}, {len(coupes)} coupes")
    it = lambda t: int(np.argmin(abs(T - t)))
    frag = {d["nom"]: d["id"] for d in meta["fragments"]}

    # D1 convergence Europe–Adria imposée = reconstruction, mesurée sur les points suivis
    ecarts = []
    for nom, s in meta["suivi"].items():
        fac = meta["coupes"][[c["nom"] for c in meta["coupes"]].index(nom)].get("facteur_35", 1.0)
        for (a, b), ref in CONVERGENCE.items():
            if fac != 1.0 and b == 0:
                continue
            d = (np.array(s["Adria"], float) - np.array(s["Europe"], float))
            mesure = d[it(a)] - d[it(b)]
            ecarts.append((nom, a, b, mesure, ref))
    pire = max(ecarts, key=lambda e: abs(e[3] / e[4] - 1)) if ecarts else None
    ok("D1 convergence Europe–Adria = Le Breton et al. 2021 (680 km depuis 84 Ma ; 420 puis 260 km) à 10 %",
       ecarts and all(abs(m / r - 1) <= 0.10 for *_, m, r in ecarts),
       f"{len(ecarts)} mesures ; pire : {pire[0]} {pire[1]}→{pire[2]} Ma {pire[3]:.0f} km pour {pire[4]:.0f}" if pire else "aucun point suivi")

    # D2 Téthys alpine (océan liguro-piémontais) fermée vers 35 Ma : aire océanique à la surface de la carte
    pas = meta["carte"]["pas_km"]
    oc = [(f[k] == frag["océan liguro-piémontais"]).sum() * pas * pas for k in range(len(T))]
    oc0 = oc[0]
    ferme = next((T[k] for k in range(len(T)) if oc[k] < 0.05 * oc0), None) if oc0 > 0 else None
    ok("D2 Téthys ouverte à −84 Ma (≥ 20 000 km² d'océan) et fermée vers 35 Ma (< 5 % entre −42 et −30 Ma, et après)",
       oc0 >= 2e4 and ferme is not None and -42 <= ferme <= -30 and all(oc[k] < 0.05 * oc0 for k in range(len(T)) if T[k] >= -30),
       f"océan à −84 Ma : {oc0:.0f} km² ; < 5 % à {ferme} Ma ; à 0 Ma : {oc[-1]:.0f} km²")

    # D3 fragments suivis qui bougent les uns par rapport aux autres après −35 Ma
    rel = {}
    for nom, s in meta["suivi"].items():
        a = {k: np.array(v, float) for k, v in s.items()}
        rel[nom] = {k: abs((a[k][-1] - a["Europe"][-1]) - (a[k][it(-35)] - a["Europe"][it(-35)])) for k in a if k != "Europe"}
        rel[nom] = {k: (0.0 if not np.isfinite(v) else v) for k, v in rel[nom].items()}   # fragment perdu : ne compte pas
    ok("D3 au moins deux fragments bougent de ≥ 50 km par rapport à l'Europe après −35 Ma, sur chaque coupe",
       rel and all(sum(v >= 50 for v in r.values()) >= 2 for r in rel.values()),
       " ; ".join(f"{n} : " + ", ".join(f"{k} {v:.0f} km" for k, v in r.items()) for n, r in rel.items()))

    # D4 relief à −20 Ma décorrélé du relief final, mesuré là où le relief vient des coupes (domaines « coupes »,
    # « avant-pays européen » et « raccord » du paquet, ≥ 50 % de la carte). Depuis le 08/12, les bassins hors des
    # coupes (mer liguro-provençale, Pô, Adriatique, Apennins) sont menés sur la géographie d'aujourd'hui (hypothèse
    # signalée) : leur fond, à −2 500 m aux deux instants, rendait la corrélation triviale (0,99 dans le bassin
    # liguro-provençal) sans rien dire de la chaîne, que ce contrôle vise.
    dom = domaines_paquet(base, meta)
    zone = np.isin(dom, (0, 5, 6)) if dom is not None else np.ones(h[0].shape, bool)
    r = np.corrcoef(h[it(-20)][zone], h[-1][zone])[0, 1]
    ok("D4 relief à −20 Ma décorrélé du relief final (corrélation < 0,3), sur le domaine des coupes (≥ 50 % de la carte)",
       r < 0.3 and zone.mean() >= 0.5, f"r = {r:.2f} sur {zone.mean():.0%} de la carte")

    # D5 altitudes : moyenne de la chaîne et sommets au Miocène, comparés aux estimations publiées
    moy, som = [], []
    for k in range(len(T)):
        if not (MIOCENE[0] <= T[k] <= MIOCENE[1]):
            continue
        for cp, m in zip(meta["coupes"], coupes):
            z, _ = surface_coupe(m, k)
            w = max(1, int(round(100 / cp["pas_km"])))           # fenêtre de 100 km sur la crête
            moy.append(np.convolve(z, np.ones(w) / w, "valid").max())
            som.append(z.max())
    mm, sm = (float(np.mean(moy)), float(np.max(som))) if moy else (np.nan, np.nan)
    ok("D5 altitudes miocènes : moyenne de la chaîne 1 900–2 850 m, sommets 2 500–6 500 m (Krsnik et al. 2021)",
       MOYENNE_MIOCENE[0] <= mm <= MOYENNE_MIOCENE[1] and SOMMETS_MIOCENE[0] <= sm <= SOMMETS_MIOCENE[1],
       f"moyenne {mm:.0f} m, sommet {sm:.0f} m")
    ok("D5b aucune altitude au-dessus de 7 000 m, à aucun instant", float(h.max()) <= 7000, f"max carte {h.max():.0f} m")

    # D6 vallées glaciaires seulement dans les 2,6 derniers Ma
    g = np.array(meta["glaciaire_m"], float)
    ok("D6 aucune érosion glaciaire avant −2,6 Ma", len(g) == len(T) and float(np.abs(g[T < -2.6]).sum()) == 0.0,
       f"érosion glaciaire avant −2,6 Ma : {np.abs(g[T < -2.6]).sum():.0f} m")

    # D7 continuité des couches : aucune maille sans matériau, toutes les couches présentes
    vides = sum(int((m == 255).sum()) for m, _ in coupes)
    manque = [n for n, c in LITHO.items() if not all(((m[0] % 8) == c).any() for m, _ in coupes)]
    ok("D7 couches continues : aucune maille vide dans les coupes, cinq couches présentes au départ",
       vides == 0 and not manque, f"{vides} mailles vides ; absentes : {manque or 'aucune'}")

    # D8 la carte est faite des coupes : altitude de la carte le long de chaque trace = coupe (± 300 m)
    # Mesuré sur les points de trace du domaine « coupes » du paquet (la carte y est la coupe, ni bassin, ni
    # avant-pays lissé, ni raccord), au moins 100 points ; ailleurs les domaines ont leurs propres contrôles (R20–R25).
    c = meta["carte"]
    err = []
    for cp, m in zip(meta["coupes"], coupes):
        (xa, ya), (xb, yb) = cp["trace"]
        for k in (it(-60), it(-30), it(-10), len(T) - 1):
            z, _ = surface_coupe(m, k)
            # la carte déclare un filtre d'anti-repliement en temps (1-2-1, passes) : la coupe y est passée aussi
            for _ in range(int(c.get("anti_repliement", 0))):
                if 0 < k < len(T) - 1:
                    z = 0.25 * surface_coupe(m, k - 1)[0] + 0.5 * z + 0.25 * surface_coupe(m, k + 1)[0]
            xf = cp.get("x_front_t_km", [cp["x_front_km"]] * len(T))[k]      # ancre mobile (07/12)
            xs = xf + np.linspace(-200, 200, 41)
            u = (xs - xf + 200) / 400
            X, Y = xa + u * (xb - xa), ya + u * (yb - ya)
            i = np.round((Y - c["y0_km"]) / c["pas_km"]).astype(int)
            j = np.round((X - c["x0_km"]) / c["pas_km"]).astype(int)
            dedans = (i >= 0) & (i < c["ny"]) & (j >= 0) & (j < c["nx"])
            if dom is not None:
                dedans &= dom[np.clip(i, 0, c["ny"] - 1), np.clip(j, 0, c["nx"] - 1)] == 0
            zc = np.interp(xs, (np.arange(m[0].shape[2]) + 0.5) * cp["pas_km"], z)
            err += list(np.abs(h[k][i[dedans], j[dedans]] - zc[dedans]))
    e90 = float(np.percentile(err, 90)) if err else np.inf
    ok("D8 la carte est faite des coupes calculées (90 % des points de trace du domaine des coupes à ± 300 m, ≥ 100 points ; filtre en temps déclaré par le paquet)",
       e90 <= 300 and len(err) >= 100, f"P90 = {e90:.0f} m sur {len(err)} points")

    # D9 le modèle bouge vraiment : les coupes changent et la chaîne monte puis s'use
    chg = [float(((m[it(-60)] != m[-1])).mean()) for m, _ in coupes]
    mx = [float(h[k].max()) for k in range(len(T))]
    kmax = int(np.argmax(mx))
    ok("D9 le modèle calcule : coupes qui changent (> 10 % des mailles), relief qui monte puis s'use quelque part",
       min(chg) > 0.10 and mx[kmax] > mx[0] + 1500 and any(
           (h[k] - h[k + 1] > 200).any() for k in range(len(T) - 1)),
       f"mailles changées {min(chg):.0%}–{max(chg):.0%} ; altitude max {mx[0]:.0f} → {mx[kmax]:.0f} m à {T[kmax]:g} Ma")

    # Revue d'usage (30/11) : ce qu'un visiteur verrait de faux
    o = meta["carte"].get("origine_lonlat", [5.72, 45.19])
    villes = {"Lyon": (4.84, 45.76), "Grenoble": (5.72, 45.19), "Turin": (7.68, 45.07), "Milan": (9.19, 45.46), "Zurich": (8.54, 47.37)}
    alt = {}
    for v_, (lo, la) in villes.items():
        x = (lo - o[0]) * 111.32 * np.cos(np.radians(o[1])); y = (la - o[1]) * 110.57
        alt[v_] = float(h[-1][int(round((y - c["y0_km"]) / c["pas_km"])), int(round((x - c["x0_km"]) / c["pas_km"]))])
    ok("R1 aujourd'hui, Lyon, Grenoble, Turin, Milan et Zurich sont à l'air libre (altitude > 0)",
       all(a_ > 0 for a_ in alt.values()), ", ".join(f"{k} {v:.0f} m" for k, v in alt.items()))
    fr, p99 = [], []
    for k in (it(-60), it(-30), len(T) - 1):
        a_ = h[k]
        d2 = np.r_[np.abs(a_[:, 2:] - 2 * a_[:, 1:-1] + a_[:, :-2]).ravel(), np.abs(a_[2:] - 2 * a_[1:-1] + a_[:-2]).ravel()]
        fr.append(float((d2 > 300).mean())); p99.append(float(np.percentile(d2, 99)))
    ok("R4 carte sans facettes ni coutures (dérivée seconde > 300 m sur ≤ 2 % des pixels, P99 ≤ 400 m)",
       max(fr) <= 0.02 and max(p99) <= 400, f"{max(fr):.1%}, P99 {max(p99):.0f} m")
    # R28 (ÉTAT du 08/12 : « R4 à tout instant ») : la même mesure et les mêmes seuils que R4, non plus à trois instants
    # mais à tout instant, sur l'altitude telle que la page l'interpole (linéaire dans le temps), pas de 0,5 Ma
    fautes, pire = [], (0.0, 0.0, None)
    for t in np.round(np.arange(T[0], T[-1] + 0.001, 0.5), 2):
        k_ = min(int(np.searchsorted(T, t, "right")) - 1, len(T) - 2)
        w_ = (t - T[k_]) / (T[k_ + 1] - T[k_])
        a_ = h[k_] * (1 - w_) + h[k_ + 1] * w_
        d2 = np.r_[np.abs(a_[:, 2:] - 2 * a_[:, 1:-1] + a_[:, :-2]).ravel(), np.abs(a_[2:] - 2 * a_[1:-1] + a_[:-2]).ravel()]
        f_, p_ = float((d2 > 300).mean()), float(np.percentile(d2, 99))
        if f_ > 0.02 or p_ > 400:
            fautes.append(f"{t:g} Ma : {f_:.1%}, P99 {p_:.0f} m")
        if p_ > pire[1]:
            pire = (f_, p_, t)
    ok("R28 carte sans facettes ni coutures à tout instant (mesure et seuils de R4, de −84 Ma à aujourd'hui, pas de 0,5 Ma)",
       not fautes, f"{len(fautes)} instants fautifs ; " + "; ".join(fautes[:4]) + f" | pire P99 {pire[1]:.0f} m à {pire[2]:g} Ma ({pire[0]:.1%})")

    controles_paleogeo_donnees(meta, h)

    taille = sum(os.path.getsize(os.path.join(ICI, "donnees", n)) for n in os.listdir(os.path.join(ICI, "donnees")))
    ok("D10 paquet ≤ 10 Mo avant la première image", taille <= 10e6, f"{taille/1e6:.1f} Mo")
    return meta, h, f, coupes


# ---------------------------------------------------------------- paléogéographie (revue du maître, 08/12)
# Lieux (coordonnées publiées) et ce que la littérature dit de leur rivage.
# Nice : le bassin liguro-provençal s'ouvre par rifting à l'Oligocène (≈ 30–23 Ma, Séranne 1999, Geol. Soc. Spec.
# Publ. 156, 15) puis par accrétion océanique pendant la rotation du bloc corso-sarde, 21–16 Ma (Gattacceca et al.
# 2007, Earth Planet. Sci. Lett. 258, 359 ; Speranza et al. 2002, Tectonophysics 347, 231) : depuis ≈ 20 Ma la
# mer est au sud de Nice et la côte des Alpes-Maritimes est à sa place (marge nord du bassin).
# Pô : la plaine du Pô est un golfe marin (avant-fosse des Apennins et des Alpes du Sud) du Miocène au Pléistocène
# inférieur ; la mer pliocène atteint le pied des Alpes et le Piémont (sables d'Asti) ; le Piémont émerge vers
# 3 Ma (début du Villafranchien à Villafranca d'Asti, Carraro 1996, Il Quaternario 9, 5) ; la plaine lombarde
# passe du marin au continental vers 0,9 Ma (Muttoni et al. 2003, Geology 31, 989) ; progradation vers l'est des
# systèmes plateau–talus (Ghielmi et al. 2013, Mar. Petrol. Geol. 42, 50). La crise messinienne (5,97–5,33 Ma,
# Krijgsman et al. 1999, Nature 400, 652), où le golfe s'est vidé, n'est pas représentée (hypothèse signalée) :
# elle est hors du contrôle.
NICE = (7.27, 43.70)
GOLFE_PO = {"Milan": ((9.19, 45.46), -1.5, -0.5), "Plaisance": ((9.69, 45.05), -1.5, -0.5), "Asti": ((8.21, 44.90), -3.5, -2.5)}
MESSINIEN = (-5.97, -5.33)


def km_de(meta, lo, la):
    o = meta["carte"].get("origine_lonlat", [5.72, 45.19])
    return (lo - o[0]) * 111.32 * np.cos(np.radians(o[1])), (la - o[1]) * 110.57


def _instant(meta, t):
    T = np.array(meta["temps_ma"], float)
    tt = min(T[-1], max(T[0], t)); k = 0
    while k < len(T) - 2 and T[k + 1] <= tt:
        k += 1
    return k, min(1.0, max(0.0, (tt - T[k]) / (T[k + 1] - T[k])))


def champ_page(meta, h, t):
    """Altitude aux nœuds telle que la page l'interpole : linéaire dans le temps entre deux images."""
    k, w = _instant(meta, t)
    return h[k] * (1 - w) + h[k + 1] * w


def alt_page(meta, h, t, x, y):
    """Altitude telle que la page la dessine : linéaire dans le temps, bilinéaire entre les nœuds (le rivage)."""
    c = meta["carte"]
    x, y = np.asarray(x, float), np.asarray(y, float)
    fj = np.clip((x - c["x0_km"]) / c["pas_km"], 0, c["nx"] - 1.0001); fi = np.clip((y - c["y0_km"]) / c["pas_km"], 0, c["ny"] - 1.0001)
    j, i = fj.astype(int), fi.astype(int); a, b = fj - j, fi - i
    H = champ_page(meta, h, t)
    return (H[i, j] * (1 - a) + H[i, j + 1] * a) * (1 - b) + (H[i + 1, j] * (1 - a) + H[i + 1, j + 1] * a) * b


def relief_fin_paquet(meta):
    """Relief fin publié (int8 ou int16 × pas_m, grille de 2 km calée sur les nœuds de la carte), ou None."""
    rf = meta.get("relief_fin")
    if not rf:
        return None
    b = gzip.decompress(open(os.path.join(ICI, "donnees", rf["fichier"]), "rb").read())
    nt = len(meta["temps_ma"])
    D = np.frombuffer(b, "<i2" if rf.get("type") == "int16" else np.int8)[: nt * rf["ny"] * rf["nx"]].reshape(nt, rf["ny"], rf["nx"])
    return rf, D.astype(np.float32) * rf["pas_m"]


def alt_affichee(meta, h, rf, t, x, y):
    """Altitude que la page dessine (teinte, ombrage) : carte bilinéaire aux nœuds du relief fin + relief fin, linéaires
    dans le temps (orogenese.js, ombrageFin), puis bilinéaire entre les nœuds du relief fin. Sans relief fin : la carte."""
    if rf is None:
        return alt_page(meta, h, t, x, y)
    rf, D = rf
    c = meta["carte"]; f = int(round(c["pas_km"] / rf["pas_km"]))
    k, w = _instant(meta, t)
    H = champ_page(meta, h, t)
    I, J = np.arange(rf["ny"]), np.arange(rf["nx"])
    i = np.minimum(c["ny"] - 2, I // f); b = I / f - i
    j = np.minimum(c["nx"] - 2, J // f); a = J / f - j
    hc = ((H[i][:, j] * (1 - a) + H[i][:, j + 1] * a) * (1 - b)[:, None]
          + (H[i + 1][:, j] * (1 - a) + H[i + 1][:, j + 1] * a) * b[:, None])
    Z = hc + D[k] * (1 - w) + D[k + 1] * w
    fj = min(max((x - c["x0_km"]) / rf["pas_km"], 0), rf["nx"] - 1.0001); fi = min(max((y - c["y0_km"]) / rf["pas_km"], 0), rf["ny"] - 1.0001)
    jj, ii = int(fj), int(fi); a_, b_ = fj - jj, fi - ii
    return (Z[ii, jj] * (1 - a_) + Z[ii, jj + 1] * a_) * (1 - b_) + (Z[ii + 1, jj] * (1 - a_) + Z[ii + 1, jj + 1] * a_) * b_


def cadre_temps(meta, t):
    """Cadre de la page à l'instant t, sans geste du visiteur (orogenese.js, cadre) : largeur, hauteur, centre (km)."""
    c = meta["carte"]; NX, NY, P = c["nx"], c["ny"], c["pas_km"]
    l0, cx0, cy0 = NX * P, c["x0_km"] + (NX - 1) * P / 2, c["y0_km"] + (NY - 1) * P / 2
    u = min(1, max(0, (t + 10) / 8)); e = u * u * (3 - 2 * u)
    l = l0 * (204.8 / l0) ** e
    return l, l * NY / NX, cx0 * (1 - e), cy0 * (1 - e)


def _composantes(m):
    """Composantes connexes (4-connexité) d'un masque booléen, sans scipy."""
    lab = np.zeros(m.shape, np.int32); n = 0
    H, W = m.shape
    for i0, j0 in zip(*np.nonzero(m)):
        if lab[i0, j0]:
            continue
        n += 1; pile = [(i0, j0)]; lab[i0, j0] = n
        while pile:
            i, j = pile.pop()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < H and 0 <= b < W and m[a, b] and not lab[a, b]:
                    lab[a, b] = n; pile.append((a, b))
    return lab, n


def controles_paleogeo_donnees(meta, h):
    T = np.array(meta["temps_ma"], float)
    # R20 (données) mer liguro-provençale au sud de Nice et Nice sur la côte, de −20 Ma à aujourd'hui (pas de 0,5 Ma) :
    # 12 points de 25 à 45 km au sud de Nice, de 10 km à l'ouest à 20 km à l'est (bathymétrie d'aujourd'hui : 1 500 à
    # 2 500 m), tous sous la mer ; la mer et la terre à moins de 6 km de Nice (Nice sur le rivage, à la maille près).
    xn, yn = km_de(meta, *NICE)
    sud = [(xn + dx, yn - dy) for dx in (-10, 0, 10, 20) for dy in (25, 35, 45)]
    ang = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    disque = [(xn, yn)] + [(xn + r * np.cos(a), yn + r * np.sin(a)) for r in (2, 4, 6) for a in ang]
    fautes = []
    for t in np.round(np.arange(-20, 0.001, 0.5), 2):
        zs = alt_page(meta, h, t, *zip(*sud))
        zd = alt_page(meta, h, t, *zip(*disque))
        if (zs >= 0).any():
            fautes.append(f"{t:g} Ma : {(zs >= 0).sum()}/12 points au sud de Nice émergés (max {zs.max():.0f} m)")
        if not ((zd < 0).any() and (zd >= 0).any()):
            fautes.append(f"{t:g} Ma : Nice {'dans les terres' if (zd >= 0).all() else 'sous la mer'} ({zd[0]:.0f} m)")
    ok("R20 mer liguro-provençale au sud de Nice (25–45 km) et Nice sur le rivage (± 6 km), de −20 Ma à aujourd'hui (données publiées, pas de 0,5 Ma)",
       not fautes, f"{len(fautes)} fautes ; " + "; ".join(fautes[:4]))

    # R21 (données) golfe marin du Pô : Milan, Plaisance et Asti sous la mer de −20 Ma jusqu'à leur émersion publiée,
    # à l'air libre ensuite (pas de 0,5 Ma ; Messinien hors contrôle, non représenté)
    fautes, lu = [], []
    for nom, ((lo, la), mer_jusqua, terre_des) in GOLFE_PO.items():
        x, y = km_de(meta, lo, la)
        for t in np.round(np.arange(-20, 0.001, 0.5), 2):
            if MESSINIEN[0] <= t <= MESSINIEN[1]:
                continue
            z = float(alt_page(meta, h, t, x, y))
            if t <= mer_jusqua and z >= 0:
                fautes.append(f"{nom} émergé à {t:g} Ma ({z:.0f} m)")
            if t >= terre_des and z < 0:
                fautes.append(f"{nom} sous la mer à {t:g} Ma ({z:.0f} m)")
        lu.append(f"{nom} {float(alt_page(meta, h, -12, x, y)):.0f} m à −12 Ma")
    ok("R21 golfe marin du Pô : Milan et Plaisance sous la mer de −20 à −1,5 Ma, Asti jusqu'à −3,5 Ma, à l'air libre après −0,5 et −2,5 Ma (Muttoni et al. 2003 ; Carraro 1996)",
       not fautes, f"{len(fautes)} fautes ; " + "; ".join(fautes[:4]) + " | " + ", ".join(lu))

    # R22 part de mer de la carte (telle que la page la dessine) sans saut de plus de 5 points entre deux instants
    # distants de 0,5 Ma, de −84 Ma à aujourd'hui, sauf événement signalé dans le paquet (meta.evenements :
    # [début, fin, nom], en Ma)
    ev = meta.get("evenements", [])
    ts = np.round(np.arange(T[0], T[-1] + 0.001, 0.5), 2)
    part = np.array([100.0 * (champ_page(meta, h, t) < 0).mean() for t in ts])
    sauts = [(ts[q], ts[q + 1], part[q + 1] - part[q]) for q in range(len(ts) - 1)
             if abs(part[q + 1] - part[q]) > 5 and not any(a <= ts[q] and ts[q + 1] <= b for a, b, *_ in ev)]
    pire = max(sauts, key=lambda s: abs(s[2])) if sauts else None
    vu = lambda t: part[int(np.argmin(abs(ts - t)))]
    ok("R22 part de mer de la carte sans saut de plus de 5 points en 0,5 Ma, de −84 Ma à aujourd'hui (hors événement signalé)",
       not sauts, f"{len(sauts)} sauts" + (f" ; pire {pire[0]:g} → {pire[1]:g} Ma : {pire[2]:+.1f} points" if pire else "")
       + f" ; mer à −45 Ma {vu(-45):.0f} %, −12 Ma {vu(-12):.0f} %, −10 Ma {vu(-10):.0f} %, aujourd'hui {vu(0):.0f} %")

    # R24 aucune mer close : une étendue sous le niveau de la mer qui ne communique pas avec la mer ouverte (le bord
    # de la carte) n'est pas une mer — un bassin fermé se comble de sédiments ou devient un lac. La revue montrait une
    # tache bleue isolée à −20 Ma et un petit lac bleu à −12 Ma (pas de 0,5 Ma, nœuds de 4 km, connexité par les côtés)
    fautes = []
    for t in ts:
        lab, n = _composantes(champ_page(meta, h, t) < 0)
        if n == 0:
            continue
        bord = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist()) - {0}
        closes = [q for q in range(1, n + 1) if q not in bord]
        if closes:
            aire = sum(int((lab == q).sum()) for q in closes) * meta["carte"]["pas_km"] ** 2
            fautes.append(f"{t:g} Ma : {len(closes)} mer(s) close(s), {aire:.0f} km²")
    ok("R24 aucune mer close sur la carte (toute étendue sous le niveau de la mer communique avec la mer ouverte), −84 Ma à aujourd'hui",
       not fautes, f"{len(fautes)} instants fautifs ; " + "; ".join(fautes[:4]))

    # R25 (revue d'usage du 08/12, passage 10) : rivages et courbes de niveau sans escalier de la maille de 4 km. La
    # revue montrait la mer de la molasse (−20 Ma), la ria du Rhône (−5 Ma) et la côte adriatique en marches d'escalier,
    # et des paliers d'altitude crénelés : des masques posés nœud par nœud. Mesure : la courbe (0, 300, 800, 1 500 m) de
    # l'altitude telle que la page la dessine (bilinéaire, linéaire dans le temps), rééchantillonnée au km ; un point
    # est « en escalier » quand sa tangente à 2 km est alignée sur la maille (± 8°) et s'écarte de plus de 20° de la
    # tangente à 12 km, avec, à moins de 4 km le long de la courbe, des marches dans les deux directions de la maille. Par carreau de 100 km portant ≥ 40 km de courbe : ≤ 5 % de points en escalier (rivages
    # naturels d'ETOPO1 à la même maille : 0 à 3 %), de −84 Ma à aujourd'hui, pas de 0,5 Ma.
    fautes = []
    for niv in (0, 300, 800, 1500):
        for t in ts:
            for (kx, ky), v in escalier_carreaux(champ_page(meta, h, t), niv, meta["carte"]).items():
                if v > 5:
                    fautes.append((v, t, niv, kx, ky))
    fautes.sort(reverse=True)
    c_ = meta["carte"]
    ok("R25 rivages et courbes de niveau (0, 300, 800, 1 500 m) sans escalier de la maille : ≤ 5 % de points en escalier par carreau de 100 km, −84 Ma à aujourd'hui",
       not fautes, f"{len(fautes)} carreaux × instants fautifs ; " + "; ".join(
           f"{v:.0f} % à {t:g} Ma, {niv} m, carreau x {c_['x0_km'] + 100 * kx:.0f}, y {c_['y0_km'] + 100 * ky:.0f} km" for v, t, niv, kx, ky in fautes[:4]))

    # R26 (retour du maître, 08/12 : « Grenoble 2 480 m à −2 Ma ») : les villes de vallée et de plaine aux instants
    # intermédiaires, avant le relief réel. Grenoble (cluse de l'Isère), Lyon (Rhône), Turin (Pô) et Milan (plaine du
    # Pô) sont au fond de vallées dont le niveau de base est celui du Rhône et du Pô : la mer pliocène remontait la ria
    # du Rhône au-delà de Lyon jusqu'à ≈ 3,6 Ma (Clauzon 1982) et le golfe du Pô jusqu'au pied des Alpes (R21). Depuis
    # −3 Ma, leur altitude n'a pas pu dépasser de plus de 500 m celle d'aujourd'hui (altitude de la carte telle que la
    # page la dessine, à −3, −2,5, −2, −1,5, −1 et −0,5 Ma).
    villes = {"Grenoble": ((5.72, 45.19), 214), "Lyon": ((4.84, 45.76), 170), "Turin": ((7.68, 45.07), 239), "Milan": ((9.19, 45.46), 120)}
    fautes, lu = [], []
    for nom, ((lo, la), z0) in villes.items():
        x, y = km_de(meta, lo, la)
        for t in (-3, -2.5, -2, -1.5, -1, -0.5):
            z = float(alt_page(meta, h, t, x, y))
            if z > z0 + 500:
                fautes.append(f"{nom} {z:.0f} m à {t:g} Ma")
        lu.append(f"{nom} {float(alt_page(meta, h, -2, x, y)):.0f} m à −2 Ma (aujourd'hui {z0} m)")
    ok("R26 villes de vallée et de plaine (Grenoble, Lyon, Turin, Milan) à moins de 500 m au-dessus de leur altitude d'aujourd'hui, de −3 Ma à −0,5 Ma",
       not fautes, f"{len(fautes)} fautes ; " + "; ".join(fautes[:4]) + " | " + ", ".join(lu))

    # R27 (revue du maître, planche orogenese-5 : « à −5 Ma, pas de ria pliocène du Rhône remontant jusqu'à Lyon ») :
    # à la fin de la crise messinienne (5,33 Ma), la mer pliocène envahit le canyon creusé par le Rhône pendant
    # l'assèchement de la Méditerranée et forme une ria qui remonte à ≈ 300 km de la côte, jusqu'à Lyon (Clauzon 1982,
    # Bull. Soc. géol. France 24, 597 ; Clauzon et al. 1995) ; les deltas de Gilbert la comblent ensuite du nord vers le
    # sud. À −5 et −4,5 Ma : l'axe du Rhône sous la mer, d'Arles à Givors (points sur le fleuve d'aujourd'hui), la mer à
    # moins de 6 km du confluent de Lyon, et cette mer reliée à la Méditerranée (la mer ouverte, bord de la carte).
    axe = {"Arles": (4.63, 43.68), "Avignon": (4.81, 43.95), "Montélimar": (4.70, 44.56), "Valence": (4.88, 44.93),
           "Vienne": (4.87, 45.52), "Givors": (4.77, 45.59)}
    fautes, lu = [], []
    xl_, yl_ = km_de(meta, 4.82, 45.73)                          # confluent Rhône–Saône (Lyon)
    disque = [(xl_, yl_)] + [(xl_ + r * np.cos(a), yl_ + r * np.sin(a)) for r in (2, 4, 6) for a in ang]
    c_ = meta["carte"]
    for t in (-5.0, -4.5):
        Hn = champ_page(meta, h, t)
        lab, n = _composantes(Hn < 0)
        bord = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist()) - {0}
        for nom, (lo, la) in axe.items():
            x, y = km_de(meta, lo, la)
            z = float(alt_page(meta, h, t, x, y))
            # composante de mer du nœud le plus bas des quatre qui entourent le point
            j0, i0 = int((x - c_["x0_km"]) // c_["pas_km"]), int((y - c_["y0_km"]) // c_["pas_km"])
            q = min(((i0 + a, j0 + b) for a in (0, 1) for b in (0, 1)), key=lambda p: Hn[p])
            if z >= 0:
                fautes.append(f"{nom} émergé à {t:g} Ma ({z:.0f} m)")
            elif lab[q] not in bord:
                fautes.append(f"{nom} sous une mer close à {t:g} Ma")
            if t == -5.0:
                lu.append(f"{nom} {z:.0f} m")
        zd = alt_page(meta, h, t, *zip(*disque))
        if not (zd < 0).any():
            fautes.append(f"pas de mer à moins de 6 km de Lyon à {t:g} Ma (min {zd.min():.0f} m)")
    ok("R27 ria pliocène du Rhône jusqu'à Lyon (Clauzon 1982) : à −5 et −4,5 Ma, le Rhône sous la mer d'Arles à Givors, la mer à moins de 6 km de Lyon, reliée à la Méditerranée",
       not fautes, f"{len(fautes)} fautes ; " + "; ".join(fautes[:4]) + " | à −5 Ma : " + ", ".join(lu))

    # R29 (ÉTAT du 14/12, passage 12 : « l'avant-pays autour de Lyon reste à ≈ 800 m hors de la vallée, réel 200–500 m »)
    # Avant-pays du Rhône hors des grandes vallées : plaine de la Bresse, plateau de la Dombes, Lyonnais de l'est,
    # Bas-Dauphiné (Isle-Crémieu, Bourbre, Bièvre, Chambaran), Valentinois, Tricastin, Comtat. Ce sont des surfaces de
    # comblement pliocènes et quaternaires (lac bressan pliocène ; cailloutis des plateaux du Bas-Dauphiné et de
    # Chambaran ; moraines et alluvions de la Dombes) au-dessus d'une ria pliocène au niveau de la mer jusqu'à Lyon
    # (Clauzon 1982 ; Mandier 1988, « Le relief de la moyenne vallée du Rhône au Tertiaire et au Quaternaire ») :
    # depuis 5 Ma, l'érosion n'y a enlevé que quelques centaines de mètres au plus (dénudation de l'avant-pays
    # ≤ 0,06 mm/an). Mesure : altitude de la carte telle que la page la dessine, aux lieux ci-dessous (altitude
    # d'aujourd'hui : ETOPO1, NOAA, à la minute d'arc) ; de −5 à −0,5 Ma (pas de 0,5 Ma), au plus l'altitude
    # d'aujourd'hui + 300 m ; aujourd'hui, à ± 250 m de l'altitude d'aujourd'hui (maille de 4 km).
    avant_pays = {"Louhans": ((5.22, 46.63), 179), "Bourg-en-Bresse": ((5.23, 46.20), 232), "Villars-les-Dombes": ((5.03, 45.99), 278),
                  "Saint-Priest": ((4.94, 45.70), 205), "Heyrieux": ((5.06, 45.63), 291), "Crémieu": ((5.25, 45.72), 265),
                  "Bourgoin-Jallieu": ((5.27, 45.59), 278), "La Côte-Saint-André": ((5.26, 45.39), 353), "Roybon": ((5.24, 45.26), 567),
                  "Beaurepaire": ((5.05, 45.34), 262), "Chabeuil": ((5.02, 44.90), 209), "Valréas": ((4.99, 44.38), 224),
                  "Carpentras": ((5.05, 44.06), 100)}
    fautes, lu = [], []
    for nom, ((lo, la), z0) in avant_pays.items():
        x, y = km_de(meta, lo, la)
        for t in np.round(np.arange(-5, -0.499, 0.5), 2):
            z = float(alt_page(meta, h, t, x, y))
            if z > z0 + 300:
                fautes.append(f"{nom} {z:.0f} m à {t:g} Ma (aujourd'hui {z0} m)")
        z = float(alt_page(meta, h, 0, x, y))
        if abs(z - z0) > 250:
            fautes.append(f"{nom} {z:.0f} m aujourd'hui (réel {z0} m)")
        lu.append(f"{nom} {float(alt_page(meta, h, -2, x, y)):.0f}/{z:.0f} m ({z0})")
    ok("R29 avant-pays du Rhône hors des grandes vallées (Bresse, Dombes, Lyonnais, Bas-Dauphiné, Valentinois, Tricastin, Comtat ; 13 lieux) : ≤ altitude d'aujourd'hui + 300 m de −5 à −0,5 Ma, à ± 250 m aujourd'hui",
       not fautes, f"{len(fautes)} fautes ; " + "; ".join(fautes[:4]) + " | à −2 Ma / aujourd'hui (réel) : " + ", ".join(lu))

    # R30 (revue d'usage du 14/12, passage 13 : dans le cadre resserré sur Grenoble, la Maurienne, l'Oisans, la cluse de
    # Chambéry sont des plateaux de 2 500 à 4 500 m à −2 Ma — Saint-Jean-de-Maurienne 4 391 m, Bourg-d'Oisans 3 912 m —
    # et le grand sillon de l'Isère n'a aucun affluent) : le réseau des vallées alpines est en place avant les glaciations
    # (vallées fluviales du Pliocène, creusées jusqu'au canyon messinien en aval : Clauzon 1982 ; Kuhlemann et al. 2002 ;
    # surcreusement glaciaire ensuite). Mesure de R26 (villes de fond de vallée, altitude ≤ altitude d'aujourd'hui
    # + 500 m) sur les grands affluents, de −3 Ma à aujourd'hui (pas de 0,5 Ma), sur le relief que la page dessine
    # (teinte et ombrage) : carte bilinéaire aux nœuds du relief fin (2 km) + relief fin, linéaires dans le temps, puis
    # bilinéaire entre les nœuds de 2 km (orogenese.js, ombrageFin). Une vallée de 1 à 3 km de fond n'est pas
    # représentable à la maille de 4 km de la carte sans facettes (R4) : le relief réel lui-même, vu à cette maille,
    # met ces villes 300 à 900 m au-dessus de leur altitude. Altitudes d'aujourd'hui : IGN et offices fédéraux.
    fond_vallee = {"Chambéry": ((5.917, 45.566), 270), "Albertville": ((6.392, 45.676), 344), "Moûtiers": ((6.531, 45.485), 479),
                   "Saint-Jean-de-Maurienne": ((6.353, 45.277), 556), "Vizille": ((5.771, 45.078), 290),
                   "Le Bourg-d'Oisans": ((6.031, 45.055), 720), "Die": ((5.370, 44.754), 415), "Annecy": ((6.129, 45.899), 448),
                   "Genève": ((6.143, 46.204), 375), "Sisteron": ((5.944, 44.195), 490), "Briançon": ((6.643, 44.897), 1326),
                   "Aoste": ((7.320, 45.737), 583), "Martigny": ((7.070, 46.100), 471)}
    fautes, lu = [], []
    rf = relief_fin_paquet(meta)
    for nom, ((lo, la), z0) in fond_vallee.items():
        x, y = km_de(meta, lo, la)
        pire_ = max((float(alt_affichee(meta, h, rf, t, x, y)), t) for t in np.round(np.arange(-3, 0.001, 0.5), 2))
        if pire_[0] > z0 + 500:
            fautes.append(f"{nom} {pire_[0]:.0f} m à {pire_[1]:g} Ma (aujourd'hui {z0} m)")
        lu.append(f"{nom} {float(alt_affichee(meta, h, rf, -2, x, y)):.0f} m")
    ok("R30 vallées alpines ramifiées : villes de fond de vallée des affluents (13, de Chambéry à Martigny), sur le relief dessiné (carte + relief fin), ≤ altitude d'aujourd'hui + 500 m, de −3 Ma à aujourd'hui",
       not fautes, f"{len(fautes)} fautes ; " + "; ".join(fautes[:5]) + " | à −2 Ma : " + ", ".join(lu))


def escalier_carreaux(H, niv, c):
    """Part (%) de points « en escalier » de la courbe de niveau niv, par carreau de 100 km (≥ 40 km de courbe)."""
    from skimage import measure
    from scipy import ndimage
    U, P = 4, c["pas_km"]
    Z = ndimage.zoom(H.astype(float), U, order=1, mode="nearest", grid_mode=False)
    fy, fx = P * (H.shape[0] - 1) / (Z.shape[0] - 1), P * (H.shape[1] - 1) / (Z.shape[1] - 1)
    res = {}
    for ct in measure.find_contours(Z, niv):
        y, x = ct[:, 0] * fy, ct[:, 1] * fx
        s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
        if s[-1] < 14:
            continue
        q = np.arange(0, s[-1], 1.0); xq = np.interp(q, s, x); yq = np.interp(q, s, y); L = 6
        a = np.arctan2(yq[2:] - yq[:-2], xq[2:] - xq[:-2])[L - 1: len(q) - 2 - L + 1]
        A = np.arctan2(yq[2 * L:] - yq[:-2 * L], xq[2 * L:] - xq[:-2 * L])
        dev = np.degrees(np.abs(np.angle(np.exp(1j * (a - A))))); ad = np.degrees(a) % 180
        hz = (np.minimum(ad, 180 - ad) <= 8) & (dev > 20)              # marche horizontale
        vt = (np.abs(ad - 90) <= 8) & (dev > 20)                       # marche verticale
        # escalier : marches horizontales ET verticales à moins de 4 km le long de la courbe (un méandre qui passe une
        # fois par la direction de la maille n'en est pas un)
        k4 = np.ones(9)
        n_ = hz.size
        e = (hz | vt) & (np.convolve(hz, k4)[4: 4 + n_] > 0) & (np.convolve(vt, k4)[4: 4 + n_] > 0)
        for kx, ky, v in zip((xq[L:-L] // 100).astype(int), (yq[L:-L] // 100).astype(int), e):
            r = res.setdefault((int(kx), int(ky)), [0, 0]); r[0] += 1; r[1] += int(v)
    return {k: 100.0 * v[1] / v[0] for k, v in res.items() if v[0] >= 40}


def energie_bande(img, l0, l1):
    """Énergie spectrale (moyenne du carré du module, fenêtre de Hann) entre les longueurs d'onde l0 et l1, en pixels
    (même mesure que C19 de labo/terre)."""
    hh, ww = img.shape; f = (img - img.mean()) * np.outer(np.hanning(hh), np.hanning(ww))
    P = np.abs(np.fft.fft2(f)) ** 2
    fy, fx = np.meshgrid(np.fft.fftfreq(hh), np.fft.fftfreq(ww), indexing="ij"); k = np.hypot(fx, fy)
    sel = (k >= 1 / l1) & (k <= 1 / l0)
    return float(P[sel].sum() / (hh * ww) ** 2)


def mer_pixel(px):
    """Pixel peint en mer par la page (teinte de profondeur : vert ≥ 1,4 × rouge et bleu > vert) ; aucune teinte de
    fragment émergé ne remplit cette condition (Valais 143/163/173, ophiolites 111/143/124)."""
    px = np.asarray(px, float)
    return (px[..., 1] >= 1.4 * px[..., 0]) & (px[..., 2] > px[..., 1])


def controles_paleogeo_page(page, meta, O, h):
    """Revue d'usage du maître (08/12, 390 × 844) : à −12 Ma Nice à l'intérieur des terres, pas de Méditerranée, plaine
    du Pô émergée ; dans les cadres resserrés, un beige presque uni sans vallées."""
    from PIL import Image
    cache = page.add_style_tag(content=".lieu, #trace, #echelle-carte, .compteur-temps { visibility: hidden !important; }")

    def capture():
        page.wait_for_timeout(350)
        im = np.asarray(Image.open(io.BytesIO(page.locator("#carte").screenshot())).convert("RGB"), float)
        return im, page.evaluate(f"{O}.vue()")

    def pixel(im, v, x, y):
        s = im.shape[1] / v["largeur_km"]
        j = int((x - (v["centre_km"][0] - v["largeur_km"] / 2)) * s); i = int(((v["centre_km"][1] + v["hauteur_km"] / 2) - y) * s)
        if 2 <= i < im.shape[0] - 2 and 2 <= j < im.shape[1] - 2:
            return im[i - 2: i + 3, j - 2: j + 3].reshape(-1, 3).mean(0)
        return None

    # R20b : à l'écran, la mer au sud de Nice quand Nice est dans le cadre du temps (−20 → −7 Ma)
    xn, yn = km_de(meta, *NICE)
    fautes, vus = [], 0
    for t in (-20, -16, -12, -10, -8, -7):
        l, hk, cx, cy = cadre_temps(meta, t)
        if not (abs(xn - cx) < l / 2 - 10 and abs(yn - 35 - cy) < hk / 2 - 10):
            continue
        page.evaluate(f"{O}.aller({t})"); im, v = capture()
        for dx in (-10, 0, 10, 20):
            p = pixel(im, v, xn + dx, yn - 35)
            if p is None:
                continue
            vus += 1
            if not mer_pixel(p):
                fautes.append(f"{t:g} Ma, {dx:+d} km : {p.astype(int).tolist()}")
    ok("R20b à l'écran, la mer au sud de Nice (35 km) à chaque instant où Nice est dans le cadre du temps (−20 → −7 Ma)",
       vus >= 8 and not fautes, f"{vus} pixels mesurés ; " + ("; ".join(fautes[:4]) or "tous en mer"))

    # R21b : à l'écran, Milan dans le golfe du Pô à −12 et −6 Ma
    xm, ym = km_de(meta, 9.19, 45.46)
    det, bon = [], True
    for t in (-12, -6):
        page.evaluate(f"{O}.aller({t})"); im, v = capture()
        p = pixel(im, v, xm, ym)
        okp = p is not None and bool(mer_pixel(p)); bon &= okp
        det.append(f"{t} Ma : {'hors cadre' if p is None else p.astype(int).tolist()}")
    ok("R21b à l'écran, Milan dans le golfe marin du Pô à −12 et −6 Ma", bon, " ; ".join(det))

    # R23 relief lisible dans le cadre resserré : énergie de la luminance de la carte aux longueurs d'onde de 2 à 20 km,
    # dans un cadre de ≈ 205 km centré sur Grenoble (−20 Ma zoomé à la molette, −5 Ma zoomé, −2,7 Ma), ≥ 60 % de celle
    # du relief réel de S7 (Copernicus ombré, drapé de Sentinel-2) que la page montre aujourd'hui au même cadre (seuil
    # de C19, labo/terre). Noms, trace, échelle et compteur masqués.
    # Décision D-52 du maître (08/12) : le cadre ENTIER est mesuré à −16, −12, −8, −5 et −2,7 Ma ; à −20 Ma, la chaîne
    # n'occupe qu'une partie du cadre (à l'ouest, l'avant-pays de la molasse, < 160 m) : on y mesure la partie du cadre
    # où la carte dépasse 500 m (énergie moyenne de la luminance filtrée 2–20 km sur cette partie, comparée à la même
    # mesure sur tout le cadre réel), même seuil 60 %, et sa part du cadre est affichée.
    def zoom_grenoble(t):
        page.evaluate(f"{O}.aller({t})")
        page.evaluate("document.getElementById('cadre').dispatchEvent(new MouseEvent('dblclick', {bubbles: true}))")
        for _ in range(60):
            v = page.evaluate(f"{O}.vue()")
            if v["largeur_km"] <= 212:
                break
            rc = page.evaluate("(() => { const r = document.getElementById('carte').getBoundingClientRect(); return [r.left, r.top, r.width]; })()")
            s0 = rc[2] / v["largeur_km"]
            page.mouse.move(rc[0] + (0 - (v["centre_km"][0] - v["largeur_km"] / 2)) * s0,
                            rc[1] + ((v["centre_km"][1] + v["hauteur_km"] / 2) - 0) * s0)
            page.mouse.wheel(0, -40 if v["largeur_km"] < 240 else -200); page.wait_for_timeout(60)
        return capture()

    def energie(im, v):
        lum = 0.2126 * im[..., 0] + 0.7152 * im[..., 1] + 0.0722 * im[..., 2]
        s = im.shape[1] / v["largeur_km"]                        # pixels par km
        return energie_bande(lum, 2 * s, 20 * s)
    if meta.get("relief_fin"):
        try:
            page.wait_for_function(f"{O}.raccord().fin", timeout=60000)
        except Exception:
            pass
    def energie_zone(im, v, zone):
        """Moyenne, sur la zone, du carré de la luminance filtrée entre 2 et 20 km (filtre de Fourier sur le cadre
        prolongé en miroir : pas de bord artificiel)."""
        lum = 0.2126 * im[..., 0] + 0.7152 * im[..., 1] + 0.0722 * im[..., 2]
        s = im.shape[1] / v["largeur_km"]
        hh, ww = lum.shape; ph, pw = hh // 2, ww // 2
        L = np.pad(lum - lum.mean(), ((ph, ph), (pw, pw)), mode="reflect")
        fy, fx = np.meshgrid(np.fft.fftfreq(L.shape[0]), np.fft.fftfreq(L.shape[1]), indexing="ij"); k = np.hypot(fx, fy)
        B = np.real(np.fft.ifft2(np.fft.fft2(L) * ((k >= 1 / (20 * s)) & (k <= 1 / (2 * s)))))[ph: ph + hh, pw: pw + ww]
        return float((B[zone] ** 2).mean()) if zone.any() else 0.0

    page.evaluate(f"{O}.aller(0)"); page.wait_for_timeout(600)
    im0, v0 = capture(); e0 = energie(im0, v0); z0 = energie_zone(im0, v0, np.ones(im0.shape[:2], bool))
    det, bon = [f"aujourd'hui (relief réel, {v0['largeur_km']:.0f} km) {e0:.3g}"], True
    for t in (-20, -16, -12, -8, -5, -2.7):
        im, v = zoom_grenoble(t)
        if t == -20:
            hh, ww = im.shape[:2]; s = ww / v["largeur_km"]
            X = v["centre_km"][0] - v["largeur_km"] / 2 + (np.arange(ww) + 0.5) / s
            Y = v["centre_km"][1] + v["hauteur_km"] / 2 - (np.arange(hh) + 0.5) / s
            XX, YY = np.meshgrid(X[::4], Y[::4])
            zc = alt_page(meta, h, t, XX.ravel(), YY.ravel()).reshape(XX.shape)
            zone = np.repeat(np.repeat(zc > 500, 4, 0), 4, 1)[:hh, :ww]
            e = energie_zone(im, v, zone); r = e / max(z0, 1e-12)
            okt = r >= 0.6 and v["largeur_km"] <= 215 and zone.any(); bon &= okt
            det.append(f"{t:g} Ma ({v['largeur_km']:.0f} km), partie > 500 m ({100 * zone.mean():.0f} % du cadre) {100 * r:.0f} %"
                       + ("" if okt else " ✗"))
            continue
        e = energie(im, v)
        okt = e >= 0.6 * e0 and v["largeur_km"] <= 215; bon &= okt
        det.append(f"{t:g} Ma ({v['largeur_km']:.0f} km) {100 * e / max(e0, 1e-12):.0f} %" + ("" if okt else " ✗"))
    page.evaluate("document.getElementById('cadre').dispatchEvent(new MouseEvent('dblclick', {bubbles: true}))")
    ok("R23 relief lisible dans le cadre resserré (≈ 205 km sur Grenoble) : énergie de la carte à 2–20 km ≥ 60 % de celle du relief réel de S7 au même cadre (cadre entier à −16, −12, −8, −5, −2,7 Ma ; partie > 500 m à −20 Ma, D-52)",
       bon, " ; ".join(det))
    cache.evaluate("e => e.remove()")


# ---------------------------------------------------------------- page servie
def controles_page(base, paquet):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    erreurs = []
    with sync_playwright() as pw:
        nav = pw.chromium.launch(executable_path="/usr/bin/google-chrome",
                                 args=["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader",
                                       "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        page = nav.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True)
        page.on("console", lambda m: erreurs.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: erreurs.append(str(e)))
        page.goto(base + "?essai")
        try:
            page.wait_for_function("window.OROGENESE && window.OROGENESE.pret", timeout=120000)
            pret = True
        except Exception:
            pret = False
        ok("P1 page prête (paquet chargé)", pret, "; ".join(erreurs)[:200])
        if not pret or paquet is None:
            nav.close()
            return
        meta, h, f, coupes = paquet
        T = np.array(meta["temps_ma"], float)
        O = "window.OROGENESE"

        v = page.evaluate(f"{O}.vue()")
        ok("P2 vue des Alpes entières : 600–1 000 km de large à l'ouverture", 600 <= v["largeur_km"] <= 1000,
           f"{v['largeur_km']:.0f} km × {v['hauteur_km']:.0f} km")

        # P3 la page affiche le paquet publié : sondes comparées au décodage
        rng = np.random.default_rng(3)
        c = meta["carte"]
        mauvais = 0
        for t in (-80, -45, -20, 0):
            k = int(np.argmin(abs(T - t)))
            for _ in range(15):
                i, j = int(rng.integers(c["ny"])), int(rng.integers(c["nx"]))
                x, y = c["x0_km"] + j * c["pas_km"], c["y0_km"] + i * c["pas_km"]
                s = page.evaluate(f"{O}.aller({T[k]}), {O}.sonde({x}, {y})")
                if abs(s["altitude_m"] - h[k, i, j]) > 1 or s["fragment"] != int(f[k, i, j]):
                    mauvais += 1
        ok("P3 la page affiche le paquet publié (60 sondes : altitude à 1 m, fragment exact)", mauvais == 0, f"{mauvais} écarts")

        # P4 mouvement visible : images différentes d'une époque à l'autre
        imgs = []
        for t in (-80, -55, -35, -15, 0):
            page.evaluate(f"{O}.aller({t})")
            page.wait_for_timeout(300)
            imgs.append(np.asarray(Image.open(io.BytesIO(page.screenshot())).convert("L"), np.float32))
        d = [float(np.abs(imgs[i + 1] - imgs[i]).mean()) for i in range(4)]
        ok("P4 fragments et reliefs qui changent à l'écran (écart moyen ≥ 3 niveaux entre époques)", min(d) >= 3,
           ", ".join(f"{x:.1f}" for x in d))

        # P5 coupe : les couches réelles du modèle
        page.evaluate(f"{O}.aller(-20)")
        if not page.evaluate(f"{O}.coupeInfo().visible"):
            page.click("#bcoupe")
        page.wait_for_timeout(500)
        cinfo = page.evaluate(f"{O}.coupeInfo()")
        couleurs = {tuple(int(cc[i:i + 2], 16) for i in (1, 3, 5)) for cc in cinfo["couleurs_couches"]}
        px = np.asarray(Image.open(io.BytesIO(page.locator("#coupe").screenshot())).convert("RGB")).reshape(-1, 3)
        pres = sum(1 for cc in couleurs if (np.abs(px.astype(int) - cc).sum(1) <= 24).mean() > 0.002)
        ok("P5 bouton coupe : ≥ 5 couches du modèle visibles, échelle en km", cinfo["visible"] and pres >= 5 and "km" in cinfo["echelle"],
           f"{pres} couches visibles, échelle « {cinfo['echelle']} »")
        # R3 coupe centrée sur la chaîne : son point culminant (entre l'Europe et l'Adria suivies) est dans la
        # fenêtre, à 100 km au moins des bords
        cps = meta["coupes"]; ic = next(i for i, c_ in enumerate(cps) if c_["nom"].startswith("Grenoble"))
        su = {k: np.array(v, float) for k, v in meta["suivi"][cps[ic]["nom"]].items()}
        marge = []
        for t in (-40, -20, 0):
            k = int(np.argmin(abs(T - t)))
            page.evaluate(f"{O}.aller({T[k]})")
            f0, f1 = page.evaluate(f"{O}.coupeInfo().fenetre_km")
            z = coupes[ic][1][k]; xr = (np.arange(z.size) + 0.5) * cps[ic]["pas_km"]
            sel = (xr > su["Europe"][k] + 100) & (xr < su["Adria"][k])
            w_ = max(1, int(round(50 / cps[ic]["pas_km"])))
            zl = np.convolve(z, np.ones(2 * w_ + 1) / (2 * w_ + 1), "same")
            if not sel.any() or zl[sel].max() < 500:
                continue                                  # pas encore de chaîne à cet instant
            xm = xr[sel][np.argmax(zl[sel])]
            marge.append(min(xm - f0, f1 - xm))
        ok("R3 coupe centrée sur la chaîne (sommet lissé à ≥ 100 km des bords de la fenêtre, à −40, −20 et 0 Ma quand la chaîne dépasse 500 m)",
           len(marge) > 0 and min(marge) >= 100, ", ".join(f"{m_:.0f} km" for m_ in marge) or "aucune chaîne > 500 m")
        # R18 revue d'usage du 07/12 (13 h) : la coupe montrait des cases de roche de 5 km dressées au-dessus de la
        # surface calculée (ligne blanche) et des cases d'air sous elle. Mesure sur l'image affichée : au-dessus de la
        # surface (à plus de 3 px), rien que le fond ; au-dessous (à plus de 3 px), aucun pixel du fond. Surface
        # recalculée ici à partir du paquet publié (topo de la coupe, fenêtre affichée, constantes de la page).
        r18 = []
        for t in (-35, -15, -5, 0):
            k = int(np.argmin(abs(T - t)))
            page.evaluate(f"{O}.aller({T[k]})"); page.wait_for_timeout(200)
            f0, f1 = page.evaluate(f"{O}.coupeInfo().fenetre_km")
            # contenu du canevas seul (sans le filet du bord haut), découpé dans la capture de l'écran
            bx = page.evaluate("""() => { const e = document.getElementById('coupe'), r = e.getBoundingClientRect();
                return [r.left + e.clientLeft, r.top + e.clientTop, e.clientWidth, e.clientHeight]; }""")
            wc = bx[2]
            im = np.asarray(Image.open(io.BytesIO(page.screenshot(clip=dict(x=bx[0], y=bx[1], width=bx[2], height=bx[3])))).convert("RGB"), int)
            sc = im.shape[1] / wc
            p_ = cps[ic]["pas_km"]; zh = cps[ic]["z_haut_km"]; i0 = max(0, int(np.floor((zh - 6) / p_)))
            kmpx = wc / (f1 - f0)
            z = coupes[ic][1][k] / 1000.0; xr = (np.arange(z.size) + 0.5) * p_
            xs = (np.arange(im.shape[1]) + 0.5) / sc / kmpx + f0
            ys = (zh - np.interp(xs, xr, z) - i0 * p_) * kmpx * 2 * sc
            fond = (np.abs(im - np.array([4, 5, 10])).sum(-1) <= 12)
            Y = np.arange(im.shape[0])[:, None]
            dessus = Y < ys[None, :] - 3 * sc; dessous = (Y > ys[None, :] + 3 * sc)
            r18.append((t, int((dessus & ~fond).sum()), int((dessous & fond).sum())))
        ok("R18 coupe bornée par sa surface calculée : aucune roche au-dessus, aucun trou d'air dessous (à −35, −15, −5 et 0 Ma, à 3 px près)",
           all(a == 0 and b == 0 for _, a, b in r18), " ; ".join(f"{t} Ma : {a} px de roche au-dessus, {b} px de fond dessous" for t, a, b in r18))
        # R2 étiquettes des fragments : jamais sur le nom d'une ville
        chev = []
        for t in (-84, -60, -42, -30, -15, 0):
            page.evaluate(f"{O}.aller({t})")
            n_ = page.evaluate("""() => { const r = e => e.getBoundingClientRect();
              const vis = e => getComputedStyle(e).opacity > 0.2;
              const f = [...document.querySelectorAll('.lieu.frag')].filter(vis).map(r), v = [...document.querySelectorAll('.lieu.ville')].map(r);
              let n = 0; for (const a of f) for (const b of v) if (a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom) n++; return n; }""")
            chev.append(n_)
        ok("R2 étiquettes des fragments sans chevaucher les villes (6 époques)", sum(chev) == 0, f"chevauchements {chev}")
        # R13 revue d'usage du 07/12 : à −35 Ma, « Briançonnais » et « Téthys » s'écrivaient l'un sur l'autre.
        # Les étiquettes des fragments ne se chevauchent pas entre elles (marge de 2 px), d'une époque à l'autre, une
        # fois le fondu des étiquettes fini (0,6 s) : ce que lit le visiteur qui arrête le temps
        chev = []
        for t in range(-84, 1, 3):
            page.evaluate(f"{O}.aller({t})")
            page.wait_for_timeout(700)
            n_ = page.evaluate("""() => { const vis = e => +getComputedStyle(e).opacity > 0.2;
              const f = [...document.querySelectorAll('.lieu.frag')].filter(vis).map(e => [e.textContent, e.getBoundingClientRect()]);
              const out = []; for (let i = 0; i < f.length; i++) for (let j = i + 1; j < f.length; j++) { const a = f[i][1], b = f[j][1];
                if (a.left < b.right + 2 && b.left < a.right + 2 && a.top < b.bottom + 2 && b.top < a.bottom + 2) out.push(f[i][0] + "/" + f[j][0]); }
              return out; }""")
            chev += [f"{t} Ma : {x}" for x in n_]
        ok("R13 étiquettes des fragments sans se chevaucher entre elles (de −84 Ma à aujourd'hui, tous les 3 Ma)", not chev,
           "; ".join(chev[:5]) or "aucun chevauchement")

        # Z1–Z2 zoom vers Grenoble et raccord à la fin de S7 (D-41, N32)
        z = {}
        for t in (-12, -6, -1, 0):
            page.evaluate(f"{O}.aller({t})")
            z[t] = page.evaluate(f"{O}.vue()")
        g0 = z[0]["centre_km"]
        ok("Z1 le cadre se resserre vers Grenoble : 800 km à −12 Ma, décroissant, ≤ 210 km et centré sur Grenoble (± 10 km) aujourd'hui",
           z[-12]["largeur_km"] >= 780 and z[-12]["largeur_km"] > z[-6]["largeur_km"] > z[0]["largeur_km"] and z[0]["largeur_km"] <= 210
           and abs(g0[0]) <= 10 and abs(g0[1]) <= 10,
           ", ".join(f"{t} Ma : {v['largeur_km']:.0f} km" for t, v in z.items()) + f" ; centre {g0[0]:.0f}, {g0[1]:.0f} km")
        try:
            page.wait_for_function(f"{O}.raccord().charge", timeout=60000)
        except Exception:
            pass
        r = {t: page.evaluate(f"{O}.aller({t}), {O}.raccord()") for t in (-3, -1, 0)}
        ok("Z2 raccord à S7 : relief réel (Copernicus) et mosaïque Sentinel-2 chargés, part du réel 0 avant −2 Ma, 100 % aujourd'hui",
           r[0]["charge"] and r[-3]["part"] == 0 and 0 < r[-1]["part"] < 1 and r[0]["part"] == 1,
           ", ".join(f"{t} Ma : {v['part']:.2f}" for t, v in r.items()))

        # P6 compteur : cible de l'aiguille = vitesse réelle (log, à 1°), lisible, sans masquer les commandes
        v = page.evaluate(f"""async () => {{
            const A = {O}; A.aller(-70); A.lire();
            const image = () => new Promise(r => requestAnimationFrame(ts => r([ts, A.temps()])));
            await new Promise(r => setTimeout(r, 1200));
            let [ta, a] = await image(); let tp = ta, bp = a, tb = ta, b = a;
            while (tb - ta < 1200) {{ tp = tb; bp = b; [tb, b] = await image(); }}
            const vi = (b - bp) / ((tb - tp) / 1000); const ang = A.compteur.etat().cible; A.pause();
            return [vi, ang]; }}""")
        att = -135 + 270 * min(max(log10(max(v[0], 1e-12) * 1e6), 0), 10) / 10
        geo = page.evaluate(f"""() => {{ const r = e => {{ const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; }};
            return {{ c: r({O}.compteur.element), bas: r(document.getElementById('bas')) }}; }}""")
        cc, bas = geo["c"], geo["bas"]
        inter = cc[0] < bas[2] and bas[0] < cc[2] and cc[1] < bas[3] and bas[1] < cc[3]
        ok("P6 compteur : aiguille = vitesse réelle (à 1°), ≥ 100 px, ne masque pas les commandes",
           abs(v[1] - att) <= 1 and (cc[2] - cc[0]) >= 100 and not inter,
           f"{v[0]*1e6:.3g} ans/s → attendu {att:.1f}°, aiguille {v[1]:.1f}° ; {cc[2]-cc[0]:.0f} px")

        # P7 textes courts, sensibles, en français, qui suivent le temps
        textes = []
        for t in np.linspace(-84, 0, 29):
            page.evaluate(f"{O}.aller({t})")
            textes.append(page.inner_text("#recit").strip())
        uniques = list(dict.fromkeys(x for x in textes if x))
        anglais = [x for x in uniques if re.search(r"\b(the|and|of|is|with)\b", x)]
        ok("P7 récit : ≥ 5 textes français de ≤ 220 signes qui suivent le temps",
           len(uniques) >= 5 and all(len(x) <= 220 for x in uniques) and not anglais,
           f"{len(uniques)} textes, plus long {max(map(len, uniques), default=0)} signes")

        # P8 date affichée = temps de la page
        page.evaluate(f"{O}.aller(-47.3)")
        dt = page.inner_text("#date")
        ok("P8 date affichée en Ma = temps de la page", "47" in dt and "Ma" in dt, dt)
        controles_usage(page, meta, O)

        # P10 hypothèses signalées comme telles sur la page : bouton « hypothèses » qui ouvre la liste complète
        # du paquet (meta.modele.hypotheses), lisible dans l'écran du téléphone
        hyp = meta["modele"]["hypotheses"]
        bh = page.locator("#bhyp")
        if bh.count():
            bh.click(); page.wait_for_timeout(400)
        h_ = page.evaluate("""() => { const e = document.getElementById('hypotheses'); if (!e) return null;
            const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
            return { txt: e.innerText, vis: cs.display !== 'none' && cs.visibility !== 'hidden' && +cs.opacity > 0.5,
                     dans: r.top >= 0 && r.left >= 0 && r.right <= innerWidth + 1 && r.top < innerHeight - 100,
                     defile: cs.overflowY === 'auto' || cs.overflowY === 'scroll' || e.scrollHeight <= e.clientHeight + 1 }; }""")
        manque = [x[:40] for x in hyp if not h_ or " ".join(x[:80].split()) not in " ".join(h_["txt"].split())]
        ok("P10 hypothèses du modèle signalées sur la page : bouton « hypothèses », liste complète du paquet, lisible à l'écran",
           bh.count() == 1 and h_ is not None and h_["vis"] and h_["dans"] and h_["defile"] and not manque and "hypoth" in h_["txt"].lower(),
           "pas de bouton ni de liste" if not h_ else f"{len(hyp) - len(manque)}/{len(hyp)} hypothèses lisibles ; visible {h_['vis']}, dans l'écran {h_['dans']}")
        if bh.count():
            bh.click(); page.wait_for_timeout(300)

        # R8 légende de la coupe entièrement lisible : aucune entrée sous la barre de commandes
        r8 = page.evaluate("""() => { const b = document.getElementById('bas').getBoundingClientRect().top;
            return [...document.querySelectorAll('#legende span')].map(e => [e.textContent, e.getBoundingClientRect().bottom <= b]); }""")
        caches = [n for n, v in r8 if not v]
        ok("R8 légende de la coupe entièrement visible au-dessus des commandes", len(r8) >= 5 and not caches,
           f"cachées : {caches or 'aucune'}")
        controles_zoom(page, meta, O, h)
        controles_chaine(page, meta, O)
        controles_lisibilite(page, O)
        # R16 revue d'usage du 07/12 (13 h) : « temps arrêté » (sous le compteur) et l'échelle de la carte, blancs,
        # se perdaient sur le relief beige clair du cadre resserré (−5, −2,7 Ma) ; même mesure que R15
        page.evaluate(f"{O}.pause()")
        controles_lisibilite(page, O, ".compteur-temps .lecture, .compteur-temps .sens, #echelle-carte .txt",
                             ".compteur-temps .lecture, .compteur-temps .sens, #echelle-carte .txt{color:transparent !important}",
                             "R16 lecture du compteur et échelle de la carte lisibles sur le fond réel : contraste WCAG ≥ 4,5 sur 90 % du tracé des lettres (7 instants dont −2,7 Ma)", 14)
        controles_subalpins(page, meta, O)
        controles_etiquettes_cadre(page, O)
        controles_paleogeo_page(page, meta, O, h)
        ok("P9 aucune erreur dans la console", not erreurs, "; ".join(erreurs)[:200])
        nav.close()


VILLES = {"Lyon": (4.84, 45.76), "Grenoble": (5.72, 45.19), "Turin": (7.68, 45.07), "Milan": (9.19, 45.46),
          "Zurich": (8.54, 47.37), "Nice": (7.27, 43.70)}


def villes_a_leur_place(page, meta, O):
    """Pour chaque ville : (nom, attendue dans le cadre ?, pastille sur la ville ?, visible ?)."""
    v = page.evaluate(f"{O}.vue()")
    r = page.evaluate("""() => { const b = document.getElementById('carte').getBoundingClientRect();
        const e = [...document.querySelectorAll('.lieu.ville')].map(x => { const q = x.getBoundingClientRect();
          return [x.textContent.trim(), q.left, q.top, q.right, q.bottom, +getComputedStyle(x).opacity, getComputedStyle(x).display]; });
        return { c: [b.left, b.top, b.width, b.height], e }; }""")
    cl, ct, cw, chh = r["c"]
    o = meta["carte"].get("origine_lonlat", [5.72, 45.19])
    s = cw / v["largeur_km"]
    out = []
    for nom, l, t_, rr, bb, op, disp in r["e"]:
        lo, la = VILLES.get(nom, (np.nan, np.nan))
        x = (lo - o[0]) * 111.32 * np.cos(np.radians(o[1])); y = (la - o[1]) * 110.57
        px = cl + (x - (v["centre_km"][0] - v["largeur_km"] / 2)) * s
        py = ct + ((v["centre_km"][1] + v["hauteur_km"] / 2) - y) * s
        dedans = cl + 4 <= px <= cl + cw - 4 and ct + 4 <= py <= ct + chh - 4
        # vue : opaque et dans le cadre de la carte (le cadre rogne ce qui dépasse)
        visible = op > 0.2 and disp != "none" and l < cl + cw and rr > cl and t_ < ct + chh and bb > ct
        # la pastille de la ville est à gauche de l'étiquette : le point de la ville doit y tomber (± 3 px)
        place = l - 3 <= px <= l + 10 and t_ - 3 <= py <= bb + 3
        out.append((nom, dedans, place, visible))
    return out


def toucher(page, etapes):
    """Gestes tactiles réels (CDP Input.dispatchTouchEvent) : etapes = [(type, [(x, y), ...]), ...]."""
    cdp = page.context.new_cdp_session(page)
    for typ, pts in etapes:
        cdp.send("Input.dispatchTouchEvent", {"type": typ, "touchPoints": [{"x": x, "y": y, "id": i} for i, (x, y) in enumerate(pts)]})
        page.wait_for_timeout(30)
    cdp.detach()


def controles_usage(page, meta, O):
    """Revue d'usage du 30/11 (passage 4) : ce qu'un visiteur sur téléphone voit en zoomant et en se déplaçant."""
    # R5 noms des villes à leur place à toute échelle, cachés hors du cadre
    fautes = []
    for t in (-84, -30, -6, -1, 0):
        page.evaluate(f"{O}.aller({t})")
        page.wait_for_timeout(100)
        for nom, dedans, place, visible in villes_a_leur_place(page, meta, O):
            if dedans and not (visible and place):
                fautes.append(f"{nom} à {t} Ma {'mal placée' if visible else 'cachée'}")
            if not dedans and visible:
                fautes.append(f"{nom} à {t} Ma affichée hors du cadre")
    ok("R5 noms des villes à leur place à toute échelle (pastille sur la ville à ± 3 px, cachés hors du cadre ; 5 époques)",
       not fautes, "; ".join(fautes[:6]) or "toutes à leur place")

    # R6 la carte réagit au doigt : pincer zoome autour des doigts, glisser déplace, double tap revient
    page.evaluate(f"{O}.aller(-30)")
    b = page.evaluate("() => { const r = document.getElementById('carte').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    cx, cy = b[0] + b[2] / 2, b[1] + b[3] / 2
    v0 = page.evaluate(f"{O}.vue()")
    km = lambda v, px, py: (v["centre_km"][0] + (px - (b[0] + b[2] / 2)) * v["largeur_km"] / b[2],
                            v["centre_km"][1] - (py - (b[1] + b[3] / 2)) * v["largeur_km"] / b[2])
    p0 = km(v0, cx + 30, cy - 20)
    gestes = [("touchStart", [(cx - 20, cy - 20), (cx + 80, cy - 20)])]
    for k in range(1, 11):
        gestes.append(("touchMove", [(cx - 20 - 6 * k, cy - 20), (cx + 80 + 6 * k, cy - 20)]))
    gestes.append(("touchEnd", []))
    toucher(page, gestes)
    v1 = page.evaluate(f"{O}.vue()")
    p1 = km(v1, cx + 30, cy - 20)
    rapport = v0["largeur_km"] / v1["largeur_km"]
    fixe = float(np.hypot(p1[0] - p0[0], p1[1] - p0[1]))
    g = [("touchStart", [(cx, cy)])] + [("touchMove", [(cx + 10 * k, cy + 5 * k)]) for k in range(1, 11)] + [("touchEnd", [])]
    toucher(page, g)
    v2 = page.evaluate(f"{O}.vue()")
    dx_att, dy_att = -100 * v1["largeur_km"] / b[2], 50 * v1["largeur_km"] / b[2]
    dep = (v2["centre_km"][0] - v1["centre_km"][0], v2["centre_km"][1] - v1["centre_km"][1])
    glisse = abs(dep[0] - dx_att) <= 0.1 * abs(dx_att) + 1 and abs(dep[1] - dy_att) <= 0.1 * abs(dy_att) + 1
    mal = [n for n, d_, p_, vi in villes_a_leur_place(page, meta, O) if (d_ and not (vi and p_)) or (vi and not d_)]
    page.wait_for_timeout(400)
    toucher(page, [("touchStart", [(cx, cy)]), ("touchEnd", []), ("touchStart", [(cx, cy)]), ("touchEnd", [])])
    page.wait_for_timeout(100)
    v3 = page.evaluate(f"{O}.vue()")
    revient = abs(v3["largeur_km"] - v0["largeur_km"]) < 1 and abs(v3["centre_km"][0] - v0["centre_km"][0]) < 1
    ok("R6 la carte réagit au doigt : pincer zoome (×2 au moins, point sous les doigts fixe à 5 km), glisser déplace (à 10 %), noms suivis, double tap revient",
       rapport >= 2 and fixe <= 5 and glisse and not mal and revient,
       f"zoom ×{rapport:.2f}, dérive {fixe:.1f} km ; glissé {dep[0]:.0f}, {dep[1]:.0f} km pour {dx_att:.0f}, {dy_att:.0f} ; "
       f"villes mal placées {mal or 'aucune'} ; retour {'oui' if revient else 'non'}")

    # R7 échelle de la carte en km, juste, qui suit le zoom
    err = []
    for t, pince in ((-84, False), (0, False), (-30, True)):
        page.evaluate(f"{O}.aller({t})")
        if pince:
            toucher(page, [("touchStart", [(cx - 20, cy), (cx + 20, cy)]), ("touchMove", [(cx - 60, cy), (cx + 60, cy)]), ("touchEnd", [])])
        e = page.evaluate("""() => { const e = document.getElementById('echelle-carte'); if (!e) return null;
            const t = e.querySelector('.barre').getBoundingClientRect(); return [e.textContent, t.width, document.getElementById('carte').getBoundingClientRect().width]; }""")
        if not e:
            err.append(f"{t} Ma : pas d'échelle"); continue
        v = page.evaluate(f"{O}.vue()")
        m = re.search(r"(\d[\d\s]*)\s*km", e[0])
        if not m:
            err.append(f"{t} Ma : « {e[0]} » sans km"); continue
        kmx = float(re.sub(r"\s", "", m.group(1)))
        att = kmx * e[2] / v["largeur_km"]
        if abs(e[1] / att - 1) > 0.02:
            err.append(f"{t} Ma : {kmx:g} km sur {e[1]:.0f} px, attendu {att:.0f} px")
    page.wait_for_timeout(400)
    toucher(page, [("touchStart", [(cx, cy)]), ("touchEnd", []), ("touchStart", [(cx, cy)]), ("touchEnd", [])])
    ok("R7 échelle de la carte en km, juste à 2 % (ouverture, aujourd'hui, après un zoom)", not err, "; ".join(err) or "juste")


def controles_zoom(page, meta, O, paquet_h):
    """Revue d'usage du 01/12 (passage 5) : le cadre resserré sur Grenoble avant le relief réel."""
    from PIL import Image
    # R9 dans les vues resserrées (−6 à −2 Ma), Grenoble est à terre, et Lyon tant qu'il est dans le cadre :
    # la page montrait Grenoble au fond d'une mer à −4 Ma
    o = meta["carte"].get("origine_lonlat", [5.72, 45.19])
    lyon = ((4.84 - o[0]) * 111.32 * np.cos(np.radians(o[1])), (45.76 - o[1]) * 110.57)
    alt = []
    for t in (-6, -4, -2):
        page.evaluate(f"{O}.aller({t})")
        v = page.evaluate(f"{O}.vue()")
        a = {"Grenoble": page.evaluate(f"{O}.sonde(0, 0).altitude_m")}
        if abs(lyon[0] - v["centre_km"][0]) < v["largeur_km"] / 2 and abs(lyon[1] - v["centre_km"][1]) < v["hauteur_km"] / 2:
            a["Lyon"] = page.evaluate(f"{O}.sonde({lyon[0]}, {lyon[1]}).altitude_m")
        alt.append((t, a))
    ok("R9 vues resserrées (−6, −4, −2 Ma) : Grenoble à terre, et Lyon quand il est dans le cadre (altitude > 0)",
       all(x > 0 for _, a in alt for x in a.values()),
       " ; ".join(f"{t} Ma : " + ", ".join(f"{k} {x:.0f} m" for k, x in a.items()) for t, a in alt))

    # R10 cadre resserré sans marches de maille : le rivage dessiné suit le zéro de l'altitude interpolée
    # (bilinéaire entre les nœuds de 4 km), pas les bords des mailles. Écart moyen = aire mal coloriée / longueur
    # du rivage ≤ 0,5 km (une marche d'escalier de 4 km donne ≈ 1 km).
    # Passage 8 (07/12, 21 h) : avec le paquet du balayage 15, le cadre resserré de −6 et −4 Ma n'a plus de rivage
    # (chaîne et avant-pays émergés, R14, R17). Le rivage est alors mesuré au même grossissement (cadre ≤ 405 km,
    # celui de −6 Ma), en zoomant à la molette sur la côte la plus proche du centre, aux instants où la carte a une mer
    # (−10, −9, −8 Ma). Même seuil ; au moins une mesure exigée.
    ec, lieux_mes = [], []
    h_, T_ = paquet_h, np.array(meta["temps_ma"], float)
    c = meta["carte"]
    for t in (-6, -4, -10, -9, -8):
        page.evaluate(f"{O}.aller({t})")
        page.wait_for_timeout(300)
        v = page.evaluate(f"{O}.vue()")
        if v["largeur_km"] > 410:                                # cadre pas encore resserré : zoom sur la côte
            H0 = h_[int(np.argmin(abs(T_ - t)))]
            m0 = H0 < 0
            cote = m0 & ~(np.roll(m0, 1, 0) & np.roll(m0, -1, 0) & np.roll(m0, 1, 1) & np.roll(m0, -1, 1))
            cote[[0, -1], :] = False; cote[:, [0, -1]] = False
            if cote.sum() < 10:
                continue
            ii, jj = np.nonzero(cote)
            xk, yk = c["x0_km"] + jj * c["pas_km"], c["y0_km"] + ii * c["pas_km"]
            n_ = int(np.argmin((xk - v["centre_km"][0]) ** 2 + (yk - v["centre_km"][1]) ** 2))
            rc = page.evaluate("(() => { const r = document.getElementById('carte').getBoundingClientRect(); return [r.left, r.top, r.width]; })()")
            s0 = rc[2] / v["largeur_km"]
            px = rc[0] + (xk[n_] - (v["centre_km"][0] - v["largeur_km"] / 2)) * s0
            py = rc[1] + ((v["centre_km"][1] + v["hauteur_km"] / 2) - yk[n_]) * s0
            page.mouse.move(px, py)
            for _ in range(6):
                if page.evaluate(f"{O}.vue()")["largeur_km"] <= 405:
                    break
                page.mouse.wheel(0, -250); page.wait_for_timeout(150)
            page.wait_for_timeout(300)
            v = page.evaluate(f"{O}.vue()")
        im = np.asarray(Image.open(io.BytesIO(page.locator("#carte").screenshot())).convert("RGB"), float)
        mer = im[..., 2] > im[..., 0] + 20                      # bleu de la mer, du plateau à la fosse
        ny_, nx_ = mer.shape
        s_ = nx_ / v["largeur_km"]
        X = v["centre_km"][0] - v["largeur_km"] / 2 + (np.arange(nx_) + 0.5) / s_
        Y = v["centre_km"][1] + v["hauteur_km"] / 2 - (np.arange(ny_) + 0.5) / s_
        fj = np.clip((X - c["x0_km"]) / c["pas_km"], 0, c["nx"] - 1.001)
        fi = np.clip((Y - c["y0_km"]) / c["pas_km"], 0, c["ny"] - 1.001)
        j0, i0_ = fj.astype(int), fi.astype(int)
        a, b = fj - j0, fi - i0_
        H = h_[int(np.argmin(abs(T_ - t)))]
        z = ((H[i0_][:, j0] * (1 - a) + H[i0_][:, j0 + 1] * a) * (1 - b)[:, None]
             + (H[i0_ + 1][:, j0] * (1 - a) + H[i0_ + 1][:, j0 + 1] * a) * b[:, None])
        vrai = z < 0
        m = np.ones_like(vrai); m[:8] = m[-8:] = False; m[:, :8] = m[:, -8:] = False
        lieux = page.evaluate(f"""() => {{ const c = document.getElementById('carte').getBoundingClientRect();
            const es = [...document.querySelectorAll('.lieu, #echelle-carte, #trace *')].filter(e => getComputedStyle(e).opacity > 0.2);
            es.push({O}.compteur.element);                    // le compteur et son libellé débordent sur la carte
            return es.map(e => {{ const r = e.getBoundingClientRect(); return [r.left - c.left, r.top - c.top, r.right - c.left, r.bottom - c.top]; }}); }}""")
        k_ = nx_ / page.evaluate("document.getElementById('carte').getBoundingClientRect().width")
        for l, t_, r, bb in lieux:                               # étiquettes : hors mesure
            m[max(0, int(t_ * k_) - 4): int(bb * k_) + 4, max(0, int(l * k_) - 4): int(r * k_) + 4] = False
        long_km = (np.abs(np.diff(vrai.astype(int), axis=1))[:, :-0 or None][m[:, 1:]].sum()
                   + np.abs(np.diff(vrai.astype(int), axis=0))[m[1:]].sum()) / s_ * (np.pi / 4)
        faux_km2 = float((mer != vrai)[m].sum()) / s_ ** 2
        if long_km > 50 and v["largeur_km"] <= 410:
            ec.append(faux_km2 / long_km); lieux_mes.append(f"{t:g} Ma ({v['largeur_km']:.0f} km)")
        page.evaluate("document.getElementById('cadre').dispatchEvent(new MouseEvent('dblclick', {bubbles: true}))")
    ok("R10 cadre resserré (≤ 405 km) sans marches de la maille de 4 km : rivage dessiné à ≤ 0,5 km en moyenne du zéro de l'altitude interpolée",
       len(ec) > 0 and max(ec) <= 0.5, ", ".join(f"{l_} : {x:.2f} km" for l_, x in zip(lieux_mes, ec)) or "aucun rivage")

    # R11 revue d'usage du 07/12 : dans le cadre resserré, à l'arrêt, la maille de 4 km se voyait encore (limites
    # des fragments en escalier, ombrage à facettes). Une interpolation bilinéaire casse la pente de l'image sur
    # chaque ligne de nœuds : on compare la dérivée seconde de la luminance sur les lignes de nœuds et entre elles
    # (rapport 1 : la maille ne se voit pas). Hors étiquettes et bords.
    rap = []
    for t in (-6, -4):
        page.evaluate(f"{O}.aller({t})")
        page.wait_for_timeout(300)
        v = page.evaluate(f"{O}.vue()")
        im = np.asarray(Image.open(io.BytesIO(page.locator("#carte").screenshot())).convert("L"), float)
        ny_, nx_ = im.shape
        s_ = nx_ / v["largeur_km"]
        m = np.ones_like(im, bool); m[:8] = m[-8:] = False; m[:, :8] = m[:, -8:] = False
        lieux = page.evaluate(f"""() => {{ const c = document.getElementById('carte').getBoundingClientRect();
            const es = [...document.querySelectorAll('.lieu, #echelle-carte, #trace *')].filter(e => getComputedStyle(e).opacity > 0.2);
            es.push({O}.compteur.element);
            return es.map(e => {{ const r = e.getBoundingClientRect(); return [r.left - c.left, r.top - c.top, r.right - c.left, r.bottom - c.top]; }}); }}""")
        k_ = nx_ / page.evaluate("document.getElementById('carte').getBoundingClientRect().width")
        for l, t_, r, bb in lieux:
            m[max(0, int(t_ * k_) - 6): int(bb * k_) + 6, max(0, int(l * k_) - 6): int(r * k_) + 6] = False
        # distance (px) de chaque colonne / rangée de pixels à la ligne de nœuds la plus proche
        X = v["centre_km"][0] - v["largeur_km"] / 2 + (np.arange(nx_) + 0.5) / s_
        Y = v["centre_km"][1] + v["hauteur_km"] / 2 - (np.arange(ny_) + 0.5) / s_
        dX = np.abs(((X - c["x0_km"]) / c["pas_km"] + 0.5) % 1 - 0.5) * c["pas_km"] * s_
        dY = np.abs(((Y - c["y0_km"]) / c["pas_km"] + 0.5) % 1 - 0.5) * c["pas_km"] * s_
        d2x = np.zeros_like(im); d2x[:, 1:-1] = np.abs(im[:, 2:] - 2 * im[:, 1:-1] + im[:, :-2])
        d2y = np.zeros_like(im); d2y[1:-1] = np.abs(im[2:] - 2 * im[1:-1] + im[:-2])
        mx = m.copy(); mx[:, :1] = mx[:, -1:] = False
        my = m.copy(); my[:1] = my[-1:] = False
        prs, loin = (dX <= 0.75)[None, :] & mx, (dX >= 1.5)[None, :] & mx
        rx = d2x[prs].mean() / max(d2x[loin].mean(), 1e-6)
        prs, loin = (dY <= 0.75)[:, None] & my, (dY >= 1.5)[:, None] & my
        ry = d2y[prs].mean() / max(d2y[loin].mean(), 1e-6)
        rap.append((t, rx, ry))
    ok("R11 cadre resserré (−6 et −4 Ma), à l'arrêt : la maille de 4 km ne se voit pas (dérivée seconde de la luminance sur les lignes de nœuds ≤ 1,3 fois celle entre les lignes)",
       all(max(rx, ry) <= 1.3 for _, rx, ry in rap), " ; ".join(f"{t} Ma : {rx:.2f} en x, {ry:.2f} en y" for t, rx, ry in rap))

    # R12 revue d'usage du 07/12 : aujourd'hui, le récit disait encore « Bientôt, le froid ; bientôt, les glaciers ».
    # Le récit suit le temps jusqu'au bout : un texte pour les glaciations (−2,6 Ma → 0) et un pour aujourd'hui,
    # chacun différent de celui de −4 Ma, sans futur annonçant ce qui est déjà là
    tx = {}
    for t in (-4, -1.5, 0):
        page.evaluate(f"{O}.aller({t})")
        tx[t] = page.inner_text("#recit").strip()
    ok("R12 récit jusqu'à aujourd'hui : un texte des glaciations (−1,5 Ma) et un texte d'aujourd'hui, distincts de celui de −4 Ma, sans « bientôt »",
       tx[-1.5] != tx[-4] and tx[0] != tx[-4] and tx[0] != tx[-1.5] and "bientôt" not in (tx[-1.5] + tx[0]).lower(),
       " | ".join(f"{t} Ma : « {x[:60]}… »" for t, x in tx.items()))


# R14 — sommets de la chaîne (coordonnées publiées des sommets, IGN / swisstopo) : massifs cristallins externes
# (Belledonne, Pelvoux–Oisans, Beaufortain, Mont-Blanc) et zone interne (Vanoise, Briançonnais, Mont Viso,
# Grand Paradis). Émergés depuis l'Oligocène (zone interne) et exhumés, en relief, au Miocène supérieur–Pliocène
# (massifs externes) : Schmid et al. 2004 (Eclogae 97, 93), Kuhlemann 2007 (Global Planet. Change 58, 224),
# Fox et al. 2016 (Earth Planet. Sci. Lett. 434, 92). La mer du Miocène (molasse burdigalienne) et la ria pliocène
# du Rhône sont à l'ouest et au nord, jamais dans la chaîne.
CHAINE = {"Belledonne (Grand Pic)": (5.989, 45.166), "Pelvoux–Oisans (Barre des Écrins)": (6.360, 44.922),
          "Beaufortain (Pierra Menta)": (6.589, 45.636), "Mont-Blanc": (6.865, 45.833),
          "Vanoise (Grande Casse)": (6.828, 45.405), "Briançonnais (Briançon)": (6.643, 44.899),
          "Mont Viso": (7.090, 44.667), "Grand Paradis": (7.266, 45.517)}


def controles_chaine(page, meta, O):
    """Revue d'usage du 07/12 (7 h) : à −5 Ma, la page montrait la mer à −843 m dans Belledonne–Maurienne et à
    −704 m dans le Beaufortain–Tarentaise ; à −2,7 Ma, un bras de mer au sud-est de Grenoble."""
    o = meta["carte"].get("origine_lonlat", [5.72, 45.19])
    c = meta["carte"]
    pts = {n: ((lo - o[0]) * 111.32 * np.cos(np.radians(o[1])), (la - o[1]) * 110.57) for n, (lo, la) in CHAINE.items()}
    # sud-est de Grenoble : tous les nœuds de la carte à l'est et au sud de Grenoble, jusqu'à 60 km (Taillefer,
    # Matheysine, Oisans, Dévoluy, Champsaur) : aucun dépôt marin néogène (cartes géologiques BRGM 1/50 000)
    se = [(float(x), float(y)) for x in np.arange(c["x0_km"], c["x0_km"] + c["nx"] * c["pas_km"], c["pas_km"])
          for y in np.arange(c["y0_km"], c["y0_km"] + c["ny"] * c["pas_km"], c["pas_km"]) if 0 < x <= 60 and -60 <= y < 0]
    fautes, pire = [], {}
    temps = sorted(set(np.round(np.arange(-12, 0.001, 0.5), 2).tolist() + [-5.0, -2.7]))
    for t in temps:
        page.evaluate(f"{O}.aller({t})")
        a = page.evaluate(f"pts => pts.map(([x, y]) => {O}.sonde(x, y).altitude_m)", list(pts.values()) + se)
        for n, z in zip(pts, a[:len(pts)]):
            pire[n] = min(pire.get(n, 1e9), z)
            if z <= 0:
                fautes.append(f"{n} {z:.0f} m à {t:g} Ma")
        zs = np.array(a[len(pts):])
        pire["sud-est de Grenoble"] = min(pire.get("sud-est de Grenoble", 1e9), float(zs.min()))
        if (zs <= 0).any():
            fautes.append(f"sud-est de Grenoble : {(zs <= 0).sum()} nœuds sous la mer à {t:g} Ma (min {zs.min():.0f} m)")
    ok("R14 la chaîne émergée de −12 Ma à aujourd'hui (pas de 0,5 Ma) : massifs externes, zone interne et sud-est de Grenoble (60 km) à l'air libre",
       not fautes, f"{len(fautes)} fautes ; " + "; ".join(fautes[:4]) + " ; minimums : "
       + ", ".join(f"{n.split(' (')[0]} {z:.0f} m" for n, z in pire.items()))


# R17 — chaînes subalpines (sommets publiés, IGN) : Chartreuse, Vercors, Bauges, Dévoluy, plissées et émergées au
# Miocène supérieur (Kalifi et al. 2021, Solid Earth 12, 2735 ; dernière molasse marine des synclinaux du
# Vercors et de la Chartreuse : Burdigalien–Serravallien). La ria pliocène n'a envahi que le couloir rhodanien, à
# l'ouest : aucun dépôt marin pliocène entre le Vercors et l'Oisans (cartes géologiques BRGM 1/50 000, Grenoble,
# Vif, Mens). Tous les nœuds de 30 km à l'ouest à 60 km à l'est de Grenoble, jusqu'à 60 km au sud, à l'air libre.
SUBALPINS = {"Chartreuse (Chamechaude)": (5.787, 45.288), "Vercors (Grand Veymont)": (5.524, 44.867),
             "Bauges (Arcalod)": (6.207, 45.677), "Dévoluy (Obiou)": (5.857, 44.765)}


def controles_subalpins(page, meta, O):
    """Revue d'usage du maître (07/12, 7 h) puis du chantier (07/12, 13 h) : à −2,7 Ma, un bras de mer au sud et au
    sud-ouest de Grenoble, dans le Vercors et le Trièves, que R14 (sud-est seulement) ne voyait pas."""
    o = meta["carte"].get("origine_lonlat", [5.72, 45.19]); c = meta["carte"]
    pts = {n: ((lo - o[0]) * 111.32 * np.cos(np.radians(o[1])), (la - o[1]) * 110.57) for n, (lo, la) in SUBALPINS.items()}
    sud = [(float(x), float(y)) for x in np.arange(c["x0_km"], c["x0_km"] + c["nx"] * c["pas_km"], c["pas_km"])
           for y in np.arange(c["y0_km"], c["y0_km"] + c["ny"] * c["pas_km"], c["pas_km"]) if -30 <= x <= 60 and -60 <= y < 0]
    fautes, pire = [], {}
    for t in sorted(set(np.round(np.arange(-6, 0.001, 0.5), 2).tolist() + [-2.7])):
        page.evaluate(f"{O}.aller({t})")
        a = page.evaluate(f"pts => pts.map(([x, y]) => {O}.sonde(x, y).altitude_m)", list(pts.values()) + sud)
        for n, z in zip(pts, a[:len(pts)]):
            pire[n] = min(pire.get(n, 1e9), z)
            if z <= 0:
                fautes.append(f"{n} {z:.0f} m à {t:g} Ma")
        zs = np.array(a[len(pts):])
        pire["sud de Grenoble"] = min(pire.get("sud de Grenoble", 1e9), float(zs.min()))
        if (zs <= 0).any():
            fautes.append(f"sud de Grenoble : {(zs <= 0).sum()} nœuds sous la mer à {t:g} Ma (min {zs.min():.0f} m)")
    ok("R17 chaînes subalpines (Chartreuse, Vercors, Bauges, Dévoluy) et sud de Grenoble (−30 à +60 km, 60 km au sud) à l'air libre de −6 Ma à aujourd'hui",
       not fautes, f"{len(fautes)} fautes ; " + "; ".join(fautes[:4]) + " ; minimums : "
       + ", ".join(f"{n.split(' (')[0]} {z:.0f} m" for n, z in pire.items()))


def controles_etiquettes_cadre(page, O):
    """Revue d'usage du chantier (07/12, 20 h, 390 × 844, en lecture) : à −33 Ma « VALAIS » passait sous « 1,5 million
    d'années par seconde » (lecture du compteur, posée sur la carte) ; à −6 Ma « RESTES DE L'OCÉAN » était coupé par
    le bord droit du cadre. Chaque nom de fragment affiché (opacité > 0,2), de −84 Ma à aujourd'hui tous les 3 Ma et à
    −6 et −2,7 Ma, en lecture : entièrement dans le cadre de la carte (à 1 px près), hors du compteur (cadran et
    lecture) et hors de l'échelle de la carte."""
    fautes, n = [], 0
    page.evaluate(f"{O}.compteur.vitesse(1.5e6, 1)")       # lecture la plus longue : « 1,5 million d'années par seconde »
    page.wait_for_timeout(300)
    for t in sorted(set(list(range(-84, 1, 3)) + [-6, -2.7, 0])):
        page.evaluate(f"{O}.aller({t})")
        page.wait_for_timeout(120)
        r = page.evaluate("""() => { const q = e => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; };
            const obst = [...document.querySelectorAll('.compteur-temps, #echelle-carte')].map(q);
            return { c: q(document.getElementById('carte')), o: obst,
                     f: [...document.querySelectorAll('.lieu.frag')].filter(e => +getComputedStyle(e).opacity > 0.2 && e.textContent.trim())
                          .map(e => [e.textContent.trim(), ...q(e)]) }; }""")
        cl, ct, cr, cb = r["c"]
        for nom, l, tp, rr, bb in r["f"]:
            n += 1
            if l < cl - 1 or tp < ct - 1 or rr > cr + 1 or bb > cb + 1:
                fautes.append(f"{nom} coupé par le bord à {t:g} Ma")
            if any(l < o[2] and o[0] < rr and tp < o[3] and o[1] < bb for o in r["o"]):
                fautes.append(f"{nom} sous le compteur ou l'échelle à {t:g} Ma")
    page.evaluate(f"{O}.pause()")
    ok("R19 noms des fragments entiers dans le cadre, hors du compteur et de l'échelle (en lecture, −84 Ma à aujourd'hui)",
       n >= 20 and not fautes, f"{n} noms × instants ; {len(fautes)} fautes ; " + "; ".join(fautes[:5]))


def controles_lisibilite(page, O, selecteur=".lieu", cacher=".lieu{color:transparent !important}", nom_ctrl=None, min_n=20):
    """Revue d'usage du 07/12 (7 h) : à −2,7 Ma, les noms des villes (blancs) se perdaient sur le relief beige clair.
    Chaque nom affiché (villes et fragments), sur le fond réel de la page : capture normale et capture où le texte
    est rendu transparent (halo et ombre conservés : ils font partie du fond que voit le lecteur). Les pixels du
    tracé des lettres sont ceux qui changent entre les deux (au moins la moitié de l'écart maximal dans la boîte) ;
    contraste WCAG entre la lettre affichée et le fond sous elle ≥ 4,5 sur 90 % de ces pixels (comme P11 de
    labo/soleil, texte courant)."""
    from PIL import Image

    def lum_rel(c):
        c = np.asarray(c, float) / 255.0
        c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
    pires, n_mes = [], 0
    for t in (-84, -45, -20, -6, -2.7, -1, 0):
        page.evaluate(f"{O}.aller({t})")
        page.wait_for_timeout(800)
        boites = page.evaluate("""() => { const c = document.getElementById('carte').getBoundingClientRect();
            return [...document.querySelectorAll(SEL)].filter(e => +getComputedStyle(e).opacity > 0.2).map(e => {
              const b = e.getBoundingClientRect();
              return [e.textContent.trim(), Math.max(b.left, c.left), Math.max(b.top, c.top), Math.min(b.right, c.right), Math.min(b.bottom, c.bottom)]; })
              .filter(b => b[0] && b[3] - b[1] > 4 && b[4] - b[2] > 4); }""".replace("SEL", repr(selecteur)))
        dpr = page.evaluate("devicePixelRatio")
        vu = np.asarray(Image.open(io.BytesIO(page.screenshot())).convert("RGB"), float)
        h = page.add_style_tag(content=cacher)
        page.wait_for_timeout(150)
        fond = np.asarray(Image.open(io.BytesIO(page.screenshot())).convert("RGB"), float)
        h.evaluate("e => e.remove()")
        for nom, l, tp, r, b in boites:
            sl = (slice(int(tp * dpr), int(np.ceil(b * dpr))), slice(int(l * dpr), int(np.ceil(r * dpr))))
            V, F = vu[sl], fond[sl]
            d = np.abs(V - F).sum(-1)
            if d.max() < 1:
                pires.append((1.0, t, nom)); n_mes += 1; continue
            m = d >= 0.5 * d.max()
            lv, lf = lum_rel(V[m]), lum_rel(F[m])
            k = (np.maximum(lv, lf) + 0.05) / (np.minimum(lv, lf) + 0.05)
            pires.append((float(np.percentile(k, 10)), t, nom)); n_mes += 1
    pires.sort()
    ok(nom_ctrl or "R15 chaque nom (villes, fragments) lisible sur le fond réel de la carte : contraste WCAG ≥ 4,5 sur 90 % du tracé des lettres (7 instants dont −2,7 Ma)",
       n_mes >= min_n and all(p >= 4.5 for p, _, _ in pires),
       f"{n_mes} noms × instants ; pires : " + " ; ".join(f"{nom} à {t:g} Ma {p:.2f}" for p, t, nom in pires[:5]))


def main():
    srv, base = servir()
    print(f"Contrôles S7b sur {base}")
    paquet = controles_donnees(base)
    try:
        controles_page(base, paquet)
    except Exception as e:
        ok("P page servie", False, repr(e)[:200])
    srv.shutdown()
    n_ok = sum(1 for _, c, _ in resultats if c)
    print(f"\n{n_ok}/{len(resultats)} contrôles verts")
    return 0 if n_ok == len(resultats) else 1


if __name__ == "__main__":
    sys.exit(main())
