import json, os
from pyspark.sql import functions as F
from common import BASE, OUT, get_spark

spark = get_spark("ETL-BankMarketing")
os.makedirs(f"{OUT}/processed", exist_ok=True)
report = {}

# 1. EXTRACCION (HDFS raw)
df = spark.read.csv(f"{BASE}/raw/bank-additional-full.csv", header=True, inferSchema=True)
report["filas_raw"] = df.count()

# 2. LIMPIEZA
for c in df.columns:
    df = df.withColumnRenamed(c, c.replace(".", "_"))
cat_cols = [c for c, t in df.dtypes if t == "string"]
for c in cat_cols:
    df = df.withColumn(c, F.trim(F.col(c)))
df = df.dropDuplicates()
report["filas_sin_duplicados"] = df.count()

# 3. VALORES FALTANTES ("unknown" -> null -> moda)
feat_cat = [c for c in cat_cols if c not in ("y", "default")]
for c in feat_cat:
    df = df.withColumn(c, F.when(F.col(c) == "unknown", None).otherwise(F.col(c)))
report["nulos_por_columna"] = {c: df.filter(F.col(c).isNull()).count() for c in feat_cat}
modas = {}
for c in feat_cat:
    modas[c] = (df.filter(F.col(c).isNotNull()).groupBy(c).count()
                  .orderBy(F.desc("count")).first()[0])
df = df.fillna(modas)
report["modas_imputadas"] = modas

# 4. OUTLIERS (capping IQR)
report["outliers_cap"] = {}
for c in ["age", "campaign", "duration"]:
    q1, q3 = df.approxQuantile(c, [0.25, 0.75], 0.001)
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    n_out = df.filter((F.col(c) < lo) | (F.col(c) > hi)).count()
    df = df.withColumn(c, F.when(F.col(c) > hi, hi).when(F.col(c) < lo, lo).otherwise(F.col(c)))
    report["outliers_cap"][c] = {"lo": lo, "hi": hi, "n_outliers": n_out}

# 5. NUEVAS VARIABLES / TRANSFORMACION
meses = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]
df = (df
  .withColumn("contacted_before", (F.col("pdays") != 999).cast("int"))
  .withColumn("pdays", F.when(F.col("pdays") == 999, 0).otherwise(F.col("pdays")))
  .withColumn("prev_success", (F.col("poutcome") == "success").cast("int"))
  .withColumn("age_group", F.when(F.col("age") < 25, "joven")
                            .when(F.col("age") < 40, "adulto_joven")
                            .when(F.col("age") < 60, "adulto")
                            .otherwise("senior"))
    .withColumn("month_num", F.expr("array_position(array('jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'), month)").cast("int"))
  .withColumn("label", (F.col("y") == "yes").cast("double")))

report["filas_final"] = df.count()
report["balance_clases"] = {r["y"]: r["count"] for r in df.groupBy("y").count().collect()}

# 6. CARGA: parquet particionado por mes en HDFS + CSV procesado (entregable)
df.write.mode("overwrite").partitionBy("month").parquet(f"{BASE}/processed/bank_clean")
df.toPandas().to_csv(f"{OUT}/processed/bank_processed.csv", index=False)

with open(f"{OUT}/etl_report.json", "w") as f:
    json.dump(report, f, indent=2, ensure_ascii=False)
print(json.dumps(report, indent=2, ensure_ascii=False))
spark.stop()
