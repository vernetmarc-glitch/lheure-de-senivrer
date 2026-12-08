#!/usr/bin/env python3
"""Promeut une variante de l'impact (sim/theia/sorties/<v>/) en données de la page (donnees/theia/).

    python3 promouvoir_theia.py <v> [n_max]

Au-delà de n_max particules (défaut 120 000), on garde une particule sur k (tirage régulier
dans l'ordre des identifiants, donc les deux corps au prorata) : le volume reste raisonnable
pour un téléphone ; l'analyse du satellite (theia.json) reste celle du calcul complet.
"""
import json
import os
import shutil
import sys

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
v = sys.argv[1]
nmax = int(float(sys.argv[2])) if len(sys.argv) > 2 else 120000
src = os.path.join(ICI, "theia", "sorties", v)
dst = os.path.join(ICI, "..", "donnees", "theia")
with open(os.path.join(src, "theia.json"), encoding="utf-8") as f:
    meta = json.load(f)
N = meta["n_particules"]
k = max(1, int(np.ceil(N / nmax)))
garde = np.arange(0, N, k)
shutil.rmtree(dst, ignore_errors=True)
os.makedirs(dst)
np.fromfile(os.path.join(src, "theia_mat.bin"), dtype=np.uint8)[garde].tofile(os.path.join(dst, "theia_mat.bin"))
# SWIFT retire les particules sorties de sa boîte : un instantané plus court n'est plus aligné
# par identifiant (l'assembleur trie par identifiant sans combler les trous). On ne publie que
# les instants complets, consécutifs depuis le premier.
gardes = []
for ins in meta["instants"]:
    q = np.fromfile(os.path.join(src, ins["fichier"]), dtype="<u4")
    if len(q) != N:
        print(f"{ins['h']} h : {N - len(q)} particules sorties de la boîte du calcul — instants suivants écartés")
        break
    q[garde].tofile(os.path.join(dst, ins["fichier"]))
    gardes.append(ins)
meta["instants_calcules"] = len(meta["instants"])
meta["instants"] = gardes
meta["n_particules_calcul"] = N
meta["n_particules"] = int(len(garde))
meta["variante"] = v
meta["sous_echantillonnage"] = k
with open(os.path.join(dst, "theia.json"), "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, separators=(",", ":"))
print(f"variante {v} : {N} particules calculées, {len(garde)} publiées (1 sur {k}), {len(meta['instants'])} instants")
