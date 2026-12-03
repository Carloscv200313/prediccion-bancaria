"""Build the academic Word report from verified Spark outputs and reviewed narrative."""
import csv,json,math,re,datetime
from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor,Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH,WD_TAB_ALIGNMENT,WD_TAB_LEADER
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from evidence_sections import insert as insert_evidence
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'artifacts';OUT=ROOT/'output';OUT.mkdir(exist_ok=True)
def load(name):return json.loads((A/'metrics'/name).read_text())
def rows(name):return list(csv.DictReader((A/name).open()))
def f(x,d=4):return f'{float(x):.{d}f}'
def pct(x):return f'{float(x)*100:.2f} %'
def integer(x):return f'{int(float(x)):,}'.replace(',',' ')
q=load('quality_report.json');run=load('training_run.json');sel=load('selection_frozen.json');etl=load('etl_run.json');source=load('source_manifest.json')
test=rows('metrics/test_metrics.csv');cv=rows('metrics/cv_results.csv');stats={r['column']:r for r in rows('tables/descriptives.csv')};rates=rows('tables/category_rates.csv');splits=rows('metrics/split_summary.csv');folds=rows('metrics/fold_summary.csv')
models={r['model']:r for r in test if r['operating_point']=='validation_f1'};win=sel['winner'];best=models[win];baseline=next(r for r in test if r['model']=='AlwaysNo');winner='Random Forest' if win=='RF' else 'regresión logística'
D=Document();section=D.sections[0];section.page_width=Inches(8.5);section.page_height=Inches(11);section.top_margin=Cm(2.2);section.bottom_margin=Cm(2.2);section.left_margin=Cm(2.5);section.right_margin=Cm(2.5);section.header_distance=Cm(.8);section.footer_distance=Cm(.8)
for name in ['Normal','Title','Subtitle','Heading 1','Heading 2','Heading 3','Caption']:
 st=D.styles[name];st.font.name='Times New Roman';st.font.color.rgb=RGBColor(0,0,0);st.font.size=Pt(12)
 st.paragraph_format.space_after=Pt(7);st.paragraph_format.line_spacing=1.15
D.styles['Title'].font.size=Pt(16);D.styles['Title'].font.bold=True
D.styles['Heading 1'].font.size=Pt(15);D.styles['Heading 1'].font.bold=True;D.styles['Heading 1'].paragraph_format.space_after=Pt(12)
D.styles['Heading 2'].font.size=Pt(12);D.styles['Heading 2'].font.bold=True
D.styles['Caption'].font.size=Pt(10);D.styles['Caption'].font.italic=True
D.styles['Normal'].paragraph_format.widow_control=True
# Remove inherited decorative title borders and theme font overrides.
for st in D.styles:
 for node in list(st.element.iter()):
  if node.tag==qn('w:pBdr'):node.getparent().remove(node)
  if node.tag==qn('w:rFonts'):
   for key in list(node.attrib):
    if 'Theme' in key:del node.attrib[key]
D.styles['Heading 2'].paragraph_format.space_before=Pt(12)
D.styles['Normal'].paragraph_format.line_spacing=1.2
footer=section.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
page=1;contents=[];figcount=0;tablecount=0;codecount=0;lineage=[];current_chapter=None;figure_numbers={}
def p(text,style=None):
 par=D.add_paragraph(text,style);par.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY if not style else None;return par
def h(text):D.add_heading(text,2)
def new(title,chapter=False,force=False):
 global page,current_chapter
 if chapter and current_chapter:
  insert_evidence(current_chapter,new,code,fig,p)
 if force or chapter or title in ['Índice del informe','Resumen del estudio','13 3 Sensibilidad con registros posteriores','Referencias técnicas y fuentes de implementación','4 2 Diccionario de variables','4 3 Calidad y representatividad','5 1 Servicios y recursos','16 2 Validez y limitaciones','6 1 Representación del modelo mediante código','7 1 Esquema lógico implementado con PySpark','8 1 Implementación del almacenamiento físico']:
  D.add_page_break();page+=1
 D.add_heading(title,1 if chapter else 2)
 if chapter:
  contents.append((title,page));current_chapter=title
def paras(text):
 for x in text.strip().split('\n\n'):p(x.strip())
def code(text,caption,sourcefile):
 global codecount
 codecount+=1
 cap=D.add_paragraph(f'Código {codecount}. {caption}','Caption')
 cap.paragraph_format.keep_with_next=True
 lines=text.strip('\n').splitlines()
 for i,line in enumerate(lines):
  par=D.add_paragraph();par.alignment=WD_ALIGN_PARAGRAPH.LEFT
  par.paragraph_format.space_before=Pt(0)
  par.paragraph_format.space_after=Pt(0 if i<len(lines)-1 else 6)
  par.paragraph_format.line_spacing=1.0
  par.paragraph_format.keep_with_next=True
  par.paragraph_format.keep_together=True
  run=par.add_run(line or ' ');run.font.name='DejaVu Sans Mono';run.font.size=Pt(8.5)
 note=D.add_paragraph('Fuente: '+sourcefile,'Caption')
 note.paragraph_format.keep_with_next=False
 lineage.append({'type':'code','number':codecount,'caption':caption,'source':sourcefile})
def table(headers,data,caption,sourcefile=None,widths=None):
 global tablecount
 tablecount+=1;cap=D.add_paragraph(f'Tabla {tablecount}. {caption}','Caption');cap.paragraph_format.keep_with_next=True
 t=D.add_table(rows=1,cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 if widths:
  for c,w in zip(t.columns,widths):c.width=Cm(w)
 for cell,txt in zip(t.rows[0].cells,headers):cell.text=str(txt)
 for row in data:
  for cell,txt in zip(t.add_row().cells,row):cell.text=str(txt)
 for i,row in enumerate(t.rows):
  trpr=row._tr.get_or_add_trPr();cant=OxmlElement('w:cantSplit');trpr.append(cant)
  if i==0:
   repeat=OxmlElement('w:tblHeader');trpr.append(repeat)
  for j,cell in enumerate(row.cells):
   if widths:cell.width=Cm(widths[j])
   cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   pr=cell._tc.get_or_add_tcPr();borders=OxmlElement('w:tcBorders')
   for edge in ['top','left','bottom','right']:
    e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');borders.append(e)
   pr.append(borders);sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'E7E9EB' if i==0 else 'FFFFFF');pr.append(sh)
   margins=OxmlElement('w:tcMar')
   for side in ['top','left','bottom','right']:
    e=OxmlElement('w:'+side);e.set(qn('w:w'),'65');e.set(qn('w:type'),'dxa');margins.append(e)
   pr.append(margins)
   for par in cell.paragraphs:
    par.paragraph_format.space_after=Pt(2);par.paragraph_format.line_spacing=1.0
    if j>0 and len(str(cell.text))<18:par.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in par.runs:r.font.size=Pt(10);r.bold=i==0
 if sourcefile:
  note=D.add_paragraph('Fuente: '+sourcefile,'Caption');note.paragraph_format.space_after=Pt(4);lineage.append({'type':'table','number':tablecount,'caption':caption,'source':sourcefile})
 return t

def fig(name,caption,sourcefile,width=6.0):
 global figcount
 figcount+=1;figure_numbers[name]=figcount;par=D.add_paragraph();par.alignment=WD_ALIGN_PARAGRAPH.CENTER;par.paragraph_format.keep_with_next=True
 if name.startswith('evidence_'):
  phase=name[len('evidence_'):]
  filename='pipeline_finished.png' if phase=='pipeline' else phase+'.png'
  asset=A/'evidence/reproduction_run/screenshots'/filename
 else:asset=A/'figures'/f'{name}.png'
 r=par.add_run();r.add_picture(str(asset),width=Inches(width))
 pic=r._r.xpath('.//wp:docPr')[0];pic.set('descr',caption)
 D.add_paragraph(f'Figura {figcount}. {caption}','Caption');D.add_paragraph('Fuente: '+sourcefile,'Caption')
 lineage.append({'type':'figure','number':figcount,'caption':caption,'asset':str(asset.relative_to(ROOT)),'source':sourcefile})
# Cover follows the supplied PDF.
for text in ['UNIVERSIDAD NACIONAL TECNOLÓGICA DE LIMA SUR','FACULTAD DE INGENIERÍA DE SISTEMAS COMPUTACIONALES','CARRERA PROFESIONAL DE INGENIERÍA DE SISTEMAS']:
 par=p(text);par.alignment=WD_ALIGN_PARAGRAPH.CENTER;par.runs[0].bold=True;par.paragraph_format.space_after=Pt(12)
logo=ROOT/'docs/assets/escudo_untels.png'
if logo.exists():
 par=D.add_paragraph();par.alignment=WD_ALIGN_PARAGRAPH.CENTER;par.add_run().add_picture(str(logo),height=Inches(1.45))
par=p('Predicción de suscripción de depósitos bancarios mediante Machine Learning','Title');par.alignment=WD_ALIGN_PARAGRAPH.CENTER
for text in ['Curso Big Data','DIRIGIDO POR EL DOCENTE','Myrna Manco Caycho','PRESENTADO POR LOS ESTUDIANTES','Calderón Vega Carlos Sebastián','Carruitero Pablo Ana Daniela','Custodio Martinez Alondra Janeth','Lopez Rodriguez Jesus Inocencio','Lozada Ñaupas Luis David','Villa El Salvador','2026']:
 par=p(text);par.alignment=WD_ALIGN_PARAGRAPH.CENTER;par.paragraph_format.space_after=Pt(9)
new('Índice del informe');toc_index=len(D.paragraphs)-1
# Filled after all chapter positions are known; entries are compact on one page.
toc_placeholder=[]
for _ in range(24):toc_placeholder.append(D.add_paragraph())
new('Resumen del estudio')
paras(f'''Se implementó un flujo batch reproducible para estudiar la respuesta a campañas de telemarketing bancario con Docker, Hadoop/HDFS y Apache Spark. Se utilizó Bank Marketing de UCI en su versión adicional completa: 41 188 contactos, 20 atributos de entrada y una respuesta binaria. Se verificaron la procedencia, la licencia CC BY 4.0 y la equivalencia de contenido del archivo recibido respecto de la distribución oficial. El volumen es moderado; el interés académico reside en la arquitectura distribuida y en la evaluación reproducible.

El procesamiento conservó todos los registros válidos, incluidas las categorías unknown y los duplicados exactos auditados. Para la predicción previa al contacto se excluyeron duration y campaign. Se separaron perfiles de predictores mediante huellas y hash determinista, con {integer(run['n_train'])} registros de entrenamiento y {integer(run['n_test'])} de prueba. Los perfiles idénticos permanecieron juntos, tanto entre conjuntos como entre folds. Los transformadores se ajustaron dentro de cada entrenamiento.

Se compararon regresión logística y Random Forest mediante tres folds y cuatro configuraciones, seleccionando por PR-AUC promedio. El modelo elegido fue {winner}. En prueba obtuvo PR-AUC {f(best['pr_auc'])} y ROC-AUC {f(best['roc_auc'])}. Con el umbral {f(best['threshold'],2)}, fijado con predicciones de validación, alcanzó precision {f(best['precision'])}, recall {f(best['recall'])} y F1 positivo {f(best['f1'])}. Estos resultados se refieren al test de este experimento y no acreditan eficacia comercial ni desempeño futuro.

La principal conclusión es que el pipeline permite identificar una fracción de los suscriptores que una línea base siempre negativa no detecta, con un costo de falsos positivos que requiere evaluación operativa. Se guardaron predicciones, métricas, configuraciones y modelos recargables en HDFS. Las limitaciones incluyen ausencia de identificación de cliente, dependencia temporal de los indicadores económicos y falta de validación externa o de una prueba de campaña prospectiva.''')
p('Palabras clave: marketing bancario, clasificación binaria, HDFS, Apache Spark, MLlib, validación, reproducibilidad.')
new('1 Introducción',True)
paras('''Los bancos emplean diversas estrategias para ofrecer sus productos financieros y captar clientes. Una de ellas es el telemarketing, mediante el cual los agentes contactan a personas para presentar productos como depósitos a plazo. Sin embargo, una llamada no garantiza la contratación. La planificación de estas campañas requiere comprender qué información histórica puede ayudar a ordenar los contactos sin confundir una asociación estadística con una causa de la decisión.

El análisis de datos permite examinar el perfil de los contactos, la historia de campañas y el contexto en que se ofreció el producto. El aprendizaje automático aporta modelos capaces de asignar un score a nuevos registros con una estructura semejante a la de entrenamiento. Ese score puede apoyar la priorización, siempre que los atributos estén disponibles antes de la decisión y la evaluación no utilice información del futuro.

Este trabajo estudia Bank Marketing, un conjunto público de campañas de una institución bancaria de Portugal. Se utiliza el archivo bank-additional-full.csv. Su documentación describe 41 188 registros ordenados por fecha entre mayo de 2008 y noviembre de 2010. Los datos disponibles son una versión reducida de la información del estudio original por razones de privacidad, por lo que los resultados de diferentes trabajos no son automáticamente equivalentes (Moro et al., 2014; Moro et al., conjunto de datos).

El proyecto combina Docker para definir el entorno, HDFS para almacenar las capas de datos y Spark para ejecutar ETL, agregaciones y modelos MLlib. Se presenta un ejercicio académico de procesamiento distribuido con volumen moderado. No se sostiene que estos pocos megabytes requieran un clúster por razones de capacidad ni que una ejecución distribuida sea necesariamente más rápida que una solución local.

El informe desarrolla el problema, los antecedentes, la descripción de datos, la arquitectura y los modelos conceptual, lógico y físico. A continuación explica ETL, EDA, construcción y ajuste de modelos, validación y comparación. Los resultados se interpretan junto con sus limitaciones para formular conclusiones y un plan de trabajo futuro. La evidencia de ejecución y los archivos fuente permiten revisar las afirmaciones del documento.''')
new('2 Planteamiento del problema',True)
h('2 1 Problema y pregunta de investigación')
paras('''Una campaña de telemarketing dispone de un número limitado de agentes, horas y contactos. Cuando una gran parte de las ofertas no termina en suscripción, el número de llamadas realizadas no basta para describir su efectividad. El problema analítico consiste en distinguir registros con distinta propensión observada a aceptar un depósito, utilizando información disponible antes de efectuar el contacto.

La pregunta del estudio es la siguiente: ¿qué capacidad de discriminación y de detección de suscriptores alcanzan la regresión logística y Random Forest, sin utilizar la duración de la llamada, bajo un protocolo reproducible de procesamiento con HDFS y Spark? El resultado buscado es una evaluación de clasificación, no una estimación causal del efecto de llamar ni una decisión de concesión de crédito.''')
h('2 2 Objetivos')
paras('''El objetivo general es implementar y evaluar un pipeline reproducible de almacenamiento, preparación y clasificación de los registros de marketing bancario en contenedores Docker, con HDFS y PySpark MLlib.

Los objetivos específicos son verificar la fuente y calidad de los datos; representar su estructura conceptual, lógica y física; ejecutar ETL y EDA mediante Spark; comparar una línea base con dos familias de clasificadores; ajustar hiperparámetros y umbrales con validación independiente del test; y documentar resultados, errores y restricciones de aplicación.

La hipótesis de trabajo establece que al menos un clasificador podrá recuperar suscriptores que la regla de predecir siempre no deja sin detectar. Esta hipótesis es deliberadamente limitada: detectar más positivos puede producir más falsos positivos. El juicio de utilidad requeriría conocer costos, capacidad de atención y beneficios, datos que no proporciona el conjunto público.''')
new('2 3 Delimitación y diseño del estudio')
paras('''La unidad observacional es un registro de contacto o campaña, según la estructura del archivo. No se asume que cada fila corresponde a una persona distinta: no existe un identificador fiable de cliente que permita verificar esa condición. Por ello, una separación por huella del perfil reduce la coincidencia exacta de atributos entre entrenamiento y prueba, pero no demuestra independencia entre todas las personas contactadas.

El momento de predicción se sitúa antes de un contacto planificado. Se supone que canal, mes y día de semana forman parte de la planificación. La disponibilidad operativa de los indicadores macroeconómicos debe auditarse antes de una implantación, incluyendo su fecha de publicación y eventuales revisiones. La variable duration se excluye porque solo se conoce al terminar la llamada. Campaign también se excluye como medida conservadora, ya que cuenta contactos de la campaña actual e incluye el último contacto.

El diseño es cuantitativo, observacional y retrospectivo. Se organiza como un ciclo de comprensión del problema, verificación de datos, preparación, modelado, evaluación y comunicación, compatible con una adaptación práctica de CRISP-DM. No se realizan intervenciones sobre clientes ni se incorporan datos privados de una organización. Tampoco se crean registros sintéticos para aumentar el volumen.

La tarea implementada es clasificación binaria de y. La regresión logística pertenece a esta tarea aunque su nombre incluya regresión. No se interpreta como un modelo de target continuo. Regresión numérica y clustering no forman parte del experimento presentado; podrían incorporarse con objetivos independientes si se amplía el alcance académico.

El alcance tecnológico es batch local: todos los servicios de procesamiento están definidos en Docker Compose y se ejecutan en un único equipo Ubuntu. Esto permite reproducir los nombres de servicio, rutas y dependencias, pero conserva un único punto físico de fallo. Los resultados estiman comportamiento dentro de una muestra histórica; no constituyen una garantía de generalización al Perú, al año 2026 o a otro banco.''')
new('3 Estado del arte',True)
h('3 1 Predicción de respuesta bancaria')
paras('''Moro, Cortez y Rita (2014) estudian la predicción del éxito de llamadas para vender depósitos mediante minería de datos. Su trabajo constituye el antecedente directamente relacionado con la fuente elegida y muestra el interés de incorporar información de contactos y contexto económico. La documentación de UCI advierte que la versión pública no contiene todos los atributos del estudio original. En consecuencia, este proyecto toma su planteamiento como antecedente, sin intentar reproducir ni atribuirse sus cifras de desempeño.

La contribución del presente trabajo se encuentra en la integración reproducible de HDFS, Spark y un protocolo de evaluación explícito. Se comparan dos familias con distinta capacidad de representación. La regresión logística ofrece una relación aditiva entre predictores y log-odds; Random Forest representa relaciones no lineales e interacciones mediante un conjunto de árboles. El trabajo de Breiman (2001) fundamenta esta segunda familia y su construcción a partir de árboles con aleatoriedad.

La elección de estos modelos responde a su disponibilidad en MLlib y a la posibilidad de examinar coeficientes o importancias. No se afirma que sean las únicas alternativas adecuadas ni que dominen a modelos no evaluados. Algoritmos como gradient boosting o redes neuronales quedan fuera de esta comparación para mantener una búsqueda pequeña y trazable con los recursos locales.''')
h('3 2 Evaluación con clases desbalanceadas')
paras('''Saito y Rehmsmeier (2015) explican las dificultades de interpretar curvas ROC en problemas con desequilibrio de clases y la utilidad de observar precisión y recall. Esta consideración sustenta el uso de PR-AUC como criterio primario, acompañado de ROC-AUC y métricas de la clase positiva. Una alta exactitud puede coexistir con una detección nula de suscriptores cuando predomina la clase negativa.

El estudio conserva la prevalencia observada y no balancea el test. Tampoco confunde el F1 ponderado de todas las clases con el F1 de yes. La matriz de confusión se conserva como evidencia que permite reconstruir los indicadores y revisar el tipo de error que produce cada punto de operación.''')
new('3 3 Reproducibilidad y procesamiento distribuido')
paras('''Kapoor y Narayanan (2023) analizan la fuga de información como una causa de resultados no reproducibles en investigación con aprendizaje automático. Su marco motiva tres controles concretos de este experimento: excluir atributos posteriores al evento, ajustar transformadores dentro de cada fold y reservar el test para la evaluación final. El mismo principio obliga a seleccionar el umbral con validación, pues también es una decisión aprendida a partir de datos.

Zaharia et al. (2012) presentan los RDD como una abstracción de cómputo distribuido y recuperación mediante linaje, que forma parte del fundamento de Spark. En este proyecto se emplean DataFrames y MLlib para la mayor parte del trabajo; se utiliza un RDD al principio para conservar una posición de fila estable del archivo original. Esta posición es un identificador técnico y no una identidad de cliente.

HDFS separa la gestión de metadatos del almacenamiento de bloques. El NameNode administra el espacio de nombres y el DataNode conserva los datos. En el entorno académico se utiliza un DataNode y replicación uno. Esta elección demuestra el flujo cliente-almacenamiento, sin proporcionar redundancia entre equipos ni alta disponibilidad (Apache Hadoop, 3.2.1).

Docker Compose declara servicios, redes y volúmenes. Sus verificaciones de salud permiten condicionar el arranque de clientes a la disponibilidad de servicios, aunque deben complementarse con comprobaciones específicas. Aquí, además de los healthchecks HTTP, se exige que HDFS reporte un DataNode activo antes de cargar el archivo (Docker, documentación de Compose).''')
table(['Fuente','Aporte al diseño','Aplicación'],[
('Moro et al. 2014','Caso de telemarketing bancario','Definición de y y contexto'),('Breiman 2001','Ensamble de árboles','Random Forest MLlib'),('Saito y Rehmsmeier 2015','Evaluación del desbalance','PR-AUC y recall positivo'),('Kapoor y Narayanan 2023','Prevención de fuga','Separación y ajuste por fold'),('Zaharia et al. 2012','Cómputo distribuido','Ejecución Spark')], 'Antecedentes y decisiones metodológicas',widths=[3.2,5.4,6.5])
new('4 Descripción de datos',True)
h('4 1 Fuente y adquisición')
paras('''La fuente es UCI Machine Learning Repository, conjunto Bank Marketing, DOI 10.24432/C5K306. Se descargó la distribución oficial bank+marketing.zip y, dentro de ella, bank-additional.zip. De este segundo archivo se conservaron bank-additional-full.csv y su diccionario bank-additional-names.txt. La ficha de UCI declara licencia Creative Commons Attribution 4.0 International. Se conserva la atribución a sus creadores y la referencia del estudio original.

La variante adicional completa es distinta de bank-full.csv y de bank-additional.csv, que es una muestra reducida. El diccionario dentro del ZIP especifica las 20 entradas y la respuesta, además del orden cronológico de la versión completa. Se utilizó ese diccionario para evitar mezclar definiciones de variantes: en la versión seleccionada, por ejemplo, pdays=999 representa ausencia del contacto previo descrito por la fuente.''')
table(['Propiedad','Valor comprobado'],[
('Archivo oficial','bank-additional-full.csv'),('Registros','41 188'),('Columnas','21 = 20 entradas + y'),('Bytes del original',integer(source['official_bytes'])),('Tamaño decimal',f(source['official_bytes']/1e6,6)+' MB'),('Tamaño binario',f(source['official_bytes']/1048576,6)+' MiB'),('Separador oficial','Punto y coma'),('Licencia','CC BY 4.0'),('Descarga UTC',source['retrieved_utc'])], 'Identificación del archivo de trabajo','artifacts/metrics/source_manifest.json',widths=[5.5,9.6])
p('El CSV recibido por el equipo usa comas y tiene 4 928 744 bytes. Una comparación con lectores CSV comprobó que sus filas y campos coinciden en el mismo orden con el original oficial. La diferencia de bytes corresponde a la representación; no se usó como evidencia de filas adicionales o perdidas.')
new('4 2 Diccionario de variables')
dictionary=[('age','Numérica','Edad'),('job','Categórica','Ocupación'),('marital','Categórica','Estado civil'),('education','Categórica','Escolaridad'),('default','Categórica','Incumplimiento crediticio'),('housing','Categórica','Préstamo hipotecario'),('loan','Categórica','Préstamo personal'),('contact','Categórica','Canal de contacto'),('month','Categórica','Mes del último contacto'),('day_of_week','Categórica','Día de semana del contacto'),('duration','Numérica','Duración en segundos; excluida'),('campaign','Numérica','Contactos campaña actual; excluida'),('pdays','Numérica','Días previos; 999 valor especial'),('previous','Numérica','Contactos de campañas anteriores'),('poutcome','Categórica','Resultado de campaña previa'),('emp.var.rate','Numérica','Variación del empleo trimestral'),('cons.price.idx','Numérica','Índice de precios mensual'),('cons.conf.idx','Numérica','Confianza del consumidor mensual'),('euribor3m','Numérica','Euribor a tres meses diario'),('nr.employed','Numérica','Indicador de empleados trimestral'),('y','Objetivo','Suscripción yes o no')]
table(['Campo original','Tipo conceptual','Definición'],dictionary,'Diccionario de la variante adicional completa','data/source/bank-additional-names.txt',widths=[3.5,3.3,8.3])
p('Los nombres con punto se normalizan a guion bajo en Spark. La respuesta se convierte explícitamente: yes=1.0 y no=0.0. Las unidades y periodicidades anteriores provienen del diccionario; no se inventan fechas individuales ni claves de cliente.')
new('4 3 Calidad y representatividad')
paras(f'''La lectura tipada conserva {integer(q['curated'])} registros y deriva {integer(q['rejected'])} a cuarentena. No se detectaron nulos en las 21 columnas del archivo aceptado. Esa ausencia no significa información completa: unknown representa valores categóricos desconocidos y debe distinguirse de un nulo de lectura. El campo default contiene {integer(q['unknown']['default'])} valores unknown; education contiene {integer(q['unknown']['education'])}.

Se identificaron {q['exact_duplicate_excess']} registros excedentes respecto de las filas distintas en las columnas originales. No se eliminaron automáticamente porque la ausencia de un identificador y de una fecha exacta impide concluir que sean errores. El criterio aplicado conserva la población recibida y agrupa perfiles idénticos para evitar que sus copias se repartan entre train y test.

La huella de agrupación se calcula sobre los predictores utilizados, excluyendo el target. Se encontraron {integer(q['conflicting_predictor_groups'])} grupos con más de una respuesta observada. Este resultado evidencia que un mismo perfil medido puede asociarse a desenlaces diferentes; no se modifica y para hacer los datos deterministas ni se fuerza una clasificación perfecta.

La población pertenece a una institución y un periodo histórico concretos. No se conoce el mecanismo completo de selección de las personas contactadas ni la exposición de quienes no aparecen en las campañas. La prevalencia de suscripción no representa necesariamente a toda la población bancaria. Tampoco se puede identificar cuántos individuos únicos están presentes.

Los indicadores económicos pueden compartir información temporal y mostrar colinealidad. Aunque sean útiles para ordenar contactos históricos, su transporte a otro periodo exige revisar disponibilidad, cambios de distribución y estabilidad. Se mantienen como predictores bajo el supuesto de que el contexto conocido está disponible al planificar el contacto; esta condición requiere auditoría antes de cualquier uso real.''')
p('SHA-256 del original oficial').alignment=WD_ALIGN_PARAGRAPH.LEFT
par=p(source['official_sha256']);par.alignment=WD_ALIGN_PARAGRAPH.LEFT;par.runs[0].font.name='DejaVu Sans Mono';par.runs[0].font.size=Pt(9)
p('La procedencia, fecha de adquisición y comparación de contenido están registradas en source_manifest.json; el hash fija exactamente el archivo usado para reproducir la ingestión.')
new('5 Arquitectura Big Data',True)
fig('arquitectura','Flujo batch implementado en Docker con almacenamiento HDFS y procesamiento Spark','compose.yaml; src/etl_eda.py; src/train.py',6.0)
paras('''La arquitectura separa almacenamiento, coordinación de tareas, ejecución y generación de artefactos. HDFS recibe el CSV original en la capa raw. El driver PySpark solicita recursos al master standalone y ejecuta tareas en el worker. El resultado tipado se escribe en Parquet curated y se reutiliza para EDA y entrenamiento. Los modelos se guardan en HDFS; métricas y figuras se exportan a una carpeta persistente accesible desde el equipo anfitrión.

El proyecto Compose se denomina ta-bank y utiliza su propia red. Los nombres de servicio actúan como nombres DNS dentro de los contenedores, por lo que Spark accede a hdfs://namenode:9000 sin depender de una dirección IP fija. Se preserva el aporte original en bigdata-bank y se mantiene la versión reproducida en los archivos de la raíz y src.

No se utiliza YARN para planificar Spark: el gestor es Spark standalone. Hadoop aporta HDFS. Esta distinción evita describir procesos de ResourceManager o NodeManager que no forman parte de la ejecución realizada. Tampoco se implementan streaming, microservicios o una aplicación web de predicción.''')
new('5 1 Servicios y recursos')
table(['Servicio','Responsabilidad','Configuración'],[('namenode','Metadatos HDFS','Hadoop 3.2.1, volumen persistente'),('datanode','Bloques HDFS','Un nodo, replicación 1'),('spark-master','Planificación standalone','Spark 3.5.1'),('spark-worker','Ejecución de tareas','2 cores, 3 GiB anunciados'),('spark-client','Driver PySpark','2 GiB driver; executor 2 GiB')],'Servicios de la configuración ejecutada','compose.yaml; scripts/run_pipeline.sh',widths=[3.4,5.0,6.7])
paras('''Se fijó la imagen base de Spark 3.5.1 con digest SHA-256 en Dockerfile y se añadieron dependencias Python con versiones explícitas. Los servicios HDFS utilizan las imágenes versionadas del proyecto Big Data Europe, que son imágenes de terceros y no imágenes oficiales de Apache. Sus identificadores y versiones efectivas se registran junto con la evidencia de ejecución. La compatibilidad HDFS/Spark se verificó mediante lectura, escritura y entrenamiento, además de consultar la documentación de los proyectos.

Las interfaces publicadas se enlazan a 127.0.0.1: NameNode en 19870, master en 18080, worker en 18081 y driver en 14040 durante la aplicación. No se inicia Jupyter ni se publican credenciales. Los volúmenes bank-name y bank-data persisten al detener los servicios; el reinicio no formatea HDFS.

El ejecutor usa dos cores y 2 GiB para mantener un consumo acotado en un equipo compartido. La asignación no representa una prueba de escalabilidad. Los tiempos incluyen la configuración local, cachés, planificación y concurrencia del anfitrión, y no deben extrapolarse a un clúster de varias máquinas.

Las verificaciones de salud comprueban disponibilidad de los servicios principales y el lanzador exige un DataNode activo. El reporte de HDFS permite revisar bloques y capacidad. La ejecución registrada en un worker constituye una evidencia más fuerte que la mera existencia de contenedores en estado Running.''')
new('6 Modelo conceptual',True)
fig('conceptual','Conceptos observados alrededor del registro de contacto','data/source/bank-additional-names.txt; src/common.py',6.0)
paras('''El concepto central es el registro de contacto de una campaña de marketing. A su alrededor se agrupan características del cliente, atributos del contacto, antecedentes de campañas y contexto macroeconómico. La respuesta observada indica si el contacto se asocia a una suscripción del depósito. El diagrama representa grupos semánticos del mismo registro; las flechas no son claves foráneas ni relaciones causales.

El perfil de cliente incluye edad, ocupación, estado civil y escolaridad, además de indicadores crediticios. La historia previa se describe mediante previous, pdays y poutcome. El contexto económico incorpora cinco indicadores compartidos por muchos registros. La información del contacto incluye canal, mes y día de semana. La duración forma parte de los datos descriptivos, pero queda fuera de la vista predictiva previa a la llamada.

No se construyen entidades Cliente, Banco o Campaña con identificadores inventados. El archivo no contiene claves que permitan mantener una relación verificable entre tablas de esas entidades. Una arquitectura conceptual adecuada respeta esa limitación y diferencia el dominio comercial deseable de lo que realmente mide la fuente.

El modelo podría ampliarse en un sistema operacional con claves auténticas de cliente y campaña, marcas de tiempo y registro de consentimiento. Esa ampliación requeriría otra fuente y controles de protección de datos; no está representada como trabajo ejecutado en este informe.''')
new('6 1 Representación del modelo mediante código')
paras(f'''El modelo conceptual expresa qué información describe un contacto y cómo se organiza su significado. Su representación principal es el diagrama. El siguiente código Mermaid documenta los mismos grupos y conexiones de la figura {figure_numbers["conceptual"]} en un formato de texto editable; no es un algoritmo de clasificación ni crea tablas o clientes.

Las flechas de perfil, planificación, historia y contexto indican información asociada al registro. La conexión hacia y representa la respuesta observada. Todas las columnas proceden de una misma tabla plana; no se les asignan cardinalidades ni claves foráneas que la fuente no permita verificar.''')
code((ROOT/'docs/models/conceptual.mmd').read_text(),
     'Representación declarativa del modelo conceptual',
     f'docs/models/conceptual.mmd; correspondencia con figura {figure_numbers["conceptual"]}')
paras('''Perfil del cliente agrupa age, job, marital, education, default, housing y loan. Contacto planificado agrupa contact, month y day_of_week. Historia previa incluye pdays, previous y poutcome; el contexto económico incluye los cinco indicadores macroeconómicos. La respuesta corresponde a y. Duration y campaign se conservan para descripción y auditoría, pero no pertenecen a la vista de predictores previa al contacto usada en este experimento.

La figura incluida en el informe se generó mediante la función diagram del archivo src/plot_results.py. El código Mermaid es una representación adicional del diseño, añadida para explicar su estructura; no se presenta como una ejecución nueva del procesamiento. El esquema lógico siguiente convierte estos conceptos en campos y tipos concretos.''')
new('7 Modelo lógico',True)
paras('''El modelo lógico implementado es una tabla plana de contactos. Se conservan los 21 campos originales y se añaden columnas técnicas y derivadas. Row_id es la posición del registro dentro del archivo oficial, obtenida antes de cualquier redistribución. Sirve para enlazar predicciones y datos procesados, pero no identifica personas ni convierte el conjunto en un historial individual.

Group_id es una huella SHA-256 del perfil de predictores. Se calcula sin y, label, duración ni campaña actual. Su finalidad es mantener el mismo perfil dentro de una partición. Como varias personas pueden compartir atributos, tampoco funciona como identificación de cliente. Split y fold registran decisiones experimentales reproducibles y no se utilizan como features.''')
table(['Grupo','Atributos o reglas','Tratamiento'],[('Origen','21 columnas de UCI','Preservación semántica'),('Normalización','emp_var_rate y otros nombres','Puntos a guion bajo'),('Respuesta','label','yes 1.0; no 0.0'),('Historia','was_previously_contacted','pdays distinto de 999'),('Historia','pdays_value','0 si pdays=999; indicador separado'),('Trazabilidad','row_id','Posición de fila original'),('Agrupación','group_id','Hash sin target'),('Experimento','split, fold','Hash con semillas 42 y 43')],'Campos derivados y controles del esquema lógico','src/etl_eda.py; artifacts/metrics/schema.json',widths=[3.1,6.0,6.0])
paras('''Las categorías unknown se preservan como un valor explícito. La codificación del objetivo no utiliza StringIndexer, por lo que la clase positiva no depende de la frecuencia de categorías. Los campos numéricos se almacenan como double para mantener una ruta homogénea hacia MLlib; los recuentos originales conservan su interpretación discreta.

Las reglas verifican el dominio del target, la ausencia de nulos después del casteo y valores negativos imposibles en los campos controlados. La cuarentena permite conservar registros rechazados sin mezclarlos con datos válidos. El esquema completo se exporta como JSON para contrastar futuras lecturas y detectar cambios de estructura.''')
new('7 1 Esquema lógico implementado con PySpark')
paras('''El esquema lógico se materializa en el DataFrame de Spark. El fragmento siguiente corresponde a la ingestión y al tipado del ETL; se han distribuido sus expresiones en varias líneas para facilitar su lectura. Las variables lines, header, RAW_NUM y la función parse se definen en el archivo completo. Se muestra el código en su contexto de uso, no como un programa independiente.''')
code('''cols = [c.replace('.', '_') for c in header]
schema = T.StructType(
    [T.StructField(c, T.StringType(), True) for c in cols]
    + [T.StructField('row_id', T.LongType(), False)]
)
df = s.createDataFrame(
    lines.filter(lambda p: p[1] > 0).map(parse), schema
)
for c in cols:
    df = df.withColumn(c, F.trim(F.col(c)))
for c in RAW_NUM:
    df = df.withColumn(c, F.col(c).cast('double'))
df = df.withColumn(
    'label',
    F.when(F.col('y') == 'yes', 1.0)
     .when(F.col('y') == 'no', 0.0)
)''', 'Esquema de lectura y conversión al esquema lógico',
     'src/etl_eda.py; RAW_NUM definido en src/common.py')
paras('''La lectura inicial usa StringType para conservar los valores antes de validar su conversión. Row_id es LongType y no admite nulos en ese esquema: representa la posición original. Las variables numéricas se convierten a double; las categorías permanecen como string. Label se deriva con correspondencia explícita yes=1.0 y no=0.0, para que la clase positiva no dependa del orden de frecuencia.

Después se aplican las reglas de aceptación y se crean los campos técnicos de la tabla 5. El esquema final realmente escrito, incluidas sus propiedades nullable y los tipos de split, fold y group_id, se conserva en artifacts/metrics/schema.json. Esa salida permite contrastar el diseño con la ejecución y no supone que declarar un tipo reemplace las comprobaciones de calidad del ETL.''')
new('8 Modelo físico',True)
table(['Ruta','Formato','Propósito'],[('/bank/raw/bank-additional-full.csv','CSV ;','Original oficial en HDFS'),('/bank/curated/contacts','Parquet','Tabla tipada reutilizable'),('/bank/rejected/contacts','Parquet','Cuarentena de lectura'),('/bank/validation','Parquet','Scores fuera de fold'),('/bank/models/LR y RF','PipelineModel','Transformadores y estimador'),('/bank/exports','CSV distribuido','Exportaciones generadas por Spark'),('artifacts/metrics','JSON y CSV','Resultados y manifiestos'),('artifacts/figures','PNG','Gráficos del informe')],'Organización física de almacenamiento','src/common.py; artifacts/evidence/hdfs_files.txt',widths=[6.3,3.1,5.7])
paras('''Las rutas HDFS utilizan el prefijo hdfs://namenode:9000. Raw conserva el CSV y curated almacena los valores tipados con sus columnas de auditoría. Parquet permite reutilizar el esquema sin repetir inferencias y facilita la lectura selectiva de columnas. No se aplica una partición física por mes al pequeño conjunto, para evitar una fragmentación innecesaria de archivos.

El número de particiones de shuffle se fija en cuatro y el procesamiento de lectura puede producir un número distinto según la operación. El manifiesto de ejecución registra las particiones efectivas. El CSV procesado se genera mediante la escritura de Spark y, por su volumen moderado, se consolida en una sola parte para su entrega local. No se recoge toda la tabla con toPandas.

El directorio artifacts se monta en el driver y sobrevive al ciclo de los contenedores. Los modelos permanecen en HDFS y se recargan durante la evaluación. Los volúmenes Docker de NameNode y DataNode son necesarios para preservar sus metadatos y bloques. El comando de parada recomendado evita eliminar volúmenes.

La capa física separa los resultados reproducidos de las salidas recibidas del compañero. Esto permite auditar cambios de protocolo sin sobrescribir la evidencia anterior ni presentar sus métricas como si provinieran del experimento corregido.''')
new('8 1 Implementación del almacenamiento físico')
paras('''El modelo físico especifica dónde y en qué formato se conservan los datos. Los siguientes extractos muestran su implementación con las variables y objetos del pipeline completo. La URI base se define en common.py; las escrituras pertenecen al ETL y export utiliza la función de escritura CSV de Spark descrita en ese archivo.''')
code('''BASE = 'hdfs://namenode:9000/bank'
path = f'{BASE}/raw/bank-additional-full.csv'
bad.write.mode('overwrite').parquet(
    f'{BASE}/rejected/contacts'
)
df.write.mode('overwrite').parquet(f'{BASE}/curated/contacts')
export(df, 'processed/bank_processed.csv')''',
     'Rutas y escritura de las capas físicas',
     'src/common.py y src/etl_eda.py; extractos con saltos de línea')
p('Parquet conserva la tabla tipada en HDFS. La cuarentena tiene una ruta independiente, aunque esta ejecución no rechazó registros. Overwrite sustituye las salidas de esas rutas al repetir el ETL; no modifica el CSV raw. El CSV local de entrega procede de una exportación escrita por Spark.')
code('''spark-client:
  volumes:
    - ./src:/workspace/src:ro
    - ./artifacts:/workspace/artifacts
    - ./data:/workspace/data
    - ./config:/workspace/config:ro

volumes:
  bank-name:
  bank-data:''', 'Montajes del driver y volúmenes persistentes',
     'compose.yaml; extracto del servicio spark-client y volúmenes globales')
p('Los montajes permiten acceder al código y conservar resultados fuera del contenedor. Bank-name y bank-data son volúmenes con nombre, montados por los servicios HDFS en sus respectivos directorios. El extracto conserva las partes relevantes; los demás servicios y opciones se consultan en compose.yaml.')
code('''docker compose exec -T namenode \\
  hdfs dfs -ls -R /bank
docker compose exec -T namenode \\
  hdfs dfsadmin -report''', 'Comprobación del almacenamiento implementado',
     'scripts/capture_evidence.sh; comandos mostrados en varias líneas')
p('Los resultados de estos comandos ya ejecutados están en artifacts/evidence/hdfs_files.txt y hdfs_report.txt. Permiten comprobar rutas y DataNode activo; fsck añade la revisión de bloques. Así se relaciona el diseño físico con evidencia del almacenamiento real.')
new('9 ETL',True)
h('9 1 Extracción y validación de lectura')
paras('''La extracción comienza con la descarga oficial y el registro de URL, fecha UTC, tamaño y SHA-256. El archivo se carga a HDFS desde un montaje de solo lectura. La ingestión usa el delimitador punto y coma del original oficial y conserva el orden inicial mediante textFile y zipWithIndex. Cada línea se analiza con el lector CSV; una longitud diferente de 21 campos provoca un error explícito. No se permite que un separador incorrecto convierta silenciosamente la fila en una sola columna.

Se crea un DataFrame inicial de cadenas con esquema definido y posición de origen. Se recortan espacios de los campos y se normalizan nombres. Las variables numéricas se convierten a double y se verifican valores nulos o NaN derivados del casteo. La respuesta y se valida antes de crear label. Este procedimiento distingue un registro aceptado de una lectura aparentemente exitosa con datos mal tipados.

Las comprobaciones incluyen edad y duración no negativas, campaign al menos uno, previous no negativo y pdays no negativo. Estas reglas son controles de consistencia del experimento; no constituyen una verificación exhaustiva de todos los dominios posibles. Los registros que incumplen se escriben en la ruta rejected. El código exige que entradas sea igual a curated más rechazados.

La tabla aceptada conserva los valores extremos observados. No se recorta edad con una regla IQR, porque una edad infrecuente puede ser válida. Tampoco se acorta duration para mejorar gráficos: se mantiene como evidencia descriptiva aunque no intervenga en el modelo. Una regla de tratamiento adicional exigiría justificación y ajuste exclusivamente dentro de entrenamiento cuando dependa de la distribución.''')
table(['Control','Resultado'],[('Entradas',integer(q['raw'])),('Curated',integer(q['curated'])),('Cuarentena',integer(q['rejected'])),('Eliminaciones','0'),('Excedentes duplicados exactos',str(q['exact_duplicate_excess'])),('Solapamiento de grupos train/test','0')],'Reconciliación de registros y separación','artifacts/metrics/quality_report.json',widths=[9.5,5.6])
new('9 2 Transformación y carga')
paras('''La transformación de pdays conserva el campo original y crea dos predictores: was_previously_contacted vale uno cuando pdays es distinto de 999, y pdays_value reemplaza 999 por cero. El indicador distingue la ausencia de contacto previo de un valor numérico cero. Se evita interpretar 999 como un número de días ordinario en el ensamblado de features.

El target se codifica de forma explícita. No se incorpora y ni label al vector de entrada. La duración permanece en curated para EDA y auditoría, pero no forma parte de la lista de predictores. La lista explícita en common.py y su exportación a features.json permiten revisar esta exclusión.

Después de crear la huella de perfil, se asigna test a los grupos cuyo hash cae en los primeros 2 000 de 10 000 buckets. El resto forma entrenamiento. Otra transformación hash, con una semilla distinta, asigna tres folds de entrenamiento. Como el reparto depende del perfil y de semillas constantes, no cambia por el orden de las particiones Spark. No se utiliza la etiqueta para definir el grupo.

La carga escribe Parquet curated, cuarentena y exportaciones CSV. Las estadísticas, el esquema, los conteos y los manifiestos se guardan por separado. Los indicadores categóricos para ML se ajustan después, dentro de cada pipeline de entrenamiento. Así, ETL no estima modas globales ni escalas a partir del futuro test.

El tiempo registrado para ETL y EDA fue de '''+f(etl['seconds'],1)+''' segundos en esta ejecución. Incluye múltiples acciones de auditoría y agregación. No se presenta como tiempo mínimo ni como benchmark; el objetivo fue producir evidencia reproducible y no optimizar la velocidad para un CSV pequeño.''')
p('La correspondencia entre etapas es: original verificado → raw HDFS → DataFrame tipado → reglas de calidad → derivados y asignaciones → Parquet → exportaciones. Los archivos quality_report.json, schema.json y split_manifest.csv documentan la transición y permiten reconciliar cada predicción con una fila de origen.')
new('10 EDA',True)
h('10 1 Distribución de respuesta y desconocidos')
fig('balance','Conteos y proporciones de la variable objetivo en el conjunto completo','artifacts/tables/class_balance.csv',5.8)
paras('''La clase no representa 36 548 registros y yes representa 4 640. La proporción positiva es 11.27 %, de modo que una regla que predijera no para todos los contactos lograría 88.73 % de exactitud global y recall positivo cero. Esta referencia orienta la evaluación: el objetivo de detectar suscriptores requiere examinar errores por clase y no solamente el total de aciertos.

El EDA global se utiliza para describir la fuente y comunicar sus características. Las listas de predictores, la búsqueda y el criterio de selección se fijaron en la configuración antes de entrenar. Las decisiones aprendidas, como los índices de categorías y las escalas, se estiman dentro de entrenamiento. Se conserva además una tabla descriptiva de train para permitir una revisión separada del conjunto empleado en modelado.''')
table(['Campo','Unknown','Porcentaje'],[(c,integer(v),pct(v/q['raw'])) for c,v in q['unknown'].items() if v], 'Valores categóricos desconocidos conservados','artifacts/tables/unknown.csv',widths=[6.5,4.3,4.3])
new('10 2 Distribuciones numéricas')
fig('distribuciones','Histogramas de edad, contactos, duración e historia previa sin recortes','artifacts/tables/histograms.csv',5.5)
paras('''La edad varía entre 17 y 98 años, con mediana aproximada de 38. La distribución presenta mayor concentración en edades adultas, aunque se conservan los extremos. No se interpreta una edad poco frecuente como error de captura sin evidencia externa.

Campaign tiene mediana dos y máximo 56, lo que describe una cola de contactos repetidos. Duration muestra mediana aproximada de 179 segundos y máximo 4 918 segundos. La cola hace que la media sea mayor que la mediana. Estas diferencias justifican reportar cuantiles y revisar gráficos, pero no determinan por sí solas un tratamiento de outliers.

Previous se concentra en cero: numerosos registros no aportan contactos de campañas anteriores. Los histogramas muestran conteos absolutos y las barras de no dominan por la prevalencia. No deben usarse sus alturas como si compararan tasas de suscripción entre clases del mismo tamaño. Duration y campaign permanecen aquí por su interés descriptivo, aunque no entran en el modelo principal.''')
table(['Variable','Media','Mediana','Mínimo','Máximo'],[(c,f(stats[c]['mean'],2),f(stats[c]['median'],2),f(stats[c]['min'],0),f(stats[c]['max'],0)) for c in ['age','duration','campaign','previous']], 'Resumen numérico de los campos representados','artifacts/tables/descriptives.csv',widths=[4.3,2.7,2.7,2.7,2.7])
new('10 3 Distribución por clase')
fig('cajas_clase','Cajas por clase con cuartiles y bigotes en los extremos observados','artifacts/tables/box_quantiles.csv',6.0)
paras('''Las cajas representan el primer cuartil, la mediana y el tercer cuartil por respuesta. En esta figura los bigotes llegan al mínimo y máximo observados; no representan el criterio de 1.5 veces el rango intercuartílico ni clasifican automáticamente puntos como anómalos. Los cuantiles se obtuvieron con approxQuantile de Spark y tolerancia de rango 0.001.

La comparación de edad permite observar si la concentración central difiere entre no y yes sin convertir intervalos etarios en reglas de aceptación. Las distribuciones comparten una parte importante de su rango, de manera que la edad por sí sola no separa de forma determinista a los suscriptores. Esta superposición es coherente con tratar la respuesta como una clasificación incierta y multivariable.

En duration se observa la distribución de un resultado del contacto que puede estar asociado a la suscripción. Esta asociación tiene interés descriptivo, pero su utilidad como predictor previo es inválida: el sistema no conoce la duración antes de llamar. Mantenerla fuera de features evita que una señal posterior al evento haga parecer más fácil la tarea real.

Conservar mínimos y máximos permite ver la distancia entre la caja central y la cola. Si se necesitara una vista ampliada del centro, debería mostrarse como una segunda escala claramente identificada, manteniendo el gráfico completo para no ocultar los extremos. No se cambian los registros para obtener una figura visualmente más compacta.''')
new('10 4 Diferencias entre categorías')
fig('tasas_job','Proporción de suscripción por ocupación con denominador de cada grupo','artifacts/tables/category_rates.csv',6.0)
paras('''La categoría student presenta 275 respuestas positivas entre 875 registros, una tasa de 31.43 %. Retired registra 434 entre 1 720, equivalente a 25.23 %. En blue-collar se observan 638 entre 9 254, aproximadamente 6.89 %. Estos valores describen contactos incluidos en campañas históricas; no expresan probabilidades universales de todas las personas de esas ocupaciones.

La lectura conjunta de tasa y tamaño evita sobrerrepresentar grupos pequeños. En education, por ejemplo, illiterate tiene solo 18 registros, cuatro positivos. Su porcentaje es muy sensible a cambios de pocas observaciones. No se utiliza este resultado para imponer reglas de exclusión de personas ni para derivar conclusiones causales sobre educación y suscripción.

Poutcome success concentra 894 positivos entre 1 373 registros, frente a 3 141 entre 35 563 en nonexistent. La historia previa se asocia con una respuesta distinta dentro de la muestra. Los denominadores y la selección histórica de campañas impiden concluir que obtener un resultado previo exitoso cause la siguiente suscripción.

Los meses reflejan campañas y contextos diferentes. Marzo tiene 546 registros y mayo 13 769; comparar sus tasas sin considerar esa composición sería incompleto. Las categorías temporales no prueban que mover cualquier contacto a otro mes produzca el cambio observado.''')
new('10 5 Correlaciones y lectura del contexto')
fig('correlacion','Correlaciones de Pearson entre variables numéricas originales','artifacts/tables/correlations.csv',5.8)
paras('''Los indicadores macroeconómicos presentan asociaciones fuertes entre sí. Una correlación alta puede reflejar que varios atributos describen el mismo periodo económico. Esta colinealidad complica atribuir una señal predictiva a un indicador aislado y puede volver inestables los coeficientes sin regularización.

La matriz utiliza Pearson y los valores numéricos originales. Pdays conserva 999 en esta visualización para auditar la codificación de origen; por tanto, su correlación no debe interpretarse como una relación lineal de días transcurridos ordinarios. El modelo utiliza pdays_value junto con el indicador de contacto previo.

Los coeficientes de correlación no son efectos causales y una matriz numérica no resume relaciones con variables categóricas. El análisis se complementa con frecuencias y tasas por categoría. Las decisiones de ajuste permanecen sujetas a validación; la matriz global describe la fuente y no se usa para elegir atributos mirando el test.''')
new('11 Construcción de modelos',True)
h('11 1 Línea base y familias comparadas')
paras('''La línea base predice no para todos los registros. No necesita ajuste y permite medir el costo de la desproporción de clases: obtiene muchos verdaderos negativos, pero ningún verdadero positivo. Su ROC-AUC de referencia es 0.5 y su referencia de PR es la prevalencia positiva; no se interpreta ese último valor como una curva de probabilidades informativas.

La regresión logística modela log-odds como una combinación lineal de los predictores codificados. La salida logística ofrece un score entre cero y uno. La regularización L2 reduce la magnitud de coeficientes y ayuda ante variables correlacionadas. No se presupone que la salida esté calibrada para otro banco o periodo. El umbral convierte el score en una etiqueta; cambiarlo modifica precision y recall aunque no altere el orden de scores.

Random Forest combina árboles de decisión. Cada árbol construye divisiones de variables y el conjunto agrega sus respuestas. Su capacidad para representar interacciones puede ser útil ante relaciones no aditivas, pero también exige limitar profundidad y complejidad. Se utilizan 30 árboles en todas las configuraciones de esta familia, para mantener un costo de cómputo acotado y hacer trazable el efecto de la profundidad.

Ambas familias se entrenan con el mismo conjunto, folds y lista de features. No se agregan duration ni campaign como ventajas particulares de un modelo. La comparación examina el mismo problema y la misma población de evaluación. No se comparan MAE o RMSE con F1 porque en este experimento no hay una tarea de regresión numérica.''')
table(['Elemento','Configuración común'],[('Target','label con yes=1.0'),('Categorías','10 predictores categóricos'),('Numéricas derivadas','9 predictores numéricos'),('Pesos de clase','No se aplican'),('Ajuste','Cada fold desde cero'),('Métrica de selección','PR-AUC promedio'),('Semillas','42 para partición y RF; 43 para folds')],'Contrato común de modelado','config/experiment.json; artifacts/metrics/features.json',widths=[5.1,10.0])
new('11 2 Preparación dentro de cada pipeline')
paras('''Cada variable categórica utiliza StringIndexer con orden alfabético y handleInvalid=keep. El modelo aprende las categorías de su subconjunto de entrenamiento; una categoría no vista en validación o test recibe tratamiento explícito en lugar de provocar un error o ser descartada. OneHotEncoder transforma esos índices en indicadores y evita interpretar números de categorías nominales como una escala ordenada.

VectorAssembler une los indicadores con las nueve entradas numéricas: age, pdays_value, previous, los cinco indicadores económicos y was_previously_contacted. El vector es explícito y se exporta su contrato de columnas. Para logística se aplica StandardScaler con desviación estándar y sin centrar, preservando la representación dispersa. En Random Forest se utiliza el vector sin escalado. La codificación one-hot es común a las dos familias para facilitar la comparación. El nivel reservado para valores no vistos del indexador es el nivel omitido por dropLast=True del encoder; unknown permanece como categoría observada. Los coeficientes no son contrastes simples frente a la categoría más frecuente.

StringIndexer, OneHotEncoder, StandardScaler y el estimador se incluyen en un objeto Pipeline. Cada ajuste de validación construye un pipeline nuevo. Las categorías, escalas y coeficientes de un fold no se reutilizan en otro. Así se evita que una transformación aproveche información de la porción que luego se evalúa como si fuera desconocida.

El experimento no aplica imputación porque los registros aceptados no contienen nulos numéricos, y las categorías desconocidas permanecen identificadas. Tampoco utiliza pesos de clase. Esta simplificación evita estimar proporciones con el test y permite estudiar el desbalance mediante PR-AUC y el ajuste de umbral. Comparar pesos correctamente calculados por fold constituye una extensión posible, no un tratamiento ejecutado.

Una vez seleccionados los parámetros dentro de cada familia, se ajusta el pipeline final con todo train y se guarda en HDFS. Se recarga PipelineModel y se produce la evaluación de test desde el modelo persistido. Esto verifica una ruta de inferencia reproducible con los mismos transformadores, en lugar de guardar solamente los parámetros del último clasificador.''')
p('Los coeficientes se interpretan sobre el vector escalado de logística. Los nombres exportados conservan la categoría codificada; las magnitudes no se comparan directamente con la importancia de impureza de Random Forest.')
new('12 Ajuste de hiperparámetros',True)
paras('''La búsqueda contiene cuatro configuraciones y tres folds por configuración, equivalentes a doce ajustes de validación. Para logística se prueban regParam 0.01 y 0.1 con elasticNetParam=0 y maxIter=100. Para Random Forest se prueban profundidades máximas cinco y ocho, con 30 árboles, maxBins=64 y semilla 42. La búsqueda se mantiene pequeña por los recursos locales; no se presenta como una optimización exhaustiva.

El criterio primario es el promedio de PR-AUC sobre los tres folds. Se registra también ROC-AUC y la desviación estándar poblacional de los tres resultados de PR-AUC como una descripción de variabilidad entre folds. Esa desviación no es un intervalo de confianza ni una prueba de significación. Cada combinación exporta su identificación, parámetros, tiempos y conteos de entrenamiento/validación.

La selección se realiza antes de calcular scores de test. Primero se elige la mejor configuración de cada familia; después se fija la familia ganadora por el mismo criterio. El archivo selection_frozen.json conserva estas decisiones y permite verificar que la tabla final de test no se utilizó para ordenar candidatos.''')
table(['Candidato','PR-AUC media','Desv. entre folds','ROC-AUC media'],[(r['candidate'],f(r['pr_auc_mean']),f(r['pr_auc_sd']),f(r['roc_auc_mean'])) for r in cv],'Comparación de configuraciones mediante validación','artifacts/metrics/cv_results.csv',widths=[4.1,3.6,3.8,3.6])
fig('validacion_cv','PR-AUC promedio de cada configuración y dispersión entre folds','artifacts/metrics/cv_results.csv',4.9)
new('12 1 Selección del umbral')
fig('umbrales','F1 positivo según umbral calculado con predicciones fuera de fold','artifacts/metrics/threshold_validation.csv',5.8)
paras('''El umbral por defecto 0.5 no tiene una justificación automática cuando interesa detectar una clase minoritaria. Para cada mejor configuración se reúnen las predicciones fuera de fold: cada registro de train recibe un score de un pipeline que no lo usó para ajustarse. Sobre estos scores se evalúa una rejilla de umbrales fijada en la configuración.

El criterio es maximizar F1 de yes. En caso de empate se favorece el umbral mayor. Esta elección asigna el mismo papel a precision y recall dentro de su media armónica, pero no representa un costo monetario ni una política comercial óptima. Si el banco tuviera un límite diario de llamadas o un costo de falso positivo, sería necesario otro objetivo.

La validación sirve para elegir el umbral y, por ello, el F1 fuera de fold obtenido en este mismo proceso no debe presentarse como una estimación final imparcial. La prueba independiente evalúa el punto de operación después de fijarlo. El informe muestra también el resultado con 0.5 para que se vea el cambio de compromiso entre errores sin volver a escoger usando el test.''')
table(['Familia','Parámetro elegido','Umbral','F1 fuera de fold'],[(k,str(v['parameter']),f(v['threshold'],2),f(v['oof_f1'])) for k,v in sel['models'].items()],'Decisiones fijadas antes de la prueba','artifacts/metrics/selection_frozen.json',widths=[3.1,4.6,2.5,4.9])
new('13 Validación',True)
h('13 1 Separación y controles de independencia')
table(['Conjunto','No','Yes','Total','Porcentaje yes'],[(name,integer(sum(int(r['count']) for r in splits if r['split']==name and float(r['label'])==0)),integer(sum(int(r['count']) for r in splits if r['split']==name and float(r['label'])==1)),integer(sum(int(r['count']) for r in splits if r['split']==name)),pct(sum(int(r['count']) for r in splits if r['split']==name and float(r['label'])==1)/sum(int(r['count']) for r in splits if r['split']==name))) for name in ['train','test']], 'Distribución real de la separación por grupos','artifacts/metrics/split_summary.csv',widths=[3.1,2.9,2.7,2.9,3.5])
paras('''La separación utiliza hash por perfil y aproxima la relación 80/20 sin imponer un tamaño exacto. No es una estratificación exacta por clase: se verifica después la distribución obtenida y se reportan sus proporciones. Este diseño mantiene perfiles coincidentes juntos y evita depender del orden de lectura de Parquet. Los tres folds siguen el mismo criterio de agrupación con una semilla distinta.

Se comprueba que la intersección de group_id entre train y test sea vacía, y que dentro de cada ajuste tampoco haya un grupo compartido entre el entrenamiento del fold y su validación. Un conflicto de etiqueta dentro de un grupo se conserva en el mismo conjunto; no se resuelve usando el target para separar filas.

La separación por perfil no sustituye una división por cliente auténtico. Puede haber contactos del mismo cliente con diferentes atributos que queden en conjuntos distintos. Tampoco es una validación temporal: mezcla periodos históricos y puede compartir regímenes económicos. Por ello, la evaluación principal describe generalización dentro de la distribución histórica agrupada y no equivale a predecir una campaña futura.''')
table(['Fold','No','Yes','Total'],[(i,integer(sum(int(r['count']) for r in folds if int(r['fold'])==i and float(r['label'])==0)),integer(sum(int(r['count']) for r in folds if int(r['fold'])==i and float(r['label'])==1)),integer(sum(int(r['count']) for r in folds if int(r['fold'])==i))) for i in range(3)],'Composición de los folds de entrenamiento','artifacts/metrics/fold_summary.csv',widths=[3.1,4.0,4.0,4.0])
new('13 2 Métricas y comprobaciones')
paras('''La matriz de confusión utiliza filas reales y columnas predichas en orden no, yes. TP representa un suscriptor detectado, FP un contacto marcado como suscriptor que no suscribió, FN un suscriptor no detectado y TN una respuesta negativa correctamente identificada. Las métricas por clase se calculan directamente a partir de esos recuentos.

Accuracy=(TP+TN)/N resume aciertos totales. Precision positiva=TP/(TP+FP) responde qué proporción de los contactos priorizados fue positiva. Recall positivo=TP/(TP+FN) mide cuántos suscriptores fueron detectados. F1=2TP/(2TP+FP+FN) resume el compromiso entre ambos. La especificidad es TN/(TN+FP) y balanced accuracy promedia recall y especificidad. Si un denominador es cero, el código devuelve cero en la métrica correspondiente en lugar de una división inválida.

ROC-AUC y PR-AUC usan scores continuos de la clase positiva, no las predicciones binarias. Se calculan con BinaryClassificationEvaluator de Spark y numBins=0 para no reducir la curva mediante bins. PR-AUC se identifica como el área producida por ese evaluador; no se renombra average precision, porque son convenciones diferentes de integración.

La verificación posterior reconstruye accuracy, precision, recall y F1 desde las predicciones exportadas y contrasta los resultados con las tablas. También comprueba el número de registros por modelo, el dominio binario de label, los límites del score y la ausencia de row_id repetidos en test. La prueba de recarga verifica que el pipeline persistido puede producir todas las predicciones esperadas.

No se calcula un intervalo de confianza poblacional ni se afirma significación estadística de las diferencias. Solo se dispone de una separación principal y los registros pueden tener dependencia temporal o de cliente. Presentar un intervalo que asumiera observaciones independientes sin revisar estas condiciones daría una precisión injustificada.''')
p('La validación incluye la integridad de los artefactos y la metodología. Un archivo CSV con métricas internamente consistentes no basta para demostrar que el protocolo fue correcto; se requiere conservar particiones, configuración y evidencia de ejecución.')
new('13 3 Sensibilidad con registros posteriores')
temporal=load('temporal_sensitivity.json')
paras(f'''Se ejecutó una comprobación temporal independiente del criterio de selección principal. Se fijó una regresión logística con regParam=0.1 y umbral 0.5, sin elegir esos valores con el periodo posterior ni reutilizar la familia ganadora para decidir esta configuración. Se utilizaron las primeras 32 950 posiciones como periodo inicial y las últimas 8 238 como prueba temporal, respetando el orden de la distribución oficial. La fuente aporta orden, mes y día de semana, pero no una fecha exacta por fila.

Para reducir coincidencias de perfil entre periodos se excluyeron {temporal['excluded_train_overlapping_profiles']} filas del entrenamiento inicial cuyos grupos también aparecían en el tramo posterior. Se entrenó entonces con {integer(temporal['train'])} registros. Los transformadores se ajustaron solo con este subconjunto, sin categorías ni escalas aprendidas del test temporal.

El periodo posterior contiene {integer(temporal['test_yes'])} positivos de {integer(temporal['test'])}, una prevalencia de {pct(temporal['test_yes']/temporal['test'])}. Es considerablemente distinta de la prueba principal. Con umbral 0.5, el recall fue {f(temporal['recall'])} y la ROC-AUC {f(temporal['roc_auc'])}. El resultado muestra la dificultad de transportar una configuración fija al tramo posterior; no demuestra por sí solo una degradación atribuible exclusivamente al tiempo, porque también cambian composición y diseño de evaluación.''')
table(['Indicador temporal','Resultado'],[(k,f(temporal[v])) for k,v in [('Accuracy','accuracy'),('Precision positiva','precision'),('Recall positivo','recall'),('F1 positivo','f1'),('ROC-AUC','roc_auc'),('PR-AUC','pr_auc')]],'Evaluación temporal de sensibilidad con configuración fija','artifacts/metrics/temporal_sensitivity.json',widths=[9.5,5.6])
p('PR-AUC depende de la prevalencia: su valor temporal no se compara directamente con el del test principal para declarar una mejora. Esta comprobación no es una evaluación temporal de Random Forest ni una selección de modelo de producción. Se conserva como evidencia de sensibilidad y refuerza la necesidad de validación futura con fechas e identidad verificables.')
new('14 Comparación de modelos',True)
paras(f'''La familia seleccionada por validación es {winner}, con PR-AUC promedio {f(sel['models'][win]['pr_auc_mean'])}. La selección no cambia después de observar el test. La tabla siguiente presenta los dos pipelines fijados y la línea base en la misma prueba. Los resultados dependen del umbral cuando se trata de métricas de etiqueta, mientras que las áreas de curvas permanecen asociadas al score.''')
table(['Modelo','Umbral','Precision','Recall','F1','PR-AUC'],[(r['model'],f(r['threshold'],2),f(r['precision']),f(r['recall']),f(r['f1']),f(r['pr_auc'])) for r in test if r['operating_point'] in ['validation_f1','baseline']], 'Comparación final con umbral elegido en validación','artifacts/metrics/test_metrics.csv',widths=[3.1,2.0,2.5,2.5,2.5,2.5])
table(['Modelo y operación','Accuracy','Balanced acc.','ROC-AUC'],[(r['model']+' '+('0.5' if r['operating_point']=='default' else 'validación' if r['operating_point']=='validation_f1' else 'base'),f(r['accuracy']),f(r['balanced_accuracy']),f(r['roc_auc'])) for r in test], 'Indicadores complementarios y efecto del umbral','artifacts/metrics/test_metrics.csv',widths=[5.0,3.3,3.5,3.3])
paras(f'''La exactitud de siempre-no es {pct(baseline['accuracy'])}, junto con recall cero. La comparación muestra por qué el criterio de selección se orientó a ranking y detección positiva. Una disminución de accuracy al bajar el umbral puede acompañar una recuperación de suscriptores; la conveniencia depende del costo de FP y FN.

Los resultados preliminares del compañero corresponden a otro protocolo: eliminaban duplicados, imputaban y recortaban globalmente, calculaban pesos antes de separar y elegían por test. No se mezclan sus cifras con las del experimento corregido ni se interpreta su diferencia como el efecto causal de una modificación aislada.''')
new('15 Resultados',True)
fig('curvas_test','Curvas ROC y PR calculadas con scores continuos sobre el test reservado','artifacts/metrics/test_curves.csv; test_metrics.csv',6.0)
paras(f'''El pipeline seleccionado alcanza ROC-AUC {f(best['roc_auc'])} y PR-AUC {f(best['pr_auc'])}. Estas medidas describen discriminación en la muestra de prueba; una curva situada por encima de la referencia indica que el orden de scores contiene información para recuperar positivos, pero no cuantifica beneficios financieros.

Con el umbral fijado de {f(best['threshold'],2)}, se obtuvieron {integer(best['TP'])} verdaderos positivos, {integer(best['FP'])} falsos positivos, {integer(best['FN'])} falsos negativos y {integer(best['TN'])} verdaderos negativos. El modelo marcó {integer(int(best['TP'])+int(best['FP']))} de los {integer(run['n_test'])} contactos como positivos. Entre ellos, la proporción de suscripción fue {pct(best['precision'])}; se recuperó {pct(best['recall'])} de los suscriptores presentes en test.

La referencia horizontal de la curva PR representa la prevalencia positiva del test, {pct(run['test_positive']/run['n_test'])}. La curva se construye recorriendo los scores distintos. La representación y el área de Spark pueden aplicar convenciones diferentes de unión visual; las cifras oficiales del experimento son las exportadas por el evaluador configurado.''')
new('15 1 Errores y perfiles de predicción')
fig('confusion','Matrices de confusión con umbrales fijados fuera del test','artifacts/metrics/test_metrics.csv',6.0)
paras(f'''Los falsos positivos representan contactos que el sistema priorizaría aunque su respuesta histórica sea no. Los falsos negativos son oportunidades positivas que quedarían fuera de la selección. El equilibrio obtenido para {winner} responde a maximizar F1 en validación, no a una restricción de llamadas impuesta por una empresa.

La proporción de contactos marcados como positivos es {pct((int(best['TP'])+int(best['FP']))/run['n_test'])}. Si se quisiera operar con una capacidad distinta, sería necesario fijar la política usando nuevas validaciones o una muestra reservada para decisiones de negocio, sin volver a optimizar sobre el test ya observado.

Se exportaron predicciones por fila con row_id, group_id, label, score y prediction. No se incluyen nombres, teléfonos o datos de identidad inexistentes en la fuente. Los archivos permiten reconstruir los recuentos y examinar errores concretos sin confundir una huella técnica con una persona.

Los scores pueden servir para ordenar, pero no se verificó calibración probabilística. Una salida 0.30 no garantiza que tres de cada diez contactos comparables suscriban en otra campaña. Esa interpretación requiere curvas de calibración, una muestra adecuada y revisión de cambios de prevalencia.''')
new('15 2 Interpretación de los modelos')
fig('interpretacion','Coeficientes logísticos con signo e importancias de Random Forest','artifacts/metrics/interpretation.csv',6.0)
paras('''La regresión logística exporta coeficientes con signo. Un coeficiente positivo aumenta el log-odds dentro del modelo y condicionado al resto de entradas; uno negativo lo reduce. Para categorías codificadas se necesita considerar la referencia y el escalado del pipeline. No se atribuye causalidad ni se interpreta cada coeficiente como el efecto de cambiar una característica de una persona.

Random Forest exporta importancias basadas en reducción de impureza. Esas importancias describen el uso de variables dentro del conjunto de árboles y pueden favorecer variables con más oportunidades de división. La colinealidad puede repartir o concentrar señal entre indicadores económicos. Un valor bajo no prueba que una variable sea irrelevante fuera de este modelo.

Las dos escalas de la figura son distintas y no se comparan numéricamente entre paneles. Los coeficientes de logística responden al vector escalado y las importancias RF son relativas al bosque. Para una explicación más estable podrían añadirse pruebas de permutación sobre validación y análisis de sensibilidad, sin usar el test para reconfigurar el modelo.

Se conservó una tabla de recuentos por edad, modelo, etiqueta y predicción para revisar heterogeneidad de errores. Es un diagnóstico exploratorio y no una certificación de equidad: tamaños reducidos, dependencia entre observaciones y falta de otros atributos limitan cualquier conclusión sobre grupos.''')
new('16 Discusión',True)
h('16 1 Alcance de los hallazgos')
paras(f'''Los resultados responden a una pregunta de clasificación retrospectiva: si los atributos disponibles permiten ordenar contactos con respuestas diferentes dentro de la fuente histórica. La selección por validación favoreció {winner}. Su recall positivo {f(best['recall'])} demuestra una detección distinta de la línea base que nunca identifica yes. Al mismo tiempo, precision {f(best['precision'])} muestra que parte de los contactos priorizados seguiría sin suscribir.

Esta combinación evita afirmar que una sola cifra resuelve el problema comercial. Para estimar ahorro, incremento de ingresos o retorno de campaña se necesitarían costos de llamadas, margen del producto, capacidad de agentes y un diseño prospectivo. El dataset solo informa respuesta histórica; tampoco mide qué ocurriría con las personas que no fueron contactadas.

El ajuste de umbral tiene una función operativa concreta: desplaza el compromiso entre omisiones y contactos no exitosos. Elegir F1 ofrece un criterio transparente para el ejercicio, aunque no representa una función de utilidad bancaria. La mejora de esa política requeriría definir costos y restricciones antes de medir el desempeño final.

La conservación de unknown evita reemplazar información ausente con una categoría artificialmente conocida. Conservar extremos y duplicados auditados mantiene la población original; agrupar perfiles reduce una forma específica de fuga. Estas decisiones priorizan una evaluación defendible sobre una limpieza destinada solamente a mejorar métricas.

La arquitectura se justifica como demostración reproducible de ingeniería de datos. HDFS, Parquet, Spark y persistencia de modelos permiten recorrer el flujo que se emplearía con mayores volúmenes. La ejecución en un solo anfitrión no demuestra tolerancia a fallos físicos ni ventajas de rendimiento, y el tamaño de Bank Marketing no debe describirse como masivo.''')
new('16 2 Validez y limitaciones')
table(['Riesgo','Efecto posible','Control o alcance'],[('Dependencia temporal','Evaluación optimista para futuro','Prueba principal mezclada; sensibilidad temporal fija documentada'),('Cliente sin ID','Contactos relacionados entre conjuntos','Agrupar perfiles; no afirmar independencia de clientes'),('Indicadores revisados','Datos no disponibles a tiempo','Auditar disponibilidad antes de producción'),('Una separación principal','Variabilidad no estimada','No afirmar significación estadística'),('Muestra de un banco','Transporte limitado','Requiere validación externa'),('Sin costos ni consentimiento','Uso operativo no demostrado','No desplegar como decisión automática')],'Amenazas a la validez y límites de uso',widths=[3.5,5.2,6.4])
paras('''La restricción principal es temporal. La fuente está ordenada por fecha y los indicadores macroeconómicos pueden codificar regímenes compartidos por train y test. Una separación por hash no responde a cómo funcionaría el modelo en meses posteriores. Incluso una prueba temporal de sensibilidad quedaría limitada por falta de fechas exactas y por el reducido horizonte disponible.

La sensibilidad temporal fija obtuvo ROC-AUC 0.703 y recall 0.1138. Su prevalencia positiva difiere de la prueba principal, por lo que la comparación de áreas PR requiere cautela.

Existe además un riesgo de medir patrones de selección de la campaña en lugar de una propensión general de la población. Algunas ocupaciones o meses pudieron recibir ofertas distintas. El análisis de tasas no elimina ese sesgo y el clasificador no es un modelo causal de la suscripción.

En materia ética, este ejercicio usa datos públicos sin identificadores directos y se limita a estudiar priorización. Un sistema real necesitaría revisar protección de datos, consentimiento de contacto, política de retención y diferencias de error entre grupos. Las métricas aquí obtenidas no autorizan excluir a personas de productos financieros ni acreditan ausencia de discriminación.

La comparación tampoco abarca todas las familias ni una búsqueda extensa. Las configuraciones se eligieron para una ejecución local trazable. Otro grid o un horizonte diferente podría alterar el orden relativo. Los modelos guardados representan este experimento y deben versionarse junto con datos, código y parámetros.''')
new('17 Conclusiones',True)
paras(f'''Se implementó un pipeline batch con Docker Compose, Hadoop/HDFS y Apache Spark que procesa el original oficial de Bank Marketing y conserva evidencia de ingestión, calidad, particiones, entrenamiento y evaluación. La ejecución demuestra lectura y escritura reales en HDFS y trabajo de un ejecutor Spark en un worker. Por su volumen moderado y su despliegue en un equipo, el proyecto demuestra integración y reproducibilidad, sin probar superioridad de rendimiento ni alta disponibilidad.

Se verificaron 41 188 registros y 21 columnas. El CSV recibido y el oficial tienen el mismo contenido lógico en el mismo orden. La capa curated conserva todas las filas aceptadas, las categorías unknown y los extremos válidos; los {q['exact_duplicate_excess']} duplicados exactos excedentes quedaron auditados. La separación por perfil evitó solapamientos exactos entre entrenamiento y prueba.

Se compararon regresión logística y Random Forest bajo el mismo protocolo. Se completaron doce ajustes de validación y se eligió {winner} mediante PR-AUC promedio, antes de observar el test. El umbral se fijó con predicciones fuera de fold y ambos pipelines se guardaron y recargaron desde HDFS.

En test, el modelo seleccionado obtuvo PR-AUC {f(best['pr_auc'])}, ROC-AUC {f(best['roc_auc'])} y F1 positivo {f(best['f1'])}, con recall {f(best['recall'])} y precision {f(best['precision'])} al umbral {f(best['threshold'],2)}. Detectó {integer(best['TP'])} de {integer(run['test_positive'])} suscriptores y produjo {integer(best['FP'])} falsos positivos. La línea base siempre-no mostró recall cero, lo que confirma la necesidad de evaluar por clase y no solo por accuracy.

El desempeño observado respalda la capacidad de ordenar contactos históricos bajo el diseño ejecutado. No demuestra beneficios comerciales, calibración futura ni generalización a otras instituciones. La falta de identidad de cliente y la dependencia temporal requieren validaciones adicionales antes de plantear una aplicación operativa.''')
new('18 Trabajo a futuro',True)
paras('''La primera ampliación debe fortalecer la evaluación temporal: separar campañas posteriores, ajustar todos los transformadores con el pasado y reservar un periodo futuro para una prueba prospectiva. Con fechas auténticas y claves de cliente se podría controlar simultáneamente el orden temporal y la dependencia entre contactos. Un historial de publicación de indicadores permitiría reconstruir exactamente qué información estaba disponible en cada momento.

La política de priorización debería definirse con la organización usuaria. Se propone comparar costos de FP y FN, capacidad diaria, precisión en los primeros k contactos y curva de ganancias. Estas métricas requieren límites y objetivos fijados antes de observar el test final. Una prueba controlada de campaña sería necesaria para medir incremento real de contratación.

Otra línea consiste en estudiar calibración y estabilidad. Se podrían reservar datos para calibrar scores, revisar su ajuste por rango y medir degradación ante cambios de prevalencia. El seguimiento de categorías nuevas, valores desconocidos y distribución de indicadores ayudaría a detectar deriva. El reentrenamiento tendría que documentar origen y versión de cada lote.

En modelado se podrían incorporar gradient boosting, comparación con pesos calculados dentro de cada fold y análisis de importancia por permutación. Cualquier ampliación debe mantener particiones comparables y evitar reutilizar indefinidamente el test actual para seleccionar diseños. Un nuevo estudio confirmatorio necesitaría una nueva prueba reservada.

La infraestructura podría ampliarse a varios DataNodes y workers en máquinas distintas, con replicación y ensayos controlados de fallos. También se podrían medir tiempos y consumo con volúmenes reales mayores, conservando un baseline de ejecución local. No se propone multiplicar artificialmente filas para llamar masivo al conjunto.

Si la evaluación académica exige regresión o clustering, se deberán formular objetivos independientes. La regresión requiere un target numérico y métricas de error; el clustering exige variables, distancia y criterios de segmentación justificables. Ninguna de esas tareas se considera cubierta por el clasificador logístico actual.''')
new('Referencias',True)
refs=[
('Moro, S., Rita, P., y Cortez, P. (2014). Bank Marketing [Conjunto de datos]. UCI Machine Learning Repository.','https://doi.org/10.24432/C5K306'),
('Moro, S., Cortez, P., y Rita, P. (2014). A data-driven approach to predict the success of bank telemarketing. Decision Support Systems, 62, 22–31.','https://doi.org/10.1016/j.dss.2014.03.001'),
('Breiman, L. (2001). Random forests. Machine Learning, 45, 5–32.','https://doi.org/10.1023/A:1010933404324'),
('Saito, T., y Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. PLOS ONE, 10(3), e0118432.','https://doi.org/10.1371/journal.pone.0118432'),
('Kapoor, S., y Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. Patterns, 4(9), 100804.','https://doi.org/10.1016/j.patter.2023.100804'),
('Zaharia, M., Chowdhury, M., Das, T., Dave, A., Ma, J., McCauley, M., Franklin, M. J., Shenker, S., y Stoica, I. (2012). Resilient distributed datasets: A fault-tolerant abstraction for in-memory cluster computing. NSDI 12.','https://www.usenix.org/conference/nsdi12/technical-sessions/presentation/zaharia'),
('Apache Hadoop. (s. f.). HDFS architecture. Documentación de Hadoop 3.2.1.','https://hadoop.apache.org/docs/r3.2.1/hadoop-project-dist/hadoop-hdfs/HdfsDesign.html')]
for text,url in refs:p(text+' '+url).alignment=WD_ALIGN_PARAGRAPH.LEFT
new('Referencias técnicas y fuentes de implementación')
for text,url in [
('Apache Spark. (s. f.). ML tuning: Model selection and hyperparameter tuning. Documentación 3.5.7.','https://spark.apache.org/docs/3.5.7/ml-tuning.html'),
('Apache Spark. (s. f.). Classification and regression. Documentación 3.5.7.','https://spark.apache.org/docs/3.5.7/ml-classification-regression.html'),
('Apache Spark. (s. f.). Extracting, transforming and selecting features. Documentación 3.5.7.','https://spark.apache.org/docs/3.5.7/ml-features.html'),
('Apache Spark. (s. f.). BinaryClassificationEvaluator. Documentación PySpark 3.5.7.','https://spark.apache.org/docs/3.5.7/api/python/reference/api/pyspark.ml.evaluation.BinaryClassificationEvaluator.html'),
('Apache Software Foundation. (s. f.). Apache Spark container image.','https://hub.docker.com/r/apache/spark'),
('Big Data Europe. (s. f.). Docker Hadoop. Repositorio de imágenes HDFS.','https://github.com/big-data-europe/docker-hadoop'),
('Docker. (s. f.). Control startup and shutdown order in Compose.','https://docs.docker.com/compose/how-tos/startup-order/'),
('Creative Commons. (s. f.). Attribution 4.0 International.','https://creativecommons.org/licenses/by/4.0/')]:p(text+' '+url).alignment=WD_ALIGN_PARAGRAPH.LEFT
p('La versión ejecutada de Spark es 3.5.1. Las páginas públicas consultadas de la rama 3.5 corresponden a 3.5.7; las APIs utilizadas se contrastaron además con la ejecución y los parámetros exportados de 3.5.1. Las versiones reales del entorno se conservan en artifacts/evidence y en los manifiestos. Consulta de fuentes: 30 de noviembre de 2026, America/Lima.')
new('Anexo A Reproducción y archivos de evidencia',True)
paras('''La ejecución principal parte del original oficial conservado en data/source. Desde la raíz del proyecto se construye la imagen y se invoca el lanzador. Este comprueba HDFS, carga raw, ejecuta ETL/EDA y modelado. Si una etapa termina con código distinto de cero, se detiene la secuencia y se conserva el log para diagnóstico. No se debe ejecutar el lanzador del aporte original pensando que reproduce esta versión.''')
for command in ['docker compose build','bash scripts/run_pipeline.sh','docker compose exec -T spark-client python3 /workspace/src/plot_results.py','python3 scripts/verify_results.py','docker compose ps','docker compose exec -T namenode hdfs dfsadmin -report','docker compose stop']:
 par=p(command);par.runs[0].font.name='DejaVu Sans Mono';par.runs[0].font.size=Pt(9)
paras('''La escritura del pipeline reemplaza salidas procesadas y modelos de sus rutas del experimento; raw local y el aporte recibido permanecen intactos. Para conservar una ejecución previa, se debe copiar artifacts y usar un proyecto o rutas HDFS diferentes antes de reentrenar. La parada con compose stop mantiene los volúmenes; no se requiere borrar HDFS.

Los archivos mínimos para revisar el experimento son source_manifest.json, quality_report.json, split_manifest.csv, cv_folds.csv, cv_results.csv, threshold_validation.csv, selection_frozen.json, test_metrics.csv y predictions_LR/RF.csv. Los manifiestos de ejecución incluyen versión de Spark, identificador de aplicación y tiempos. Los modelos HDFS contienen pipeline y estimador y fueron recargados para inferencia.''')
table(['Etapa','Archivo fuente','Salida'],[('ETL y EDA','src/etl_eda.py','Parquet, calidad, agregados'),('Modelado','src/train.py','CV, umbrales, test, modelos'),('Gráficos','src/plot_results.py','PNG desde tablas pequeñas'),('Verificación','scripts/verify_results.py','validation_report.json'),('Informe','scripts/build_report.py','Word y trazabilidad')],'Mapa de reproducción de artefactos',widths=[3.1,5.8,6.2])
new('Anexo B Evidencia de ejecución y controles',True)
paras(f'''La aplicación de ETL/EDA fue {etl['application_id']} y la de entrenamiento fue {run['application_id']}. Ambas se conectaron al master standalone y utilizaron un ejecutor remoto dentro de la red Docker. El tiempo de ETL/EDA fue {f(etl['seconds'],1)} segundos; el de modelado y evaluación fue {f(run['seconds'],1)} segundos. Estos tiempos pertenecen a una ejecución local y no constituyen un benchmark.

El log de entrenamiento registra cada fold y termina con TRAIN_OK. Las salidas no se infieren de una captura ni de una tabla escrita manualmente. La recarga de PipelineModel produjo {integer(run['n_test'])} predicciones por familia. La matriz de confusión y el cálculo independiente sobre CSV permiten comprobar el resultado de la evaluación.

Los fallos de preparación detectados durante el montaje se conservaron en logs separados y se corrigieron antes del entrenamiento válido. Las incidencias incluyeron dependencias faltantes de la imagen base y la necesidad de expresar todos los cuantiles como decimales en la API. No se presentan como ejecuciones exitosas ni se mezclan sus salidas parciales con la evaluación final.''')
checks=load('validation_report.json')
table(['Control','Resultado'],[(str(k),'Superado' if v else 'Falló') for k,v in checks['checks'].items()], 'Controles ejecutados sobre los resultados finales','artifacts/metrics/validation_report.json',widths=[10.0,5.1])
p('Los reportes de infraestructura son compose_ps.txt, hdfs_report.txt, hdfs_files.txt y versions.txt. Las capturas reales están en los apartados técnicos y el anexo C. Las fuentes de figuras, tablas y código se registran en artifacts/metrics/report_lineage.csv.')
new('Anexo C Reproducción completa y capturas',True)
repro=json.loads((ROOT/'artifacts/evidence/reproduction_run/comparison.json').read_text())
p('Se ejecutó el lanzador completo en ta-bank-proof con volúmenes HDFS nuevos y un workspace separado. El proceso terminó con código de salida cero, incluidos ETL, EDA, entrenamiento, validación, prueba, sensibilidad temporal, figuras y verificación. Esta ejecución adicional conserva sus propios logs y tiempos; los resultados base del informe permanecieron intactos.')
fig('evidence_pipeline','Cierre real del lanzador completo en el terminal de la reproducción',
    'artifacts/evidence/reproduction_run/screenshots/pipeline_finished.png; launcher_exit_code.txt',6.15)
p(f'La comparación automática confirmó iguales particiones, matrices, ganador y umbrales. La diferencia máxima entre métricas del test principal fue {repro["maximum_metric_difference"]:.2e}, inferior a la tolerancia 1e-9. Las capturas son píxeles de ventanas reales de xterm; las consultas posteriores a archivos se identifican como tales. Los originales PNG, las transcripciones y sus hashes están en screenshots/manifest.json y terminal/ del directorio de reproducción.')
new('Anexo D Correspondencia de apartados y evidencias',True)
p('Los apartados de diseño y fundamentación se acreditan con fuentes, diagramas y código. Los apartados experimentales se acreditan además con archivos de salida y capturas de terminal. Una captura de estado o un código fuente no reemplaza una métrica ni acredita por sí solo una conclusión. Esta matriz indica qué revisar para cada afirmación del informe.')
coverage=[
('1 Introducción','Contexto de la fuente y alcance del caso','UCI y Moro et al.; referencias'),
('2 Planteamiento del problema','Pregunta, objetivos y predicción previa al contacto','Apartado 2; features.json y experiment.json'),
('3 Estado del arte','Antecedentes y decisiones metodológicas','Tabla 1 y DOI de las referencias'),
('4 Descripción de datos',f'Tabla 2, diccionario y captura de hashes en figura {figure_numbers["evidence_source"]}','source_manifest.json; source.png'),
('5 Arquitectura Big Data',f'Diagrama, servicios y captura Docker/HDFS en figura {figure_numbers["evidence_infra_compact"]}','compose.yaml; infra_compact.png; hdfs_fsck.txt'),
('6 Modelo conceptual',f'Diagrama en figura {figure_numbers["conceptual"]} y código declarativo','docs/models/conceptual.mmd; src/plot_results.py'),
('7 Modelo lógico','Esquema real, tipos y campos técnicos','Tabla 5; schema.json; src/etl_eda.py'),
('8 Modelo físico','Rutas HDFS, formatos, volúmenes y comandos','Tabla 6; hdfs_files.txt; hdfs_fsck.txt'),
('9 ETL',f'Código, reconciliación y captura ETL en figura {figure_numbers["evidence_etl"]}','quality_report.json; etl_eda.log; etl.png'),
('10 EDA',f'Tablas, gráficos y cierre del programa en figura {figure_numbers["evidence_eda"]}','artifacts/tables; src/plot_results.py; eda.png'),
('11 Construcción de modelos',f'Código, modelos persistidos y recarga en figura {figure_numbers["evidence_models"]}','model_LR/RF.json; /bank/models; models.png'),
('12 Ajuste de hiperparámetros',f'Doce folds y selección congelada en figura {figure_numbers["evidence_cv"]}','cv_folds.csv; cv_results.csv; cv.png'),
('13 Validación',f'Manifiestos, sensibilidad y verificador en figura {figure_numbers["evidence_validation"]}','split_manifest.csv; validation_report.json; temporal_sensitivity.json'),
('14 Comparación de modelos','Mismos test, baseline y umbrales fijados','test_metrics.csv; selection_frozen.json'),
('15 Resultados',f'Curvas, matrices y consulta de métricas en figura {figure_numbers["evidence_test"]}','predictions_LR/RF.csv; test_metrics.csv; test.png'),
('16 Discusión','Interpretación y amenazas a la validez','Resultados de apartados 13 a 15; tabla 18'),
('17 Conclusiones','Respuesta a objetivos mediante cifras verificadas','test_metrics.csv; calidad; comparación de reproducción'),
('18 Trabajo a futuro','Extensiones formuladas como propuestas','Apartados 16 y 18; no se atribuye ejecución a propuestas')]
table(['Apartado','Evidencia presentada','Fuente que permite comprobarla'],coverage,
      'Correspondencia entre contenido y evidencia verificable',
      'artifacts/metrics/section_evidence.csv; report_lineage.csv',widths=[3.6,6.0,5.5])
with (A/'metrics/section_evidence.csv').open('w',newline='') as out:
 writer=csv.writer(out);writer.writerow(['section','evidence','source']);writer.writerows(coverage)
p('Las rutas metrics y tables de la matriz se refieren a artifacts/ del experimento base. Los nombres de PNG corresponden a artifacts/evidence/reproduction_run/screenshots/. Las salidas de la reproducción están bajo su workspace/artifacts/. El paquete de evidencias conserva ambas ejecuciones y la comparación para evitar confundir sus fechas e identificadores.')
h('Revisión de una evidencia')
p('Para comprobar una captura, se localiza su fase en screenshots/manifest.json, se contrasta el hash del PNG y se abre su transcripción terminal/*.typescript o los logs indicados en el manifiesto. La fecha de consulta y el comando quedan visibles. Los archivos de aplicación identifican qué ejecución produjo el resultado; una lectura posterior de un CSV no se presenta como una imagen del momento original del entrenamiento.')
p('Como ejemplo, la fila RF con umbral 0.20 en test_metrics.csv debe contener TP=475, FP=593, FN=417 y TN=6 830. El verificador reconstruye esas cantidades desde predictions_RF.csv. La tabla comparativa y la matriz gráfica se contrastan contra los mismos conteos, no contra una cifra transcrita manualmente.')
p('Para la infraestructura se revisan compose_ps.txt y hdfs_fsck.txt de la reproducción, junto con la captura de terminal. Para datos se recalcula el SHA-256 del CSV indicado en el manifiesto. Para decisiones de selección se consultan cv_folds.csv y selection_frozen.json. Las referencias de introducción y estado del arte se verifican mediante sus fuentes bibliográficas, y el trabajo futuro permanece identificado como propuesta.')
p('El paquete conserva once capturas principales y sus originales; el informe incorpora nueve, seleccionadas por su relación con las etapas. La captura temporal adicional se entrega con el JSON correspondiente. No se asigna una captura de ejecución a una actividad teórica ni se atribuyen aportes individuales sin información del equipo.')
new('Participación del equipo',True)
p('Integrantes consignados en la portada del informe recibido. Los porcentajes deben reflejar el acuerdo real del equipo y sumar 100 %.')
contrib=ROOT/'config/participation.json'
if contrib.exists():
 parts=json.loads(contrib.read_text());assert len(parts)==5 and all(isinstance(v,(int,float)) and 0<=v<=100 for v in parts.values()) and abs(sum(parts.values())-100)<1e-9;table(['Integrante','Participación'],[(k,str(v)+' %') for k,v in parts.items()],'Participación acordada por los integrantes',widths=[11,4.1])
else:
 table(['Integrante','Participación'],[(n,'Por completar') for n in ['Calderón Vega Carlos Sebastián','Carruitero Pablo Ana Daniela','Custodio Martinez Alondra Janeth','Lopez Rodriguez Jesus Inocencio','Lozada Ñaupas Luis David']],'Participación del equipo pendiente de acuerdo',widths=[11,4.1])
 p('El equipo debe completar esta tabla antes de la entrega. No se asignan porcentajes ni contribuciones personales sin confirmación de sus integrantes.')
# Index pages are populated from the last rendered PDF and verified after rendering.
page_map_path=ROOT/'docs/report_page_map.json'
page_map=json.loads(page_map_path.read_text()) if page_map_path.exists() else {}
for par,(title,num) in zip(toc_placeholder,contents):
 par.text=title+'\t'+str(page_map.get(title,num));par.paragraph_format.tab_stops.add_tab_stop(Inches(6.3),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS);par.paragraph_format.space_after=Pt(4);par.paragraph_format.line_spacing=1.0
 for r in par.runs:r.font.size=Pt(11)
D.core_properties.title='Predicción de suscripción de depósitos bancarios mediante Machine Learning';D.core_properties.subject='Trabajo Aplicativo de Big Data';D.core_properties.author='Equipo de trabajo';D.core_properties.language='es-PE'
D.save(OUT/'Informe_Big_Data_Bank_Marketing.docx')
with (A/'metrics/report_lineage.csv').open('w',newline='') as out:
 fields=['type','number','caption','asset','source'];w=csv.DictWriter(out,fieldnames=fields);w.writeheader();w.writerows(lineage)
(A/'metrics/report_structure.json').write_text(json.dumps({'explicit_page_sections':page,'contents':contents,'figures':figcount,'tables':tablecount,'code_blocks':codecount},ensure_ascii=False,indent=2))
print('REPORT_CREATED',page,'explicit page sections',figcount,'figures',tablecount,'tables')
