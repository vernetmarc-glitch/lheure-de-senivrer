"""Longitude de référence de chaque époque (30/11/2026).

Le paléomagnétisme donne la latitude des continents et leur orientation, pas leur longitude :
celle des reconstructions (PALEOMAP, Merdith, Cao) est une convention. Le globe de la page est
éclairé par un Soleil fixe (solstice de juin, 10° O à midi) : avec la convention PALEOMAP, de
420 à 540 Ma, le barycentre des terres passe aux antipodes (≈ 170° E) et les continents de
l'Ordovicien restent dans la nuit.

Ce script mesure, sur la page servie sans décalage (?brut), le barycentre des terres émergées
(pondéré par l'aire) tous les 2,5 Ma, déroule son angle, le lisse (gaussienne de 40 Ma : la
rotation d'ensemble ne dépasse pas ≈ 1,4°/Ma) et écrit donnees/longitude-reference.json :
δ(t) = λ(0) − λ(t), rotation autour de l'axe des pôles appliquée aux terres de l'époque t, de
sorte que leur barycentre fasse face au Soleil comme celui d'aujourd'hui ; δ(0) = 0.

Usage : python3 prepa/longitude.py
"""
import asyncio, json, pathlib, sys
import numpy as np
from scipy import ndimage

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent))
import controles as C          # noqa: E402

PAS, SIGMA = 2.5, 40.0


async def main():
    from playwright.async_api import async_playwright
    port = C.port_libre(); srv = C.servir(port)
    async with async_playwright() as p:
        nav = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--ignore-gpu-blocklist"])
        pg = await nav.new_page(viewport={"width": 390, "height": 844})
        await pg.goto(f"http://127.0.0.1:{port}{C.URL_PAGE}&brut=1")
        await pg.wait_for_function("window.terre && window.terre.pret === true", timeout=120000)
        T = float((await pg.evaluate("terre.plage()"))[0])
        serie = []
        for t in np.arange(0, T + 1e-9, PAS):
            e = await C.etat(pg, float(t)); h, w = e.shape
            la = np.radians(90 - (np.arange(h) + .5) * 180 / h); lo = np.radians(-180 + (np.arange(w) + .5) * 360 / w)
            m = (e > 0) * np.cos(la)[:, None]
            x = float((m * np.cos(la)[:, None] * np.cos(lo)[None]).sum()); y = float((m * np.cos(la)[:, None] * np.sin(lo)[None]).sum())
            serie.append((float(t), x, y))
        await nav.close()
    srv.shutdown()
    s = np.array(serie)
    a = np.degrees(np.unwrap(np.arctan2(s[:, 2], s[:, 1])))
    b = ndimage.gaussian_filter1d(a, SIGMA / PAS, mode="nearest")
    d = b[0] - b
    sortie = ICI.parent / "donnees" / "longitude-reference.json"
    sortie.write_text(json.dumps({"pas": PAS, "sigma_Ma": SIGMA, "jusqua": T,
                                  "source": "barycentre des terres émergées de la page (?brut), lissé ; prepa/longitude.py",
                                  "d": [round(float(v), 3) for v in d]}))
    r = np.abs(np.diff(b)) / PAS
    print(f"{sortie} : {len(d)} valeurs, δ de {d.min():.1f}° à {d.max():.1f}°, rotation max {r.max():.2f}°/Ma (vers {s[r.argmax(), 0]:g} Ma)")


if __name__ == "__main__":
    asyncio.run(main())
