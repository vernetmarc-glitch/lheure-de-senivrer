"""Assemble le paquet publié à partir du choix (choix.json) : copie chaque réalisation retenue dans calculs/
sous le nom de sa coupe, puis carte.py, puis relief_fin.py (relief fin de 2 km, ≈ 5 min). Usage : python3 assembler.py"""
import json, os, shutil, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__))
ch = json.load(open(os.path.join(ICI, "choix.json")))["choix"]
os.makedirs(os.path.join(ICI, "calculs"), exist_ok=True)
for coupe, real in ch.items():
    shutil.copy(os.path.join(ICI, "essais_coupes", real + ".npz"), os.path.join(ICI, "calculs", coupe + ".npz"))
d = os.path.join(ICI, "..", "donnees")
shutil.rmtree(d, ignore_errors=True)
r = subprocess.call([sys.executable, os.path.join(ICI, "carte.py"), os.path.join(ICI, "coupes.json"), os.path.join(ICI, "calculs"), d])
sys.exit(r or subprocess.call([sys.executable, os.path.join(ICI, "relief_fin.py"), d]))
