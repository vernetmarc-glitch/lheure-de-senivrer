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


async def main(url):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        err, req = [], []
        pg.on("pageerror", lambda e: err.append(str(e)))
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

        # 15. aucune erreur JS (page et scènes)
        note("aucune erreur JS", not err, f"{len(err)} erreur(s) {err[:1]}", "règle : la page ne casse pas")
        await b.close()
    print(f"\n{sum(RES)}/{len(RES)} contrôles passent")
    return 0 if all(RES) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8790/labo/integration/index.html")))
