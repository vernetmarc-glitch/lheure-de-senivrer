"""Provinces géologiques publiées (Hasterok et al. 2022, Earth-Science Reviews 231, 104069,
dépôt GitHub dhasterok/global_tectonics) rastérisées sur la grille de la page (1440 × 720,
pixel (i, j) centré lon -180+(i+.5)/4, lat 90-(j+.5)/4), pour la croûte archéenne du chantier
S3b (avant 1,8 Ga, hypothèse).

Sorties (dossier <sortie>) :
  inventaire.txt     : fichiers trouvés, champs et valeurs distinctes des champs de catégorie ;
  <nom>-index.png    : indice (16 bits) du polygone de chaque pixel, 0 hors polygone ;
  <nom>-table.json   : attributs de chaque polygone (ligne k = indice k+1).

Usage (runner GitHub) : python3 provinces.py <clone de global_tectonics> <sortie>
"""
import sys, json, pathlib, zipfile, io, collections
import numpy as np
import shapefile
from PIL import Image, ImageDraw

SRC, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
W, H = 1440, 720
log = open(OUT / "inventaire.txt", "w")
def p(*a):
    print(*a); print(*a, file=log); log.flush()

fichiers = sorted(SRC.rglob("*"))
p("fichiers du dépôt :")
for f in fichiers:
    if f.is_file() and ".git/" not in str(f): p(f"  {f.stat().st_size/1e6:8.2f} Mo  {f.relative_to(SRC)}")

# shapefiles, y compris dans des archives zip
lecteurs = []
for f in fichiers:
    if ".git/" in str(f) or not f.is_file(): continue
    if f.suffix.lower() == ".shp":
        lecteurs.append((f.stem, lambda f=f: shapefile.Reader(str(f), encoding="latin-1")))
    elif f.suffix.lower() == ".zip":
        try:
            z = zipfile.ZipFile(f)
        except Exception:
            continue
        for n in z.namelist():
            if n.lower().endswith(".shp"):
                base = n[:-4]
                def ouvrir(z=z, base=base):
                    lire = lambda ext: io.BytesIO(z.read(base + ext)) if (base + ext) in z.namelist() else None
                    return shapefile.Reader(shp=lire(".shp"), shx=lire(".shx"), dbf=lire(".dbf"), encoding="latin-1")
                lecteurs.append((pathlib.Path(n).stem, ouvrir))


def anneaux(forme):
    pts = forme.points; parts = list(forme.parts) + [len(pts)]
    for a, b in zip(parts[:-1], parts[1:]):
        yield pts[a:b]


def dessiner(dr, ring, val):
    # coupure de la ligne de changement de date : anneau déplié en longitude, dessiné trois fois
    lon = np.array([q[0] for q in ring], float); lat = np.array([q[1] for q in ring], float)
    if len(lon) < 3: return
    d = np.diff(lon); saut = np.concatenate([[0], np.cumsum(np.where(d > 180, -360, np.where(d < -180, 360, 0)))])
    lon = lon + saut
    for dec in (-360, 0, 360):
        xy = [((x + dec + 180) / 360 * W, (90 - y) / 180 * H) for x, y in zip(lon, lat)]
        dr.polygon(xy, fill=int(val))


for nom, ouvrir in lecteurs:
    try:
        r = ouvrir()
    except Exception as e:
        p(f"\n{nom} : illisible ({e})"); continue
    champs = [f[0] for f in r.fields[1:]]
    p(f"\n=== {nom} : {len(r)} objets, type {r.shapeTypeName}, champs {champs}")
    recs = r.records()
    for k, c in enumerate(champs):
        vals = collections.Counter(str(x[k]) for x in recs)
        if len(vals) <= 80:
            p(f"  {c} : " + " | ".join(f"{v} ({n})" for v, n in vals.most_common()))
        else:
            p(f"  {c} : {len(vals)} valeurs, ex. " + " | ".join(v for v, _ in vals.most_common(12)))
    if r.shapeType not in (shapefile.POLYGON, shapefile.POLYGONZ, shapefile.POLYGONM) or len(r) > 65000:
        continue
    img = Image.new("I", (W, H), 0); dr = ImageDraw.Draw(img)
    formes = r.shapes()
    # les grands polygones d'abord, les petits par-dessus
    aire = []
    for s in formes:
        bb = s.bbox if hasattr(s, "bbox") and len(s.points) else [0, 0, 0, 0]
        aire.append((bb[2] - bb[0]) * (bb[3] - bb[1]))
    for k in np.argsort(aire)[::-1]:
        s = formes[k]
        if not s.points: continue
        for ring in anneaux(s): dessiner(dr, ring, k + 1)
    a = np.asarray(img, np.int64)
    p(f"  rastérisé : couverture {(a > 0).mean()*100:.1f} % des pixels")
    Image.fromarray(a.astype(np.uint16)).save(OUT / f"{nom}-index.png")
    (OUT / f"{nom}-table.json").write_text(json.dumps({"champs": champs, "lignes": [[str(x) for x in rec] for rec in recs]},
                                                       ensure_ascii=False))
p("fin")
