#!/usr/bin/env bash
# Disque C (FARGO3D) : compile, puis lance ou reprend la simulation pendant DUREE secondes.
#   ETAT : dossier d'état (sorties FARGO3D dans $ETAT/sortie), conservé d'une étape à l'autre.
#   FARGO_SHA : version de FARGO3D. NP : nombre de processus MPI.
set -uo pipefail
ICI=$(cd "$(dirname "$0")" && pwd)
ETAT=${ETAT:?}
DUREE=${DUREE:-18900}
NP=${NP:-4}
mkdir -p "$ETAT/sortie" "$ETAT/journal"
J="$ETAT/journal/etape-$(date -u +%Y%m%dT%H%M).log"

if [ ! -x f3d/fargo3d ]; then
  git clone -q https://github.com/FARGO3D/fargo3d.git f3d
  ( cd f3d && git checkout -q "${FARGO_SHA:-HEAD}" && git rev-parse HEAD > ../fargo_sha.txt )
  mkdir -p f3d/setups/hltau && cp "$ICI"/hltau/* f3d/setups/hltau/ && cp "$ICI"/hltau3.cfg f3d/planets/
  # chemin court : FARGO3D compose les noms de fichiers dans des tampons de 80 caractères
  sed -i "s|^OutputDir.*|OutputDir\t\t/tmp/f3s|" f3d/setups/hltau/hltau.par
  ( cd f3d && make SETUP=hltau PARALLEL=1 GPU=0 > ../make.log 2>&1 ) || { tail -60 make.log; exit 1; }
fi
PAR=setups/hltau/hltau.par
ln -sfn "$ETAT/sortie" /tmp/f3s

# dernière sortie complète : tous ses fichiers présents, à la taille de ceux de la sortie 0
derniere() {
  local n best=-1
  for f in "$ETAT"/sortie/gasdens*.dat; do
    [ -e "$f" ] || continue
    n=${f##*gasdens}; n=${n%.dat}
    [[ "$n" =~ ^[0-9]+$ ]] || continue
    local ok=1
    for g in "$ETAT"/sortie/*0.dat; do
      local base; base=$(basename "$g"); base=${base%0.dat}
      [[ "$base" =~ (dens|vx|vy|energy)$ ]] || continue
      [ -s "$ETAT/sortie/$base$n.dat" ] && [ "$(stat -c %s "$ETAT/sortie/$base$n.dat")" = "$(stat -c %s "$g")" ] || ok=0
    done
    [ $ok = 1 ] && [ "$n" -gt "$best" ] && best=$n
  done
  echo $best
}

NTOT=$(awk '$1=="Ntot"{print $2}' f3d/$PAR); NINT=$(awk '$1=="Ninterm"{print $2}' f3d/$PAR)
FIN=$((NTOT / NINT))
D=$(derniere)
echo "dernière sortie complète : $D (fin à $FIN)" | tee -a "$J"
if [ "$D" -ge "$FIN" ]; then echo "simulation terminée" | tee -a "$J"; exit 0; fi
cd f3d
T0=$(date +%s)
if [ "$D" -lt 0 ]; then
  timeout --signal=TERM --kill-after=60 "$DUREE" mpirun --oversubscribe -np "$NP" ./fargo3d -m $PAR >> "$J" 2>&1
else
  timeout --signal=TERM --kill-after=60 "$DUREE" mpirun --oversubscribe -np "$NP" ./fargo3d -m -S "$D" $PAR >> "$J" 2>&1
fi
CODE=$?
ECOULE=$(( $(date +%s) - T0 ))
pkill -9 -f fargo3d 2>/dev/null || true
echo "code de sortie : $CODE après $ECOULE s (minuteur à $DUREE s)" | tee -a "$J"
# rythme : date de chaque sortie
( cd "$ETAT/sortie" && ls -tr --time-style=+%H:%M:%S -l gasdens*.dat | awk '{print $6, $7}' ) > "$ETAT/journal/rythme.txt" 2>/dev/null
tail -5 "$ETAT/journal/rythme.txt" | tee -a "$J"
cd ..
echo "dernière sortie complète après l'étape : $(derniere)" | tee -a "$J"
tail -40 "$J"
# un arrêt anormal arrête la chaîne (pas de minuteur, pas de fin normale)
[ "$CODE" = 0 ] || [ "$ECOULE" -ge $((DUREE - 10)) ] || exit 1
exit 0
