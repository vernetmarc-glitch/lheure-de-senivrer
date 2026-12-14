#!/usr/bin/env python3
"""Contrôles du chantier S2 — Planètes, grand ménage, Théia, Lune (labo/planetes).

Mesure ce qui est PUBLIÉ : les fichiers de `donnees/` tels qu'ils sont servis, et la page
`index.html` servie localement (Playwright + Chrome sans écran, 390 × 844).

    python3 app/public/labo/planetes/controles.py

Un seul échec bloque la publication (règle 0). Chaque contrôle porte l'exigence qu'il protège
(N4 : la périphérie se nettoie à mesure que les planètes se forment ; N5 : la Terre se forme
par accrétion, puis la collision qui donne la Lune ; N6 : la Lune s'éloigne ; N20 : même
esthétique, fluide sur téléphone ; N25 : signature de la référence visuelle ; N28 : compteur).

Seuils fixés le 07/12/2026, avant toute construction (PLAN.md, S2 ; références visuelles) :
  D01 données présentes ; volume publié de la page ≤ 25 Mo ;
  D02 la Terre de la simulation d'accrétion : 0,9–1,1 M⊕, à 0,85–1,15 UA ;
  D03 accrétion en calcul réel (REBOUND) : de ≥ 40 corps à ≤ 6 corps telluriques ; masse
      conservée (vivants + absorbés par le Soleil + éjectés) à 1e-6 ; énergie à 1e-3 ;
  D04 grand ménage : au-delà de 2 UA, il reste ≤ 20 % de la masse initiale d'embryons ;
  D05 calendrier recalé : dernier impact géant sur la Terre (Théia) à 4,51 Ga ± 10 Ma
      (Barboni et al. 2017) ; gaz du disque dissipé à 3,8 Ma (Wang et al. 2017) ;
  D06 Lune : 384 400 km aujourd'hui à 1 %, éloignement 3,8 cm/an à 0,1 cm/an près ;
  D07 jour de 18 à 20 h à 1,4 Ga (Meyers & Malinverno 2018), lu sur la page ;
  P01 WebGL2, aucune erreur JavaScript ;
  P02 signature de la référence (simulations SPH de Durham, Kegerreis et al. 2022) : dans les
      24 premières heures après le contact, un bras de débris (matière brillante étendue au-delà
      de 4 rayons terrestres du centre), un satellite (amas brillant détaché, au-delà de la
      limite de Roche, 2,9 R⊕), deux matières distinguables (Théia et la Terre : ΔE ≥ 20) ;
      ≥ 1e5 particules SPH publiées ;
  P03 compteur de vitesse du temps (S1-P10) : aiguille = vitesse réelle du curseur à 1°,
      butée à l'arrêt, cadran ≤ 150 px, ne masque ni la Terre, ni la Lune, ni le Soleil ;
  P04 chaque texte lisible sur le fond réel à cinq instants (WCAG ≥ 4,5 sur 90 % des pixels) ;
  P05 fluidité : calcul d'une image côté page ≤ 16 ms ;
  P06 matière en points lumineux sur fond noir : au stade de l'accrétion, ≥ 60 % de noir et
      ≥ 200 pixels brillants ; ton à bornes fixes (moitié des points → image plus sombre) ;
  P07 curseur et lecture : la lecture avance, le curseur aux 3/4 mène au-delà de Théia ;
  P08 accrétion vue sur la page : corps tenus par la page ≥ 40 à la fin du gaz, ≤ 6 aujourd'hui ;
      masse de la Terre de la page = donnée publiée ;
  P09 aujourd'hui, la distance Terre–Lune mesurée à l'écran (pixels × km/pixel de la page)
      vaut 384 400 km à 1 %.
Ajoutés le 07/12/2026 au soir, après la revue d'usage sur téléphone (MAITRE.md : ce qui surprend
devient un contrôle avant correction) :
  P10 le récit dit ce que montrent les données : chaque récit de l'impact est lu à l'écran, dans
      l'ordre du temps (aucun n'est sauté) ; le récit du « bras » vient au premier instant où le
      calcul SPH a ≥ 1 masse lunaire au-delà de la limite de Roche ; un nombre de planètes dit
      par le récit (« quelques », « trois »…) est celui que la page compte à cet instant ;
  P11 les nombres affichés se lisent : au plus 4 chiffres significatifs (pas de « 74 798 935 km »).
Ajouté le 08/12/2026, revue d'usage du relancé (le récit de Théia disait « de la taille de Mars »
quel que soit le calcul ; l'ensemble 21–36 donnait des Théia de 0,36 M⊕, plus de trois Mars) :
  P12 la taille de Théia dite par le récit, lu à l'écran, est celle du dernier impact géant du
      calcul d'accrétion publié, à 35 % près (« de la taille de Mars » = 1 masse de Mars,
      0,1074 M⊕ ; « N fois plus massive que Mars » ; « N fois la masse de la Lune », 0,0123 M⊕).
Ajouté le 08/12/2026 matin, revue d'usage (à 12 min du choc, le récit disait « Quarante minutes avant
le choc » à côté de l'horloge « 12 min avant le choc ») :
  P13 le récit de l'impact ne contredit pas l'horloge : à chaque instant échantillonné du chapitre de
      l'impact, une durée dite par le récit (« N minutes / une heure avant / après le choc ») est celle
      que lit l'horloge à 25 % près (au moins 5 min) ; une vitesse dite (« N kilomètres par seconde »)
      est celle du calcul SPH publié (v/v_lib × vitesse de libération mutuelle), à 10 % près.
  P14 Théia est vue quand le récit la nomme (« Un dernier monde vient vers la Terre : Théia » s'affichait
      pendant toute la plongée sur la Terre, Théia restant hors du cadre) : à 5 instants de chaque
      récit du chapitre de l'accrétion qui nomme Théia, le corps de Théia (calcul publié) est vivant, dessiné
      dans la zone libre de l'écran (sous l'en-tête, au-dessus des sources), brillant (luminance ≥ 0,25 à
      4 px de sa position) et marqué d'une étiquette « Théia » à moins de 40 px.
  P15 chaque récit se lit pendant la lecture (en lecture, le récit de Théia restait 0,3 s à l'écran, celui
      du jour de 1,4 Ga 1,1 s) : chaque récit reste à l'écran au moins max(3 s, mots / 4 par seconde), le
      dernier excepté (il reste après l'arrêt) ; durées lues sur l'horloge du film de la page
      (window.__planetes.tempsFilm, à défaut l'allure uniforme de 80 s), vérifiée par une lecture réelle de
      2 s dans le segment le plus ralenti (avance mesurée = horloge à 25 % près).
Ajoutés le 14/12/2026, revue d'usage sur téléphone (film joué, arrêts à 15 Ma, 35 Ma, 4,41 Ga, aujourd'hui) :
  P16 les nombres du récit sont ceux de la page tant que le récit reste à l'écran (à 35 Ma, « Il ne reste que
      sept planètes rocheuses » à côté de « 6 mondes rocheux ») : à 5 instants de chaque récit qui compte les
      planètes, le nombre dit (ou « quelques » : ≤ 8) est celui que la page compte et affiche ; une durée du
      jour dite « il y a N milliard(s) d'années » est celle que la page affiche à cette date, à 5 min près.
  P17 les lectures courtes tiennent sur une ligne à 390 px (« 200 000 km — 31,4 rayons de la / Terre ») :
      l'horloge (#temps), l'âge (#age) et la légende de l'échelle (#barreTxt) à 24 instants du film, sans
      chevaucher le texte des sources.
  P18 la Terre et la Lune se voient pendant tout le chapitre de la Lune (à 4,41 Ga la Terre n'était qu'un point
      presque noir) : à 12 instants, luminance ≥ 0,3 à 3 px de la position de chacune.
"""
import functools
import http.server
import io
import json
import math
import os
import re
import socket
import sys
import threading

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
DON = os.path.join(ICI, "donnees")
RES = []
M_TERRE = 3.0035e-6
AGE_SS = 4.5673e9           # âge du Système solaire (Connelly et al. 2012), ans


def note(cle, exigence, ok, detail):
    RES.append((cle, exigence, bool(ok), detail))
    print(f"[{'OK ' if ok else 'ÉCHEC'}] {cle} ({exigence}) — {detail}", flush=True)


def garde(cle, exigence):
    def deco(f):
        @functools.wraps(f)
        def g(*a, **k):
            try:
                return f(*a, **k)
            except Exception as e:  # noqa: BLE001
                note(cle, exigence, False, f"exception : {type(e).__name__}: {e}")
        return g
    return deco


def charge(nom):
    with open(os.path.join(DON, nom), encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- données publiées
@garde("S2-D01", "N20")
def d01_volume():
    attendus = ["accretion.json", "accretion.bin", "lune.json", "theia/theia.json", "theia/theia_mat.bin"]
    manque = [f for f in attendus if not os.path.exists(os.path.join(DON, f))]
    total = 0
    for racine, _, fichiers in os.walk(ICI):
        if "donnees" in os.path.relpath(racine, ICI).split(os.sep):
            total += sum(os.path.getsize(os.path.join(racine, f)) for f in fichiers)
    note("S2-D01", "N20", not manque and total <= 25e6,
         f"{total/1e6:.1f} Mo de données servies (≤ 25 Mo) ; manquants : {manque or 'aucun'}")


@garde("S2-D08", "N25")
def d08_troncature():
    """Aucune particule de l'impact n'est rabattue sur le bord de la boîte de codage (bord droit) ;
    avant le choc, Théia est entière dans la boîte (aucune particule hors boîte ni sur une face)."""
    import numpy as np
    th = charge("theia/theia.json")
    mat = np.fromfile(os.path.join(DON, "theia", "theia_mat.bin"), dtype=np.uint8)
    pire, pire_h, theia_coupee = 0.0, None, []
    for ins in th["instants"]:
        q = np.fromfile(os.path.join(DON, "theia", ins["fichier"]), dtype="<u4")
        dedans = q != 0xFFFFFFFF
        x, y, z = q & 2047, (q >> 11) & 2047, q >> 22
        face = dedans & ((x == 0) | (x == 2047) | (y == 0) | (y == 2047) | (z == 0) | (z == 1023))
        fr = face.sum() / max(1, dedans.sum())
        if fr > pire:
            pire, pire_h = fr, ins["h"]
        if ins["h"] < 0:
            t = mat >= 2
            n = int((t & (face | ~dedans)).sum())
            if n:
                theia_coupee.append(f"{ins['h']:+.2f} h : {n}")
    note("S2-D08", "N25", pire <= 1e-4 and not theia_coupee,
         f"particules rabattues sur le bord de la boîte : au pire {pire*100:.3f} % (à {pire_h} h, ≤ 0,01 %) ; "
         f"Théia coupée avant le choc : {', '.join(theia_coupee) or 'jamais'}")


def etat_final(acc):
    with open(os.path.join(DON, acc["fichier"]), "rb") as f:
        b = f.read()
    K, NID, NC = len(acc["instants"]), acc["n_id"], acc["n_champs"]
    E = np.frombuffer(b, dtype="<f4", count=K * NID * NC).reshape(K, NID, NC)
    return E


@garde("S2-D02", "N5")
def d02_terre(acc):
    E = etat_final(acc)
    i = acc["terre"]["id"]
    m, a = float(E[-1, i, 0]), float(E[-1, i, 1])
    note("S2-D02", "N5", 0.9 <= m <= 1.1 and 0.85 <= a <= 1.15,
         f"Terre (corps {i}) à la fin du calcul : {m:.3f} M⊕ (0,9–1,1) à {a:.3f} UA (0,85–1,15)")


@garde("S2-D03", "N5")
def d03_accretion(acc):
    E = etat_final(acc)
    vivants = lambda k: int(np.sum(E[k, 10:, 0] > 0))
    n0, n1 = vivants(0), vivants(-1)
    m0 = acc["m_embryons_initiale"]
    ev = acc["evenements"]
    soleil = sum(e["m_absorbe"] for e in ev if e["type"] == "soleil")
    ejecte = sum(e["m_absorbe"] for e in ev if e["type"] == "ejection")
    vit = float(np.sum(E[-1, 10:, 0]))
    ecart = abs(vit + soleil + ejecte - m0) / m0
    eE = acc["erreur_energie"]
    note("S2-D03", "N5", n0 >= 40 and n1 <= 6 and ecart <= 1e-6 and eE is not None and eE <= 1e-3,
         f"REBOUND (graine {acc['graine']}, rayons × {acc['grossi']:g}) : {n0} → {n1} corps (≥ 40 → ≤ 6) ; "
         f"masse vivants {vit:.4f} + Soleil {soleil:.4f} + éjectés {ejecte:.4f} = {m0:.4f} M⊕ "
         f"(écart {ecart:.1e} ≤ 1e-6) ; énergie {eE:.1e} (≤ 1e-3)")


@garde("S2-D04", "N4")
def d04_menage(acc):
    E = etat_final(acc)
    m0 = float(np.sum(np.where(E[0, 10:, 1] > 2.0, E[0, 10:, 0], 0)))
    m1 = float(np.sum(np.where((E[-1, 10:, 1] > 2.0) & (E[-1, 10:, 0] > 0), E[-1, 10:, 0], 0)))
    note("S2-D04", "N4", m0 > 0 and m1 <= 0.2 * m0,
         f"au-delà de 2 UA : {m0:.3f} M⊕ d'embryons au départ, {m1:.3f} M⊕ à la fin "
         f"({100*m1/max(m0,1e-9):.0f} %, ≤ 20 %)")


# ---------------------------------------------------------------- page servie
class Silence(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serveur():
    for port in range(8850, 8870):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                break
    else:
        raise RuntimeError("aucun port libre entre 8850 et 8869")
    h = functools.partial(Silence, directory=os.path.dirname(os.path.dirname(ICI)))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port


def luma(img):
    a = img[..., :3].astype(np.float64) / 255.0
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def capture(page):
    from PIL import Image
    import base64
    url = page.evaluate("document.getElementById('ciel').toDataURL('image/png')")
    img = Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1]))).convert("RGB")
    w = page.evaluate("document.getElementById('ciel').clientWidth")
    if img.width != w:
        img = img.resize((w, round(img.height * w / img.width)), Image.BILINEAR)
    return np.array(img)


def lab(rgb):
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def composantes(masque):
    """Étiquetage 8-connexe (sans scipy obligatoire)."""
    try:
        from scipy import ndimage
        lab_, n = ndimage.label(masque, structure=np.ones((3, 3)))
        return lab_, n
    except ImportError:  # pragma: no cover
        raise


def controles_page():
    from playwright.sync_api import sync_playwright
    srv, port = serveur()
    erreurs = []
    with sync_playwright() as p:
        nav = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
                                args=["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader",
                                      "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        ctx = nav.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1,
                              has_touch=True, is_mobile=True)
        page = ctx.new_page()
        page.route(re.compile(r"https://fonts\.(googleapis|gstatic)\.com/.*"),
                   lambda r: r.fulfill(status=200, body="", content_type="text/css"))
        page.on("pageerror", lambda e: erreurs.append(str(e)))
        page.on("console", lambda m: m.type == "error" and erreurs.append(m.text))
        page.goto(f"http://127.0.0.1:{port}/labo/planetes/index.html")
        try:
            page.wait_for_function("window.__planetes && window.__planetes.pret === true", timeout=120000)
            pret = True
        except Exception as e:  # noqa: BLE001
            pret = False
            erreurs.append(f"page jamais prête : {e}")
        gl2 = page.evaluate("!!document.createElement('canvas').getContext('webgl2')")
        if not pret:
            note("S2-P01", "N20", False, f"WebGL2 {gl2} ; erreurs : {erreurs[:3]}")
            nav.close(); srv.shutdown(); return
        P = "window.__planetes"
        page.evaluate(f"{P}.joue(false)")
        cal = page.evaluate(f"{P}.calendrier()")   # {gaz_fin, theia, contact, aujourdhui, debut, fin}

        # D05 — calendrier recalé (lu sur la page)
        try:
            age_theia = (AGE_SS - cal["theia"]) / 1e9
            gaz = page.evaluate(f"[{P}.poidsGaz({cal['gaz_fin']} - 2e5), {P}.poidsGaz({cal['gaz_fin']} + 1e4)]")
            ok = abs(AGE_SS - cal["theia"] - 4.51e9) <= 1e7 and abs(cal["gaz_fin"] - 3.8e6) <= 1e5 and gaz[0] > 0 and gaz[1] == 0
            note("S2-D05", "N5", ok, f"Théia il y a {age_theia:.3f} Ga (4,51 ± 0,01) ; gaz dissipé à "
                 f"{cal['gaz_fin']/1e6:.2f} Ma (3,8 ± 0,1) ; poids du gaz avant/après {gaz[0]:.2f}/{gaz[1]:.2f}")
        except Exception as e:  # noqa: BLE001
            note("S2-D05", "N5", False, f"exception : {e}")

        # D06 — Lune aujourd'hui (page)
        try:
            tj = cal["aujourdhui"]
            a0 = page.evaluate(f"{P}.distanceLune({tj})")
            v = page.evaluate(f"({P}.distanceLune({tj}) - {P}.distanceLune({tj} - 1e5)) / 1e5 * 1e5")  # cm/an
            note("S2-D06", "N6", abs(a0 / 384400 - 1) <= 0.01 and abs(v - 3.8) <= 0.1,
                 f"distance aujourd'hui {a0:,.0f} km (384 400 à 1 %) ; éloignement {v:.2f} cm/an (3,8 ± 0,1)")
        except Exception as e:  # noqa: BLE001
            note("S2-D06", "N6", False, f"exception : {e}")

        # D07 — jour à 1,4 Ga, lu sur la page (fonction et texte affiché)
        try:
            t14 = AGE_SS - 1.4e9
            j = page.evaluate(f"{P}.jour({t14})")
            page.evaluate(f"{P}.regle({t14})"); page.wait_for_timeout(300)
            txt = page.locator("#jour").inner_text()
            m = re.search(r"(\d+)\s*h\s*(\d+)?", txt)
            jt = int(m.group(1)) + (int(m.group(2)) / 60 if m and m.group(2) else 0) if m else None
            note("S2-D07", "N6", 18 <= j <= 20 and jt is not None and 18 <= jt <= 20,
                 f"jour à 1,4 Ga : {j:.2f} h (18–20) ; affiché « {txt} »")
        except Exception as e:  # noqa: BLE001
            note("S2-D07", "N6", False, f"exception : {e}")

        # P02 — signature Kegerreis : bras, satellite, deux matières
        try:
            th = page.evaluate(f"{P}.theia()")   # {n_particules, contact, t_ref_h, rT_km}
            meilleur = None
            for h in th["instants_h"]:
                if h < 1 or h > 24:   # après le contact seulement (avant, Théia elle-même serait un « satellite »)
                    continue
                page.evaluate(f"{P}.vueParDefaut()")
                page.evaluate(f"{P}.regle({th['contact']} + {h} / 8766)"); page.wait_for_timeout(500)
                img = capture(page)
                y = luma(img)
                c = page.evaluate(f"{P}.ecranTerre()")
                kmpx = page.evaluate(f"{P}.kmParPx()")
                H, W = y.shape
                jj, ii = np.meshgrid(np.arange(W), np.arange(H))
                d = np.hypot(jj - c[0], ii - c[1]) * kmpx / 6371.0   # en rayons terrestres
                br = y > 0.12
                bras = float(d[br].max()) if br.any() else 0.0
                lab_, n = composantes(br)
                sat = 0
                for k in range(1, n + 1):
                    m = lab_ == k
                    if m.sum() >= 6 and d[m].min() > 2.9:
                        sat = max(sat, int(m.sum()))
                # couleurs des deux matières : rendu « Théia seule » puis « Terre seule »
                cols = []
                for qui in ("theia", "terre"):
                    page.evaluate(f"{P}.seule('{qui}')"); page.wait_for_timeout(250)
                    im = capture(page); yy = luma(im)
                    cols.append(np.median(lab(im[yy > 0.12]), axis=0) if (yy > 0.12).any() else np.array([0, 0, 0.0]))
                page.evaluate(f"{P}.seule(null)")
                dE = float(np.linalg.norm(cols[0] - cols[1]))
                r = (bras >= 4.0 and sat > 0 and dE >= 20, h, bras, sat, dE)
                if meilleur is None or (r[0] and not meilleur[0]):
                    meilleur = r
                if r[0]:
                    break
            ok, h, bras, sat, dE = meilleur
            note("S2-P02", "N25", ok and th["n_particules"] >= 1e5,
                 f"{th['n_particules']:,} particules SPH (≥ 1e5) ; à {h:g} h après le contact : bras jusqu'à {bras:.1f} R⊕ (≥ 4), "
                 f"satellite détaché au-delà de 2,9 R⊕ : {sat} px ; Théia/Terre ΔE {dE:.0f} (≥ 20)")
        except Exception as e:  # noqa: BLE001
            note("S2-P02", "N25", False, f"exception : {e}")

        # P03 — compteur
        try:
            page.evaluate(f"{P}.vueParDefaut()")
            page.evaluate(f"{P}.regle({cal['debut']})")
            page.evaluate(f"{P}.joue(true)"); page.wait_for_timeout(1500)
            r = page.evaluate("""() => { const s = window.__planetes, c = s.compteur;
                return { cible: c.etat().cible, attendu: c.angleCible(s.vitesseCurseur()), v: s.vitesseCurseur() }; }""")
            page.evaluate(f"{P}.joue(false)")
            page.evaluate(f"{P}.vitesseImposee = 1e6"); page.wait_for_timeout(2500)
            r["a"] = page.evaluate(f"{P}.compteur.angle()")
            r["a_cible"] = page.evaluate(f"{P}.compteur.angleCible(1e6)")
            page.evaluate(f"{P}.vitesseImposee = null"); page.wait_for_timeout(1500)
            arret = page.evaluate(f"{P}.compteur.angle()")
            butee = page.evaluate(f"{P}.compteur.angleCible(0)")
            bb = page.evaluate(f"(() => {{ const b = {P}.compteur.boite(); return [b.left, b.top, b.width, b.height]; }})()")
            libres = []
            for t in [cal["debut"], 3e7, cal["contact"] + 5 / 8766, cal["aujourdhui"] - 3e9, cal["aujourdhui"]]:
                page.evaluate(f"{P}.regle({t})"); page.wait_for_timeout(100)
                for nom in ("ecranSoleil", "ecranTerre", "ecranLune"):
                    q = page.evaluate(f"{P}.{nom}()")
                    if q is not None:
                        libres.append(not (bb[0] - 8 <= q[0] <= bb[0] + bb[2] + 8 and bb[1] - 8 <= q[1] <= bb[1] + bb[3] + 8))
            ok = (abs(r["cible"] - r["attendu"]) <= 1.0 and abs(r["a"] - r["a_cible"]) <= 1.0 and r["v"] > 0
                  and abs(arret - butee) <= 1.0 and bb[2] <= 150 and bb[0] + bb[2] <= 390 and all(libres) and libres)
            note("S2-P03", "N28", ok, f"lecture : {r['v']:.3g} ans/s, cible {r['cible']:.1f}° pour {r['attendu']:.1f}° ; "
                 f"à 1 Ma/s : {r['a']:.1f}° pour {r['a_cible']:.1f}° ; arrêt {arret:.1f}° (butée {butee:.1f}°) ; "
                 f"cadran {bb[2]:.0f} px ; Soleil, Terre, Lune hors du cadran : {all(libres)} ({len(libres)} positions)")
        except Exception as e:  # noqa: BLE001
            note("S2-P03", "N28", False, f"exception : {e}")

        # P04 — lisibilité des textes
        try:
            from PIL import Image
            sel = ["h1", "#recit", "#source", "#barreTxt", "#temps", "#age", "#jour"]
            css = ",".join(sel) + "{color:transparent !important;text-shadow:none !important}"

            def lum_rel(c):
                c = np.asarray(c, float) / 255.0
                c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
                return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
            pires, ok = [], True
            page.evaluate(f"{P}.vueParDefaut()")
            for nom, t in [("disque", cal["debut"]), ("accrétion", 2e7), ("Théia", cal["contact"] + 6 / 8766),
                           ("1,4 Ga", AGE_SS - 1.4e9), ("aujourd'hui", cal["aujourdhui"])]:
                page.evaluate(f"{P}.regle({t})"); page.wait_for_timeout(400)
                boites = page.evaluate("""s => s.map(q => { const e = document.querySelector(q); if (!e) return [q,0,0,0,0,0,0,0,1,0]; const b = e.getBoundingClientRect();
                    const c = getComputedStyle(e).color.match(/[0-9.]+/g).map(Number);
                    const vis = getComputedStyle(e).visibility !== 'hidden' && getComputedStyle(e).display !== 'none' && +getComputedStyle(e).opacity > 0.05;
                    return [q, b.left, b.top, b.width, b.height, c[0], c[1], c[2], c.length > 3 ? c[3] : 1, vis ? e.textContent.trim().length : 0]; })""", sel)
                h = page.add_style_tag(content=css); page.wait_for_timeout(100)
                fond = np.array(Image.open(io.BytesIO(page.screenshot())).convert("RGB")).astype(float)
                h.evaluate("e => e.remove()")
                for q, x, y, w, hh, r_, g, b, a, n in boites:
                    if n == 0 or w < 2 or hh < 2:
                        continue
                    B = fond[max(int(y), 0):int(y + hh), max(int(x), 0):int(x + w)]
                    T = a * np.array([r_, g, b]) + (1 - a) * B
                    lt, lb = lum_rel(T), lum_rel(B)
                    k = (np.maximum(lt, lb) + 0.05) / (np.minimum(lt, lb) + 0.05)
                    p10 = float(np.percentile(k, 10))
                    pires.append((p10, nom, q))
                    ok &= p10 >= 4.5
            pires.sort()
            note("S2-P04", "N20", ok and len(pires) >= 25,
                 f"{len(pires)} textes × instants mesurés ; pires (10e centile) : "
                 + " ; ".join(f"{q} à {nom} {p:.2f}" for p, nom, q in pires[:4]) + " (≥ 4,5)")
        except Exception as e:  # noqa: BLE001
            note("S2-P04", "N20", False, f"exception : {e}")

        # P05 — fluidité
        try:
            page.evaluate(f"{P}.regle({cal['debut']})")
            page.evaluate(f"{P}.joue(true)")
            page.evaluate("""() => new Promise(res => { let n = 0; function f() { if (++n < 90) requestAnimationFrame(f); else res(); } requestAnimationFrame(f); })""")
            cpu1 = page.evaluate(f"{P}.dureeImage()")
            page.evaluate(f"{P}.joue(false)")
            mes = [cpu1]
            for t in [3e7, cal["contact"] + 8 / 8766, cal["aujourdhui"] - 2e9]:
                page.evaluate(f"{P}.regle({t})")
                page.evaluate(f"{P}.mesureImages(30)")
                mes.append(page.evaluate(f"{P}.dureeImage()"))
            note("S2-P05", "N20", max(mes) <= 16.0,
                 "temps de calcul d'une image côté page : " + ", ".join(f"{x:.1f}" for x in mes) + " ms (≤ 16 ms)")
        except Exception as e:  # noqa: BLE001
            note("S2-P05", "N20", False, f"exception : {e}")

        # P06 — points lumineux sur fond noir, ton à bornes fixes
        try:
            page.evaluate(f"{P}.vueParDefaut()")
            page.evaluate(f"{P}.regle(2e7)"); page.wait_for_timeout(400)
            y = luma(capture(page))
            noir, brill = float(np.mean(y < 0.03)), int(np.sum(y >= 0.5))
            a = float(y.mean())
            page.evaluate(f"{P}.masque(0.5)"); page.wait_for_timeout(300)
            b = float(luma(capture(page)).mean())
            page.evaluate(f"{P}.masque(1.0)")
            note("S2-P06", "N20", noir >= 0.6 and brill >= 200 and a > 0 and b / a < 0.9,
                 f"accrétion (20 Ma) : {100*noir:.0f} % de noir (≥ 60), {brill} pixels brillants (≥ 200) ; "
                 f"luminance moyenne {a:.4f} → {b:.4f} avec la moitié des points (rapport {b/max(a,1e-9):.2f} < 0,9)")
        except Exception as e:  # noqa: BLE001
            note("S2-P06", "N20", False, f"exception : {e}")

        # P07 — curseur et lecture
        try:
            page.evaluate(f"{P}.regle({cal['debut']})")
            t0 = page.evaluate(f"{P}.t")
            page.locator("#lecture").click(); page.wait_for_timeout(1500)
            t1 = page.evaluate(f"{P}.t")
            page.locator("#lecture").click()
            bb = page.locator("#curseur").bounding_box()
            page.mouse.click(bb["x"] + bb["width"] * 0.75, bb["y"] + bb["height"] / 2)
            page.wait_for_timeout(300)
            t2 = page.evaluate(f"{P}.t")
            txt = page.locator("#temps").inner_text()
            note("S2-P07", "N5", t1 > t0 and t2 > cal["contact"] and len(txt) > 3,
                 f"lecture : {t0:.4g} → {t1:.4g} ans ; curseur aux 3/4 : {t2:.4g} ans (après Théia) ; « {txt} »")
        except Exception as e:  # noqa: BLE001
            note("S2-P07", "N5", False, f"exception : {e}")

        # P08 — accrétion vue sur la page
        try:
            n0 = page.evaluate(f"{P}.corpsDessines({cal['gaz_fin']})")
            n1 = page.evaluate(f"{P}.corpsDessines({AGE_SS})")
            mt = page.evaluate(f"{P}.masseTerre({AGE_SS})")
            md = page.evaluate(f"{P}.meta.terre.m_finale")
            note("S2-P08", "N5", n0 >= 40 and n1 <= 6 and abs(mt - md) <= 1e-3,
                 f"corps tenus par la page : {n0} à la fin du gaz (≥ 40), {n1} aujourd'hui (≤ 6) ; Terre {mt:.3f} M⊕ "
                 f"(donnée {md:.3f})")
        except Exception as e:  # noqa: BLE001
            note("S2-P08", "N5", False, f"exception : {e}")

        # P09 — distance Terre–Lune mesurée à l'écran, aujourd'hui
        try:
            page.evaluate(f"{P}.vueParDefaut()")
            page.evaluate(f"{P}.regle({cal['aujourdhui']})"); page.wait_for_timeout(400)
            T = page.evaluate(f"{P}.ecranTerre()"); L = page.evaluate(f"{P}.ecranLune()")
            kmpx = page.evaluate(f"{P}.kmParPx()")
            d = math.hypot(T[0] - L[0], T[1] - L[1]) * kmpx
            # la Lune doit être réellement dessinée là : pixel brillant près de sa position
            y = luma(capture(page))
            i, j = int(round(L[1])), int(round(L[0]))
            vu = float(y[max(i - 3, 0):i + 4, max(j - 3, 0):j + 4].max()) if 0 <= i < y.shape[0] and 0 <= j < y.shape[1] else 0.0
            note("S2-P09", "N6", abs(d / 384400 - 1) <= 0.01 and vu >= 0.3,
                 f"aujourd'hui, Terre–Lune à l'écran : {math.hypot(T[0]-L[0], T[1]-L[1]):.1f} px × {kmpx:.1f} km/px = "
                 f"{d:,.0f} km (384 400 à 1 %) ; éclat de la Lune {vu:.2f} (≥ 0,3)")
        except Exception as e:  # noqa: BLE001
            note("S2-P09", "N6", False, f"exception : {e}")


        # P10 — le récit dit ce que montrent les données
        try:
            page.evaluate(f"{P}.vueParDefaut()")
            rec = page.evaluate(f"{P}.recits ? {P}.recits() : null")
            if rec is None:
                raise RuntimeError("la page n'expose pas ses récits (window.__planetes.recits)")
            th = page.evaluate(f"{P}.theia()")
            pb = []
            ch2 = sorted([r for r in rec if r[0] == 2], key=lambda r: r[1])
            vus2 = []
            for k, (c, t0, x) in enumerate(ch2):
                t1 = ch2[k + 1][1] if k + 1 < len(ch2) else cal["contact"] + max(th["instants_h"]) / 8766
                page.evaluate(f"{P}.regle({(t0 + t1) / 2})"); page.wait_for_timeout(60)
                lu = page.locator("#recit").inner_text().strip()
                vus2.append(lu == x)
                if lu != x:
                    pb.append(f"récit « {x[:40]}… » jamais lu (on lit « {lu[:40]}… »)")
            hors = page.evaluate(f"{P}.theiaInstants().map(i => [i.h, i.hors_roche_lunes])")
            hb = next((h for h, m in hors if 0 < h <= 24 and m >= 1), None)
            if hb is not None:
                page.evaluate(f"{P}.regle({cal['contact']} + {hb} / 8766 + 1e-9)"); page.wait_for_timeout(60)
                lu = page.locator("#recit").inner_text()
                if "bras" not in lu or "brise" in lu:
                    pb.append(f"à {hb} h (premier débris au-delà de Roche) on lit « {lu[:50]}… »")
            mots = {"deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8, "neuf": 9, "dix": 10}
            for c, t0, x in rec:
                if c != 1 or not re.search(r"planètes|mondes", x):
                    continue
                page.evaluate(f"{P}.regle({t0} + 1)"); page.wait_for_timeout(60)
                lu = page.locator("#recit").inner_text()
                n = page.evaluate(f"{P}.corpsDessines({t0} + 1)")
                m = re.search(r"(?:que|Encore)\s+(\d+|" + "|".join(mots) + r")\b", lu)
                if "quelques planètes" in lu and n > 8:
                    pb.append(f"« quelques planètes » alors que la page en compte {n}")
                if m:
                    dit = int(m.group(1)) if m.group(1).isdigit() else mots[m.group(1)]
                    if dit != n:
                        pb.append(f"le récit dit {dit}, la page compte {n}")
            note("S2-P10", "N5", not pb and len(ch2) >= 3 and all(vus2),
                 f"{len(ch2)} récits de l'impact, {sum(vus2)} lus dans l'ordre ; bras au premier débris ({hb} h) ; "
                 + ("aucun écart" if not pb else " ; ".join(pb[:3])))
        except Exception as e:  # noqa: BLE001
            note("S2-P10", "N5", False, f"exception : {e}")

        # P11 — nombres lisibles
        try:
            page.evaluate(f"{P}.vueParDefaut()")
            trop = []
            for t in [cal["debut"], 4e6, 2e7, 4.6e7, page.evaluate(f"{P}.tDeS(0.405)"), cal["contact"] + 3 / 8766,
                      cal["contact"] + 1e3, AGE_SS - 2.46e9, AGE_SS - 1.4e9, cal["aujourdhui"]]:
                page.evaluate(f"{P}.regle({t})"); page.wait_for_timeout(60)
                for q in ("#barreTxt", "#jour", "#temps", "#age", "#recit"):
                    x = page.locator(q).inner_text()
                    for nombre in re.findall(r"\d[\d   ]*(?:,\d+)?", x):
                        chiffres = re.sub(r"[^\d,]", "", nombre).strip(",")
                        ent, _, dec = chiffres.partition(",")
                        sig = len((ent + dec).lstrip("0")) if dec else len(ent.lstrip("0").rstrip("0"))
                        if sig > 4 and nombre.replace(" ", "").replace(" ", "") not in ("384400",):
                            trop.append(f"{q} « {nombre.strip()} »")
            note("S2-P11", "N20", not trop, "nombres à plus de 4 chiffres significatifs : " + (", ".join(sorted(set(trop))[:4]) or "aucun"))
        except Exception as e:  # noqa: BLE001
            note("S2-P11", "N20", False, f"exception : {e}")

        # P12 — la taille de Théia dite par le récit est celle du calcul
        try:
            page.evaluate(f"{P}.vueParDefaut()")
            rec = page.evaluate(f"{P}.recits()")
            mth = page.evaluate(f"{P}.meta.terre.theia.m")
            r_th = [r for r in rec if r[0] == 1 and "Théia" in r[2]]
            if not r_th:
                raise RuntimeError("aucun récit ne nomme Théia avant le choc")
            page.evaluate(f"{P}.regle({r_th[0][1]} + 1)"); page.wait_for_timeout(60)
            lu = page.locator("#recit").inner_text()
            mots = {"une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8,
                    "neuf": 9, "dix": 10}
            dit = None
            if "taille de Mars" in lu:
                dit = 0.1074
            elif (m := re.search(r"Théia, (\w+) fois( et demie)? plus massive que Mars", lu)):
                dit = 0.1074 * (mots.get(m.group(1), 0) + (0.5 if m.group(2) else 0))
            elif (m := re.search(r"Théia, (\w+) fois la masse de la Lune", lu)):
                dit = 0.0123 * mots.get(m.group(1), 0)
            ok = dit is not None and dit > 0 and abs(math.log(dit / mth)) <= math.log(1.35)
            note("S2-P12", "N5", ok, f"récit lu : « {lu.strip()[:70]} » ; dit {dit if dit is None else round(dit, 3)} M⊕, "
                 f"calcul : Théia {mth:.3f} M⊕ (à 35 %)")
        except Exception as e:  # noqa: BLE001
            note("S2-P12", "N5", False, f"exception : {e}")

        # P13 — le récit de l'impact ne contredit pas l'horloge ni le calcul SPH
        try:
            page.evaluate(f"{P}.vueParDefaut()")
            rec = page.evaluate(f"{P}.recits()")
            th = page.evaluate(f"{P}.theia()")
            imp = charge("theia/theia.json")["impact"]
            G = 6.674e-11
            v_sph = imp["v_sur_vesc"] * math.sqrt(2 * G * (imp["M_cible"] + imp["M_theia"]) / (imp["R_cible"] + imp["R_theia"])) / 1e3
            mots = {"une": 1, "un": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8,
                    "neuf": 9, "dix": 10, "onze": 11, "douze": 12, "quinze": 15, "vingt": 20, "trente": 30,
                    "quarante": 40, "cinquante": 50}
            def nombre(x):
                x = x.lower().replace(" ", "")
                return float(x.replace(",", ".")) if re.fullmatch(r"[\d,.]+", x) else mots.get(x)
            ch2 = sorted([r for r in rec if r[0] == 2], key=lambda r: r[1])
            t_fin = cal["contact"] + max(th["instants_h"]) / 8766
            pb, n_vus, vit = [], 0, []
            for k, (c, t0, x) in enumerate(ch2):
                t1 = ch2[k + 1][1] if k + 1 < len(ch2) else t_fin
                for f in (0.02, 0.25, 0.5, 0.75, 0.98):
                    page.evaluate(f"{P}.regle({t0 + f * (t1 - t0)})"); page.wait_for_timeout(40)
                    lu = page.locator("#recit").inner_text()
                    horl = page.locator("#temps").inner_text()
                    n_vus += 1
                    m = re.search(r"\b(\d+(?:,\d+)?|" + "|".join(mots) + r")\s+(minutes?|heures?)\s+(avant|après) le choc", lu, re.I)
                    if m:
                        dit = nombre(m.group(1))
                        dit = None if dit is None else dit * (60 if m.group(2).startswith("heure") else 1)
                        mh = re.search(r"(?:(\d+) h(?: (\d+))?|(\d+) min) (avant|après) le choc", horl)
                        if mh is None or dit is None:
                            pb.append(f"« {m.group(0)} » sans horloge lisible (« {horl[-30:]} »)")
                        else:
                            hl = int(mh.group(1)) * 60 + int(mh.group(2) or 0) if mh.group(1) else int(mh.group(3))
                            if mh.group(4) != m.group(3).lower() or abs(dit - hl) > max(5, 0.25 * hl):
                                pb.append(f"récit « {m.group(0)} », horloge « {hl} min {mh.group(4)} le choc »")
                    mv = re.search(r"\b(\d+(?:,\d+)?|" + "|".join(mots) + r")\s+kilomètres par seconde", lu, re.I)
                    if mv:
                        dv = nombre(mv.group(1))
                        vit.append(dv)
                        if dv is None or abs(dv - v_sph) > 0.1 * v_sph:
                            pb.append(f"récit « {mv.group(0)} », calcul SPH {v_sph:.1f} km/s")
            note("S2-P13", "N5", not pb and n_vus >= 15,
                 f"{n_vus} instants de l'impact lus ; vitesse SPH {v_sph:.1f} km/s, dite {sorted(set(v for v in vit if v)) or 'nulle part'} ; "
                 + ("aucune contradiction" if not pb else " ; ".join(sorted(set(pb))[:3])))
        except Exception as e:  # noqa: BLE001
            note("S2-P13", "N5", False, f"exception : {e}")

        # P14 — Théia est vue quand le récit la nomme
        try:
            page.evaluate(f"{P}.vueParDefaut()")
            rec = sorted(page.evaluate(f"{P}.recits()"), key=lambda r: r[1])
            if page.evaluate(f"typeof {P}.ecranCorps") != "function":
                raise RuntimeError("la page n'expose pas la position des corps (window.__planetes.ecranCorps)")
            id_th = page.evaluate(f"{P}.meta.terre.theia.id")
            t_a = page.evaluate(f"{P}.tDeS(0.42)")
            r1 = [r for r in rec if r[0] == 1]
            nomme, pb, n_ok = 0, [], 0
            for k, (c, t0, x) in enumerate(r1):
                if "Théia" not in x:
                    continue
                t1 = min(r1[k + 1][1] if k + 1 < len(r1) else t_a, t_a)
                for f in (0.02, 0.25, 0.5, 0.75, 0.98):
                    tt = t0 + f * (t1 - t0)
                    page.evaluate(f"{P}.regle({tt})"); page.wait_for_timeout(60)
                    if "Théia" not in page.locator("#recit").inner_text():
                        continue
                    nomme += 1
                    pos = page.evaluate(f"{P}.ecranCorps({id_th})")
                    haut = page.evaluate("document.getElementById('tete').getBoundingClientRect().bottom")
                    bas = page.evaluate("Math.min(document.getElementById('source').getBoundingClientRect().top, document.getElementById('echelle').getBoundingClientRect().top)")
                    larg = page.evaluate("document.getElementById('ciel').clientWidth")
                    age = f"{tt / 1e6:.1f} Ma"
                    if pos is None:
                        pb.append(f"{age} : Théia non dessinée"); continue
                    px, py = pos
                    if not (4 <= px <= larg - 4 and haut <= py <= bas):
                        pb.append(f"{age} : Théia hors de la zone libre ({px:.0f}, {py:.0f} px)"); continue
                    img = luma(capture(page))
                    yy, xx = int(round(py)), int(round(px))
                    l = float(img[max(0, yy - 4):yy + 5, max(0, xx - 4):xx + 5].max())
                    etq = page.evaluate("""(() => { const e = document.getElementById('etqTheia');
                        if (!e || getComputedStyle(e).display === 'none' || getComputedStyle(e).visibility === 'hidden' || +getComputedStyle(e).opacity < 0.5) return null;
                        const r = e.getBoundingClientRect(); return [e.textContent.trim(), r.left, r.top, r.right, r.bottom]; })()""")
                    d_etq = None
                    if etq and etq[0] == "Théia":
                        cx = min(max(px, etq[1]), etq[3]); cy = min(max(py, etq[2]), etq[4])
                        d_etq = math.hypot(cx - px, cy - py)
                    if l < 0.25:
                        pb.append(f"{age} : Théia trop pâle (luminance {l:.2f})")
                    elif d_etq is None or d_etq > 40:
                        pb.append(f"{age} : pas d'étiquette « Théia » près d'elle")
                    else:
                        n_ok += 1
            note("S2-P14", "N5", nomme >= 5 and n_ok == nomme,
                 f"{nomme} instants où le récit nomme Théia avant le choc, {n_ok} où on la voit, brillante et étiquetée"
                 + ("" if not pb else " ; " + " ; ".join(pb[:3])))
        except Exception as e:  # noqa: BLE001
            note("S2-P14", "N5", False, f"exception : {e}")

        # P15 — chaque récit se lit pendant la lecture
        try:
            page.evaluate(f"{P}.vueParDefaut()")
            rec = sorted(page.evaluate(f"{P}.recits()"), key=lambda r: r[1])
            film = page.evaluate(f"typeof {P}.tempsFilm") == "function"
            ss = [page.evaluate(f"{P}.sDeT({r[1]})") for r in rec] + [1.0]
            tf = [page.evaluate(f"{P}.tempsFilm({x})") if film else 80 * x for x in ss]
            courts, pire = [], None
            for k, r in enumerate(rec[:-1]):
                d = tf[k + 1] - tf[k]
                besoin = max(3.0, len(r[2].split()) / 4)
                marge = d / besoin
                if pire is None or marge < pire[0]:
                    pire = (marge, d, besoin, r[2][:36])
                if d < besoin:
                    courts.append(f"« {r[2][:30]}… » {d:.1f} s pour {besoin:.1f}")
            # lecture réelle de 2 s dans le segment le plus ralenti : l'avance mesurée suit l'horloge du film
            reel = "non mesurée"
            ok_reel = True
            if film:
                k = max(range(len(rec) - 1), key=lambda k: (tf[k + 1] - tf[k]) / max(1e-9, 80 * (ss[k + 1] - ss[k])))
                page.evaluate(f"{P}.regle({P}.tDeS({ss[k] + 0.1 * (ss[k + 1] - ss[k])}))")
                m = page.evaluate(f"""() => new Promise(ok => {{ const S = {P}; const s0 = S.sDeT(S.t), w0 = performance.now();
                    S.joue(true); setTimeout(() => {{ S.joue(false); ok([s0, S.sDeT(S.t), (performance.now() - w0) / 1000]); }}, 2000); }})""")
                avance = page.evaluate(f"{P}.tempsFilm({m[1]}) - {P}.tempsFilm({m[0]})")
                ok_reel = m[2] > 0 and abs(avance / m[2] - 1) <= 0.25
                reel = f"{avance:.2f} s de film en {m[2]:.2f} s"
            note("S2-P15", "N20", not courts and ok_reel and len(rec) >= 10,
                 f"horloge du film : {'page' if film else 'allure uniforme 80 s'} ; plus juste : « {pire[3]}… » {pire[1]:.1f} s "
                 f"pour {pire[2]:.1f} ; lecture réelle : {reel}"
                 + ("" if not courts else f" ; {len(courts)} trop courts : " + " ; ".join(courts[:4])))
        except Exception as e:  # noqa: BLE001
            note("S2-P15", "N20", False, f"exception : {e}")

        # P16 — les nombres du récit sont ceux de la page, tant que le récit reste à l'écran
        try:
            page.evaluate(f"{P}.vueParDefaut()")
            rec = sorted(page.evaluate(f"{P}.recits()"), key=lambda r: r[1])
            mots = {"deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8, "neuf": 9, "dix": 10,
                    "onze": 11, "douze": 12}
            pb, n_lus, n_jour = [], 0, 0
            for k, (c, t0, x) in enumerate(rec):
                if c != 1 or not re.search(r"planètes|mondes", x):
                    continue
                t1 = rec[k + 1][1] if k + 1 < len(rec) else cal["contact"]
                for f in (0.02, 0.25, 0.5, 0.75, 0.98):
                    tt = t0 + f * (t1 - t0)
                    page.evaluate(f"{P}.regle({tt})"); page.wait_for_timeout(50)
                    lu = page.locator("#recit").inner_text().strip()
                    if lu != x:
                        continue
                    n_lus += 1
                    n = page.evaluate(f"{P}.corpsDessines({tt})")
                    j = page.locator("#jour")
                    affiche = None
                    if j.is_visible():
                        mj = re.search(r"(\d+) mondes rocheux", j.inner_text())
                        affiche = int(mj.group(1)) if mj else None
                    if affiche is not None and affiche != n:
                        pb.append(f"à {tt/1e6:.1f} Ma la page affiche {affiche} mondes, en compte {n}")
                    m = re.search(r"\b(\d+|" + "|".join(mots) + r")\s+(?:planètes|mondes)", lu, re.I) or \
                        re.search(r"(?:que|Encore)\s+(\d+|" + "|".join(mots) + r")\b", lu)
                    if m:
                        dit = int(m.group(1)) if m.group(1).isdigit() else mots[m.group(1).lower()]
                        if dit != n or (affiche is not None and dit != affiche):
                            pb.append(f"à {tt/1e6:.1f} Ma le récit dit {dit}, la page compte {n} et affiche {affiche}")
                    elif re.search(r"quelques|poignée", lu) and not (2 <= n <= 8):
                        pb.append(f"à {tt/1e6:.1f} Ma « quelques » pour {n} corps")
            heures = {"dix-sept": 17, "dix-huit": 18, "dix-neuf": 19, "vingt": 20, "vingt et une": 21, "vingt-deux": 22,
                      "vingt-trois": 23, "seize": 16, "quinze": 15}
            frac = {"": 0, " et quart": 15, " et demie": 30, " trois quarts": 45}
            for c, t0, x in rec:
                m = re.search(r"Il y a (\d+(?:,\d+)?) milliards? d'années, le jour durait ([\w-]+(?: et une)?) heures"
                              r"( et quart| et demie| trois quarts)?(?: et (\w+) minutes)?", x)
                if not m:
                    continue
                n_jour += 1
                age = float(m.group(1).replace(",", ".")) * 1e9
                dit = heures.get(m.group(2), -99) * 60 + frac[m.group(3) or ""]
                page.evaluate(f"{P}.regle({AGE_SS - age})"); page.wait_for_timeout(50)
                mj = re.search(r"le jour dure (\d+) h (\d+)", page.locator("#jour").inner_text())
                if not mj:
                    pb.append(f"à {m.group(1)} Ga la page n'affiche pas la durée du jour")
                    continue
                aff = int(mj.group(1)) * 60 + int(mj.group(2))
                if abs(aff - dit) > 5:
                    pb.append(f"récit « {m.group(0)[-40:]} » ({dit // 60} h {dit % 60:02d}), page à {m.group(1)} Ga : "
                              f"{aff // 60} h {aff % 60:02d}")
            note("S2-P16", "N5", not pb and n_lus >= 5,
                 f"{n_lus} instants où le récit compte les planètes, {n_jour} durée(s) du jour dite(s) ; "
                 + ("aucun écart" if not pb else " ; ".join(pb[:2] + [q for q in pb[2:] if q.startswith("récit")][:2])))
        except Exception as e:  # noqa: BLE001
            note("S2-P16", "N5", False, f"exception : {e}")

        # P17 — les lectures courtes tiennent sur une ligne
        try:
            page.evaluate(f"{P}.vueParDefaut()")
            pb, n_vus = [], 0
            lignes = """id => { const el = document.getElementById(id); if (!el || !el.offsetParent || !el.textContent.trim()) return null;
                const r = document.createRange(); r.selectNodeContents(el);
                const tops = new Set([...r.getClientRects()].filter(q => q.width > 0).map(q => Math.round(q.top)));
                return [tops.size, el.textContent]; }"""
            for x in np.linspace(0.004, 1.0, 24):
                page.evaluate(f"{P}.regle({P}.tDeS({x}))"); page.wait_for_timeout(40)
                for i in ("temps", "age", "barreTxt"):
                    r = page.evaluate(f"({lignes})('{i}')")
                    if r is None:
                        continue
                    n_vus += 1
                    if r[0] != 1:
                        pb.append(f"#{i} sur {r[0]} lignes à s = {x:.2f} : « {r[1][:44]} »")
                chev = page.evaluate("""() => { const b = document.getElementById('barreTxt').getBoundingClientRect();
                    const r = document.createRange(); r.selectNodeContents(document.getElementById('source'));
                    return [...r.getClientRects()].some(q => q.width > 0 && q.right > b.left + 1 && q.left < b.right - 1
                      && q.bottom > b.top + 1 && q.top < b.bottom - 1); }""")
                if chev:
                    pb.append(f"légende de l'échelle sur les sources à s = {x:.2f}")
            note("S2-P17", "N20", not pb and n_vus >= 60,
                 f"{n_vus} lectures (horloge, âge, échelle) mesurées à 390 px ; "
                 + ("toutes sur une ligne, sans chevauchement" if not pb else " ; ".join(sorted(set(pb))[:3])))
        except Exception as e:  # noqa: BLE001
            note("S2-P17", "N20", False, f"exception : {e}")

        # P18 — la Terre et la Lune se voient pendant le chapitre de la Lune
        try:
            page.evaluate(f"{P}.vueParDefaut()")
            pb, n_vus, pires = [], 0, [9.0, 9.0]
            for x in np.linspace(0.63, 1.0, 12):
                page.evaluate(f"{P}.regle({P}.tDeS({x}))"); page.wait_for_timeout(50)
                if page.evaluate(f"{P}.ecranLune()") is None:
                    continue
                L = luma(capture(page))
                n_vus += 1
                for k, (f, nom) in enumerate((("ecranTerre", "Terre"), ("ecranLune", "Lune"))):
                    q = page.evaluate(f"{P}.{f}()")
                    xx, yy = int(round(q[0])), int(round(q[1]))
                    v = float(L[max(0, yy - 3):yy + 4, max(0, xx - 3):xx + 4].max())
                    pires[k] = min(pires[k], v)
                    if v < 0.3:
                        pb.append(f"{nom} à {v:.2f} (« {page.locator('#temps').inner_text()} »)")
            note("S2-P18", "N20", not pb and n_vus >= 10,
                 f"{n_vus} instants du chapitre de la Lune ; luminance la plus faible : Terre {pires[0]:.2f}, Lune {pires[1]:.2f} "
                 f"(≥ 0,3)" + ("" if not pb else " ; " + " ; ".join(pb[:3])))
        except Exception as e:  # noqa: BLE001
            note("S2-P18", "N20", False, f"exception : {e}")

        page.wait_for_timeout(200)
        note("S2-P01", "N20", gl2 and not erreurs, f"WebGL2 {gl2} ; erreurs JavaScript : {erreurs[:3] or 'aucune'}")
        nav.close()
    srv.shutdown()


def main():
    d01_volume()
    try:
        acc = charge("accretion.json")
    except Exception as e:  # noqa: BLE001
        acc = None
        for c, x in (("S2-D02", "N5"), ("S2-D03", "N5"), ("S2-D04", "N4")):
            note(c, x, False, f"données d'accrétion illisibles : {e}")
    if acc is not None:
        d02_terre(acc); d03_accretion(acc); d04_menage(acc)
    d08_troncature()
    try:
        controles_page()
    except Exception as e:  # noqa: BLE001
        note("S2-P01", "N20", False, f"page non contrôlable : {e}")
    attendus = ["S2-D01", "S2-D02", "S2-D03", "S2-D04", "S2-D05", "S2-D06", "S2-D07", "S2-D08",
                "S2-P01", "S2-P02", "S2-P03", "S2-P04", "S2-P05", "S2-P06", "S2-P07", "S2-P08", "S2-P09",
                "S2-P10", "S2-P11", "S2-P12", "S2-P13", "S2-P14", "S2-P15", "S2-P16", "S2-P17", "S2-P18"]
    vus = {r[0]: r for r in RES}
    for c in attendus:
        if c not in vus:
            note(c, "—", False, "non exécuté")
    vus = {r[0]: r for r in RES}
    n_ok = sum(1 for c in attendus if vus[c][2])
    print(f"\n{n_ok} contrôles passés, {len(attendus) - n_ok} en échec (sur {len(attendus)})")
    sys.exit(0 if n_ok == len(attendus) else 1)


if __name__ == "__main__":
    main()
