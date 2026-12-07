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
  sed -i "s|^OutputDir.*|OutputDir\t\t$ETAT/sortie|" f3d/setups/hltau/hltau.par
  ( cd f3d && make SETUP=hltau PARALLEL=1 GPU=0 > ../make.log 2>&1 ) || { tail -60 make.log; exit 1; }
fi
PAR=setups/hltau/hltau.par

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
if [ "$D" -lt 0 ]; then
  timeout --signal=TERM "$DUREE" mpirun --oversubscribe -np "$NP" ./fargo3d -m $PAR >> "$J" 2>&1
else
  timeout --signal=TERM "$DUREE" mpirun --oversubscribe -np "$NP" ./fargo3d -m -S "$D" $PAR >> "$J" 2>&1
fi
echo "code de sortie : $?" | tee -a "$J"
cd ..
echo "dernière sortie complète après l'étape : $(derniere)" | tee -a "$J"
tail -40 "$J"
exit 0
