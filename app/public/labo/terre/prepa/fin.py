"""Détail fin de la surface (vue rapprochée, retour de Marc du 30/11 et revue d'usage).

Entrée : NASA Blue Marble Next Generation, composite de juin 2004, sans nuages, à 15″
(≈ 463 m), en 8 tuiles de 21 600 × 21 600 px (A1 … D2). Téléchargées par le workflow
(les sites de la NASA ne sont pas joignables du bac à sable).

Sorties :
  donnees/fin/<r>-<c>.webp  tuiles de 5° × 5° à 1/90° (≈ 1,2 km), 450 × 450 px, rangée r
                            depuis 90° N, colonne c depuis 180° O ; seulement là où il y a
                            des terres (Natural Earth)
  donnees/fin/index.json    liste des tuiles publiées
  controles/fin-ref/<nom>.jpg + index.json : fenêtres de ±300 km à la résolution native
                            (463 m) autour des lieux mesurés par le contrôle C26 (référence
                            indépendante des tuiles publiées)

Aucune grandeur n'est normalisée : ce sont les pixels de Blue Marble, moyennés par aires.
Usage : python3 fin.py <dossier des 8 tuiles> <dossier labo/terre>
"""
import json, math, pathlib, sys
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
SRC, LABO = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
OUT = LABO / "donnees" / "fin"; OUT.mkdir(parents=True, exist_ok=True)
REF = LABO / "controles" / "fin-ref"; REF.mkdir(parents=True, exist_ok=True)
PAS, PX = 5, 450                                  # tuile de 5°, 450 px : 1/90°
NATIF = 240                                       # px par degré de la source

# lieux de C26 (aujourd'hui, de jour sous le Soleil de juin) et de la planche
LIEUX = {"volga": (56.1, 43.1), "ontario": (45.1, -77.9), "hoggar": (23.3, 5.5),
         "alpes": (45.9, 7.0), "bretagne": (48.3, -4.4),
         # roche nue d'aujourd'hui, indépendante du grain du passé (pris au Hoggar) : référence
         # des époques sans végétation
         "tibesti": (21.0, 18.5), "arabie": (24.0, 45.0), "australie": (-24.0, 128.0)}

ne = np.asarray(Image.open(LABO / "controles" / "terres-actuelles-ne50m.png").convert("L")) > 127
h, w = ne.shape                                    # 0,25° par px
ty, tx = 180 // PAS, 360 // PAS
terre = ne.reshape(ty, h // ty, tx, w // tx).any((1, 3))
dil = terre                                        # les tuiles qui touchent une terre
publiees = []
for lettre_i, lettre in enumerate("ABCD"):
    for bande in (1, 2):
        f = next((p for p in (SRC / f"world.200406.3x21600x21600.{lettre}{bande}.{e}" for e in ("jpg", "png")) if p.exists()), None)
        if f is None:
            print("absente :", lettre, bande, flush=True); continue
        print("lecture", f.name, flush=True)
        im = Image.open(f).convert("RGB")
        lon0, lat0 = -180 + 90 * lettre_i, 90 - 90 * (bande - 1)
        # tuiles publiées
        for r in range(18):
            for c in range(18):
                R, C = (90 - lat0) // PAS + r, (lon0 + 180) // PAS + c
                if not dil[R, C]: continue
                s = PAS * NATIF
                t = im.crop((c * s, r * s, (c + 1) * s, (r + 1) * s)).resize((PX, PX), Image.BOX)
                t.save(OUT / f"{R}-{C}.webp", quality=92, method=6)   # q74 perdait 30 à 47 % du contraste de 2–20 km
                publiees.append([int(R), int(C)])
        # références des contrôles (résolution native)
        for nom, (la, lo) in LIEUX.items():
            dla, dlo = 2.7, 2.7 / math.cos(math.radians(la))
            if not (lat0 - 90 <= la - dla and la + dla <= lat0 and lon0 <= lo - dlo and lo + dlo <= lon0 + 90): continue
            box = (int((lo - dlo - lon0) * NATIF), int((lat0 - la - dla) * NATIF),
                   int((lo + dlo - lon0) * NATIF), int((lat0 - la + dla) * NATIF))
            im.crop(box).save(REF / f"{nom}.jpg", quality=95)
            print("référence", nom, box, flush=True)
        im.close()
publiees.sort()
(OUT / "index.json").write_text(json.dumps({"pas": PAS, "px": PX, "source": "NASA Blue Marble NG, juin 2004, 15″",
                                             "tuiles": publiees}, separators=(",", ":")))
(REF / "index.json").write_text(json.dumps({"pxParDegre": NATIF, "demiLat": 2.7,
    "lieux": {k: {"lat": v[0], "lon": v[1], "demiLon": 2.7 / math.cos(math.radians(v[0]))} for k, v in LIEUX.items()}}, indent=1))
taille = sum(p.stat().st_size for p in OUT.glob("*.webp"))
print(f"{len(publiees)} tuiles, {taille / 1e6:.1f} Mo", flush=True)
