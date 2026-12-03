import csv,json,time
from pyspark.sql import functions as F, types as T
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.stat import Correlation
from common import *
s=spark('TA ETL EDA auditado');start=time.time()
path=f'{BASE}/raw/bank-additional-full.csv'
lines=s.sparkContext.textFile(path).zipWithIndex()
header=next(csv.reader([lines.first()[0]],delimiter=';'))
cols=[c.replace('.','_') for c in header]
schema=T.StructType([T.StructField(c,T.StringType(),True) for c in cols]+[T.StructField('row_id',T.LongType(),False)])
def parse(pair):
 line,i=pair
 vals=next(csv.reader([line],delimiter=';'))
 if len(vals)!=21:raise ValueError('Invalid field count at row '+str(i))
 return tuple(vals)+(i,)
df=s.createDataFrame(lines.filter(lambda p:p[1]>0).map(parse),schema)
for c in cols:df=df.withColumn(c,F.trim(F.col(c)))
for c in RAW_NUM:df=df.withColumn(c,F.col(c).cast('double'))
df=df.withColumn('label',F.when(F.col('y')=='yes',1.0).when(F.col('y')=='no',0.0))
invalid=F.col('label').isNull()
for c in RAW_NUM:invalid=invalid|F.col(c).isNull()|F.isnan(c)
for c in CAT:invalid=invalid|F.col(c).isNull()|(F.length(F.col(c))==0)
invalid=invalid|(F.col('age')<0)|(F.col('duration')<0)|(F.col('campaign')<1)|(F.col('previous')<0)|(F.col('pdays')<0)
raw_count=df.count();bad=df.filter(invalid).cache();rejected=bad.count()
bad.write.mode('overwrite').parquet(f'{BASE}/rejected/contacts')
df=df.filter(~invalid).withColumn('was_previously_contacted',(F.col('pdays')!=999).cast('double')).withColumn('pdays_value',F.when(F.col('pdays')==999,0.0).otherwise(F.col('pdays')))
# Group on the complete usable predictor profile; label and unavailable attributes cannot separate twins.
df=df.withColumn('group_id',F.sha2(F.to_json(F.struct(*[F.col(c) for c in CAT+NUM])),256))
bucket=F.pmod(F.xxhash64('group_id',F.lit(42)),F.lit(10000))
df=df.withColumn('split',F.when(bucket<2000,'test').otherwise('train')).withColumn('fold',F.pmod(F.xxhash64('group_id',F.lit(43)),F.lit(3)).cast('int')).cache()
n=df.count();exact_unique=df.select(cols).distinct().count()
q={'raw':raw_count,'curated':n,'rejected':rejected,'removed':0,'exact_duplicate_excess':n-exact_unique,'unknown':{},'nulls':{},'split_group_overlap':0,'retained_unknown':True,'outlier_capping':False}
quality=df.agg(*[F.sum(F.col(c).isNull().cast('int')).alias(c) for c in cols]).first().asDict();q['nulls']=quality
q['unknown']=df.agg(*[F.sum((F.col(c)=='unknown').cast('int')).alias(c) for c in CAT]).first().asDict()
q['pdays_previous_inconsistency']=df.filter(((F.col('pdays')==999)&(F.col('previous')==0))|((F.col('pdays')!=999)&(F.col('previous')>0))).count()
q['pdays_previous_other']=n-q.pop('pdays_previous_inconsistency')
q['conflicting_predictor_groups']=df.groupBy('group_id').agg(F.countDistinct('label').alias('n')).filter('n>1').count()
q['split_group_overlap']=df.filter("split='train'").select('group_id').distinct().intersect(df.filter("split='test'").select('group_id').distinct()).count()
assert n+rejected==raw_count and q['split_group_overlap']==0
assert 'duration' not in CAT+NUM and 'campaign' not in CAT+NUM
js('metrics/quality_report.json',q);js('metrics/schema.json',json.loads(df.schema.json()));js('metrics/features.json',{'categorical':CAT,'numeric':NUM,'excluded':['duration','campaign','y','label','row_id','split','fold','group_id']})
df.write.mode('overwrite').parquet(f'{BASE}/curated/contacts');export(df,'processed/bank_processed.csv')
export(df.select('row_id','group_id','split','fold','label'),'metrics/split_manifest.csv')
splits=df.groupBy('split','label').count().orderBy('split','label').collect();table('metrics/split_summary.csv',splits)
table('metrics/fold_summary.csv',df.filter("split='train'").groupBy('fold','label').count().orderBy('fold','label').collect())
# Global EDA is descriptive only; features and grids were fixed before these aggregates.
table('tables/class_balance.csv',df.groupBy('y').count().orderBy('y').collect())
table('tables/unknown.csv',[{'column':c,'count':v,'percent':v/n*100} for c,v in q['unknown'].items()])
stat=[];quant=[];hist=[]
for c in RAW_NUM:
 row=df.agg(F.count(c).alias('n'),F.mean(c).alias('mean'),F.stddev(c).alias('std'),F.min(c).alias('min'),F.max(c).alias('max')).first().asDict();row={'column':c,**row};a=df.approxQuantile(c,[.25,.5,.75],.001);row.update(zip(['q25','median','q75'],a));stat.append(row)
 lo,hi=row['min'],row['max'];width=(hi-lo)/30 if hi>lo else 1
 for r in df.groupBy(F.least(F.lit(29),F.floor((F.col(c)-lo)/width)).alias('bin'),'y').count().collect():hist.append({'column':c,'left':lo+r['bin']*width,'right':lo+(r['bin']+1)*width,'y':r['y'],'count':r['count']})
 for label in ['no','yes']:
  sub=df.filter(F.col('y')==label);v=sub.approxQuantile(c,[0.0,.25,.5,.75,1.0],.001);quant.append({'column':c,'y':label,**dict(zip(['min','q25','median','q75','max'],v))})
table('tables/descriptives.csv',stat);table('tables/histograms.csv',hist);table('tables/box_quantiles.csv',quant)
rates=[]
for c in CAT:
 for r in df.groupBy(c).agg(F.count('*').alias('n'),F.sum('label').alias('yes'),F.mean('label').alias('rate')).collect():rates.append({'column':c,'category':r[c],'n':r['n'],'yes':int(r['yes']),'rate':r['rate']})
table('tables/category_rates.csv',rates)
vec=VectorAssembler(inputCols=RAW_NUM,outputCol='v').transform(df)
m=Correlation.corr(vec,'v','pearson').first()[0].toArray()
table('tables/correlations.csv',[{'variable':c,**{d:float(m[i,j]) for j,d in enumerate(RAW_NUM)}} for i,c in enumerate(RAW_NUM)])
train=df.filter("split='train'")
table('tables/train_descriptives.csv',train.select(RAW_NUM).summary('count','mean','stddev','min','25%','50%','75%','max').collect())
js('metrics/etl_run.json',{'seconds':time.time()-start,'spark_version':s.version,'master':s.sparkContext.master,'application_id':s.sparkContext.applicationId,'partitions':df.rdd.getNumPartitions(),'executors':str(s.sparkContext._jsc.sc().getExecutorMemoryStatus().toString())})
print('ETL_EDA_OK',q,flush=True);s.stop()
