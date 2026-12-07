#!/usr/bin/env bash
# Une étape (≤ 6 h) de la simulation du disque, sur une machine GitHub.
#   ETAT=dossier PHANTOM=bin bash etape.sh
# $ETAT contient run/ (dernière sortie complète, .in, journaux) et extrait/ ; il passe
# d'une étape à la suivante comme artefact.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
: "${ETAT:?}" "${PHANTOM:?}" "${NP:=50000}" "${NPD:=25000}" "${NORB:=20}" "${TWALL:=005:00}"
mkdir -p "$ETAT/run" "$ETAT/extrait"
if [ -n "${NORB_FIN:-}" ] && [ -f "$ETAT/run/disque.in" ]; then
  # prolongation : nouvelle durée totale, NORB_FIN orbites de la planète extérieure (68,8 UA, 570 ans)
  python3 - "$ETAT/run/disque.in" "$NORB_FIN" <<'EOF'
import re, sys
f, n = sys.argv[1], float(sys.argv[2])
s = open(f).read()
t_orb = 2 * 3.141592653589793 * 68.8 ** 1.5 / (1.0 + 0.00095) ** 0.5
s = re.sub(r"(?m)^(\s*tmax\s*=\s*)\S+", lambda m: m.group(1) + f"{n * t_orb:.6g}", s)
open(f, "w").write(s); print("tmax =", n * t_orb)
EOF
  rm -f "$ETAT/fini"
fi
if [ -f "$ETAT/fini" ]; then echo "simulation déjà terminée : $(cat "$ETAT/fini")"; exit 0; fi

RUN="$ETAT/run" EXTRAIT="$ETAT/extrait" NP="$NP" NPD="$NPD" NORB="$NORB" TWALL="$TWALL" PHANTOM="$PHANTOM" MODELE="${MODELE:-disque.setup}" \
  DTMAX="${DTMAX:-}" RKILL="${RKILL:-}" ECART_AN="${ECART_AN:-0}" bash "$ICI/lance.sh"

python3 - "$ETAT" <<'EOF'
import json, re, sys
d = sys.argv[1]
b = [json.loads(l) for l in open(f"{d}/extrait/bilan.jsonl")]
tmax = float(re.search(r"(?m)^\s*tmax\s*=\s*(\S+)", open(f"{d}/run/disque.in").read()).group(1))
t = b[-1]["t_an"]; tmax_an = tmax * 5.0227287900823e6 / 3.15576e7
fin = t >= 0.999 * tmax_an
print(f"t = {t:.0f} ans sur {tmax_an:.0f} ; terminé : {fin}")
if fin:
    open(f"{d}/fini", "w").write(f"t = {t:.0f} ans\n")
EOF
du -sh "$ETAT"
