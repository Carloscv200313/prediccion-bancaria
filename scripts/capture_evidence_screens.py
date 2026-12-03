"""Capture real terminal windows showing commands and outputs of the independent run."""
import json,os,subprocess,time,shlex,hashlib,datetime
from pathlib import Path
root=Path(__file__).resolve().parents[1];proof=root/'artifacts/evidence/reproduction_run';work=proof/'workspace';session=json.loads((proof/'terminal/session.json').read_text())
deadline=time.monotonic()+600
while not (proof/'capture_control/pipeline.done').exists():
 if time.monotonic()>deadline:raise TimeoutError('Pipeline completion not recorded')
 time.sleep(1)
assert (proof/'launcher_exit_code.txt').read_text().strip()=='0','The complete launcher failed; inspect its logs.'
subprocess.run(['python3',str(root/'scripts/compare_reproduction.py')],check=True)
subprocess.run(['python3',str(root/'scripts/capture_terminal.py'),'--title','TA Evidence Pipeline','--output',str(proof/'screenshots/pipeline_finished.png')],check=True)
manifest=[{'phase':'pipeline','image':'pipeline_finished.png','type':'real terminal capture of complete launcher finishing','transcript_source':'workspace/artifacts/logs; launcher_exit_code.txt'}]
phases={
 'infra_compact':(34,["docker compose ps --format 'table {{.Service}}\\t{{.State}}\\t{{.Health}}'","docker compose exec -T namenode hdfs dfsadmin -report | sed -n '/^DFS Used:/p;/Under replicated/p;/Blocks with corrupt/p;/Missing blocks:/p;/Live datanodes/p'","docker compose exec -T namenode hdfs fsck /bank | sed -n '/Under-replicated blocks/p;/Missing blocks/p;/Corrupt blocks/p;/is HEALTHY/p'"]),
 'source':(28,['python3 scripts/show_evidence.py source']),
 'infra':(28,["docker compose ps --format 'table {{.Service}}\\t{{.State}}\\t{{.Health}}'","docker compose exec -T namenode hdfs dfsadmin -report | sed -n '1,14p;/Live datanodes/p'","docker compose exec -T namenode hdfs fsck /bank | sed -n '/Under-replicated blocks/p;/Missing blocks/p;/Corrupt blocks/p;/is HEALTHY/p'"]),
 'etl':(30,['python3 scripts/show_evidence.py etl']),
 'eda':(28,['python3 scripts/show_evidence.py eda']),
 'models':(28,['python3 scripts/show_evidence.py models','docker compose exec -T namenode hdfs dfs -ls /bank/models']),
 'cv':(29,['python3 scripts/show_evidence.py cv']),
 'validation':(33,['python3 scripts/verify_results.py']),
 'test':(25,['python3 scripts/show_evidence.py test']),
 'temporal':(25,['python3 scripts/show_evidence.py temporal'])
}
selected=os.environ.get('TA_EVIDENCE_PHASE')
if selected:
 phases={selected:phases[selected]}
 old=json.loads((proof/'screenshots/manifest.json').read_text())['captures']
 manifest=[x for x in old if x['phase'] not in [selected,'pipeline']]+manifest
for phase,(height,commands) in phases.items():
 ready=proof/f'capture_control/{phase}.ready';close=proof/f'capture_control/{phase}.close';status=proof/f'terminal/{phase}.exit';shell=proof/f'terminal/{phase}.sh'
 body=f'''#!/usr/bin/env bash
set -euo pipefail
finish() {{
 result=$?
 set +x
 printf '%s\\n' "$result" > {shlex.quote(str(status))}
 touch {shlex.quote(str(ready))}
 while [ ! -f {shlex.quote(str(close))} ]; do sleep 0.2; done
 exit "$result"
}}
trap finish EXIT
cd {shlex.quote(str(work))}
export COMPOSE_PROJECT_NAME=ta-bank-proof
export PS4='+ '
set -x
date -u
'''+ '\n'.join(commands)+'\n'
 shell.write_text(body)
 env=os.environ.copy();env.update({'DISPLAY':session['display'],'LD_LIBRARY_PATH':session['ld_library_path'],'LANG':'C.UTF-8'})
 title='TA Evidence '+phase
 cmd=[session['xterm'],'-T',title,'-fa','DejaVu Sans Mono','-fs','12','-fg','black','-bg','white','-geometry',f'100x{height}+0+0','-e','script','-q','-e','-c','bash '+shlex.quote(str(shell)),str(proof/f'terminal/{phase}.typescript')]
 terminal=subprocess.Popen(cmd,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 deadline=time.monotonic()+90
 while not ready.exists():
  if time.monotonic()>deadline or terminal.poll() is not None:raise RuntimeError('Terminal failed for '+phase)
  time.sleep(.2)
 assert status.read_text().strip()=='0',('Command failed in phase',phase)
 time.sleep(.3)
 target=proof/f'screenshots/{phase}.png'
 subprocess.run(['python3',str(root/'scripts/capture_terminal.py'),'--title',title,'--output',str(target)],check=True)
 close.touch();terminal.wait(timeout=15)
 manifest.append({'phase':phase,'image':target.name,'type':'real terminal window querying generated reproduction artifacts or executing a verification command','commands':commands,'raw_transcript':f'terminal/{phase}.typescript','sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
 print('CAPTURE_OK',phase,flush=True)
for entry in manifest:
 image=proof/'screenshots'/entry['image'];entry['sha256']=hashlib.sha256(image.read_bytes()).hexdigest()
(proof/'screenshots/manifest.json').write_text(json.dumps({'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'capture_method':'Real xterm windows on isolated task-owned Xvfb display, pixel capture via GDK; no redrawn output or generated terminal images.','captures':manifest},ensure_ascii=False,indent=2))
print('ALL_CAPTURES_OK',len(manifest),flush=True)
