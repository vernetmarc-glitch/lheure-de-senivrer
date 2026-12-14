"""Planche du chantier S7b : chantiers/planches/orogenese-<n>.png — la revue d'usage sur téléphone (390 × 844).

Ouverture telle que servie, trois images du film en lecture, puis −45, −20 (et −20 zoomé à ≈ 205 km sur Grenoble),
−12, −6, −5 (ria pliocène du Rhône), −4,5, −2 Ma et aujourd'hui ; en dernière rangée, les cadres resserrés de 205 km
sur Grenoble (−12, −5, −4, −2, −1 Ma) à pleine définition.
Usage : python3 app/public/labo/orogenese/planche.py chantiers/planches/orogenese-6.png
"""
import io, sys
from PIL import Image, ImageDraw, ImageFont
import controles as C

INSTANTS = [-45, -20, -12, -6, -5, -4.5, -2, 0]
ZOOMS = [-12, -5, -4, -2, -1]
O = "window.OROGENESE"


def police(t):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", t)
    except OSError:
        return ImageFont.load_default()


def zoom_grenoble(pg, t):
    pg.evaluate(f"{O}.aller({t})")
    pg.evaluate("document.getElementById('cadre').dispatchEvent(new MouseEvent('dblclick', {bubbles: true}))")
    for _ in range(60):
        v = pg.evaluate(O + ".vue()")
        if v["largeur_km"] <= 212:
            break
        rc = pg.evaluate("(() => { const r = document.getElementById('carte').getBoundingClientRect(); return [r.left, r.top, r.width]; })()")
        s0 = rc[2] / v["largeur_km"]
        pg.mouse.move(rc[0] + (0 - (v["centre_km"][0] - v["largeur_km"] / 2)) * s0,
                      rc[1] + ((v["centre_km"][1] + v["hauteur_km"] / 2) - 0) * s0)
        pg.mouse.wheel(0, -40 if v["largeur_km"] < 240 else -200)
        pg.wait_for_timeout(60)
    pg.wait_for_timeout(500)


def main(sortie):
    from playwright.sync_api import sync_playwright
    srv, base = C.servir()
    vues, zooms = [], []
    with sync_playwright() as pw:
        nav = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = nav.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg.goto(base)
        pg.wait_for_function(f"{O} && {O}.pret", timeout=120000)
        pg.wait_for_timeout(300)
        vues.append(("ouverture", pg.screenshot()))
        for _ in range(3):
            pg.wait_for_timeout(9000)
            vues.append((f"en lecture, {-pg.evaluate(O + '.temps()'):.1f} Ma", pg.screenshot()))
        pg.evaluate(O + ".pause()")
        try:
            pg.wait_for_function(f"{O}.raccord().charge && {O}.raccord().fin", timeout=60000)
        except Exception:
            pass
        if pg.evaluate(O + ".coupeInfo().visible"):
            pg.click("#bcoupe")
        for t in INSTANTS:
            pg.evaluate(f"{O}.aller({t})")
            pg.wait_for_timeout(700)
            vues.append((f"{-t:g} Ma" if t else "aujourd'hui", pg.screenshot()))
            if t == -20:
                zoom_grenoble(pg, t)
                vues.append(("20 Ma, zoomé sur Grenoble", pg.screenshot()))
                pg.evaluate("document.getElementById('cadre').dispatchEvent(new MouseEvent('dblclick', {bubbles: true}))")
        for t in ZOOMS:
            zoom_grenoble(pg, t)
            zooms.append((f"{-t:g} Ma, 205 km sur Grenoble" if t else "aujourd'hui (relief réel de S7)", pg.locator("#carte").screenshot()))
        pg.evaluate("document.getElementById('cadre').dispatchEvent(new MouseEvent('dblclick', {bubbles: true}))")
        nav.close()
    srv.shutdown()
    ims = [(n, Image.open(io.BytesIO(b)).convert("RGB").resize((390, 844), Image.LANCZOS)) for n, b in vues]
    zs = [(n, Image.open(io.BytesIO(b)).convert("RGB")) for n, b in zooms]
    zs = [(n, i.resize((760, int(760 * i.height / i.width)), Image.LANCZOS)) for n, i in zs]
    cols = 6
    rows = (len(ims) + cols - 1) // cols
    hz = zs[0][1].height if zs else 0
    W = max(cols * 400, len(zs) * 770) + 20
    H = 40 + rows * 880 + (hz + 40 if zs else 0)
    P = Image.new("RGB", (W, H), (4, 5, 10))
    d = ImageDraw.Draw(P)
    d.text((14, 8), "S7b — orogenèse géodynamique : revue d'usage de la page servie (390 × 844)", fill=(230, 230, 220), font=police(20))
    for k, (n, im) in enumerate(ims):
        x, y = 10 + 400 * (k % cols), 40 + 880 * (k // cols)
        d.text((x, y), n, fill=(220, 220, 210), font=police(15))
        P.paste(im, (x, y + 22))
    y0 = 40 + rows * 880
    for k, (n, im) in enumerate(zs):
        x = 10 + 770 * k
        d.text((x, y0), n, fill=(220, 220, 210), font=police(15))
        P.paste(im, (x, y0 + 22))
    P.save(sortie)
    print("planche :", sortie, P.size)


if __name__ == "__main__":
    main(sys.argv[1])
