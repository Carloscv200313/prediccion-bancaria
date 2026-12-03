"""Prespecified sensitivity: LR regParam=.1, threshold=.5, last 20% by source order.
No hyperparameter/threshold selection on temporal test. Main selection is not used here.
"""
import time
from pyspark.sql import functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer,OneHotEncoder,VectorAssembler,StandardScaler
from pyspark.ml.classification import LogisticRegression
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from pyspark.ml.functions import vector_to_array
from common import *
s=spark('TA sensibilidad temporal fija');start=time.time();df=s.read.parquet(f'{BASE}/curated/contacts');n=df.count();boundary=int(n*.8)
test=df.filter(F.col('row_id')>boundary).cache();initial=df.filter(F.col('row_id')<=boundary)
train=initial.join(test.select('group_id').distinct(),'group_id','left_anti').cache()
prep=[StringIndexer(inputCol=c,outputCol=c+'_i',handleInvalid='keep',stringOrderType='alphabetAsc') for c in CAT]+[OneHotEncoder(inputCols=[c+'_i' for c in CAT],outputCols=[c+'_oh' for c in CAT]),VectorAssembler(inputCols=[c+'_oh' for c in CAT]+NUM,outputCol='raw_features'),StandardScaler(inputCol='raw_features',outputCol='features'),LogisticRegression(regParam=.1,elasticNetParam=0.,maxIter=100)]
model=Pipeline(stages=prep).fit(train);pred=model.transform(test).withColumn('score',vector_to_array('probability')[1]).cache()
counts={(r['label'],r['prediction']):r['count'] for r in pred.groupBy('label','prediction').count().collect()};tp=counts.get((1.,1.),0);fp=counts.get((0.,1.),0);fn=counts.get((1.,0.),0);tn=counts.get((0.,0.),0);total=tp+fp+fn+tn
m={'model':'LR fixed regParam 0.1','threshold':.5,'source_order_boundary':boundary,'initial_train':initial.count(),'train':train.count(),'excluded_train_overlapping_profiles':initial.count()-train.count(),'test':total,'test_yes':tp+fn,'TP':tp,'FP':fp,'FN':fn,'TN':tn,'accuracy':(tp+tn)/total,'precision':tp/(tp+fp) if tp+fp else 0,'recall':tp/(tp+fn),'f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0,'pr_auc':BinaryClassificationEvaluator(rawPredictionCol='score',metricName='areaUnderPR',numBins=0).evaluate(pred),'roc_auc':BinaryClassificationEvaluator(rawPredictionCol='score',metricName='areaUnderROC',numBins=0).evaluate(pred),'seconds':time.time()-start,'application_id':s.sparkContext.applicationId}
assert train.select('group_id').distinct().intersect(test.select('group_id').distinct()).count()==0
export(pred.select('row_id','label','score','prediction'),'metrics/predictions_temporal.csv');js('metrics/temporal_sensitivity.json',m);print('TEMPORAL_OK',m,flush=True);s.stop()
