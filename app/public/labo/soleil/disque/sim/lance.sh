#!/usr/bin/env bash
# Disque du jeune Soleil avec trois planètes enfouies, gaz + poussière en deux fluides
# (Phantom, Price et al. 2018 ; d'après Dipierro et al. 2015 pour HL Tauri).
# Lance ou reprend la simulation dans $RUN, extrait les sorties au fil de l'eau.
#
#   RUN=run EXTRAIT=extrait NP=50000 NPD=25000 NORB=20 TWALL=005:20 PHANTOM=bin [MODELE=disque-b.setup] bash lance.sh
#
# Les anneaux ne sont pas dessinés : ils naissent (ou non) de la simulation. Les sorties
# complètes sont extraites puis effacées ; la plus récente reste pour la reprise.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
: "${RUN:?}" "${EXTRAIT:?}" "${NP:=50000}" "${NPD:=25000}" "${NORB:=20}" "${TWALL:=005:00}" "${PHANTOM:?}"
mkdir -p "$RUN" "$EXTRAIT"; cd "$RUN"

if [ ! -f disque.in ]; then
  sed -e "s/@NP@/${NP}/" -e "s/@NPD@/${NPD}/" -e "s/@NORB@/${NORB}/" "$ICI/${MODELE:-disque.setup}" > disque.setup
  (yes '' | head -100) | "$PHANTOM/phantomsetup" disque > setup.log 2>&1 || true
  [ -f disque.in ] || { (yes '' | head -100) | "$PHANTOM/phantomsetup" disque >> setup.log 2>&1 || true; }
  tail -20 setup.log
  test -f disque.in
  # toutes les sorties complètes (reprise possible depuis n'importe laquelle)
  sed -i -E "s/^( *nfulldump *= *)\S+/\11/" disque.in
fi

dernier=$(ls disque_[0-9][0-9][0-9][0-9][0-9] 2>/dev/null | sort | tail -1 || true)
if [ -n "$dernier" ]; then
  sed -i -E "s/^( *dumpfile *= *)\S+/\1${dernier}/" disque.in
fi
sed -i -E "s/^( *twallmax *= *)\S+/\1${TWALL}/" disque.in
# reprise du 01/12 : sorties plus rapprochées (Phantom s'arrête avant une sortie qui dépasserait
# twallmax : avec une sortie par heure, ≈ 1 h 50 de chaque tâche de 5 h était perdue) ; gaz égaré
# au-delà de RKILL UA retiré à chaque sortie (option rkill de Phantom)
if [ -n "${DTMAX:-}" ]; then sed -i -E "s/^( *dtmax *= *)\S+/\1${DTMAX}/" disque.in; fi
if [ -n "${RKILL:-}" ]; then
  grep -q "^ *rkill *=" disque.in && sed -i -E "s/^( *rkill *= *)\S+/\1${RKILL}/" disque.in \
    || echo "               rkill =        ${RKILL}    ! deactivate particles outside this radius" >> disque.in
fi
grep -E "^ *(dumpfile|tmax|dtmax|twallmax|nfulldump|ieos|idrag|grainsize|rkill) *=" disque.in

export OMP_NUM_THREADS=${OMP:-$(nproc)}
ulimit -s unlimited || true
JOURNAL="phantom_$(date +%s).log"
"$PHANTOM/phantom" disque.in > "$JOURNAL" 2>&1 &
pid=$!
while kill -0 $pid 2>/dev/null; do
  sleep 120
  python3 "$ICI/extraire.py" . "$EXTRAIT" --nettoie --sauf-plus-recente --ecart-an "${ECART_AN:-0}" >> "$EXTRAIT/../extraction.log" 2>&1 || echo "extraction en échec (voir extraction.log)"
done
wait $pid || echo "phantom s'est arrêté (code $?)"
python3 "$ICI/extraire.py" . "$EXTRAIT" --nettoie --ecart-an "${ECART_AN:-0}" >> "$EXTRAIT/../extraction.log" 2>&1 || echo "extraction finale en échec"
tail -3 "$EXTRAIT/../extraction.log"
tail -25 "$JOURNAL" | tee "$EXTRAIT/../fin_phantom.txt"
df -h . | tail -1
