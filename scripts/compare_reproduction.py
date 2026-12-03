"""Compare independent reproduction with the original report experiment."""
import csv,json,math,hashlib,datetime
from pathlib import Path
root=Path(__file__).resolve().parents[1];proof=root/'artifacts/evidence/reproduction_run';other=proof/'workspace/artifacts/metrics';main=root/'artifacts/metrics'
def j(p):return json.loads(p.read_text())
def rows(p):return list(csv.DictReader(p.open()))
checks={};checks['complete_launcher_exit_zero']=(proof/'launcher_exit_code.txt').read_text().strip()=='0'
checks['independent_verifier_passed']=j(other/'validation_report.json')['all_passed']
checks['same_source_content']=j(main/'source_manifest.json')['official_sha256']==j(other/'source_manifest.json')['official_sha256']
checks['same_quality_counts']=j(main/'quality_report.json')==j(other/'quality_report.json')
checks['same_splits']=(main/'split_manifest.csv').read_bytes()==(other/'split_manifest.csv').read_bytes()
# Split row ordering can differ although the assignments must be identical.
checks['same_splits']=sorted(rows(main/'split_manifest.csv'),key=lambda r:int(r['row_id']))==sorted(rows(other/'split_manifest.csv'),key=lambda r:int(r['row_id']))
a={(r['model'],r['operating_point']):r for r in rows(main/'test_metrics.csv')};b={(r['model'],r['operating_point']):r for r in rows(other/'test_metrics.csv')}
maxdiff=0.;counts=True;metrics=True
for key,x in a.items():
 y=b[key]
 counts &= all(x[c]==y[c] for c in ['n','TP','FP','FN','TN'])
 for c in ['threshold','accuracy','precision','recall','f1','pr_auc','roc_auc','specificity','balanced_accuracy']:
  diff=abs(float(x[c])-float(y[c]));maxdiff=max(maxdiff,diff);metrics &= math.isclose(float(x[c]),float(y[c]),abs_tol=1e-9)
checks['same_confusion_matrices']=counts;checks['same_test_metrics_within_1e_9']=metrics
checks['same_winner']=j(main/'selection_frozen.json')['winner']==j(other/'selection_frozen.json')['winner']
checks['same_selected_parameters_thresholds']=all(all(j(main/'selection_frozen.json')['models'][k][p]==j(other/'selection_frozen.json')['models'][k][p] for p in ['parameter','threshold']) for k in ['LR','RF'])
checks['twelve_cv_fits']=len(rows(other/'cv_folds.csv'))==12
checks['same_temporal_confusion']=all(j(main/'temporal_sensitivity.json')[k]==j(other/'temporal_sensitivity.json')[k] for k in ['train','test','TP','FP','FN','TN'])
fsck=(proof/'workspace/artifacts/evidence/hdfs_fsck.txt').read_text();checks['hdfs_healthy']='is HEALTHY' in fsck
result={'checks':checks,'all_passed':all(checks.values()),'maximum_metric_difference':maxdiff,'tolerance':1e-9,'verified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'project':'ta-bank-proof','note':'Original results remain the report source. Captures show this separately identified complete reproduction; runtimes and application IDs differ.'}
(proof/'comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps(result,ensure_ascii=False,indent=2));assert result['all_passed']
