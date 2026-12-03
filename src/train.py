import json,time,math
from pyspark.sql import functions as F
from pyspark.ml import Pipeline,PipelineModel
from pyspark.ml.feature import StringIndexer,OneHotEncoder,VectorAssembler,StandardScaler
from pyspark.ml.classification import LogisticRegression,RandomForestClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator
from pyspark.ml.functions import vector_to_array
from common import *
s=spark('TA validacion y prueba independiente');start=time.time();cfg=json.load(open('/workspace/config/experiment.json'))
df=s.read.parquet(f'{BASE}/curated/contacts');train=df.filter("split='train'").cache()
pr=BinaryClassificationEvaluator(labelCol='label',rawPredictionCol='score',metricName='areaUnderPR',numBins=0)
roc=BinaryClassificationEvaluator(labelCol='label',rawPredictionCol='score',metricName='areaUnderROC',numBins=0)
def pipeline(kind,param):
 prep=[StringIndexer(inputCol=c,outputCol=c+'_i',handleInvalid='keep',stringOrderType='alphabetAsc') for c in CAT]
 prep += [OneHotEncoder(inputCols=[c+'_i' for c in CAT],outputCols=[c+'_oh' for c in CAT],dropLast=True)]
 prep += [VectorAssembler(inputCols=[c+'_oh' for c in CAT]+NUM,outputCol='features_raw')]
 if kind=='LR':
  prep += [StandardScaler(inputCol='features_raw',outputCol='features',withMean=False,withStd=True),LogisticRegression(featuresCol='features',labelCol='label',regParam=param,maxIter=100,elasticNetParam=0.0)]
 else:prep += [RandomForestClassifier(featuresCol='features_raw',labelCol='label',seed=42,numTrees=30,maxDepth=int(param),maxBins=64)]
 return Pipeline(stages=prep)
def scores(model,data):return model.transform(data).withColumn('score',vector_to_array('probability')[1])
candidates=[('LR',p) for p in cfg['lr_regParam']]+[('RF',p) for p in cfg['rf_maxDepth']]
foldrows=[];averages=[]
for kind,param in candidates:
 cid=f'{kind}_{param}';scores_pr=[];scores_roc=[];t0=time.time()
 for fold in range(3):
  fit=train.filter(F.col('fold')!=fold);valid=train.filter(F.col('fold')==fold)
  assert fit.select('group_id').distinct().intersect(valid.select('group_id').distinct()).count()==0
  ft=time.time();model=pipeline(kind,param).fit(fit)
  pred=scores(model,valid).select('row_id','group_id','label','score').cache()
  a,b=pr.evaluate(pred),roc.evaluate(pred);scores_pr.append(a);scores_roc.append(b)
  foldrows.append({'candidate':cid,'model':kind,'parameter':param,'fold':fold,'pr_auc':a,'roc_auc':b,'train_n':fit.count(),'validation_n':pred.count(),'seconds':time.time()-ft})
  pred.write.mode('overwrite').parquet(f'{BASE}/validation/{cid}/fold{fold}');pred.unpersist()
  print('CV_FOLD',foldrows[-1],flush=True)
 avg={'candidate':cid,'model':kind,'parameter':param,'pr_auc_mean':sum(scores_pr)/3,'pr_auc_sd':(sum((a-sum(scores_pr)/3)**2 for a in scores_pr)/3)**.5,'roc_auc_mean':sum(scores_roc)/3,'seconds':time.time()-t0};averages.append(avg)
 table('metrics/cv_folds.csv',foldrows);table('metrics/cv_results.csv',averages)
# Select globally and within family using validation only. Freeze before reading test scores.
winner=max(averages,key=lambda x:x['pr_auc_mean']);best={kind:max([x for x in averages if x['model']==kind],key=lambda x:x['pr_auc_mean']) for kind in ['LR','RF']}
selected={};thresholdrows=[]
def metrics_from_counts(tp,fp,fn,tn):
 n=tp+fp+fn+tn;p=tp/(tp+fp) if tp+fp else 0;r=tp/(tp+fn) if tp+fn else 0;spec=tn/(tn+fp) if tn+fp else 0
 return {'n':n,'TP':tp,'FP':fp,'FN':fn,'TN':tn,'accuracy':(tp+tn)/n,'precision':p,'recall':r,'f1':2*p*r/(p+r) if p+r else 0,'specificity':spec,'balanced_accuracy':(r+spec)/2}
def countmetrics(pred,t):
 c={(r.label,r.pred):r['count'] for r in pred.withColumn('pred',(F.col('score')>=t).cast('double')).groupBy('label','pred').count().collect()}
 return metrics_from_counts(c.get((1.,1.),0),c.get((0.,1.),0),c.get((1.,0.),0),c.get((0.,0.),0))
for kind,item in best.items():
 oof=s.read.parquet(*[f'{BASE}/validation/{item["candidate"]}/fold{i}' for i in range(3)]).cache()
 for threshold in cfg['threshold_grid']:thresholdrows.append({'model':kind,'threshold':threshold,**countmetrics(oof,threshold)})
 chosen=max([x for x in thresholdrows if x['model']==kind],key=lambda x:(x['f1'],x['threshold']))
 selected[kind]={**item,'threshold':chosen['threshold'],'oof_f1':chosen['f1']};oof.unpersist()
js('metrics/selection_frozen.json',{'winner':winner['model'],'criterion':'mean 3-fold PR-AUC','models':selected,'configuration':cfg});table('metrics/threshold_validation.csv',thresholdrows)
# Test accessed for final evaluation, with both families already fixed.
test=df.filter("split='test'").cache();n_test=test.count();n_pos=test.filter('label=1').count();testrows=[];curves=[];interpret=[];subgroups=[]
for kind,item in selected.items():
 ft=time.time();model=pipeline(kind,item['parameter']).fit(train);fitseconds=time.time()-ft
 model.write().overwrite().save(f'{BASE}/models/{kind}')
 loaded=PipelineModel.load(f'{BASE}/models/{kind}');it=time.time()
 pred=scores(loaded,test).cache();assert pred.count()==n_test
 a,b=pr.evaluate(pred),roc.evaluate(pred)
 for op,t in [('default',.5),('validation_f1',item['threshold'])]:testrows.append({'model':kind,'operating_point':op,'threshold':t,**countmetrics(pred,t),'pr_auc':a,'roc_auc':b,'fit_seconds':fitseconds})
 export(pred.select('row_id','group_id','label','score').withColumn('prediction',(F.col('score')>=item['threshold']).cast('int')),f'metrics/predictions_{kind}.csv')
 # Curves for a compact plotting artifact, aggregated at every distinct test score.
 bins=pred.groupBy('score').agg(F.sum('label').alias('pos'),(F.count('*')-F.sum('label')).alias('neg')).orderBy(F.desc('score')).collect()
 tp=fp=0;curves.append({'model':kind,'threshold':1.00001,'recall':0.,'precision':1.,'fpr':0.})
 for row in bins:
  tp+=int(row.pos);fp+=int(row.neg);curves.append({'model':kind,'threshold':row.score,'recall':tp/n_pos,'precision':tp/(tp+fp),'fpr':fp/(n_test-n_pos)})
 for r in pred.withColumn('age_group',F.when(F.col('age')<30,'<30').when(F.col('age')<60,'30-59').otherwise('60+')).withColumn('pred',(F.col('score')>=item['threshold']).cast('double')).groupBy('age_group','label','pred').count().collect():subgroups.append({'model':kind,**r.asDict()})
 metadata=pred.schema['features_raw'].metadata['ml_attr']['attrs'];attrs=sorted([a for group in metadata.values() for a in group],key=lambda a:a['idx']);last=loaded.stages[-1]
 values=last.coefficients.toArray() if kind=='LR' else last.featureImportances.toArray()
 for attr,v in zip(attrs,values):interpret.append({'model':kind,'feature':attr['name'],'value':float(v)})
 js(f'metrics/model_{kind}.json',{'fitted_parameters':{p.name:v for p,v in last.extractParamMap().items()},'fit_seconds':fitseconds,'inference_and_evaluation_seconds':time.time()-it,'reload_prediction_count':n_test,'features':len(values)})
 table('metrics/test_metrics.csv',testrows);pred.unpersist()
baseline={'model':'AlwaysNo','operating_point':'baseline','threshold':1.0,**metrics_from_counts(0,0,n_pos,n_test-n_pos),'pr_auc':n_pos/n_test,'roc_auc':.5,'fit_seconds':0.}
testrows.append(baseline);table('metrics/test_metrics.csv',testrows);table('metrics/test_curves.csv',curves);table('metrics/interpretation.csv',interpret);table('metrics/age_groups.csv',subgroups)
js('metrics/training_run.json',{'seconds':time.time()-start,'spark_version':s.version,'application_id':s.sparkContext.applicationId,'winner_selected_without_test':winner['model'],'n_train':train.count(),'n_test':n_test,'test_positive':n_pos,'test_negative':n_test-n_pos,'model_reloaded':True})
print('TRAIN_OK',testrows,flush=True);s.stop()
