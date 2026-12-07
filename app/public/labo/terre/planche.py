"""Planche du chantier S3b (revue d'usage du 07/12) : la page servie sur un téléphone (390 × 844) —
540 Ma (vue d'ouverture, plus d'éventail polaire), 445 Ma, aujourd'hui, côte de Bretagne à ≈ 1 km
par point (zoom au doigt), 300 Ma, 300 Ma à ≈ 1 km par point (coutures irrégulières), 66 Ma, fonds
marins à ≈ 1 km par point (plus de carreaux).
Usage : python3 planche.py <sortie.png>"""
import asyncio, sys, io, pathlib
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from controles import port_libre, servir, URL_PAGE, lieu_mer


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

        await pg.evaluate("terre.regler({t: 540, auto: true})"); await prise("540 Ma, vue d'ouverture")
        await pg.evaluate("terre.regler({t: 445, auto: true})"); await prise("445 Ma, Gondwana")
        await pg.evaluate("terre.regler({t: 0, auto: true})"); await prise("aujourd'hui")
        await zoom((48.3, -4.4)); await prise(f"aujourd'hui, Bretagne, {6371 / (await pg.evaluate('terre.disque().r')):.1f} km/point")
        await dezoom()
        await pg.evaluate("terre.regler({t: 300, auto: true})"); await prise("300 Ma, Pangée")
        await pg.evaluate("terre.vueRapprochee({t: 300, kmParPx: 1, rang: 2})"); await prise("300 Ma, 1 km/point")
        await pg.evaluate("terre.vueRapprochee(null)")
        lieu = await lieu_mer(pg, 66.0); await pg.evaluate("terre.regler({t: 66})"); await zoom(lieu); await prise("66 Ma, fonds marins, 1 km/point")
        await b.close()
    srv.shutdown()
    W, H = vues[0].size
    pl = Image.new("RGB", (W * len(vues) + 20 * (len(vues) - 1), H), (4, 5, 10))
    for k, im in enumerate(vues): pl.paste(im, (k * (W + 20), 0))
    pl = pl.resize((pl.width // 2, pl.height // 2), Image.LANCZOS)
    pl.save(sortie, optimize=True); print("planche :", sortie, pl.size)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "planche.png"))
