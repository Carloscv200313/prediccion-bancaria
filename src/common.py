import csv,json,os
from pathlib import Path
from pyspark.sql import SparkSession, functions as F
BASE='hdfs://namenode:9000/bank'
OUT=Path('/workspace/artifacts')
CAT=['job','marital','education','default','housing','loan','contact','month','day_of_week','poutcome']
NUM=['age','pdays_value','previous','emp_var_rate','cons_price_idx','cons_conf_idx','euribor3m','nr_employed','was_previously_contacted']
RAW_NUM=['age','duration','campaign','pdays','previous','emp_var_rate','cons_price_idx','cons_conf_idx','euribor3m','nr_employed']
def spark(app):
 s=(SparkSession.builder.appName(app).config('spark.hadoop.dfs.replication','1').config('spark.sql.shuffle.partitions','4').config('spark.default.parallelism','4').getOrCreate());s.sparkContext.setLogLevel('WARN');return s
def js(name,obj):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,indent=2,ensure_ascii=False,default=str))
def table(name,rows):
 rows=[r.asDict() if hasattr(r,'asDict') else r for r in rows]
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 if not rows:p.write_text('');return
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def export(df,path):
 # Spark writes the complete data; only copy its one output part to the local deliverable.
 target=f'{BASE}/exports/{path}'
 df.coalesce(1).write.mode('overwrite').option('header',True).csv(target)
 fs=df.sparkSession._jvm.org.apache.hadoop.fs.FileSystem.get(df.sparkSession._jsc.hadoopConfiguration())
 # Explicit HDFS URI, since the driver default filesystem need not be HDFS.
 uri=df.sparkSession._jvm.java.net.URI(BASE)
 fs=df.sparkSession._jvm.org.apache.hadoop.fs.FileSystem.get(uri,df.sparkSession._jsc.hadoopConfiguration())
 for st in fs.listStatus(df.sparkSession._jvm.org.apache.hadoop.fs.Path(target)):
  if st.getPath().getName().startswith('part-'):
   dest=OUT/path;dest.parent.mkdir(parents=True,exist_ok=True)
   fs.copyToLocalFile(False,st.getPath(),df.sparkSession._jvm.org.apache.hadoop.fs.Path(str(dest)),True)
