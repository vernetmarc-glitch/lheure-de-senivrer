"""Planche du chantier S3b (08/12, terre-8) : la page servie sur un téléphone (390 × 844) —
1,6 Ga (Nuna, au jour), 1 Ga (Grenville, Rodinia), 750 Ma, 600 Ma (raccord Cao → PALEOMAP),
540 Ma, 250 Ma (Pangée), 445 Ma en vue rapprochée (mers peu profondes), aujourd'hui.
Usage : python3 planche.py <sortie.png>"""
import asyncio, sys, io, pathlib
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from controles import port_libre, servir, URL_PAGE, lieu_peu_profond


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

        for t, titre in ((1600, "1,6 Ga, Nuna"), (1000, "1 Ga, Grenville, Rodinia"), (750, "750 Ma, Rodinia se fend"),
                         (600, "600 Ma, raccord des modèles"), (540, "540 Ma"), (250, "250 Ma, Pangée")):
            await pg.evaluate("t => terre.regler({t, auto: true})", float(t)); await prise(titre)
        lieu = await lieu_peu_profond(pg, 445.0); await pg.evaluate("terre.regler({t: 445})"); await zoom(lieu)
        await prise(f"445 Ma, mer peu profonde, {6371 / (await pg.evaluate('terre.disque().r')):.1f} km/point")
        await dezoom()
        await pg.evaluate("terre.regler({t: 0, auto: true})"); await prise("aujourd'hui")
        await b.close()
    srv.shutdown()
    W, H = vues[0].size
    pl = Image.new("RGB", (W * len(vues) + 20 * (len(vues) - 1), H), (4, 5, 10))
    for k, im in enumerate(vues): pl.paste(im, (k * (W + 20), 0))
    pl = pl.resize((pl.width // 2, pl.height // 2), Image.LANCZOS)
    pl.save(sortie, optimize=True); print("planche :", sortie, pl.size)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "planche.png"))
