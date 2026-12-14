"""Revue d'usage sur téléphone (390 × 844) : captures de la page servie, pour être regardées.
Ouverture, 1,6 Ga, 1,4 Ga, 1 Ga, 750, 600, 540, 250 Ma, aujourd'hui, vue rapprochée et glisser, lecture.
Usage : python3 prepa/revue.py <dossier de sortie>"""
import asyncio, sys, io, pathlib
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from controles import port_libre, servir, URL_PAGE


async def main(out):
    from playwright.async_api import async_playwright
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    port = port_libre(); srv = servir(port)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--ignore-gpu-blocklist"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1, has_touch=True)
        pg = await ctx.new_page()
        pg.on("pageerror", lambda e: print("pageerror", e))
        pg.on("console", lambda m: print("console", m.text) if m.type == "error" else None)
        await pg.goto(f"http://127.0.0.1:{port}{URL_PAGE.replace('?test=1', '')}")
        await pg.wait_for_function("window.terre && window.terre.pret === true", timeout=180000)
        await pg.wait_for_timeout(1500)

        async def prise(nom):
            await pg.wait_for_timeout(600)
            Image.open(io.BytesIO(await pg.screenshot())).convert("RGB").save(out / f"{nom}.png"); print(nom, flush=True)

        await prise("00-ouverture")
        for t in (1600, 1400, 1200, 1000, 900, 750, 600, 540, 450, 250, 0):
            await pg.evaluate("t => terre.regler({t, auto: true})", float(t)); await prise(f"t{t:04d}")
        # vue rapprochée à 1 Ga au centre de la vue, puis glisser du doigt
        await pg.evaluate("terre.regler({t: 1000, auto: true})")
        bb = await pg.locator("#globe").bounding_box(); g = await pg.evaluate("terre.disque()")
        cx, cy = bb["x"] + g["cx"], bb["y"] + g["cy"]
        await pg.mouse.move(cx, cy)
        for _ in range(5): await pg.mouse.wheel(0, -500); await pg.wait_for_timeout(80)
        await prise("z1000-rapproche")
        await pg.mouse.move(cx, cy); await pg.mouse.down(); await pg.mouse.move(cx - 120, cy + 40, steps=8); await pg.mouse.up()
        await prise("z1000-glisse")
        for _ in range(8): await pg.mouse.wheel(0, 600); await pg.wait_for_timeout(40)
        await pg.evaluate("terre.regler({t: 1650, auto: true})")
        # lecture
        await pg.locator("#lecture").click() if await pg.locator("#lecture").count() else None
        for k in range(4):
            await pg.wait_for_timeout(2500); await prise(f"lecture-{k}")
        await b.close()
    srv.shutdown()


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
