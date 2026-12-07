#!/usr/bin/env bash
# Théia : assemble les instantanés de la variante $VARIANTE et les dépose sur la branche.
set -uo pipefail
SIM=app/public/labo/planetes/sim/theia
DEST=$SIM/sorties/$VARIANTE
TRAV=${TRAV:-$PWD/travail}
rm -rf nouv && mkdir -p nouv
{ echo "Théia, variante $VARIANTE (N=$N, angle $ANGLE°, $VITESSE v_esc) — $(date -u)"
  cat "$TRAV/swift_version.txt" 2>/dev/null
  python3 $SIM/assembler.py "$TRAV" nouv 2>&1 || echo "assemblage impossible"
} > journal.txt
{ echo "--- impact.log (fin)"; tail -25 "$TRAV/impact.log" 2>/dev/null
  echo "--- assise_cible.log (fin)"; tail -8 "$TRAV/assise_cible.log" 2>/dev/null
  echo "--- configure (fin)"; tail -15 "$TRAV/src-impact/configure.log" 2>/dev/null; } >> journal.txt
cat journal.txt | head -80
git config user.name "chantier-planetes (workflow)"
git config user.email "noreply@github.com"
for essai in 1 2 3 4 5 6; do
  git fetch -q origin chantier/planetes && git reset -q --hard origin/chantier/planetes
  rm -rf "$DEST" && mkdir -p "$DEST"
  cp nouv/* "$DEST"/ 2>/dev/null; cp journal.txt "$DEST"/
  git add -A "$DEST"
  git diff --cached --quiet && { echo "rien de neuf"; exit 0; }
  git commit -q -m "Planètes : Théia en SPH, variante $VARIANTE ($(grep -c ' h  L = ' journal.txt) instants) [skip ci]"
  git push -q origin HEAD:chantier/planetes && { echo "déposé"; exit 0; }
  sleep $((essai * 9))
done
exit 1
