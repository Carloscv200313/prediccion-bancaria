#!/usr/bin/env bash
set -euo pipefail
finish() {
 result=$?
 set +x
 printf '%s\n' "$result" > /home/carlos-calderon/Escritorio/Personal/BigData/TA/artifacts/evidence/reproduction_run/terminal/source.exit
 touch /home/carlos-calderon/Escritorio/Personal/BigData/TA/artifacts/evidence/reproduction_run/capture_control/source.ready
 while [ ! -f /home/carlos-calderon/Escritorio/Personal/BigData/TA/artifacts/evidence/reproduction_run/capture_control/source.close ]; do sleep 0.2; done
 exit "$result"
}
trap finish EXIT
cd /home/carlos-calderon/Escritorio/Personal/BigData/TA/artifacts/evidence/reproduction_run/workspace
export COMPOSE_PROJECT_NAME=ta-bank-proof
export PS4='+ '
set -x
date -u
python3 scripts/show_evidence.py source
