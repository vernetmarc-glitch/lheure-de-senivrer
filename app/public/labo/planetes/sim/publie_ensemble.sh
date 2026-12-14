#!/usr/bin/env bash
# Accrétion : bilan de l'ensemble après l'étape $ETAPE, assemblage du meilleur calcul, dépôt (et promotion dans donnees/ si PROMEUT).
set -uo pipefail
SIM=app/public/labo/planetes/sim
DEST=${DEST:-$SIM/ensemble}
rm -rf nouv && mkdir -p nouv
{ echo "Accrétion, ensemble REBOUND, étape $ETAPE — $(date -u)"
  for f in runs/*.log; do echo "$f : $(grep -v Warn "$f" | grep '^t = ' | tail -1)"; done
  python3 $SIM/assembler.py --choisit nouv $(ls -d runs/g*/ | sed 's#/$##') 2>&1 || echo "aucun calcul assemblable"
} > nouv/bilan.txt
cat nouv/bilan.txt
for d in $(ls -d runs/g*/ | sed 's#/$##'); do cp "$d/evenements.json" "nouv/evenements_$(basename $d).json" 2>/dev/null; done
git config user.name "chantier-planetes (workflow)"
git config user.email "noreply@github.com"
for essai in 1 2 3 4 5 6; do
  git fetch -q origin chantier/planetes && git reset -q --hard origin/chantier/planetes
  rm -rf "$DEST" && mkdir -p "$DEST" && cp nouv/* "$DEST"/
  [ -n "${PROMEUT:-}" ] && grep -q "retenu possible" nouv/bilan.txt && [ -f nouv/accretion.json ] && cp nouv/accretion.json nouv/accretion.bin $SIM/../donnees/ && git add $SIM/../donnees/accretion.json $SIM/../donnees/accretion.bin
  git add -A "$DEST"
  git diff --cached --quiet && { echo "rien de neuf"; exit 0; }
  git commit -q -m "Planètes : accrétion, ensemble REBOUND, étape $ETAPE ($(grep -m1 'retenu possible\|non$' nouv/bilan.txt | head -c 120)) [skip ci]"
  git push -q origin HEAD:chantier/planetes && { echo "déposé"; exit 0; }
  sleep $((essai * 11))
done
exit 1
