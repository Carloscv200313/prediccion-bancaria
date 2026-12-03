#!/usr/bin/env bash
set -euo pipefail

docker compose up -d --build

# HDFS listo
docker compose exec -T namenode hdfs dfsadmin -safemode wait
until docker compose exec -T namenode hdfs dfsadmin -report | grep -q "Live datanodes (1)"; do sleep 3; done

# Ingesta: local -> HDFS (capa raw)
docker compose exec -T namenode bash -c "
  hdfs dfs -mkdir -p /bigdata/bank/raw /bigdata/bank/processed /bigdata/bank/models &&
  hdfs dfs -put -f /data/raw/bank-additional-full.csv /bigdata/bank/raw/ &&
  hdfs dfs -ls -R /bigdata"

# Pipeline Spark
for s in 02_etl 03_eda 04_modelado; do
  docker compose exec -T spark-client spark-submit \
    --master spark://spark-master:7077 \
    --conf spark.driver.host=spark-client \
    --conf spark.driver.bindAddress=0.0.0.0 \
    /workspace/src/$s.py
done
