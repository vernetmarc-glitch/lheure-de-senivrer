#!/usr/bin/env python3
"""Planche du chantier S2 : la page servie, capturée à plusieurs instants (390 × 844).

    python3 app/public/labo/planetes/planche.py chantiers/planches/planetes-1.png
"""
import functools
import http.server
import io
import os
import re
import socket
import sys
import threading

from PIL import Image, ImageDraw, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
AGE_SS = 4.5673e9


def main():
    sortie = sys.argv[1]
    from playwright.sync_api import sync_playwright

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    port = next(p for p in range(8870, 8890) if socket.socket().connect_ex(("127.0.0.1", p)) != 0)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Q, directory=os.path.dirname(os.path.dirname(ICI))))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    vues = []
    with sync_playwright() as p:
        nav = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True,
                                args=["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader",
                                      "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = nav.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        pg.route(re.compile(r"https://fonts\.(googleapis|gstatic)\.com/.*"),
                 lambda r: r.fulfill(status=200, body="", content_type="text/css"))
        erreurs = []
        pg.on("pageerror", lambda e: erreurs.append(str(e)))
        pg.on("console", lambda m: m.type == "error" and erreurs.append(m.text))
        pg.goto(f"http://127.0.0.1:{port}/labo/planetes/index.html")
        pg.wait_for_function("window.__planetes && window.__planetes.pret === true", timeout=180000)
        cal = pg.evaluate("window.__planetes.calendrier()")
        tc, H = cal["contact"], 1 / 8766
        instants = sys.argv[2:] and [float(x) for x in sys.argv[2:]] or [
            1.0e6, 3.0e6, 6.0e6, 1.5e7, 3.5e7, tc - 4e5, tc - 0.5 * H, tc + 1.333 * H, tc + 2.333 * H, tc + 6 * H,
            tc + 3e4, tc + 3e7, AGE_SS - 2.46e9, AGE_SS - 1.4e9, AGE_SS]
        for t in instants:
            pg.evaluate(f"window.__planetes.regle({t})")
            pg.wait_for_timeout(600)
            vues.append(Image.open(io.BytesIO(pg.screenshot())).convert("RGB"))
        nav.close()
        if erreurs:
            print("erreurs JavaScript :", erreurs[:5])
    srv.shutdown()
    w, h = vues[0].size
    col = 5
    lignes = (len(vues) + col - 1) // col
    planche = Image.new("RGB", (col * w + (col + 1) * 8, lignes * h + (lignes + 1) * 8 + 40), (12, 14, 21))
    d = ImageDraw.Draw(planche)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    except OSError:
        f = ImageFont.load_default()
    d.text((12, 8), "S2 — Planètes, grand ménage, Théia, Lune (labo/planetes) : la page servie, 390 × 844", fill=(230, 232, 240), font=f)
    for i, v in enumerate(vues):
        planche.paste(v, (8 + (i % col) * (w + 8), 48 + (i // col) * (h + 8)))
    os.makedirs(os.path.dirname(os.path.abspath(sortie)), exist_ok=True)
    planche.save(sortie, optimize=True)
    print(sortie, planche.size)


if __name__ == "__main__":
    main()
