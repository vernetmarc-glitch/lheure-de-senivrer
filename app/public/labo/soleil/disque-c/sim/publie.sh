#!/usr/bin/env bash
# Disque C : assemble les points après l'étape $1, dépose données + diagnostic sur la branche.
set -uo pipefail
ETAPE="$1"
SIM=app/public/labo/soleil/disque-c/sim
DON=app/public/labo/soleil/disque-c/donnees
DIAG=app/public/labo/soleil/disque-c/diagnostic
mkdir -p diag; rm -rf nouv && mkdir nouv
{ echo "disque C, étape $ETAPE — $(date -u)"
  python3 $SIM/assembler.py "$ETAT/sortie" nouv --diag diag/profil_$ETAPE.txt 2>&1 || { echo "rien à publier"; rm -rf nouv; }
} > diag/assemblage_$ETAPE.txt
python3 $SIM/carte.py "$ETAT/sortie" diag/carte_$ETAPE.png > /dev/null 2>&1 || true
{ echo "rythme (heure de chaque sortie, une toutes les 5 orbites de la planète extérieure)"; cat "$ETAT/journal/rythme.txt" 2>/dev/null; echo "journal FARGO3D (fin)"; grep -av '^\.*$' "$(ls -t "$ETAT"/journal/etape-*.log | head -1)" | tail -40; tail -30 make.log 2>/dev/null; } > diag/journal_$ETAPE.txt 2>&1
cat diag/assemblage_$ETAPE.txt
git config user.name "chantier-soleil (workflow)"
git config user.email "noreply@github.com"
for essai in 1 2 3 4 5; do
  git fetch -q origin chantier/soleil && git reset -q --hard origin/chantier/soleil
  if [ -d nouv ]; then rm -rf "$DON" && mkdir -p "$DON" && cp nouv/* "$DON"/; fi
  mkdir -p "$DIAG" && cp diag/* "$DIAG"/
  git add -A "$DIAG"; [ -d "$DON" ] && git add -A "$DON"
  git diff --cached --quiet && { echo "rien de neuf"; exit 0; }
  git commit -q -m "Soleil : disque C (FARGO3D), étape $ETAPE ($(sed -n 2p diag/assemblage_$ETAPE.txt | head -c 140)) [skip ci]"
  git push -q origin HEAD:chantier/soleil && { echo "déposé"; exit 0; }
  sleep $((essai * 7))
done
exit 1
