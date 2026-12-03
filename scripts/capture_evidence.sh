#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p artifacts/evidence
docker compose ps > artifacts/evidence/compose_ps.txt
docker compose exec -T namenode hdfs dfsadmin -report > artifacts/evidence/hdfs_report.txt
docker compose exec -T namenode hdfs dfs -ls -R /bank > artifacts/evidence/hdfs_files.txt
docker compose exec -T namenode hdfs fsck /bank -files -blocks > artifacts/evidence/hdfs_fsck.txt 2>&1
{
 date -u
 docker version --format 'Docker server {{.Server.Version}} client {{.Client.Version}}'
 docker compose version
 docker compose exec -T spark-client python3 --version
 docker compose exec -T spark-client java -version
 docker compose exec -T namenode hdfs version
 docker compose exec -T spark-client python3 -m pip freeze
 docker image inspect ta-bank-spark:3.5.1-v1 --format 'Spark built image {{.Id}}'
 uname -srmo
} > artifacts/evidence/versions.txt 2>&1
python3 - <<'PY'
import hashlib,json,pathlib
files=[pathlib.Path('compose.yaml'),pathlib.Path('Dockerfile'),pathlib.Path('requirements-docker.txt'),*pathlib.Path('src').glob('*.py'),*pathlib.Path('scripts').glob('*.py'),pathlib.Path('config/experiment.json')]
pathlib.Path('artifacts/evidence/code_sha256.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2))
PY
