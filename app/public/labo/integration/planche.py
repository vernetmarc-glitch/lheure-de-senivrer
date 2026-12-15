"""Planche du chantier S9 : la descente de l'univers aux Alpes, mesurée sur la page servie.
Usage : python3 app/public/labo/integration/planche.py URL SORTIE.png"""
import asyncio, io, sys
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw, ImageFont

ETAPES = [(0, "Univers", 4000, None), (1, "Voie lactée (carte, TNG50)", 9000, None), (1.004, "relais : même galaxie en 3D", 3000, None),
          (1.1, "glissement dans le disque", 2500, None), (1.1823, "5 000 a.-l. : le disque fin prend la main", 2500, None),
          (1.2154, "2 500 a.-l. : étoiles, bande fine", 2500, None), (1.2506, "1 200 a.-l. : plus de brouillard", 2500, None),
          (1.2925, "500 a.-l. : étoiles HYG", 2500, None), (2, "Soleil : scène « naissance »", 14000, None), (3, "Terre : scène", 16000, None),
          (4, "Alpes : relais à la verticale", 1500, "nadir"), (4, "Alpes : après la bascule", 1500, "finie")]


async def main(url, sortie):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 390, "height": 844})
        await pg.goto(url); await pg.wait_for_timeout(5000)
        await pg.evaluate("HDS.demarrerLibre()"); await pg.wait_for_function("window.INT && INT.pret")
        ims = []
        for lam, nom, att, bascule in ETAPES:
            if bascule != "finie":
                await pg.evaluate(f"INT.placer({lam})")
            if bascule == "nadir":
                await pg.wait_for_function("document.querySelector('#scenes iframe.visible') && INT.etat().bascule === 'nadir'", timeout=120000)
            if bascule == "finie":
                await pg.wait_for_function("INT.etat().bascule === 'finie'", timeout=180000)
            await pg.wait_for_timeout(att)
            e = await pg.evaluate("INT.etat()")
            im = Image.open(io.BytesIO(await pg.screenshot())).convert("RGB").resize((234, 506), Image.LANCZOS)
            ims.append((im, nom, e["largeur"]))
        await b.close()
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15); g = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    except OSError:
        f = g = ImageFont.load_default()
    W = Image.new("RGB", (len(ims) * 240 + 6, 600), (7, 10, 20)); d = ImageDraw.Draw(W)
    d.text((10, 10), "S9 — intégration, passage 3 : de 5 000 à 500 a.-l., TNG50 passe la main aux étoiles (HYG et disque fin), sans brouillard ni fondu ; on sort des scènes en pinçant", fill=(232, 230, 223), font=g)
    def larg(m):
        if m >= 9.46e14: return f"{m / 9.4607e15:.3g} a.-l." if m < 9.46e24 else f"{m / 9.4607e24:.3g} milliards a.-l."
        if m >= 7e10: return f"{m / 1.496e11:.3g} UA"
        return f"{m / 1e3:,.0f} km".replace(",", " ")
    for i, (im, nom, m) in enumerate(ims):
        x = 6 + i * 240; W.paste(im, (x, 46)); d.text((x, 556), nom, fill=(255, 154, 98), font=f); d.text((x, 576), "largeur " + larg(m), fill=(154, 160, 180), font=f)
    W.save(sortie); print("planche :", sortie)

asyncio.run(main(sys.argv[1], sys.argv[2]))
