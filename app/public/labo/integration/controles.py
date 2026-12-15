"""Contrôles du chantier S9 — intégration v1 (labo/integration).

Mesurés sur la page servie. Usage :
    python3 app/public/labo/integration/controles.py URL
    (ex. http://localhost:8790/labo/integration/index.html)
Les 81 contrôles de la carte se lancent à part sur la même URL :
    python3 maquette/controles.py URL
Sortie : une ligne par contrôle puis le bilan ; code de retour 1 si un échec.
"""
import asyncio, math, statistics, sys
from playwright.async_api import async_playwright

RES = []
ARRETS = ["univers", "galaxie", "soleil", "terre", "alpes"]
SCENES = ["soleil", "planetes", "terre", "alpes", "glaciers"]
GRENOBLE = (45.188, 5.724)
SAUT = math.log(1.02)                     # aucun saut d'échelle au-delà de 2 % d'une image à la suivante


def note(nom, ok, mesure, retour):
    ok = bool(ok); RES.append(ok)
    print(f"{'OK ' if ok else 'ÉCHEC'}  {nom:<46} {mesure:<52} ← {retour}", flush=True)


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


# ---------------------------------------------------------------- passage 2 (retours du maître, 14/12)
KPC = 3.0857e19
SAT = 230                                    # un pixel « saturé », blanc ou crème : ses trois couches ≥ 230


async def capture(pg):
    from PIL import Image
    import io, numpy as np
    return np.asarray(Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")).astype(np.int16)


def geometrie(a, ech, y0=90, y1=600):
    """isophote chaude de la galaxie (palette de la carte) : centre, aire, rapport d'axes, angle — en kpc"""
    import numpy as np
    z = a[y0:y1]
    m = (z[..., 0] >= 150) & (z[..., 0] - z[..., 2] >= 60)
    if m.sum() < 30:
        return None
    ys, xs = np.nonzero(m); ys = ys + y0
    k = ech / KPC                            # kpc par pixel
    cx, cy = xs.mean(), ys.mean()
    cxx, cyy, cxy = ((xs - cx) ** 2).mean(), ((ys - cy) ** 2).mean(), ((xs - cx) * (ys - cy)).mean()
    l1 = (cxx + cyy) / 2 + math.sqrt(((cxx - cyy) / 2) ** 2 + cxy ** 2); l2 = (cxx + cyy) / 2 - math.sqrt(((cxx - cyy) / 2) ** 2 + cxy ** 2)
    return {"cx": cx * k, "cy": cy * k, "aire": m.sum() * k * k, "q": math.sqrt(max(l2, 0) / l1), "pa": math.degrees(0.5 * math.atan2(2 * cxy, cxx - cyy)), "m": m}


async def nouveaux(pg, toucher, attendre, etat, desc=None):
    import numpy as np
    # N1. glissement dans le disque : aucune zone saturée en blanc
    sat = []
    for lam in [1.02, 1.05, 1.08, 1.12, 1.16, 1.20, 1.24]:
        await pg.evaluate(f"INT.placer({lam})"); await pg.wait_for_timeout(1500)
        a = await capture(pg)
        sat.append((lam, float(((a.min(axis=2)) >= SAT).mean())))
    pire = max(sat, key=lambda x: x[1])
    note("glissement dans le disque : pas de blanc saturé", pire[1] < 0.005,
         f"pire {100 * pire[1]:.2f} % de l'image à λ = {pire[0]} (trois couches ≥ 230 ; seuil 0,5 %)", "maître 14/12 : « le centre de la Galaxie sature en blanc »")

    # N2. relais carte → descente : même galaxie (TNG50), même géométrie, mêmes unités (étoiles par kpc², bornes fixes)
    await pg.evaluate("INT.placer(1.004); document.getElementById('chaine').style.visibility = 'hidden'"); await pg.wait_for_timeout(2500)
    ech = (await etat())["echelle"]
    await pg.evaluate("INT.couche = 'carte'"); await pg.wait_for_timeout(2500); gc = geometrie(await capture(pg), ech); kc = (await etat())["carte"]
    await pg.evaluate("INT.couche = 'integ'"); await pg.wait_for_timeout(2500); ai = await capture(pg); gi = geometrie(ai, ech); ki = (await etat())["carte"]
    if not (kc > 0.999 and ki < 0.001):          # chaque capture ne montre qu'une couche : sinon on mesurerait le mélange contre lui-même
        gc = gi = None
    await pg.evaluate("INT.couche = null; document.getElementById('chaine').style.visibility = ''")
    if gc and gi:
        dc = math.hypot(gc["cx"] - gi["cx"], gc["cy"] - gi["cy"]); ra = gi["aire"] / gc["aire"]
        dq = abs(gi["q"] / gc["q"] - 1); dpa = abs((gi["pa"] - gc["pa"] + 90) % 180 - 90)
        recouvre = (gc["m"] & gi["m"]).sum() / (gc["m"] | gi["m"]).sum()
        ok = dc < 0.5 and abs(ra - 1) < 0.10 and dq < 0.05 and dpa < 3 and recouvre > 0.8
        mes = f"centre {dc:.2f} kpc, aire ×{ra:.2f}, axes {100 * dq:.1f} %, angle {dpa:.1f}°, recouvrement {100 * recouvre:.0f} %"
    else:
        ok, mes = False, f"isophote absente (carte {bool(gc)}, descente {bool(gi)})"
    note("relais : même Voie lactée, même géométrie", ok, mes, "maître 14/12 : « même forme au relais (même géométrie mesurée) », bulbe en unités de la carte")

    # N3. Alpes : la vue verticale bascule continûment vers la vue oblique de la scène
    await pg.evaluate("INT.vitesse = 8"); await toucher("terre"); await attendre("terre")
    await pg.evaluate("INT.journal(true)"); await toucher("alpes"); await attendre("alpes")
    try:
        await pg.wait_for_function("INT.etat().bascule === 'finie'", timeout=240000)     # la scène des Alpes dessine ≈ 2 images/s ici
    except Exception:
        pass
    j = await pg.evaluate("INT.journal(false)"); await pg.evaluate("INT.vitesse = 1")
    h = [f["vue"] for f in j if f.get("vue") is not None]
    pas = max((abs(b2 - a2) for a2, b2 in zip(h, h[1:])), default=99)
    rel = await pg.evaluate("INT.relaisAlpes || null")
    ok = len(h) > 20 and h[0] > 85 and abs(h[-1] - 37) < 1.5 and pas < 2.5 and rel and rel["ecartKm"] < 1.0 and rel["lieux"] >= 3
    note("Alpes : bascule continue verticale → oblique", ok,
         f"vue {h[0] if h else 0:.0f}° → {h[-1] if h else 0:.0f}°, pas max {pas:.2f}°/image ; relais : {rel['lieux'] if rel else 0} lieux, écart {rel['ecartKm'] if rel else 99:.2f} km",
         "maître 14/12 : « bascule continue de la caméra » entre la vue verticale et la scène")

    # N4. pincer et molette dans la plage d'un arrêt ; les scènes gardent leurs gestes
    sc = await pg.evaluate("(() => { const f = document.querySelector('#scenes iframe.visible'); return f && f.contentWindow.ALPES ? f.contentWindow.ALPES.camera().distance : null; })()")
    s0 = (await etat())["sigma"]
    await pg.mouse.move(195, 300); await pg.mouse.wheel(0, 400); await pg.wait_for_timeout(600)
    sc2 = await pg.evaluate("(() => { const f = document.querySelector('#scenes iframe.visible'); return f && f.contentWindow.ALPES ? f.contentWindow.ALPES.camera().distance : null; })()")
    scene_ok = sc is not None and sc2 is not None and sc2 > sc * 1.05 and abs((await etat())["sigma"] - s0) < 1e-9
    await pg.evaluate("INT.vitesse = 8"); await toucher("galaxie"); await attendre("galaxie"); await pg.evaluate("INT.vitesse = 1")
    ch = await pg.evaluate("INT.chemins()")
    hi = (ch[1] + ch[2]) / 2
    for _ in range(40):
        await pg.mouse.move(195, 330); await pg.mouse.wheel(0, -300); await pg.wait_for_timeout(60)
    await pg.wait_for_timeout(500); e_in = await etat()
    molette_ok = ch[1] + 0.5 < e_in["sigma"] <= hi + 1e-6
    # pincement (deux doigts qui s'écartent puis se rapprochent), au centre de l'écran
    pince = """(f) => { const el = document.elementFromPoint(195, 330); const ev = (t, id, x, y) => el.dispatchEvent(new PointerEvent(t, { pointerId: id, clientX: x, clientY: y, bubbles: true, pointerType: 'touch', isPrimary: id === 1 }));
        ev('pointerdown', 1, 195, 330 - 20); ev('pointerdown', 2, 195, 330 + 20);
        for (let k = 1; k <= 10; k++) { const d = 20 * Math.pow(f, k / 10); ev('pointermove', 1, 195, 330 - d); ev('pointermove', 2, 195, 330 + d); }
        ev('pointerup', 1, 195, 330 - 20 * f); ev('pointerup', 2, 195, 330 + 20 * f); }"""
    s1 = (await etat())["sigma"]
    await pg.evaluate(pince, 0.4); await pg.wait_for_timeout(400); s2 = (await etat())["sigma"]
    await pg.evaluate(pince, 8); await pg.wait_for_timeout(400); s3 = (await etat())["sigma"]
    pince_ok = s2 < s1 - 0.2 and s3 > s2 and s3 <= hi + 1e-6
    for _ in range(60):
        await pg.mouse.move(195, 330); await pg.mouse.wheel(0, 400); await pg.wait_for_timeout(40)
    await pg.wait_for_timeout(800); e_out = await etat()
    retour_ok = e_out["carte"] > 0.999 and e_out["sigma"] < ch[1] + 1e-6
    note("pincer et molette dans la plage d'un arrêt", molette_ok and pince_ok and retour_ok and scene_ok,
         f"molette σ {e_in['sigma'] - ch[1]:+.2f} (borne {hi - ch[1]:+.2f}) ; pince {s1 - ch[1]:+.2f}→{s2 - ch[1]:+.2f}→{s3 - ch[1]:+.2f} ; retour carte {retour_ok} ; scène Alpes {sc}→{sc2}",
         "maître 14/12 : « pincer et molette dans la plage d'un arrêt, sans casser les gestes propres des scènes »")

    # N5. fluidité pendant le zoom de la carte (Univers → Voie lactée)
    if desc is None:
        await pg.evaluate("INT.vitesse = 8"); await toucher("univers"); await attendre("univers"); await pg.evaluate("INT.vitesse = 1")
        await pg.evaluate("INT.journal(true)"); await toucher("galaxie"); await attendre("galaxie")
        desc = await pg.evaluate("INT.journal(false)")
    dts = sorted(b2["t"] - a2["t"] for a2, b2 in zip(desc, desc[1:]) if b2.get("hop") == 0 and a2.get("hop") == 0)
    med = dts[len(dts) // 2] if dts else 999; p95 = dts[int(len(dts) * 0.95)] if dts else 999
    note("fluidité pendant le zoom de la carte", med <= 125 and p95 <= 300,
         f"{len(dts)} images, médiane {med:.0f} ms, 95e centile {p95:.0f} ms (machine sans carte graphique)", "maître 14/12 : « la carte tombe à 4 images/s pendant le zoom »")


# ---------------------------------------------------------------- passage 3 (retours de Marc, 15/12)
AL = 9.4607e15


async def largeur_vers_lam(pg, wl):
    """λ de l'axe où la vue mesure wl années-lumière de large (descente Voie lactée → Soleil)"""
    return await pg.evaluate("""(wl) => { const S = INT.chemins(); let a = S[1], b = S[2];
        for (let i = 0; i < 60; i++) { const m = (a + b) / 2; if (INT.camera(m).w / 9.4607e15 > wl) a = m; else b = m; }
        return 1 + (a - S[1]) / (S[2] - S[1]); }""", wl)


def champ(a):
    """la zone de ciel sans interface (bandeau du haut, axe à gauche, légende et frises en bas exclus)"""
    return a[70:620, 44:390]


def diffus_et_points(a):
    """lumière diffuse (médiane 9 px, où un point d'étoile disparaît) et points (maxima locaux nettement au-dessus)"""
    import numpy as np
    from PIL import Image, ImageFilter
    z = champ(a).astype(np.uint8)
    med = np.asarray(Image.fromarray(z).filter(ImageFilter.MedianFilter(9))).astype(np.int16)
    lum = z.max(axis=2).astype(np.int16); lm = med.max(axis=2)
    from PIL import Image as I2
    mx = np.asarray(I2.fromarray(lum.astype(np.uint8)).filter(ImageFilter.MaxFilter(5))).astype(np.int16)
    pts = int(((lum == mx) & (lum - lm >= 45) & (lum >= 90)).sum())
    chaud = (med[..., 0] >= 110) & (med[..., 0] - med[..., 2] >= 40)          # orangé, diffus (seuils absolus 0–255)
    voile = lm >= 70                                                          # tout voile diffus lumineux, quelle que soit sa teinte
    return chaud, pts, voile


async def latitudes(pg):
    """latitude galactique (degrés) de la direction vue par chaque pixel du champ, depuis la caméra de la page"""
    import numpy as np
    c = await pg.evaluate("(() => { const c = INT.camera(); return { r: c.r, u: c.u, b: c.b, tx: c.tanx, ty: c.tany, ox: c.ox, oy: c.oy, iw: innerWidth, ih: innerHeight }; })()")
    ys, xs = np.mgrid[70:620, 44:390].astype(float)
    px = (xs + 0.5 - c["iw"] / 2 - c["ox"]) / (c["iw"] / 2) * c["tx"]; py = -(ys + 0.5 - c["ih"] / 2 - c["oy"]) / (c["ih"] / 2) * c["ty"]
    d = [-c["b"][k] + c["r"][k] * px + c["u"][k] * py for k in range(3)]
    return np.degrees(np.arcsin(d[2] / np.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)))


async def toucher_ecran(pg, cdp, pts, typ):
    await cdp.send("Input.dispatchTouchEvent", {"type": typ, "touchPoints": [{"x": x, "y": y, "id": i, "radiusX": 4, "radiusY": 4, "force": 1} for i, (x, y) in enumerate(pts)]})


async def pincer(pg, cdp, f, cx=200, cy=420, d0=130, n=18):
    """deux doigts réels (évènements tactiles du navigateur) qui se rapprochent d'un facteur f (f < 1 : zoom arrière)"""
    await toucher_ecran(pg, cdp, [(cx, cy - d0), (cx, cy + d0)], "touchStart"); await pg.wait_for_timeout(30)
    for k in range(1, n + 1):
        d = d0 * f ** (k / n)
        await toucher_ecran(pg, cdp, [(cx, cy - d), (cx, cy + d)], "touchMove"); await pg.wait_for_timeout(30)
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


def continuite(j):
    e = [f["echelle"] for f in j if f.get("echelle")]
    sauts = [abs(math.log(b / a)) for a, b in zip(e, e[1:]) if a > 0 and b > 0]
    return (max(sauts) if sauts else 9), len(e)


async def passage3(pg, toucher, attendre, etat):
    import numpy as np
    # P1. sortir d'une scène en pinçant : un zoom arrière aux bornes de la scène ramène à l'arrêt du dessus,
    #     par la transition scriptée inverse (continuité ≤ 2 % par image)
    cdp = await pg.context.new_cdp_session(pg)
    await cdp.send("Emulation.setTouchEmulationEnabled", {"enabled": True, "maxTouchPoints": 5})
    vis = "(() => { const f = document.querySelector('#scenes iframe.visible'); return f ? f.dataset.cle : null; })()"
    res = {}
    await pg.evaluate("INT.vitesse = 8"); await toucher("terre"); await attendre("terre"); await pg.evaluate("INT.vitesse = 1")
    try:
        await pg.wait_for_function(vis.replace("f.dataset.cle : null", "f.dataset.cle === 'terre' : false"), timeout=60000); await pg.wait_for_timeout(1500)
    except Exception:
        pass
    sc0 = await pg.evaluate(vis)
    await pincer(pg, cdp, 0.8); await pg.wait_for_timeout(700)
    e1 = await etat(); reste = e1["arret"] == "terre" and not e1["enCours"]
    await pg.evaluate("INT.journal(true)"); await pincer(pg, cdp, 0.25); await pg.wait_for_timeout(300)
    e2 = await etat(); part = e2["enCours"]
    ok = True
    try:
        await attendre("soleil", 240000)
    except Exception:
        ok = False
    j = await pg.evaluate("INT.journal(false)") or []
    saut, nj = continuite(j)
    sig = [f["sigma"] for f in j]
    mono = all(b <= a + 1e-9 for a, b in zip(sig, sig[1:]))
    res["terre"] = (sc0 == "terre" and reste and part and ok and saut <= SAUT + 1e-9 and mono and nj > 20, f"Terre→Soleil : scène {sc0}, pince ×0,8 reste {reste}, ×0,25 sort {part and ok}, {nj} images, pire saut {100 * (math.exp(saut) - 1):.2f} %")
    # depuis les Alpes (après la bascule vers la vue d'avion)
    await pg.evaluate("INT.vitesse = 8"); await toucher("terre"); await attendre("terre"); await toucher("alpes"); await attendre("alpes"); await pg.evaluate("INT.vitesse = 1")
    try:
        await pg.wait_for_function("INT.etat().bascule === 'finie'", timeout=240000)
    except Exception:
        pass
    dist = "(() => { const f = document.querySelector('#scenes iframe.visible'); return f && f.contentWindow.ALPES ? f.contentWindow.ALPES.camera().distance : null; })()"
    d0 = await pg.evaluate(dist)
    await pincer(pg, cdp, 0.6); await pg.wait_for_timeout(700)
    d1 = await pg.evaluate(dist); e1 = await etat(); reste = e1["arret"] == "alpes" and not e1["enCours"]
    await pg.evaluate("INT.journal(true)"); await pincer(pg, cdp, 0.12); await pg.wait_for_timeout(300)
    part = (await etat())["enCours"]
    ok = True
    try:
        await attendre("terre", 300000)
    except Exception:
        ok = False
    j = await pg.evaluate("INT.journal(false)") or []
    saut, nj = continuite(j)
    geste = d0 is not None and d1 is not None and d1 > d0 * 1.3
    res["alpes"] = (geste and reste and part and ok and saut <= SAUT + 1e-9 and nj > 20,
                    f"Alpes→Terre : pince ×0,6 zoome la scène ({d0 or 0:.0f}→{d1 or 0:.0f} km) et reste {reste}, ×0,12 sort {part and ok}, {nj} images, pire saut {100 * (math.exp(saut) - 1):.2f} %")
    await cdp.send("Emulation.setTouchEmulationEnabled", {"enabled": False})
    note("sortir d'une scène en pinçant", all(r[0] for r in res.values()), " ; ".join(r[1] for r in res.values()),
         "Marc 15/12 : « un pincement d'écartement inverse dans une scène ramène à l'arrêt du dessus, par la transition inverse »")

    # P2. entre 5 000 et 500 années-lumière : pas de brouillard orangé ; les étoiles (points) et un disque plus fin
    #     prennent la main, sans couche en fondu (aucune forme qui apparaît ou disparaît en transparence)
    mes, fond = [], []
    for wl in [5000, 3500, 2500, 1700, 1200, 800, 500]:
        lam = await largeur_vers_lam(pg, wl)
        await pg.evaluate(f"INT.placer({lam}); document.getElementById('chaine').style.visibility = 'hidden'"); await pg.wait_for_timeout(1800)
        e = await etat(); a = await capture(pg)
        fr, n, vo = diffus_et_points(a)
        hp = np.abs(await latitudes(pg)) >= 10                # hors du plan galactique (|b| ≥ 10°), vu de la caméra
        mes.append((wl, float(vo[hp].mean()) if hp.any() else 1.0, n, float(fr[hp].mean()) if hp.any() else 1.0))
        fond.append((wl, e.get("aG"), e.get("aE")))
    await pg.evaluate("document.getElementById('chaine').style.visibility = ''")
    brouillard = max(max(m[1], m[3]) for m in mes)
    points_ok = all(m[2] >= 40 for m in mes if m[0] <= 2500)
    sans_fondu = all(g == 1 and s == 1 for _, g, s in fond)
    note("5 000 → 500 a.-l. : pas de brouillard orangé", brouillard <= 0.05 and points_ok,
         " ; ".join(f"{w} a.-l. : voile {100 * v:.1f} %, orangé {100 * o:.1f} %, {n} étoiles" for w, v, n, o in mes)
         + " (hors du plan, |b| ≥ 10° : voile diffus ≤ 5 % du ciel ; ≥ 40 étoiles sous 2 500 a.-l.)",
         "Marc 15/12 : « brouillard orangé entre 5 000 et 500 années-lumière »")
    note("5 000 → 500 a.-l. : aucune couche en fondu", sans_fondu,
         " ; ".join(f"{w} : TNG50 {g}, HYG {s}" for w, g, s in fond) + " (opacité des couches, 1 attendu)",
         "Marc 15/12 : « sans fondu de formes (aucune forme qui apparaît ou disparaît en transparence) »")


async def main(url, seuls_nouveaux=False, seul_p3=False):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        err, req = [], []
        pg.on("pageerror", lambda e: err.append(str(e) + " @ " + " ".join((getattr(e, "stack", "") or "").split("\n")[1:3]).strip()))
        pg.on("request", lambda r: req.append(r.url))
        await pg.goto(url); await pg.wait_for_timeout(5000)
        try:
            await pg.evaluate("HDS.demarrerLibre()")
            await pg.wait_for_function("window.INT && INT.pret", timeout=15000)
        except Exception as e:
            note("la page expose INT (axe à arrêts)", False, str(e)[:50], "S9 : une première version intégrée")
            print(f"\n{sum(RES)}/{len(RES)} contrôles passent"); await b.close(); return 1

        async def etat():
            return await pg.evaluate("INT.etat()")

        async def attendre(cle, delai=420000):
            await pg.wait_for_function(f"INT.etat().arret === '{cle}' && !INT.etat().enCours", timeout=delai)
            await pg.wait_for_timeout(300)

        async def boutons():
            return await pg.evaluate("""[...document.querySelectorAll('#chaine button[data-arret]')]
              .filter(b => b.offsetParent && getComputedStyle(b).visibility !== 'hidden')
              .map(b => { const r = b.getBoundingClientRect(); return [b.dataset.arret, r.width, r.height, r.x + r.width / 2, r.y + r.height / 2]; })""")

        async def toucher(cle):
            bt = {x[0]: x for x in await boutons()}
            if cle not in bt:
                return False
            await pg.mouse.click(bt[cle][3], bt[cle][4]); return True

        def scenes_chargees():
            return sorted({s for s in SCENES for u in req if f"/labo/{s}/" in u})

        if seul_p3:
            await passage3(pg, toucher, attendre, etat)
            note("aucune erreur JS", not err, f"{len(err)} erreur(s) {err[:1]}", "règle : la page ne casse pas"); await b.close()
            print(f"\n{sum(RES)}/{len(RES)} contrôles passent"); return 0 if all(RES) else 1
        if seuls_nouveaux:
            await nouveaux(pg, toucher, attendre, etat); await b.close()
            print(f"\n{sum(RES)}/{len(RES)} contrôles passent"); return 0 if all(RES) else 1

        # 1. chargement à la demande : rien des scènes au départ (univers)
        await pg.wait_for_timeout(1500)
        note("chargement à la demande : rien au départ", not scenes_chargees(), f"scènes demandées : {scenes_chargees() or 'aucune'}",
             "S9 : « pas de chargement d'une scène avant qu'on en approche »")

        # 2. l'axe : la chaîne de cadres emboîtés, chaque cadre un bouton ; Alpes seulement au-dessus de Terre
        bt = await boutons()
        noms0 = [x[0] for x in bt]; tailles = min((min(x[1], x[2]) for x in bt), default=0)
        note("axe : Univers, Voie lactée, Soleil, Terre", noms0 == ARRETS[:4] and tailles >= 40,
             f"{' > '.join(noms0)} ; cible min {tailles:.0f} px", "S9 : « chaque cadre est un arrêt qu'on touche » ; Alpes seulement au-dessus de Terre")

        # 3. la descente complète au rythme réel : échelle continue, aucun saut > 2 % par image
        await pg.evaluate("INT.vitesse = 1; INT.journal(true)")
        await toucher("galaxie"); await attendre("galaxie")
        req_vl = scenes_chargees()
        await toucher("soleil"); await attendre("soleil")
        req_soleil = scenes_chargees()
        await toucher("terre"); await attendre("terre")
        bt_terre = [x[0] for x in await boutons()]
        await toucher("alpes"); await attendre("alpes")
        e_alpes = await etat()
        desc = await pg.evaluate("INT.journal(false)")
        sauts = [abs(math.log(b2["echelle"] / a2["echelle"])) for a2, b2 in zip(desc, desc[1:])]
        pire = max(sauts) if sauts else 9
        tot = math.log(desc[0]["echelle"] / desc[-1]["echelle"]) / math.log(10) if desc else 0
        note("descente Univers → Alpes : échelle continue", desc and pire < SAUT and tot > 20,
             f"{len(desc)} images, {tot:.1f} décades, pire saut {100 * (math.exp(pire) - 1):.2f} %", "S9 : « aucun saut au-delà de 2 % par image »")
        relais = [abs(math.log(f["echelleCarte"] / f["echelle"])) for f in desc if f.get("echelleCarte")]
        note("relais carte ↔ scènes à la même échelle", relais and max(relais) < 0.01,
             f"{len(relais)} images à deux couches, écart max {100 * max(relais or [9]):.2f} %", "S9 : un seul mouvement, sans changement d'échelle au relais")

        # 4. chargement à la demande pendant la descente
        note("chargement à la demande : en approchant", not req_vl and set(req_soleil) <= {"soleil", "planetes"} and req_soleil,
             f"à la Voie lactée : {req_vl or 'aucune'} ; au Soleil : {req_soleil}", "S9 : « chargées à la demande »")
        note("axe : Alpes apparaît au-dessus de Terre", bt_terre == ARRETS, " > ".join(bt_terre), "S9 : « l'arrêt Alpes n'existe qu'au-dessus de Terre »")

        # 5. Alpes au centre à l'arrivée
        d_al = km((e_alpes["sol"]["lat"], e_alpes["sol"]["lon"]), GRENOBLE) if e_alpes.get("sol") else 9e9
        note("Alpes centrées à l'arrivée (depuis Terre)", d_al < 20, f"écart {d_al:.2f} km, largeur {e_alpes['largeur'] / 1e3:.0f} km",
             "S9 : « Alpes au centre à l'arrivée (écart inférieur à 20 km) »")

        # 6. vers Alpes : le globe tourne pendant qu'on plonge (rotation et zoom ensemble)
        ta = [f for f in desc if f.get("versAlpes")]
        if len(ta) > 10:
            l0, l1 = math.log(ta[0]["largeur"]), math.log(ta[-1]["largeur"])
            a0 = ta[0]["ang"] or 1e-9
            mi = [f["ang"] / a0 for f in ta if 0.25 <= (l0 - math.log(f["largeur"])) / (l0 - l1) <= 0.5]
            ok = mi and 0.05 < min(mi) and max(mi) < 0.95 and ta[-1]["ang"] * 6371 < 20
            mes = f"de {a0 * 57.3:.0f}° à {ta[-1]['ang'] * 6371:.1f} km ; à mi-plongée {min(mi or [0]):.2f}–{max(mi or [0]):.2f} de l'écart"
        else:
            ok, mes = False, f"{len(ta)} images vers Alpes"
        note("vers Alpes : rotation pendant la plongée", ok, mes, "S9 : « le globe tourne pour centrer les Alpes pendant qu'on plonge »")

        # 7. vers Soleil : glissement dans le disque jusqu'au Soleil (26 000 al du centre)
        ts = [f for f in desc if f.get("versSoleil")]
        incl = [f["incl"] for f in ts]
        rg = [f["rGal"] for f in ts if f.get("rGal")]
        ok = ts and incl[0] < 65 and max(incl) > 85 and rg and all(25000 < r < 27500 for r in rg) and max(f["decentre"] for f in ts) < 0.02
        note("vers Soleil : glissement dans le disque", ok,
             f"inclinaison {incl[0] if incl else 0:.0f}° → {max(incl or [0]):.0f}°, Soleil à {statistics.median(rg or [0]):.0f} al du centre",
             "S9 : « la caméra glisse dans le disque galactique jusqu'au Soleil (≈ 26 000 al du centre) »")

        # 8. vers Terre : centrage sur l'orbite puis sur la Terre
        tt = [f for f in desc if f.get("versTerre")]
        dT = [f["dTerre"] for f in tt]
        mono = all(b2 <= a2 * 1.0001 + 1 for a2, b2 in zip(dT, dT[1:]))
        note("vers Terre : orbite puis Terre", tt and mono and dT[-1] < 1e3 and dT[0] > 1e11,
             f"centre → Terre : {dT[0] / 1.496e11 if dT else 0:.2f} UA → {dT[-1] if dT else 0:.0f} m, décroissant : {mono}",
             "S9 : « vers Terre : centrage sur l'orbite puis sur la Terre »")

        # 9. remontée Alpes → Univers : échelle continue et chemin symétrique de la descente
        await pg.evaluate("INT.journal(true)")
        await toucher("univers"); await attendre("univers")
        mont = await pg.evaluate("INT.journal(false)")
        sauts = [abs(math.log(b2["echelle"] / a2["echelle"])) for a2, b2 in zip(mont, mont[1:])]
        pire = max(sauts) if sauts else 9
        note("remontée Alpes → Univers : échelle continue", mont and pire < SAUT,
             f"{len(mont)} images, pire saut {100 * (math.exp(pire) - 1):.2f} %", "S9 : « chemins inverses symétriques »")
        # symétrie : sur la portion commune, la position σ du chemin à échelle donnée est la même
        def courbe(j):
            return sorted((math.log(f["largeur"]), f["sigma"]) for f in j if f.get("sigma") is not None)
        cd, cm = courbe(desc), courbe(mont)
        ecarts = []
        if cd and cm:
            import bisect
            xs = [x for x, _ in cm]
            for x, s in cd[:: max(1, len(cd) // 200)]:
                i = bisect.bisect_left(xs, x)
                if 0 < i < len(xs):
                    ecarts.append(abs(cm[i][1] - s))
        note("chemin de retour symétrique", ecarts and max(ecarts) < 0.05,
             f"{len(ecarts)} points comparés, écart max {max(ecarts or [9]):.3f} (unités de chemin)", "S9 : « chemins inverses symétriques »")

        # 10. chaque arrêt atteint depuis chacun (en touchant l'axe ; accéléré ×20 pour la durée du contrôle)
        await pg.evaluate("INT.vitesse = 20")
        rates, faits = [], 0
        cur = "univers"
        for a in ARRETS:
            for c in ARRETS:
                if a == c:
                    continue
                try:
                    if cur != a:
                        if a == "alpes" and not await toucher("alpes"):
                            await toucher("terre"); await attendre("terre")
                        await toucher(a); await attendre(a); cur = a
                    if not await toucher(c):
                        await toucher("terre"); await attendre("terre")
                        await toucher(c)
                    await attendre(c, 240000); cur = c
                    e = await etat()
                    if abs(math.log(e["largeur"] / e["largeurArret"])) < 0.01: faits += 1
                    else: rates.append(f"{a}→{c}")
                except Exception:
                    rates.append(f"{a}→{c}"); cur = (await etat()).get("arret") or cur
        note("chaque arrêt atteint depuis chacun", faits == 20, f"{faits}/20" + (f" ; ratés : {', '.join(rates[:4])}" if rates else ""),
             "S9 : « chaque arrêt atteint depuis chacun »")
        await pg.evaluate("INT.vitesse = 1")

        # 11. Alpes centrées en arrivant de loin (depuis l'univers, deux touchers)
        if (await etat())["arret"] != "univers":
            await toucher("univers"); await pg.evaluate("INT.vitesse = 8"); await attendre("univers")
        await pg.evaluate("INT.vitesse = 8"); await toucher("terre"); await attendre("terre"); await toucher("alpes"); await attendre("alpes")
        e = await etat(); d2 = km((e["sol"]["lat"], e["sol"]["lon"]), GRENOBLE) if e.get("sol") else 9e9
        note("Alpes centrées à l'arrivée (depuis l'univers)", d2 < 20, f"écart {d2:.2f} km", "S9 : « écart inférieur à 20 km »")
        await pg.evaluate("INT.vitesse = 1")

        # 12. frises linéaires (frise mère 13,8 Ga ; gigognes) et barre d'échelle en unités rondes, à chaque arrêt sous la galaxie
        lin, barres = [], []
        for c in ["alpes", "terre", "soleil"]:
            if (await etat())["arret"] != c:
                await pg.evaluate("INT.vitesse = 8"); await toucher(c); await attendre(c); await pg.evaluate("INT.vitesse = 1")
            await pg.wait_for_timeout(600)
            fr = await pg.evaluate("""[...document.querySelectorAll('#frisesInt g.frise')].map(g => ({
                debut: +g.dataset.debut, fin: +g.dataset.fin,
                tics: [...g.querySelectorAll('line.tic')].map(l => [+l.dataset.age, +l.getAttribute('x1')]),
                bornes: [+g.dataset.x0, +g.dataset.x1] }))""")
            ok_c, pire_c = len(fr) >= 2 and abs(fr[0]["debut"] - 13.8e9) < 1e8 and fr[0]["fin"] == 0, 0.0
            for f in fr:
                x0, x1 = f["bornes"]
                for a2, x in f["tics"]:
                    att = x0 + (f["debut"] - a2) / (f["debut"] - f["fin"]) * (x1 - x0)
                    pire_c = max(pire_c, abs(att - x))
                ok_c = ok_c and len(f["tics"]) >= 3
            lin.append((c, len(fr), pire_c, ok_c and pire_c < 0.6))
            bar = await pg.evaluate("""(() => { const b = document.getElementById('barreInt'); if (!b || getComputedStyle(b).display === 'none' || !b.getBoundingClientRect().width) return null;
                const r = b.querySelector('div').getBoundingClientRect(); return [ +b.dataset.m, r.width, INT.etat().echelle, b.textContent ]; })()""")
            if bar:
                m, w, ech, txt = bar
                # l'unité ronde se lit dans l'unité affichée (km, UA, a.-l.) : « 2 UA », « 5 000 km »
                import re
                mt = re.match(r"\s*([\d\s\u202f\u00a0]+(?:,\d+)?)\s*(milliards?|millions?)?\s*(m|km|UA|a\.-l\.)\s*$", txt)
                x = float(re.sub(r"[\s\u202f\u00a0]", "", mt.group(1)).replace(",", ".")) if mt else 0
                mant = x / 10 ** math.floor(math.log10(x) + 1e-9) if x > 0 else 0
                barres.append((c, txt.strip(), abs(w * ech / m - 1), bool(mt) and any(abs(mant - k) < 1e-6 for k in (1, 2, 5))))
            else:
                barres.append((c, "absente", 9, False))
        note("frises linéaires (mère et gigognes)", all(x[3] for x in lin),
             " ; ".join(f"{c} {n} frises, écart {p:.2f} px" for c, n, p, _ in lin), "S9 : « frise mère linéaire et frises gigognes »")
        note("barre d'échelle en unités rondes, juste", all(x[2] < 0.03 and x[3] for x in barres),
             " ; ".join(f"{c} {t} ({100 * e:.1f} %)" for c, t, e, _ in barres), "S9 : « barre d'échelle en unités rondes »")

        # 13. le compteur sort : aucun compteur visible, ni dans la page ni dans les scènes chargées
        vis = await pg.evaluate("""(() => { let n = 0; const docs = [document, ...[...document.querySelectorAll('iframe')].map(f => { try { return f.contentDocument } catch (e) { return null } }).filter(Boolean)];
            for (const d of docs) for (const e of d.querySelectorAll('.compteur-temps')) { const r = e.getBoundingClientRect(); if (r.width > 0 && d.defaultView.getComputedStyle(e).display !== 'none') n++; } return n; })()""")
        note("le compteur sort", vis == 0, f"{vis} compteur(s) visible(s)", "S9 : « le compteur sort »")

        # 14. fluidité mesurée pendant une plongée (Terre → Alpes, au rythme réel)
        await pg.evaluate("INT.vitesse = 8"); await toucher("terre"); await attendre("terre"); await pg.evaluate("INT.vitesse = 1")
        await pg.evaluate("INT.journal(true)"); await toucher("alpes"); await attendre("alpes")
        j = await pg.evaluate("INT.journal(false)")
        dts = sorted(b2["t"] - a2["t"] for a2, b2 in zip(j, j[1:]))
        med = dts[len(dts) // 2] if dts else 999; p95 = dts[int(len(dts) * 0.95)] if dts else 999
        note("fluidité pendant la plongée", med <= 34 and p95 <= 60,
             f"{len(dts)} images, médiane {med:.1f} ms, 95e centile {p95:.1f} ms", "S9 : « fluidité mesurée » (machine sans carte graphique)")

        # 15–19. passage 2 : saturation, relais TNG50, bascule des Alpes, gestes, fluidité de la carte
        await nouveaux(pg, toucher, attendre, etat, desc)

        # 21–23. passage 3 : sortir d'une scène en pinçant ; plus de brouillard entre 5 000 et 500 a.-l.
        await passage3(pg, toucher, attendre, etat)

        # 20. aucune erreur JS (page et scènes)
        note("aucune erreur JS", not err, f"{len(err)} erreur(s) {err[:1]}", "règle : la page ne casse pas")
        await b.close()
    print(f"\n{sum(RES)}/{len(RES)} contrôles passent")
    return 0 if all(RES) else 1


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sys.exit(asyncio.run(main(args[0] if args else "http://localhost:8790/labo/integration/index.html", "--nouveaux" in sys.argv, "--p3" in sys.argv)))
