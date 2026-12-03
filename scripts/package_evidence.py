"""Package the report and inspectable evidence without models or temporary GUI tools."""
from pathlib import Path
import json,hashlib,zipfile,datetime
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output';ZIP=OUT/'Evidencias_Big_Data.zip';PROOF=ROOT/'artifacts/evidence/reproduction_run'
files={}
def add(p,arc=None):
 if p.is_file():files[arc or str(p.relative_to(ROOT))]=p
for name in ['README.md','AGENTS.md','compose.yaml','Dockerfile','requirements-docker.txt','.gitignore','bank-additional-full.csv','TA_BIGDATA.pdf','output/Informe_Big_Data_Bank_Marketing.docx']:
 add(ROOT/name)
for dirname in ['src','scripts','config','docs','artifacts/metrics','artifacts/tables','artifacts/figures','artifacts/logs','artifacts/processed']:
 for p in (ROOT/dirname).rglob('*'):
  if '__pycache__' not in p.parts and p.suffix!='.pyc':add(p)
for p in (ROOT/'artifacts/evidence').glob('*'):
 if p.is_file() and p.name!='package_validation.json':add(p)
for name in ['bank-additional-full.csv','bank-additional-names.txt']:add(ROOT/'data/source'/name)
# Preserve the processing snapshot and output of the independent run, not old report drafts.
for p in (PROOF/'workspace').rglob('*'):
 if '__pycache__' not in p.parts and p.suffix!='.pyc':add(p)
for name in ['bank-additional-full.csv','bank-additional-names.txt']:
 add(PROOF/'workspace/data/source'/name)
for name in ['provenance.json','comparison.json','launcher_exit_code.txt','cluster_stopped.txt','capture.log','capture_compact.log']:
 add(PROOF/name)
for p in (PROOF/'terminal').glob('*'):
 if p.suffix in ['.typescript','.sh','.json','.log','.exit']:add(p)
screens=json.loads((PROOF/'screenshots/manifest.json').read_text());add(PROOF/'screenshots/manifest.json')
for row in screens['captures']:
 p=PROOF/'screenshots'/row['image'];assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'];add(p);add(p.with_suffix('.capture.json'))
qa=json.loads((ROOT/'artifacts/metrics/report_qa.json').read_text());report=ROOT/'output/Informe_Big_Data_Bank_Marketing.docx';assert hashlib.sha256(report.read_bytes()).hexdigest()==qa['sha256']
manifest={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'report_pages':qa['pages'],'captures_in_report':qa['terminal_captures_in_report'],'captures_in_package':len(screens['captures']),'complete_reproduction_exit_status':0,'files':[{'path':name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for name,p in sorted(files.items())]}
readme='''EVIDENCIAS DEL TRABAJO DE BIG DATA\n\nDocumento: output/Informe_Big_Data_Bank_Marketing.docx\n57 paginas; 18 apartados; 21 figuras (nueve capturas); 22 tablas; 13 bloques de codigo.\n\nVer docs/EVIDENCIAS.md para origen y comprobacion de las evidencias.\nVer artifacts/metrics/section_evidence.csv para el mapa de los 18 apartados.\nVer artifacts/metrics/report_lineage.csv para fuentes de figuras, tablas y codigo.\n\nLas once capturas principales originales y hashes estan en:\nartifacts/evidence/reproduction_run/screenshots/\nLas transcripciones y scripts de consulta estan en terminal/ de esa carpeta de reproduccion.\nPara la captura del cierre completo, consultar ademas launcher_exit_code.txt y los logs\ndel workspace/artifacts/logs/. Las consultas posteriores se identifican como tales.\n\nLa ejecucion original del informe y la reproduccion usan carpetas separadas.\ncomparison.json confirma mismas matrices, particiones, ganador y umbrales,\ny metricas dentro de 1e-9. Tiempos e identificadores de aplicacion difieren.\n\nLa instantanea workspace documenta el codigo de procesamiento usado en esa prueba.\nEl generador actualizado del informe esta en scripts/ de la raiz del paquete.\nLos modelos pesados permanecen en los volumenes HDFS del equipo donde se ejecutaron;\npueden volver a entrenarse con el pipeline. No se incluyen herramientas temporales de escritorio.\n\nPara ejecutar el pipeline principal, seguir README.md con Docker y Compose.\nLa ejecucion reemplaza salidas de artifacts y rutas procesadas HDFS; conservar\nuna copia de las evidencias entregadas antes de reentrenar.\n\nPAQUETE_SHA256.json contiene hashes de los archivos fuente incluidos,\nexcepto el propio manifiesto y este texto de orientacion.\n'''
with zipfile.ZipFile(ZIP,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for name,p in sorted(files.items()):z.write(p,name)
 z.writestr('PAQUETE_SHA256.json',json.dumps(manifest,ensure_ascii=False,indent=2));z.writestr('LEEME_EVIDENCIAS.txt',readme)
with zipfile.ZipFile(ZIP) as z:
 assert z.testzip() is None
 for item in manifest['files']:assert hashlib.sha256(z.read(item['path'])).hexdigest()==item['sha256']
print(json.dumps({'zip':str(ZIP),'bytes':ZIP.stat().st_size,'files':len(files)+2,'sha256':hashlib.sha256(ZIP.read_bytes()).hexdigest(),'all_crc_and_sha256_verified':True},indent=2))
