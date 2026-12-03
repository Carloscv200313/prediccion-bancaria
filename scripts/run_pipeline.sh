#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p artifacts/logs artifacts/evidence
docker compose up -d
ready=0
for attempt in $(seq 1 60); do
  if docker compose exec -T namenode hdfs dfsadmin -report 2>/dev/null | grep 'Live datanodes (1)' >/dev/null; then ready=1; break; fi
  sleep 3
done
if [ "$ready" != 1 ]; then echo 'HDFS not ready after 180 seconds' >&2; exit 1; fi
docker compose exec -T namenode hdfs dfsadmin -safemode wait
docker compose exec -T namenode hdfs dfs -mkdir -p /bank/raw
docker compose exec -T namenode hdfs dfs -put -f /source/bank-additional-full.csv /bank/raw/
for stage in etl_eda train temporal; do
  docker compose exec -T spark-client /opt/spark/bin/spark-submit \
    --master spark://spark-master:7077 --driver-memory 2g --executor-memory 2g \
    --conf spark.cores.max=2 --conf spark.executor.cores=2 \
    --conf spark.driver.host=spark-client --conf spark.driver.bindAddress=0.0.0.0 \
    /workspace/src/$stage.py >"artifacts/logs/$stage.log" 2>&1
done
docker compose ps > artifacts/evidence/compose_ps.txt
docker compose exec -T namenode hdfs dfsadmin -report > artifacts/evidence/hdfs_report.txt
docker compose exec -T namenode hdfs dfs -ls -R /bank > artifacts/evidence/hdfs_files.txt

docker compose exec -T spark-client python3 /workspace/src/plot_results.py > artifacts/logs/figures.log 2>&1
python3 scripts/verify_results.py > artifacts/logs/verification.log
