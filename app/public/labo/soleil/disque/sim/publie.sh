#!/usr/bin/env bash
# Assemble les données du disque après l'étape $1 et les dépose sur la branche.
set -uo pipefail
ETAPE="$1"
SIM=app/public/labo/soleil/disque/sim
DON=${DON:-app/public/labo/soleil/disque/donnees}
DIAG=${DIAG:-app/public/labo/soleil/disque/diagnostic}
mkdir -p diag
rm -rf nouv && mkdir nouv
{ echo "assemblage, étape $ETAPE — $(date -u)"
  PHANTOM_SHA=$PHANTOM_SHA python3 $SIM/assembler.py etat/extrait nouv 2>&1 || { echo "rien à publier"; rm -rf nouv; }
  tail -2 etat/extrait/bilan.jsonl 2>/dev/null | cut -c1-400
} > diag/assemblage_$ETAPE.txt
cat diag/assemblage_$ETAPE.txt
git config user.name "chantier-soleil (workflow)"
git config user.email "noreply@github.com"
for essai in 1 2 3 4 5; do
  git fetch -q origin chantier/soleil && git reset -q --hard origin/chantier/soleil
  if [ -d nouv ]; then rm -rf "$DON" && mkdir -p "$DON" && cp nouv/* "$DON"/; fi
  mkdir -p "$DIAG" && cp diag/* "$DIAG"/
  git add -A "$DIAG"; [ -d "$DON" ] && git add -A "$DON"
  git diff --cached --quiet && { echo "rien de neuf"; exit 0; }
  git commit -q -m "Soleil : données du ${NOM_DISQUE:-disque à planètes}, étape $ETAPE ($(sed -n 2p diag/assemblage_$ETAPE.txt | head -c 140)) [skip ci]"
  git push -q origin HEAD:chantier/soleil && { echo "déposé"; exit 0; }
  sleep $((essai * 7))
done
exit 1
