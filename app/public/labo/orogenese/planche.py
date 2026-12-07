"""Planche du chantier S7b : chantiers/planches/orogenese-<n>.png.

La page servie (390 × 844) : les Alpes entières à 35 Ma (l'océan se ferme) et à 15 Ma, le cadre qui se
resserre (5 Ma) et la vue d'aujourd'hui sur Grenoble (relief réel de S7) ; puis la coupe Grenoble–Turin.
Usage : python3 app/public/labo/orogenese/planche.py chantiers/planches/orogenese-4.png
"""
import io, sys
from PIL import Image, ImageDraw, ImageFont
import controles as C

INSTANTS = [-60, -35, -15, -5, -2.7, 0]
COUPES = [-35, -15, 0]


def police(t):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", t)
    except OSError:
        return ImageFont.load_default()


def main(sortie):
    from playwright.sync_api import sync_playwright
    srv, base = C.servir()
    vues, coupes = [], []
    with sync_playwright() as pw:
        nav = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = nav.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg.goto(base + "?essai")
        pg.wait_for_function("window.OROGENESE && window.OROGENESE.pret", timeout=120000)
        try:
            pg.wait_for_function("window.OROGENESE.raccord().charge", timeout=60000)
        except Exception:
            pass
        for t in INSTANTS:
            pg.evaluate(f"window.OROGENESE.aller({t})")
            pg.wait_for_timeout(700)
            vues.append(Image.open(io.BytesIO(pg.screenshot())).convert("RGB").resize((390, 844), Image.LANCZOS))
        if not pg.evaluate("window.OROGENESE.coupeInfo().visible"):
            pg.click("#bcoupe")
        try:
            pg.wait_for_function("window.OROGENESE.raccord().charge", timeout=60000)
        except Exception:
            pass
        for t in COUPES:
            pg.evaluate(f"window.OROGENESE.aller({t})")
            pg.wait_for_timeout(400)
            im = Image.open(io.BytesIO(pg.locator("#panneau").screenshot())).convert("RGB")
            coupes.append(im.resize((780, int(780 * im.height / im.width)), Image.LANCZOS))
        nav.close()
    srv.shutdown()
    hc = max(c.height for c in coupes)
    W, H = max(len(INSTANTS) * 400, len(COUPES) * 800) + 20, 30 + 844 + 40 + hc + 40
    P = Image.new("RGB", (W, H), (4, 5, 10))
    d = ImageDraw.Draw(P)
    d.text((14, 6), "S7b — orogenèse géodynamique : page servie (390 × 844) et coupe Grenoble–Turin", fill=(230, 230, 220), font=police(18))
    for k, (v, t) in enumerate(zip(vues, INSTANTS)):
        P.paste(v, (10 + 400 * k, 30))
    for k, (c, t) in enumerate(zip(coupes, COUPES)):
        x = 10 + 800 * k
        d.text((x, 30 + 844 + 12), f"coupe Grenoble–Turin à {-t} Ma" if t else "coupe Grenoble–Turin aujourd'hui", fill=(200, 200, 190), font=police(16))
        P.paste(c, (x, 30 + 844 + 36))
    P.save(sortie)
    print("planche :", sortie, P.size)


if __name__ == "__main__":
    main(sys.argv[1])
