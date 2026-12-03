"""Genera el portal estático desde el Word y los agregados verificados; no entrena modelos."""
from pathlib import Path
import csv, json, re, shutil, hashlib
from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table
ROOT=Path(__file__).resolve().parent.parent
OUT=Path(__file__).resolve().parent/'dist'
for directory in ['assets','downloads','data']:
    (OUT/directory).mkdir(parents=True,exist_ok=True)
doc=Document(ROOT/'output/Informe_Big_Data_Bank_Marketing.docx')
chapters=[]; current=None; summary=[]; collecting=False; images=0; tables=0
for el in doc.element.body:
    if el.tag==qn('w:p'):
        p=Paragraph(el,doc); text=p.text.strip(); style=p.style.name
        if style=='Heading 1':
            title=text; n=re.match(r'^(\d+)\s',title)
            current={'id':'seccion-'+n[1] if n else 'extra-'+str(len(chapters)), 'title':title,'number':int(n[1]) if n else None,'blocks':[]}
            chapters.append(current)
        elif style=='Heading 2' and text=='Resumen del estudio': collecting=True
        if current is None:
            if collecting and text and style!='Heading 2': summary.append(text)
            continue
        if style=='Heading 1': continue
        blocks=current['blocks']
        blips=el.findall('.//'+qn('a:blip'))
        for blip in blips:
            rid=blip.get(qn('r:embed'))
            if not rid: continue
            part=doc.part.related_parts[rid]; images+=1
            ext=Path(str(part.partname)).suffix
            target=f'assets/figura-{images:02d}{ext}'
            (OUT/target).write_bytes(part.blob)
            blocks.append({'type':'image','src':target,'alt':'Figura del informe','caption':''})
        if not text: continue
        mono=any('Mono' in (r.font.name or '') for r in p.runs)
        if style=='Caption':
            if blocks and blocks[-1]['type']=='image':
                blocks[-1]['caption']=text; blocks[-1]['alt']=text
            else: blocks.append({'type':'caption','text':text})
        elif mono:
            if blocks and blocks[-1]['type']=='code': blocks[-1]['text']+='\n'+p.text.rstrip()
            else: blocks.append({'type':'code','text':p.text.rstrip()})
        else: blocks.append({'type':'heading' if style.startswith('Heading') else 'paragraph','text':text})
    elif el.tag==qn('w:tbl') and current is not None:
        table=Table(el,doc); rows=[[cell.text for cell in row.cells] for row in table.rows]
        current['blocks'].append({'type':'table','rows':rows}); tables+=1

def readcsv(rel):
    with (ROOT/rel).open(newline='',encoding='utf-8-sig') as f: return list(csv.DictReader(f))
names={'categories':'artifacts/tables/category_rates.csv','histograms':'artifacts/tables/histograms.csv','metrics':'artifacts/metrics/test_metrics.csv','thresholds':'artifacts/metrics/threshold_validation.csv','balance':'artifacts/tables/class_balance.csv','cv':'artifacts/metrics/cv_results.csv'}
data={key:readcsv(rel) for key,rel in names.items()}
for rel in names.values(): shutil.copy2(ROOT/rel,OUT/'data'/Path(rel).name)
for rel in ['artifacts/metrics/source_manifest.json','artifacts/metrics/quality_report.json','artifacts/metrics/validation_report.json','artifacts/metrics/section_evidence.csv','artifacts/metrics/report_lineage.csv']:
    shutil.copy2(ROOT/rel,OUT/'data'/Path(rel).name)
for name in ['Informe_Big_Data_Bank_Marketing.docx','Evidencias_Big_Data.zip']: shutil.copy2(ROOT/'output'/name,OUT/'downloads'/name)
shutil.copy2('/usr/share/fonts/truetype/lato/Lato-Regular.ttf',OUT/'assets/body.ttf')
shutil.copy2('/usr/share/fonts/truetype/lato/Lato-Bold.ttf',OUT/'assets/body-bold.ttf')
shutil.copy2('/usr/share/fonts/opentype/urw-base35/P052-Roman.otf',OUT/'assets/display.otf')
payload={'chapters':chapters,'summary':summary,'data':data}
(OUT/'report-data.js').write_text('window.REPORT = '+json.dumps(payload,ensure_ascii=False).replace('</','<\\/')+';\n',encoding='utf-8')
qa={'source':'output/Informe_Big_Data_Bank_Marketing.docx','sha256':hashlib.sha256((ROOT/'output/Informe_Big_Data_Bank_Marketing.docx').read_bytes()).hexdigest(),'sections':len([c for c in chapters if c['number']]),'chapters_with_annexes':len(chapters),'images':images,'tables':tables,'blocks':sum(len(c['blocks']) for c in chapters),'note':'Contenido extraído en orden del Word; sin entrenar ni alterar resultados.'}
(OUT/'data/site-build.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2))
print(json.dumps(qa,ensure_ascii=False))
