"""Read-only terminal views of real experiment artifacts, never substitute execution."""
import argparse,csv,json,hashlib,datetime
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('phase',choices=['source','etl','eda','cv','models','test','temporal','finish']);p.add_argument('--workspace',default='.');a=p.parse_args();w=Path(a.workspace).resolve();base=w/'artifacts';m=base/'metrics'
print('Consulta UTC:',datetime.datetime.now(datetime.timezone.utc).isoformat())
def j(name):return json.loads((m/name).read_text())
def rows(name):return list(csv.DictReader((m/name).open()))
def out(title,value):print(f'{title}: {value}')
if a.phase=='source':
 s=j('source_manifest.json')
 for k in ['url','retrieved_utc','official_bytes','rows','columns','separator','license','same_parsed_rows_in_order']:out(k,s[k])
 for name,key in [('data/source/bank-additional-full.csv','official_sha256'),('bank-additional-full.csv','local_sha256')]:
  digest=hashlib.sha256((w/name).read_bytes()).hexdigest();out(name+' SHA-256',digest);assert digest==s[key]
elif a.phase=='etl':
 x=j('quality_report.json');r=j('etl_run.json')
 for k in ['raw','curated','rejected','removed','exact_duplicate_excess','split_group_overlap','conflicting_predictor_groups']:out(k,x[k])
 out('Nulos por columna',x['nulls']);out('application_id',r['application_id']);out('master',r['master']);out('seconds',r['seconds'])
 for line in (base/'logs/etl_eda.log').read_text().splitlines():
  if line.startswith('ETL_EDA_OK'):out('Marca literal del log',line.split()[0])
elif a.phase=='eda':
 print((base/'logs/figures.log').read_text().strip());print('Tablas agregadas Spark:')
 for f in sorted((base/'tables').glob('*.csv')):print(f.name,f.stat().st_size,'bytes')
 print('Figuras PNG generadas:',len(list((base/'figures').glob('*.png'))))
 for r in rows('../tables/class_balance.csv'):out('Clase '+r['y'],r['count'])
elif a.phase=='cv':
 r=rows('cv_folds.csv');print('Candidato Fold PR-AUC   ROC-AUC   n_validacion')
 for x in r:print(f"{x['candidate']:9} {x['fold']:4} {float(x['pr_auc']):.6f} {float(x['roc_auc']):.6f} {x['validation_n']:>8}")
 out('Ajustes registrados',len(r));s=j('selection_frozen.json');out('Criterio',s['criterion']);out('Ganador',s['winner'])
 for name,x in s['models'].items():out(name+' parametro / umbral',(x['parameter'],x['threshold']))
elif a.phase=='models':
 for name in ['LR','RF']:
  x=j('model_'+name+'.json');out(name+' features',x['features']);out(name+' reload_prediction_count',x['reload_prediction_count']);out(name+' fit_seconds',x['fit_seconds'])
 out('Exclusiones',j('features.json')['excluded']);out('application_id',j('training_run.json')['application_id'])
elif a.phase=='test':
 print('Modelo Operacion       TP   FP   FN   TN   Precision Recall    F1     PR-AUC')
 for x in rows('test_metrics.csv'):
  print(f"{x['model']:8} {x['operating_point']:13} {x['TP']:>4} {x['FP']:>4} {x['FN']:>4} {x['TN']:>4} {float(x['precision']):.4f} {float(x['recall']):.4f} {float(x['f1']):.4f} {float(x['pr_auc']):.4f}")
elif a.phase=='temporal':
 x=j('temporal_sensitivity.json')
 for k in ['model','threshold','train','excluded_train_overlapping_profiles','test','test_yes','recall','roc_auc','pr_auc','application_id']:out(k,x[k])
elif a.phase=='finish':
 x=j('validation_report.json')
 for k,v in x['checks'].items():out(k,v)
 out('all_passed',x['all_passed']);status=w.parent/'launcher_exit_code.txt'
 if status.exists():out('Exit status del lanzador completo',status.read_text().strip())
 for name in ['etl_run.json','training_run.json','temporal_sensitivity.json']:out(name+' app',j(name)['application_id'])
