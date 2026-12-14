#!/usr/bin/env bash
# Banc d'essai : reprend la simulation du disque depuis la dernière sortie déposée, pendant
# DUREE secondes, avec une variante numérique, et mesure les années simulées par heure.
#   ETAT=dossier PHANTOM=bin VARIANTE=explicite|implicite|sansretro DUREE=1500 bash banc.sh
set -uo pipefail
: "${ETAT:?}" "${PHANTOM:?}" "${VARIANTE:?}" "${DUREE:=1500}"
cd "$ETAT/run"
dernier=$(ls disque_[0-9][0-9][0-9][0-9][0-9] | sort | tail -1)
sed -i -E "s/^( *dumpfile *= *)\S+/\1${dernier}/" disque.in
sed -i -E "s/^( *twallmax *= *)\S+/\1000:00/" disque.in
sed -i -E "s/^( *iverbose *= *)\S+/\10/" disque.in
case "$VARIANTE" in
  implicite)  grep -q "drag_implicit" disque.in && sed -i -E "s/^( *drag_implicit *= *)\S+/\1T/" disque.in \
                || sed -i -E "s/^( *idrag *=.*)$/\1\n       drag_implicit =           T    ! implicit drag/" disque.in ;;
  sansretro)  sed -i -E "s/^( *icut_backreaction *= *)\S+/\11/" disque.in ;;
esac
# rkill : gaz égaré au-delà de RKILL UA retiré (à chaque sortie : sorties rapprochées pour qu'il agisse vite)
case "$VARIANTE" in
  *rkill*) grep -q "^ *rkill *=" disque.in && sed -i -E "s/^( *rkill *= *)\S+/\1${RKILL:-250}/" disque.in \
             || echo "               rkill =        ${RKILL:-250}    ! deactivate particles outside this radius" >> disque.in
           sed -i -E "s/^( *dtmax *= *)\S+/\122.3742208/" disque.in ;;
esac
grep -E "^ *(dumpfile|idrag|drag_implicit|icut_backreaction|irecon|twallmax|dtmax|rkill) *=" disque.in
export OMP_NUM_THREADS=$(nproc) GFORTRAN_UNBUFFERED_ALL=y
ulimit -s unlimited || true
timeout "$DUREE" "$PHANTOM/phantom" disque.in 2>&1 | awk '{ print systime(), $0; fflush() }' > banc.log
echo "== $VARIANTE : $(grep -c . banc.log) lignes"
grep -iE "error|fatal|warning" banc.log | sort | uniq -c | sort -rn | head -10
# pas affichés : "> step N / M t = T dt = ..." ; on prend le temps simulé en fonction de l'horloge
python3 - banc.log "$VARIANTE" <<'PY'
import re, sys
pts = []
for l in open(sys.argv[1], errors="replace"):
    m = re.search(r"^(\d+) .*?\bt\s*=\s*([0-9.Ee+-]+)", l)
    if m and ("step" in l or "TIME" in l):
        try: pts.append((int(m.group(1)), float(m.group(2))))
        except ValueError: pass
U = 5.0227287900823e6 / 3.15576e7   # an par unité de temps code
if len(pts) < 2:
    print(sys.argv[2], ": pas assez de points", pts[:3]); sys.exit()
w0, t0 = pts[0]; w1, t1 = pts[-1]
# on écarte les 3 premières minutes (démarrage, reconstruction des niveaux de pas)
apres = [p for p in pts if p[0] - w0 >= 180] or pts
wa, ta = apres[0]
print(f"{sys.argv[2]} : {len(pts)} points ; de t = {t0*U:.1f} à {t1*U:.1f} ans en {w1-w0} s ;"
      f" après 3 min : {(t1-ta)*U:.1f} ans en {w1-wa} s → {(t1-ta)*U/max(w1-wa,1)*3600:.1f} ans/h")
PY
grep -E "dtdrag|h>cs\*ts|dtforce|dtvisc" banc.log | tail -6
grep -A16 "| bin |" banc.log | tail -17
tail -5 banc.log
