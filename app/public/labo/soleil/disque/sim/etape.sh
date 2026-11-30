#!/usr/bin/env bash
# Une étape (≤ 6 h) de la simulation du disque, sur une machine GitHub.
#   ETAT=dossier PHANTOM=bin bash etape.sh
# $ETAT contient run/ (dernière sortie complète, .in, journaux) et extrait/ ; il passe
# d'une étape à la suivante comme artefact.
set -euo pipefail
ICI="$(cd "$(dirname "$0")" && pwd)"
: "${ETAT:?}" "${PHANTOM:?}" "${NP:=50000}" "${NPD:=25000}" "${NORB:=20}" "${TWALL:=005:00}"
mkdir -p "$ETAT/run" "$ETAT/extrait"
if [ -f "$ETAT/fini" ]; then echo "simulation déjà terminée : $(cat "$ETAT/fini")"; exit 0; fi

RUN="$ETAT/run" EXTRAIT="$ETAT/extrait" NP="$NP" NPD="$NPD" NORB="$NORB" TWALL="$TWALL" PHANTOM="$PHANTOM" bash "$ICI/lance.sh"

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
