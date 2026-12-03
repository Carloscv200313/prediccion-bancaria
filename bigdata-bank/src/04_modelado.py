import os, json
import pandas as pd
from pyspark.sql import functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler, StandardScaler
from pyspark.ml.classification import LogisticRegression, RandomForestClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from pyspark.ml.tuning import ParamGridBuilder, CrossValidator
from common import BASE, OUT, get_spark

spark = get_spark("ML-BankMarketing")
os.makedirs(f"{OUT}/results", exist_ok=True)

df = spark.read.parquet(f"{BASE}/processed/bank_clean")

# Sin 'duration' (data leakage: solo se conoce tras la llamada)
cat = ["job", "marital", "education", "default", "housing", "loan", "contact",
       "month", "day_of_week", "poutcome", "age_group"]
num = ["age", "campaign", "pdays", "previous", "contacted_before", "prev_success",
       "emp_var_rate", "cons_price_idx", "cons_conf_idx", "euribor3m", "nr_employed"]

# Peso por clase (desbalance ~11% / 89%)
pos = df.filter("label = 1").count()
neg = df.count() - pos
df = df.withColumn("w", F.when(F.col("label") == 1, neg / pos).otherwise(1.0))

train, test = df.randomSplit([0.8, 0.2], seed=42)
train.cache()

prep = (
    [StringIndexer(inputCol=c, outputCol=f"{c}_i", handleInvalid="keep") for c in cat]
    + [OneHotEncoder(inputCols=[f"{c}_i" for c in cat], outputCols=[f"{c}_oh" for c in cat])]
    + [VectorAssembler(inputCols=[f"{c}_oh" for c in cat] + num, outputCol="features_raw")]
)

lr = LogisticRegression(featuresCol="features", labelCol="label", weightCol="w", maxIter=100)
rf = RandomForestClassifier(featuresCol="features_raw", labelCol="label", weightCol="w", seed=42)

pipes = {
    "LogisticRegression": (
        Pipeline(stages=prep + [StandardScaler(inputCol="features_raw", outputCol="features"), lr]),
        ParamGridBuilder().addGrid(lr.regParam, [0.0, 0.01, 0.1])
                          .addGrid(lr.elasticNetParam, [0.0, 0.5]).build()),
    "RandomForest": (
        Pipeline(stages=prep + [rf]),
        ParamGridBuilder().addGrid(rf.numTrees, [50, 100])
                          .addGrid(rf.maxDepth, [5, 10]).build()),
}

auc = BinaryClassificationEvaluator(labelCol="label", metricName="areaUnderROC")
rows, importances = [], {}

for name, (pipe, grid) in pipes.items():
    cv = CrossValidator(estimator=pipe, estimatorParamMaps=grid, evaluator=auc,
                        numFolds=3, seed=42, parallelism=2)
    model = cv.fit(train)
    pred = model.transform(test)

    c = {(r["label"], r["prediction"]): r["count"]
         for r in pred.groupBy("label", "prediction").count().collect()}
    tp, tn = c.get((1.0, 1.0), 0), c.get((0.0, 0.0), 0)
    fp, fn = c.get((0.0, 1.0), 0), c.get((1.0, 0.0), 0)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    rows.append({
        "modelo": name,
        "cv_auc_mejor": max(model.avgMetrics),
        "accuracy": (tp + tn) / (tp + tn + fp + fn),
        "precision": prec, "recall": rec,
        "f1": 2 * prec * rec / (prec + rec) if prec + rec else 0.0,
        "roc_auc": auc.evaluate(pred),
        "TP": tp, "FP": fp, "FN": fn, "TN": tn,
    })

    # Importancia de variables
    meta = pred.schema["features_raw"].metadata["ml_attr"]["attrs"]
    names = {a["idx"]: a["name"] for grp in meta.values() for a in grp}
    last = model.bestModel.stages[-1]
    vals = last.featureImportances.toArray() if name == "RandomForest" else abs(last.coefficients.toArray())
    importances[name] = (pd.DataFrame({"variable": [names[i] for i in range(len(vals))], "importancia": vals})
                           .sort_values("importancia", ascending=False))
    importances[name].to_csv(f"{OUT}/results/importancia_{name}.csv", index=False)
    model.bestModel.write().overwrite().save(f"{BASE}/models/{name}")

res = pd.DataFrame(rows).sort_values("roc_auc", ascending=False)
res.to_csv(f"{OUT}/results/comparacion_modelos.csv", index=False)
print(res.to_string(index=False))
print("Modelo final:", res.iloc[0]["modelo"])
spark.stop()
