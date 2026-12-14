#!/usr/bin/env bash
# Fin de chaque tâche de simulation du disque (réussie ou non) : dépose un diagnostic
# lisible sans compte, puis allège l'état (dernière sortie complète seulement).
#   bash diag.sh ETAT NOM
ETAT="$1"; NOM="$2"
DIAG=${DIAG:-app/public/labo/soleil/disque/diagnostic}
mkdir -p /tmp/diag
F=/tmp/diag/$NOM.txt
J="$(ls -t "$ETAT"/run/phantom_*.log 2>/dev/null | head -1)"
{
  echo "$NOM — $(date -u)"
  df -h . | tail -1
  echo "sorties complètes : $(ls "$ETAT"/run/disque_[0-9][0-9][0-9][0-9][0-9] 2>/dev/null | wc -l) ; instants extraits : $(ls "$ETAT"/extrait/instant_*.npz 2>/dev/null | wc -l)"
  du -sh "$ETAT"/run "$ETAT"/extrait 2>/dev/null
  echo "== setup"; grep -iE "warn|error|Qmin|sig_ref|T_ref|particles" "$ETAT"/run/setup.log 2>/dev/null | head -20
  echo "== bilan (3 dernières lignes)"; tail -3 "$ETAT"/extrait/bilan.jsonl 2>/dev/null | cut -c1-400
  echo "== extraction (fin)"; tail -15 "$ETAT"/extraction.log 2>/dev/null
  echo "== phantom : pas de temps"; grep -A14 "| bin |" "$J" 2>/dev/null | tail -16
  echo "== phantom : fin du journal"; tail -30 "$J" 2>/dev/null
  echo "== temps simulé"; grep "TIME =" "$J" 2>/dev/null | tail -2
} > "$F" 2>&1
cat "$F"
dernier=$(ls "$ETAT"/run/disque_[0-9][0-9][0-9][0-9][0-9] 2>/dev/null | sort | tail -1)
for f in "$ETAT"/run/disque_[0-9][0-9][0-9][0-9][0-9]; do
  [ -e "$f" ] && [ "$f" != "$dernier" ] && [ -e "$ETAT/extrait/instant_${f: -5}.npz" ] && rm -f "$f"
done
rm -f "$ETAT"/run/*.tmp
git config user.name "chantier-soleil (workflow)"; git config user.email "noreply@github.com"
for essai in 1 2 3 4 5 6; do
  git fetch -q origin chantier/soleil && git reset -q --hard origin/chantier/soleil
  mkdir -p "$DIAG" && cp "$F" "$DIAG"/ && git add "$DIAG"
  git diff --cached --quiet && exit 0
  git commit -q -m "Soleil : diagnostic du disque $NOM [skip ci]" && git push -q origin HEAD:chantier/soleil && exit 0
  sleep $((essai * 5 + RANDOM % 7))
done
