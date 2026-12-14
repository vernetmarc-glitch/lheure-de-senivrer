"""Étoiles voisines du Soleil pour la descente Voie lactée → Soleil (chantier S9).

Source publiée : catalogue HYG (version la plus récente) (Hipparcos, Yale Bright Star, Gliese ; D. Nash,
astronexus/HYG-Database, CC BY-SA 4.0). Coordonnées x, y, z équatoriales (pc) passées en
coordonnées galactiques (x vers le centre galactique, y dans le sens de rotation, z vers
le pôle Nord galactique ; matrice IAU 1958 / Hipparcos). Sortie compacte :
  etoiles.bin : float32 par étoile [x, y, z (pc), magnitude absolue, indice de couleur B−V]
  etoiles.json : provenance, nombre, noms des étoiles remarquables (indices dans le .bin)
"""
import csv, gzip, io, json, math, os, re, struct, sys, urllib.request

DEPOT = "astronexus/HYG-Database"
SORTIE = sys.argv[1] if len(sys.argv) > 1 else "app/public/labo/integration/donnees"
os.makedirs(SORTIE, exist_ok=True)
# équatorial (J2000) → galactique
T = [[-0.0548755604, -0.8734370902, -0.4838350155],
     [+0.4941094279, -0.4448296300, +0.7469822445],
     [-0.8676661490, -0.1980763734, +0.4559837762]]
# le chemin du fichier courant change d'une version à l'autre : on le cherche dans l'arbre du dépôt
arbre = None
for br in ("main", "master"):
    try:
        arbre = json.load(urllib.request.urlopen(f"https://api.github.com/repos/{DEPOT}/git/trees/{br}?recursive=1", timeout=60)); break
    except Exception as e:
        print("arbre", br, e)
cands = sorted(x["path"] for x in arbre["tree"] if re.search(r"hygdata_v[0-9]+\.csv(\.gz)?$", x["path"]))
print("candidats :", cands)
cands.sort(key=lambda c: (int(re.search(r"_v([0-9]+)", c).group(1)), c.endswith(".gz")))
chemin = cands[-1]
URL = f"https://raw.githubusercontent.com/{DEPOT}/{br}/{chemin}"
brut = urllib.request.urlopen(URL, timeout=300).read()
if not chemin.endswith(".gz"):
    brut = gzip.compress(brut)
lignes = csv.DictReader(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(brut)), encoding="utf-8"))
et, noms = [], []
for r in lignes:
    try:
        d = float(r["dist"]); x, y, z = float(r["x"]), float(r["y"]), float(r["z"])
        M = float(r["absmag"]); ci = float(r["ci"]) if r["ci"] else 0.65
    except (ValueError, KeyError):
        continue
    if d <= 0 or d >= 100000 or d > 1500:     # le Soleil (d = 0) est dessiné à part ; distances absurdes écartées
        continue
    g = [sum(T[i][j] * (x, y, z)[j] for j in range(3)) for i in range(3)]
    nom = (r.get("proper") or "").strip()
    if nom and (d < 6.2 or M < -2 or float(r["mag"] or 99) < 1.6):
        noms.append([len(et), nom, round(d * 3.26156, 2)])
    et.append((g[0], g[1], g[2], M, ci))
with open(os.path.join(SORTIE, "etoiles.bin"), "wb") as f:
    for e in et:
        f.write(struct.pack("<5f", *e))
json.dump({"source": "HYG (version la plus récente) (astronexus/HYG-Database, CC BY-SA 4.0) : Hipparcos, Yale BSC, Gliese",
           "url": URL, "nombre": len(et), "distance_max_pc": 1500,
           "colonnes": ["x_gal_pc", "y_gal_pc", "z_gal_pc", "magnitude_absolue", "B-V"],
           "repere": "galactique héliocentrique : x vers le centre, y sens de rotation, z pôle Nord",
           "noms": noms}, open(os.path.join(SORTIE, "etoiles.json"), "w"), ensure_ascii=False, indent=0)
print(len(et), "étoiles,", len(noms), "noms")
