#!/usr/bin/env bash
# Run an isolated reproduction using a copied workspace and separate Docker volumes.
set -u
cd "$(dirname "$0")/.."
root_dir="$PWD"
proof_dir="$root_dir/artifacts/evidence/reproduction_run"
cd "$proof_dir/workspace"
export COMPOSE_PROJECT_NAME=ta-bank-proof
export PS4='+ '
set -x
date -u
bash scripts/run_pipeline.sh
launcher_exit=$?
set +x
printf '%s\n' "$launcher_exit" > "$proof_dir/launcher_exit_code.txt"
if [ "$launcher_exit" -eq 0 ]; then
  set -x
  bash scripts/capture_evidence.sh
  python3 "$root_dir/scripts/show_evidence.py" finish --workspace .
  set +x
fi
touch "$proof_dir/capture_control/pipeline.done"
# The terminal remains open so its real display can be captured.
while [ ! -f "$proof_dir/capture_control/close_pipeline" ]; do sleep 1; done
exit "$launcher_exit"
