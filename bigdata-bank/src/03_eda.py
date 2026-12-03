import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from pyspark.sql import functions as F
from common import BASE, OUT, get_spark

spark = get_spark("EDA-BankMarketing")
d = f"{OUT}/eda"
os.makedirs(d, exist_ok=True)

# Calidad de datos / faltantes en RAW ("unknown")
raw = spark.read.csv(f"{BASE}/raw/bank-additional-full.csv", header=True, inferSchema=True)
raw = raw.toDF(*[c.replace(".", "_") for c in raw.columns])
unk = raw.select([F.sum((F.col(c) == "unknown").cast("int")).alias(c)
                  for c, t in raw.dtypes if t == "string"]).toPandas().T
unk.columns = ["unknown"]
unk["pct"] = (unk["unknown"] / raw.count() * 100).round(2)
unk.to_csv(f"{d}/faltantes_unknown.csv")

# Estadisticos descriptivos (Spark)
df = spark.read.parquet(f"{BASE}/processed/bank_clean")
num = ["age", "duration", "campaign", "pdays", "previous", "emp_var_rate",
       "cons_price_idx", "cons_conf_idx", "euribor3m", "nr_employed"]
df.select(num).describe().toPandas().to_csv(f"{d}/descriptivos.csv", index=False)

pdf = df.select(num + ["y", "job", "month", "poutcome", "label"]).toPandas()

pdf[num].hist(bins=30, figsize=(16, 10))
plt.tight_layout(); plt.savefig(f"{d}/histogramas.png", dpi=130); plt.close()

fig, ax = plt.subplots(2, 5, figsize=(20, 8))
for a, c in zip(ax.ravel(), num):
    sns.boxplot(data=pdf, x="y", y=c, ax=a)
plt.tight_layout(); plt.savefig(f"{d}/boxplots.png", dpi=130); plt.close()

plt.figure(figsize=(10, 8))
sns.heatmap(pdf[num + ["label"]].corr(), annot=True, fmt=".2f", cmap="coolwarm")
plt.tight_layout(); plt.savefig(f"{d}/correlaciones.png", dpi=130); plt.close()

plt.figure(figsize=(5, 4))
sns.countplot(data=pdf, x="y"); plt.title("Balance de clases")
plt.tight_layout(); plt.savefig(f"{d}/balance_clases.png", dpi=130); plt.close()

for c in ["job", "month", "poutcome"]:
    t = pdf.groupby(c)["label"].mean().sort_values(ascending=False)
    plt.figure(figsize=(9, 4)); t.plot(kind="bar"); plt.ylabel("tasa de suscripcion")
    plt.title(f"Tasa de suscripcion por {c}")
    plt.tight_layout(); plt.savefig(f"{d}/tasa_{c}.png", dpi=130); plt.close()

spark.stop()
