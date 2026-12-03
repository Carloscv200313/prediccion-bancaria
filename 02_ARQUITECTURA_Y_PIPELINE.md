# 02 — Arquitectura y procesamiento Big Data

## Diseño técnico propuesto
Batch local con Docker Compose. HDFS (NameNode y DataNode; segundo DataNode opcional si los recursos lo permiten), Spark standalone (master y worker; segundo worker opcional), contenedor cliente/driver con Python y PySpark compatibles. Fijar versiones compatibles de Java, Hadoop, Spark y Python y documentarlas tras probar. HDFS replication=1 si hay un solo DataNode; no afirmar tolerancia a fallos real en un único equipo.

```mermaid
flowchart LR
 A[UCI CSV] --> B[HDFS raw]
 B --> C[PySpark ETL]
 C --> D[HDFS curated Parquet]
 D --> E[EDA]
 D --> F[MLlib training]
 F --> G[Modelos y métricas]
 E --> H[Informe y artículo]
 G --> H
```

Modelo conceptual: registro de contacto asociado a atributos de cliente, campaña, contexto macroeconómico y respuesta. Modelo lógico: una tabla de hechos plana con estos grupos de atributos; no simular relaciones con entidades sin claves reales. Modelo físico: CSV original, Parquet tipado y CSV procesado de entrega, con rutas, esquema y política de persistencia. Diseñar diagramas con nombres coherentes con el código.

## Estructura del repositorio
```
AGENTS.md
README.md
compose.yaml
Dockerfile
.env.example
config/project.yaml
scripts/download_data.sh
scripts/ingest.sh
scripts/run_pipeline.sh
src/etl.py
src/eda.py
src/train.py
src/evaluate.py
src/common.py
tests/
data/raw/                 # original local, fuera de Git si corresponde
data/processed/           # CSV exportado
artifacts/metrics/
artifacts/figures/
artifacts/models/
artifacts/logs/
docs/requirements/
docs/DECISIONS.md
docs/report/
```

HDFS: `/bank/raw/bank-additional-full.csv`, `/bank/curated/contacts`, `/bank/rejected/`, `/bank/output/`. Separar datos, métricas y modelos. Mantener volúmenes persistentes; no borrar HDFS automáticamente. Limitar puertos de UI a localhost. Definir healthchecks; distinguir servicio levantado de servicio listo.

## Fase A: entorno y adquisición
- Verificar Docker y Compose, memoria, CPU, espacio y compatibilidad de imágenes. Registrar `docker version`, `docker compose version`, `spark-submit --version` y `hdfs version`.
- Descargar desde UCI, descomprimir versión completa adicional, conservar documentación y licencia; calcular SHA-256 y tamaño del CSV. Registrar URL, fecha y dimensiones.
- Levantar servicios (`docker compose up -d`, `docker compose ps`), verificar NameNode y DataNode con `hdfs dfsadmin -report`, crear ruta y copiar CSV con `hdfs dfs -mkdir -p` y `hdfs dfs -put`. Adaptar comandos al nombre real de los servicios.
- Verificar lectura desde Spark mediante URI `hdfs://<namenode>:<puerto>/bank/raw/...` (usar nombres y puertos reales del Compose). Probar que driver y workers resuelven hosts y pueden leer HDFS. Capturar UIs y ejecución real, no imágenes simuladas.

## Fase B: ETL
1. Leer CSV con Spark (`header=true`, `sep=';'`, `quote='"'`), inicialmente como texto para detectar valores inválidos o usando esquema explícito con auditoría de parseo. Contabilizar registros corruptos y reconciliar entradas/salidas. Verificar las 21 columnas.
2. Normalizar nombres a snake_case, por ejemplo `emp.var.rate` → `emp_var_rate`, `nr.employed` → `nr_employed`. Guardar mapeo. Limpiar espacios, tipar enteros/decimales, normalizar categorías y target. No convertir unknown indiscriminadamente en nulos.
3. Auditar nulos, vacíos, unknown, valores fuera de rango, duplicados exactos y conflictos. No borrar duplicados automáticamente: pueden ser contactos diferentes. Documentar criterio y realizar sensibilidad si afectan resultados. No permitir duplicados exactos repartidos entre entrenamiento y prueba cuando se identifiquen; agrupar por huella de atributos sin target si es necesario y documentar el impacto.
4. Validar `y` en {yes,no}; filas inválidas a cuarentena con causa. Crear `label` (yes=1.0/no=0.0); conservar `y` para auditoría, no como predictor.
5. Manejar `pdays=999` como ausencia de contacto previo: crear `was_previously_contacted` y variable de días con valor especial explícito o imputación entrenada; documentar semántica y verificar consistencia con `previous`.
6. Conservar `duration` en curated para análisis descriptivo auditado, excluir en features principales. No eliminar outliers válidos por regla automática; justificar cualquier tratamiento.
7. Escribir Parquet y CSV procesado con cabecera. Evitar demasiadas particiones pequeñas; exportar un CSV único solo si la entrega lo necesita y el tamaño lo permite. Guardar esquema, conteos y resumen de calidad antes/después.

## Fase C: EDA
Generar tablas y gráficos reproducibles desde agregaciones Spark:
- Distribución de `y`, conteos y porcentajes por clase.
- Estadística descriptiva de numéricas (media, mediana, desviación, cuartiles, min/max), histogramas y boxplots por clase.
- Frecuencias de categorías y proporciones de yes por ocupación, educación, préstamos, contacto, mes y resultado previo; incluir denominadores para evitar conclusiones con grupos pequeños.
- Matriz de correlación de numéricas (Pearson o Spearman justificado), revisar colinealidad macroeconómica; no inferir causalidad.
- Calidad: nulos, unknown, duplicados, valores especiales y transformaciones.
- Evitar usar el conjunto test para tomar decisiones de selección de features o hiperparámetros. EDA global descriptiva claramente separada de EDA para modelado, que usa train.

## Evidencias y pruebas
Exportar `quality_report.json`, `schema.json`, tablas CSV agregadas, figuras PNG con títulos, ejes y fuentes, logs y capturas reales del cluster. Verificar conteo origen=curated+cuarentena+eliminaciones justificadas; esquema y dominios válidos; integridad del original; lectura/escritura HDFS; ejecución de una tarea Spark en worker. Medir tiempo de ejecución y particiones si se desea comparar configuración, sin prometer aceleración con datos pequeños.
