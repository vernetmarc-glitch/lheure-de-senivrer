#!/usr/bin/env bash
# Théia : impact géant en SPH (SWIFT + WoMa), d'après les exemples planétaires de SWIFT
# (DemoImpactInitCond, DemoImpact ; J. Kegerreis) et Kegerreis et al. 2022.
#   N=1e5 ANGLE=45 VITESSE=1.0 EPS=0.16 HEURES=4.2 VARIANTE=a bash calcul.sh
# Travaille dans $TRAV (défaut ./travail). Rien n'est peint : tout vient du calcul.
set -euo pipefail
ICI=$(cd "$(dirname "$0")" && pwd)
TRAV=${TRAV:-$PWD/travail}
FILS=${FILS:-4}
mkdir -p "$TRAV" && cd "$TRAV"

echo "== SWIFT : deux compilations (assise à entropie fixée, puis impact)"
[ -d swift-src ] || git clone -q --depth 1 https://github.com/SWIFTSIM/SWIFT swift-src
git -C swift-src log -1 --format='%H %cd' > swift_version.txt
cat swift_version.txt
for v in assise impact; do
  if [ ! -x "swift-$v" ]; then
    rm -rf "src-$v" && cp -r swift-src "src-$v"
    ( cd "src-$v"
      ./autogen.sh > autogen.log 2>&1
      opts="--with-hydro=planetary --with-equation-of-state=planetary --disable-mpi --disable-doxygen-doc"
      [ "$v" = assise ] && opts="$opts --enable-planetary-fixed-entropy"
      ./configure $opts > configure.log 2>&1 || { tail -40 configure.log; exit 1; }
      make -j"$FILS" > make.log 2>&1 || { tail -60 make.log; exit 1; }
    )
    cp "src-$v/swift" "swift-$v"
  fi
done

echo "== Tables ANEOS (Stewart 2019, 2020)"
mkdir -p tables
for t in ANEOS_forsterite_S19.txt ANEOS_Fe85Si15_S20.txt; do
  [ -s "tables/$t" ] && continue
  wget -q -O "tables/$t" "https://virgodb.cosma.dur.ac.uk/swift-webstorage/EoS/$t" || rm -f "tables/$t"
  if [ ! -s "tables/$t" ]; then
    cp "$(python3 -c 'import woma,os; print(os.path.dirname(woma.__file__))')/data/$t" "tables/$t"
  fi
done
ls -la tables

echo "== Corps de départ (WoMa) et assise"
python3 "$ICI/conditions.py" "$N" .
python3 "$ICI/parametres.py" assise cible.hdf5 cible "$EPS" tables > cible.yml
python3 "$ICI/parametres.py" assise theia.hdf5 theia "$EPS" tables > theia.yml
debut=$(date +%s)
./swift-assise --hydro --self-gravity --threads="$FILS" cible.yml > assise_cible.log 2>&1 || { tail -40 assise_cible.log; exit 1; }
./swift-assise --hydro --self-gravity --threads="$FILS" theia.yml > assise_theia.log 2>&1 || { tail -40 assise_theia.log; exit 1; }
echo "assise : $(( $(date +%s) - debut )) s"

echo "== Impact : angle $ANGLE°, vitesse $VITESSE v_esc"
python3 "$ICI/impact_ci.py" . "$ANGLE" "$VITESSE" snapshots/cible_0005.hdf5 snapshots/theia_0005.hdf5
python3 "$ICI/parametres.py" impact impact.hdf5 impact "$EPS" tables "$HEURES" > impact.yml
debut=$(date +%s)
./swift-impact --hydro --self-gravity --threads="$FILS" impact.yml > impact.log 2>&1 || { echo "SWIFT s'est arrêté (code $?)"; tail -30 impact.log; }
echo "impact : $(( $(date +%s) - debut )) s ; $(ls snapshots/impact_*.hdf5 2>/dev/null | wc -l) instantanés"
