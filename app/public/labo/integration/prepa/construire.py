"""Construit labo/integration/index.html à partir de la carte publiée (app/public/carte/index.html).

La carte n'est pas modifiée : on en fait une copie dont les données pointent vers ../../carte/,
on y ajoute deux points d'accroche (réglage de W, appel à chaque image avant le dessin), puis
l'axe à arrêts et les scènes (integration.css, integration.js). Relancer après toute
évolution de la carte : python3 app/public/labo/integration/prepa/construire.py
"""
import os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ICI, "..", "..", "..", "carte", "index.html")
DST = os.path.join(ICI, "..", "index.html")
s = open(SRC, encoding="utf-8").read()

def remplace(a, b, n=1):
    global s
    k = s.count(a)
    if k != n:
        sys.exit(f"accroche introuvable ou ambiguë ({k}×) : {a[:70]}")
    s = s.replace(a, b)

remplace('const SUR_GITHUB = /github\\.io$/.test(location.hostname) || new URLSearchParams(location.search).has("gz");',
         'const SUR_GITHUB = true;                                  // (intégration : toujours les données compressées de la carte)')
remplace("`tuiles/${nom}", "`../../carte/tuiles/${nom}")
remplace("`donnees/${nom}.bin.gz`", "`../../carte/donnees/${nom}.bin.gz`")
remplace("`donnees/matiere2-${etq}.json`", "`../../carte/donnees/matiere2-${etq}.json`")
s = s.replace('href="icones/', 'href="../../carte/icones/').replace('href="manifest.json"', 'href="../../carte/manifest.json"')
# accroche 1 : l'intégration pilote W (même variable que le curseur, sans animation propre)
remplace("}, get t() { return t; }, get W() { return W; },",
         "}, get t() { return t; }, get W() { return W; }, set W(v) { W = v; zoomAnim = null; elZ.value = uFromW(Math.min(WMAX, Math.max(WMIN, W))); sale = true; },")
# accroche 2 : à chaque image, l'intégration règle la caméra avant que la carte ne dessine
remplace("  if (zoomAnim) {\n", "  if (window.__integAvant) window.__integAvant(now);\n  if (zoomAnim) {\n")
# accroche 3 : budget de points de la toile, réglé par l'intégration pendant ses transitions (1 au repos)
remplace("Math.min(1.4e6, tw * th / (DPR * DPR))", "Math.min(1.4e6, tw * th / (DPR * DPR)) * (window.__integBudget || 1)", 2)
# accroche 4 : définition de la carte pendant les transitions de l'intégration (1 au repos)
remplace("  DPR = Math.min(window.devicePixelRatio || 1, 2.5);\n", "  DPR = Math.min(window.devicePixelRatio || 1, 2.5) * (window.__integResol || 1);\n")
remplace("<title>", "<title>Intégration — ")
remplace("</body>", '<link rel="stylesheet" href="integration.css">\n<script type="module" src="integration.js"></script>\n</body>')
open(DST, "w", encoding="utf-8").write(s)
print("écrit", os.path.normpath(DST), len(s), "octets")
