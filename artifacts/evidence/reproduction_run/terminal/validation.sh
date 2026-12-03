#!/usr/bin/env bash
set -euo pipefail
finish() {
 result=$?
 set +x
 printf '%s\n' "$result" > /home/carlos-calderon/Escritorio/Personal/BigData/TA/artifacts/evidence/reproduction_run/terminal/validation.exit
 touch /home/carlos-calderon/Escritorio/Personal/BigData/TA/artifacts/evidence/reproduction_run/capture_control/validation.ready
 while [ ! -f /home/carlos-calderon/Escritorio/Personal/BigData/TA/artifacts/evidence/reproduction_run/capture_control/validation.close ]; do sleep 0.2; done
 exit "$result"
}
trap finish EXIT
cd /home/carlos-calderon/Escritorio/Personal/BigData/TA/artifacts/evidence/reproduction_run/workspace
export COMPOSE_PROJECT_NAME=ta-bank-proof
export PS4='+ '
set -x
date -u
python3 scripts/verify_results.py
