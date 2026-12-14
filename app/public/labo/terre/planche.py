"""Planche du chantier S3b (14/12, terre-9) : la page servie sur un téléphone (390 × 844) —
1,6 Ga (Nuna), 1,4 Ga, 1,2 Ga, 1 Ga (bords de croûte fractals, C34), 650 Ma en vue rapprochée
(terres libres de glace du Marinoen, C19), 600 Ma (hautes terres plafonnées, C33), 540 Ma,
aujourd'hui.
Usage : python3 planche.py <sortie.png>"""
import asyncio, sys, io, pathlib
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from controles import port_libre, servir, URL_PAGE


async def main(sortie):
    from playwright.async_api import async_playwright
    port = port_libre(); srv = servir(port)
    police = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 26)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome",
                                    args=["--no-sandbox", "--ignore-gpu-blocklist"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True)
        pg = await ctx.new_page()
        pg.on("pageerror", lambda e: print("pageerror", e))
        pg.on("console", lambda m: print("console", m.text) if m.type == "error" else None)
        await pg.goto(f"http://127.0.0.1:{port}{URL_PAGE}")
        await pg.wait_for_function("window.terre && window.terre.pret === true", timeout=120000)

        async def zoom(lieu):
            await pg.evaluate("o => terre.regler(o)", {"lat": lieu[0], "lon": lieu[1]})
            bb = await pg.locator("#globe").bounding_box(); g = await pg.evaluate("terre.disque()")
            await pg.mouse.move(bb["x"] + g["cx"], bb["y"] + g["cy"])
            for _ in range(8): await pg.mouse.wheel(0, -500); await pg.wait_for_timeout(60)
            await pg.wait_for_timeout(400); await pg.evaluate("terre.regler({})")

        async def dezoom():
            for _ in range(10): await pg.mouse.wheel(0, 600); await pg.wait_for_timeout(40)
            await pg.evaluate("terre.regler({auto: true})")

        vues = []
        async def prise(titre):
            await pg.wait_for_timeout(500)
            im = Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")
            d = ImageDraw.Draw(im); d.rectangle([0, im.height - 44, im.width, im.height], fill=(4, 5, 10))
            d.text((16, im.height - 38), titre, fill=(230, 228, 220), font=police); vues.append(im)

        for t, titre in ((1600, "1,6 Ga, Nuna"), (1400, "1,4 Ga, Nuna se défait"), (1200, "1,2 Ga"),
                         (1000, "1 Ga, Grenville, Rodinia")):
            await pg.evaluate("t => terre.regler({t, auto: true})", float(t)); await prise(titre)
        r = await pg.evaluate("o => terre.vueRapprochee(o)", {"t": 650.0, "kmParPx": 2.0, "rang": 2})
        await prise(f"650 Ma, terre hors des glaces, 2 km/point ({r['lat']:.0f}°)")
        await pg.evaluate("terre.vueRapprochee(null)")
        for t, titre in ((600, "600 Ma, raccord des modèles"), (540, "540 Ma"), (0, "aujourd'hui")):
            await pg.evaluate("t => terre.regler({t, auto: true})", float(t)); await prise(titre)
        await b.close()
    srv.shutdown()
    W, H = vues[0].size
    pl = Image.new("RGB", (W * len(vues) + 20 * (len(vues) - 1), H), (4, 5, 10))
    for k, im in enumerate(vues): pl.paste(im, (k * (W + 20), 0))
    pl = pl.resize((pl.width // 2, pl.height // 2), Image.LANCZOS)
    pl.save(sortie, optimize=True); print("planche :", sortie, pl.size)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "planche.png"))
