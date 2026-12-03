"""Independent arithmetic and integrity checks on exported Spark predictions."""
import csv,json,hashlib,math
from pathlib import Path
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parents[1];M=ROOT/'artifacts/metrics'
def read(name):return list(csv.DictReader((M/name).open()))
def j(name):return json.loads((M/name).read_text())
checks={};q=j('quality_report.json');src=j('source_manifest.json');selection=j('selection_frozen.json');run=j('training_run.json')
checks['Conteos reconciliados']=q['raw']==q['curated']+q['rejected']+q['removed']==41188
checks['Original oficial intacto']=hashlib.sha256((ROOT/'data/source/bank-additional-full.csv').read_bytes()).hexdigest()==src['official_sha256']
checks['Original recibido intacto']=hashlib.sha256((ROOT/'bank-additional-full.csv').read_bytes()).hexdigest()==src['local_sha256']
split=read('split_manifest.csv');groups=defaultdict(set)
for row in split:groups[row['group_id']].add(row['split'])
checks['Sin perfiles cruzados train test']=all(len(v)==1 for v in groups.values())
folds=defaultdict(set)
for row in split:
 if row['split']=='train':folds[row['group_id']].add(row['fold'])
checks['Sin perfiles cruzados entre folds']=all(len(v)==1 for v in folds.values())
checks['Doce ajustes de validación']=len(read('cv_folds.csv'))==12
checks['Ganador por validación']=max(read('cv_results.csv'),key=lambda x:float(x['pr_auc_mean']))['model']==selection['winner']
checks['Recarga de ambos pipelines']=all(j('model_'+k+'.json')['reload_prediction_count']==run['n_test'] for k in ['LR','RF'])
features=j('features.json');checks['Sin target duration ni campaign']=not set(['y','label','duration','campaign','split','fold','row_id','group_id'])&set(features['categorical']+features['numeric'])
testrows=read('test_metrics.csv');valid=True;identity=True;areas=True
for kind in ['LR','RF']:
 pred=read('predictions_'+kind+'.csv');ids=[r['row_id'] for r in pred];identity &= len(set(ids))==len(pred)==run['n_test'];valid &= all(float(r['label']) in [0,1] and 0<=float(r['score'])<=1 for r in pred)
 for row in [x for x in testrows if x['model']==kind]:
  threshold=float(row['threshold']);c=Counter((int(float(p['label'])),int(float(p['score'])>=threshold)) for p in pred);tp,fp,fn,tn=[c[k] for k in [(1,1),(0,1),(1,0),(0,0)]];n=sum(c.values())
  values={'accuracy':(tp+tn)/n,'precision':tp/(tp+fp) if tp+fp else 0,'recall':tp/(tp+fn),'f1':2*tp/(2*tp+fp+fn),'TP':tp,'FP':fp,'FN':fn,'TN':tn}
  valid &= all(math.isclose(float(row[k]),v,abs_tol=1e-12) for k,v in values.items())
 # Independent exact ROC and trapezoidal PR with ties grouped, Spark's numBins=0 convention.
 by_score=defaultdict(lambda:[0,0]);positives=sum(int(float(x['label'])) for x in pred);negatives=len(pred)-positives
 for x in pred:by_score[float(x['score'])][int(float(x['label']))]+=1
 tp=fp=0;prev_r=prev_f=0.;prev_p=None;roc=pr=0.
 for score,(nn,pp) in sorted(by_score.items(),reverse=True):
  tp+=pp;fp+=nn;r=tp/positives;fr=fp/negatives;p=tp/(tp+fp)
  if prev_p is None:prev_p=p
  roc+=(fr-prev_f)*(r+prev_r)/2;pr+=(r-prev_r)*(p+prev_p)/2
  prev_r,prev_f,prev_p=r,fr,p
 reference=next(x for x in testrows if x['model']==kind)
 areas &= math.isclose(roc,float(reference['roc_auc']),abs_tol=1e-10) and math.isclose(pr,float(reference['pr_auc']),abs_tol=1e-10)
checks['Predicciones y matrices consistentes']=bool(valid);checks['Identificadores únicos por modelo']=bool(identity);checks['Areas ROC y PR recalculadas']=bool(areas)
result={'checks':checks,'all_passed':all(checks.values()),'scope':'Main experiment; arithmetic independent of MLlib, no sklearn model fitting.'}
(M/'validation_report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False,indent=2));assert result['all_passed']
