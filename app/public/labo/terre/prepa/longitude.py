"""Longitude de référence de chaque époque (30/11/2026 ; refaite le 08/12/2026).

Le paléomagnétisme donne la latitude des continents et leur orientation, pas leur longitude :
celle des reconstructions (PALEOMAP, Cao) est une convention. Le globe de la page est éclairé
par un Soleil fixe (solstice de juin, 10° O à midi).

Première forme (30/11) : le barycentre des terres tourné face au Soleil. Revue d'usage du 08/12
(contrôle C32) : quand les terres sont loin de l'équateur (Gondwana vers le pôle Sud, Nuna à
1,6 Ga), le barycentre face au Soleil ne met pas les terres au jour : à 1,6 Ga le globe montrait
un océan vide.

Forme du 08/12 : à chaque instant (pas de 2,5 Ma), sur la page servie sans décalage (?brut), on
mesure pour chaque longitude du Soleil relative aux terres (pas de 2,5°) la plus grande part des
terres émergées qu'une vue à moins de 60° du point subsolaire montre de jour (μ > 0,12) ; puis
on choisit le chemin de longitudes qui maximise cette part sur toute la durée, la rotation
d'ensemble ne dépassant pas 1°/Ma (programmation dynamique, pénalité légère par pas), et
partant de 0 aujourd'hui (la Terre actuelle est à sa vraie longitude). Lissage gaussien de 10 Ma.
Écrit donnees/longitude-reference.json : δ(t), rotation autour de l'axe des pôles appliquée aux
terres de l'époque t ; δ(0) = 0.

Usage : python3 prepa/longitude.py [--reprendre]   (--reprendre : reprend les mesures enregistrées)
"""
import asyncio, json, pathlib, sys
import numpy as np
from scipy import ndimage

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent))
import controles as C          # noqa: E402

# (08/12, suite) pénalité 0,05 par pas de 2,5° et lissage de 40 Ma : la rotation d'ensemble ne sert
# que là où elle met des terres au jour et reste lente (≤ 0,15°/Ma presque partout) ; à 0,8°/Ma, les
# fines coutures et les côtes glissaient d'un point par demi-Ma et C4 comptait des fantômes
PAS, SIGMA, DL, PENALITE = 2.5, 40.0, 2.5, 0.05
LON_SOLEIL, OBLIQUITE = -10.0, 23.44


def u(a, b):
    a, b = np.radians(a), np.radians(b)
    return np.stack([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)], -1)


SOL = u(OBLIQUITE, 0.0)
CAMS = np.array([u(cl, cg) for cl in np.arange(-60, 85, 8.0) for cg in np.arange(-60, 61, 8.0)])
CAMS = CAMS[CAMS @ SOL >= 0.5]
LS = np.arange(0, 360, DL)
LS5 = np.arange(0, 360, 5.0)


def parts(e, pas=6):
    """Pour chaque longitude du Soleil LS (repère brut), meilleure part des terres vues de jour
    (mesurée tous les 5°, interpolée aux 2,5° de LS)."""
    h, w = e.shape
    la = 90 - (np.arange(0, h, pas) + .5) * 180 / h; lo = -180 + (np.arange(0, w, pas) + .5) * 360 / w
    LA, LO = np.meshgrid(la, lo, indexing="ij")
    m = e[::pas, ::pas] > 0
    if not m.any(): return np.zeros(len(LS))
    W = np.cos(np.radians(LA[m])); W = W / W.sum()
    out = np.zeros(len(LS5))
    for k, ls in enumerate(LS5):
        P = u(LA[m], LO[m] - ls)                      # terres vues depuis un Soleil à la longitude 0
        jour = (P @ SOL > 0.12)
        vis = (P @ CAMS.T > 0.05)
        out[k] = float((W[:, None] * (jour[:, None] & vis)).sum(0).max())
    return np.interp(LS, LS5, out, period=360)


def chemin(F, k0):
    """Programmation dynamique : un pas de longitude au plus par instant (DL / PAS = 1°/Ma)."""
    T, K = F.shape
    V = np.full((T, K), -1e9); arr = np.zeros((T, K), np.int64)
    V[0, k0] = F[0, k0]
    for t in range(1, T):
        for d in (-1, 0, 1):
            cand = np.roll(V[t - 1], d) - PENALITE * abs(d)
            mieux = cand > V[t]
            V[t] = np.where(mieux, cand, V[t]); arr[t] = np.where(mieux, (np.arange(K) - d) % K, arr[t])
        V[t] += F[t]
    k = int(np.argmax(V[-1])); res = [k]
    for t in range(T - 1, 0, -1):
        k = int(arr[t, k]); res.append(k)
    return np.array(res[::-1])


async def main():
    fF = ICI / "intermediaires" / "longitude-F.npy"
    if "--reprendre" in sys.argv and fF.exists():          # chemin seul, sans refaire les mesures
        return finir(np.load(fF))
    from playwright.async_api import async_playwright
    port = C.port_libre(); srv = C.servir(port)
    async with async_playwright() as p:
        nav = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--ignore-gpu-blocklist"])
        pg = await nav.new_page(viewport={"width": 390, "height": 844})
        await pg.goto(f"http://127.0.0.1:{port}{C.URL_PAGE}&brut=1")
        await pg.wait_for_function("window.terre && window.terre.pret === true", timeout=180000)
        T = float((await pg.evaluate("terre.plage()"))[0])
        temps = np.arange(0, T + 1e-9, PAS); F = []
        for t in temps:
            F.append(parts(await C.etat(pg, float(t))))
            if int(t) % 100 == 0 and t == int(t): print(f"{t:g} Ma", flush=True)
        await nav.close()
    srv.shutdown()
    F = np.array(F)
    np.save(fF, F)
    finir(F)


def finir(F):
    temps = np.arange(len(F)) * PAS; T = temps[-1]
    k0 = int(np.argmin(np.abs(((LS - LON_SOLEIL) + 180) % 360 - 180)))     # aujourd'hui : δ = 0
    ks = chemin(F, k0)
    ls = np.degrees(np.unwrap(np.radians(LS[ks])))
    ls = ndimage.gaussian_filter1d(ls, SIGMA / PAS, mode="nearest")
    ls += LS[k0] - ls[0]
    d = LON_SOLEIL - ls                                          # rotation des terres
    d -= d[0]
    sortie = ICI.parent / "donnees" / "longitude-reference.json"
    sortie.write_text(json.dumps({"pas": PAS, "sigma_Ma": SIGMA, "jusqua": T,
                                  "source": "longitude qui met au jour le plus de terres vues (C32) ; chemin à ≤ 1°/Ma, chaque pas de 2,5° pénalisé de 0,05, lissé sur 40 Ma (C4) ; prepa/longitude.py",
                                  "d": [round(float(v), 3) for v in d]}))
    gain = F[np.arange(len(temps)), ks].mean()
    r = np.abs(np.diff(ls)) / PAS
    print(f"{sortie} : {len(d)} valeurs, δ de {d.min():.1f}° à {d.max():.1f}°, rotation max {r.max():.2f}°/Ma ; "
          f"part moyenne des terres vues de jour {gain*100:.0f} % (meilleure à chaque instant : {F.max(1).mean()*100:.0f} %)")


if __name__ == "__main__":
    asyncio.run(main())
