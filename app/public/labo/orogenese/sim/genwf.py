N = 6
COUPES = '["Argentera–Ligurie", "Grenoble–Turin", "Valais–Ossola", "Grisons"]'
h = f'''# Chantier S7b — orogenèse géodynamique : calcule les coupes thermo-mécaniques (geodyn.py)
# sur les machines GitHub en {N} étapes enchaînées de 5 h 15 au plus, avec reprise (un état
# est sauvé à chaque fin d'étape et toutes les 30 min), puis assemble le paquet publié
# (carte + coupes) et le dépose sur la branche.
# Passage 1 (run 45271157024) : deux étapes seulement ; à 5 km le pas de temps tombait à
# ~3 ka (poinçon à vitesse imposée et vide derrière lui), le budget n'était vérifié qu'une fois
# par Ma (dépassement de la limite de 5 h 50 sur Grenoble–Turin) et un état perdu n'était
# pas rattrapé (machine perdue sur Valais–Ossola).
# Fichier généré par app/public/labo/orogenese/sim/genwf.py (ne pas éditer à la main).
name: chantier-orogenese
on:
  push:
    branches: [chantier/orogenese]
    paths:
      - "app/public/labo/orogenese/sim/geodyn.py"
      - "app/public/labo/orogenese/sim/coupes.json"
      - "app/public/labo/orogenese/sim/carte.py"
      - ".github/workflows/chantier-orogenese.yml"
  workflow_dispatch:
    inputs:
      pas_km:
        description: "pas de grille (km)"
        default: "10"
permissions:
  contents: write
  actions: read
concurrency:
  group: chantier-orogenese
  cancel-in-progress: true
env:
  PAS_KM: ${{{{ inputs.pas_km || '10' }}}}
  BUDGET_S: "18900"
jobs:
'''
def etape(k):
    besoin = f"\n    needs: e{k-1}\n    if: ${{{{ !cancelled() }}}}" if k > 1 else ""
    dl = ""
    if k > 1:
        dl = f'''      - uses: actions/download-artifact@v4
        continue-on-error: true
        with:
          name: etat-{k-1}-${{{{ strategy.job-index }}}}
          path: app/public/labo/orogenese/sim/sorties/
'''
        if k > 2:
            dl += f'''      - name: Repli sur l'étape {k-2} si l'étape {k-1} n'a rien laissé
        id: repli
        working-directory: app/public/labo/orogenese/sim
        run: ls sorties/*.npz >/dev/null 2>&1 && echo "manque=non" >> $GITHUB_OUTPUT || echo "manque=oui" >> $GITHUB_OUTPUT
      - uses: actions/download-artifact@v4
        if: steps.repli.outputs.manque == 'oui'
        continue-on-error: true
        with:
          name: etat-{k-2}-${{{{ strategy.job-index }}}}
          path: app/public/labo/orogenese/sim/sorties/
'''
    return f'''  e{k}:{besoin}
    strategy:
      fail-fast: false
      matrix:
        nom: {COUPES}
    runs-on: ubuntu-latest
    timeout-minutes: 345
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: {{ python-version: "3.12" }}
{dl}      - name: Calcul, étape {k}
        working-directory: app/public/labo/orogenese/sim
        shell: bash
        run: |
          mkdir -p sorties
          F="sorties/${{{{ matrix.nom }}}}"
          if [ -f "$F.npz" ] && [ ! -f "$F.npz.reprise.npz" ]; then echo "déjà fini"; exit 0; fi
          pip install -q numpy scipy fastscapelib==0.3.0
          set +e
          python3 geodyn.py coupes.json "${{{{ matrix.nom }}}}" "$F.npz" --pas-km "$PAS_KM" --budget-s "$BUDGET_S" 2>&1 | tee -a "$F.journal"
          c=${{PIPESTATUS[0]}}
          echo "code de sortie $c"
          [ $c -eq 0 ] || [ $c -eq 3 ]
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: etat-{k}-${{{{ strategy.job-index }}}}
          path: app/public/labo/orogenese/sim/sorties/
          if-no-files-found: ignore
          retention-days: 7
'''
asm = f'''  assemble:
    needs: e{N}
    if: ${{{{ !cancelled() }}}}
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: {{ python-version: "3.12" }}
      - run: pip install -q numpy
      - uses: actions/download-artifact@v4
        with:
          pattern: etat-{N}-*
          merge-multiple: true
          path: app/public/labo/orogenese/sim/sorties/
      - name: Paquet publié (si les quatre coupes sont finies) et journaux
        working-directory: app/public/labo/orogenese/sim
        run: |
          mkdir -p journaux && cp sorties/*.journal journaux/ || true
          ls sorties/
          fini=$(ls sorties/*.npz 2>/dev/null | grep -vc reprise || true)
          echo "coupes finies : $fini"
          if [ "$fini" = "4" ]; then rm -rf ../donnees && python3 carte.py coupes.json sorties ../donnees; fi
          mkdir -p calculs && for f in sorties/*.npz; do case "$f" in *reprise*) ;; *) cp "$f" calculs/ ;; esac; done
      - name: Dépôt sur la branche
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add app/public/labo/orogenese/donnees app/public/labo/orogenese/sim/journaux app/public/labo/orogenese/sim/calculs
          git commit -m "Orogenèse : coupes calculées à ${{PAS_KM}} km, journaux et paquet assemblé (workflow) [skip ci]" || exit 0
          for i in 1 2 3; do git pull --rebase origin chantier/orogenese && git push origin HEAD:chantier/orogenese && break; sleep 5; done
'''
import os
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../.github/workflows/chantier-orogenese.yml"), "w").write(h + "".join(etape(k) for k in range(1, N + 1)) + asm)
