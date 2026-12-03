#!/usr/bin/env bash
set -euo pipefail
finish() {
 result=$?
 set +x
 printf '%s\n' "$result" > /home/carlos-calderon/Escritorio/Personal/BigData/TA/artifacts/evidence/reproduction_run/terminal/infra_compact.exit
 touch /home/carlos-calderon/Escritorio/Personal/BigData/TA/artifacts/evidence/reproduction_run/capture_control/infra_compact.ready
 while [ ! -f /home/carlos-calderon/Escritorio/Personal/BigData/TA/artifacts/evidence/reproduction_run/capture_control/infra_compact.close ]; do sleep 0.2; done
 exit "$result"
}
trap finish EXIT
cd /home/carlos-calderon/Escritorio/Personal/BigData/TA/artifacts/evidence/reproduction_run/workspace
export COMPOSE_PROJECT_NAME=ta-bank-proof
export PS4='+ '
set -x
date -u
docker compose ps --format 'table {{.Service}}\t{{.State}}\t{{.Health}}'
docker compose exec -T namenode hdfs dfsadmin -report | sed -n '/^DFS Used:/p;/Under replicated/p;/Blocks with corrupt/p;/Missing blocks:/p;/Live datanodes/p'
docker compose exec -T namenode hdfs fsck /bank | sed -n '/Under-replicated blocks/p;/Missing blocks/p;/Corrupt blocks/p;/is HEALTHY/p'
