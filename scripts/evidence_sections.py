"""Author report evidence pages from real captures and existing source code."""
from pathlib import Path
PROOF='artifacts/evidence/reproduction_run'
SPECS={
'4 Descripción de datos':{
 'heading':'4 4 Evidencia de procedencia e integridad', 'image':'source',
 'intro':'La consulta real del manifiesto distingue la adquisición original de esta revisión y recalcula los hashes de ambos CSV. Sus dimensiones y su procedencia se vinculan con un archivo identificable; la licencia procede de la ficha UCI citada.',
 'code':"python3 scripts/show_evidence.py source",'code_caption':'Consulta reproducible de la fuente y los hashes','code_source':'scripts/show_evidence.py; modo source',
 'caption':'Captura real de terminal con procedencia y hashes de los archivos de entrada',
 'after':'La consulta se realizó desde el workspace de reproducción. El campo same_parsed_rows_in_order documenta la comparación de contenido de la adquisición; los hashes se recalculan al consultar. El tamaño distinto del CSV recibido no se interpreta como una diferencia de población.'},
'5 Arquitectura Big Data':{
 'heading':'5 2 Evidencia de Docker HDFS y ejecución Spark','image':'infra_compact',
 'intro':'La captura del proyecto aislado ta-bank-proof muestra los cinco servicios, un DataNode activo y los controles de bloques HDFS. Los identificadores de aplicación mostrados en ETL y modelos acreditan además ejecución Spark, sin inferirla únicamente de un estado Running.',
 'code':"docker compose ps\ndocker compose exec -T namenode hdfs dfsadmin -report\ndocker compose exec -T namenode hdfs fsck /bank",'code_caption':'Inspección de servicios y almacenamiento durante la reproducción','code_source':'scripts/capture_evidence.sh; entorno COMPOSE_PROJECT_NAME=ta-bank-proof',
 'caption':'Captura real de servicios Docker y comprobación de HDFS en la reproducción',
 'after':'Los volúmenes de esta prueba pertenecen al proyecto ta-bank-proof; los de ta-bank se conservaron. El despliegue sigue siendo local y con replicación uno: estos estados no prueban alta disponibilidad entre equipos.'},
'9 ETL':{
 'heading':'9 3 Evidencia de controles y finalización del ETL','image':'etl',
 'intro':'El reporte confirma 41 188 entradas y salidas, cero rechazados o eliminados, doce duplicados excedentes y cero perfiles compartidos entre train y test. La marca ETL_EDA_OK se consulta literalmente del log y se vincula con su aplicación Spark.',
 'code':"invalid = F.col('label').isNull()\nfor c in RAW_NUM:\n    invalid = invalid | F.col(c).isNull() | F.isnan(c)\nbad = df.filter(invalid).cache()\nrejected = bad.count()",'code_caption':'Extracto del control de nulos y conversiones numéricas','code_source':'src/etl_eda.py; las reglas categóricas y de rango están en el mismo archivo',
 'caption':'Captura real del reporte ETL y su marca de finalización',
 'after':'El fragmento muestra una parte del control completo; el archivo añade validación de categorías y rangos antes de separar las filas aceptadas. La captura consulta resultados generados por el ETL, con sus nuevos tiempos e identificador, y no sustituye el log íntegro conservado en el workspace.'},
'10 EDA':{
 'heading':'10 6 Evidencia de agregaciones y figuras generadas','image':'eda',
 'intro':'La captura enumera las ocho tablas agregadas de Spark y la salida FIGURES_OK 15. Se generaron quince PNG analíticos; el informe selecciona los pertinentes y distingue esas figuras de las capturas de ejecución. Los conteos por clase permiten contrastar el gráfico de balance.',
 'code':"df.groupBy('y').count().orderBy('y')\n# Dentro del bucle de variables categóricas c:\ndf.groupBy(c).agg(\n    F.count('*').alias('n'),\n    F.sum('label').alias('yes'),\n    F.mean('label').alias('rate')\n)",'code_caption':'Agregaciones Spark utilizadas para conteos y tasas','code_source':'src/etl_eda.py; extracto de operaciones antes de collect y exportación',
 'caption':'Captura real del cierre del programa de figuras y sus tablas fuente',
 'after':'La existencia de un PNG no acredita por sí sola su interpretación. Las tablas agregadas conservan denominadores y valores que permiten contrastar las figuras del EDA; la discusión del informe mantiene el alcance descriptivo de sus asociaciones.'},
'11 Construcción de modelos':{
 'heading':'11 3 Evidencia de construcción persistencia e inferencia','image':'models',
 'intro':'La reproducción guardó ambos pipelines en HDFS y los recargó antes de predecir. La captura muestra 62 componentes del vector y 8 315 predicciones de recarga por modelo, junto con sus rutas y las exclusiones de features.',
 'code':"# Fragmento de pipeline(kind, param), tras codificar categorías:\nprep += [VectorAssembler(\n    inputCols=[c + '_oh' for c in CAT] + NUM,\n    outputCol='features_raw'\n)]\n# Estimador de la rama RF con la profundidad candidata:\nRandomForestClassifier(\n    featuresCol='features_raw', labelCol='label',\n    seed=42, numTrees=30, maxDepth=int(param), maxBins=64\n)",'code_caption':'Construcción del vector y estimador Random Forest','code_source':'src/train.py; extractos de la función pipeline',
 'caption':'Captura real de la recarga de pipelines y las rutas de modelos en HDFS',
 'after':'Los tiempos pertenecen a la reproducción y pueden diferir de los de la primera ejecución. La evidencia acredita persistencia e inferencia del pipeline completo; no constituye un despliegue comercial ni una prueba de calibración.'},
'12 Ajuste de hiperparámetros':{
 'heading':'12 2 Evidencia de los folds y la selección del modelo','image':'cv',
 'intro':'Se consultan los doce folds, sus áreas PR/ROC y tamaños. La selección congelada contiene LR con regParam 0.01, RF con profundidad ocho y umbral 0.20 para ambos. El ganador se eligió por PR-AUC promedio antes de evaluar test.',
 'code':"for fold in range(3):\n    fit = train.filter(F.col('fold') != fold)\n    valid = train.filter(F.col('fold') == fold)\n    model = pipeline(kind, param).fit(fit)\n    pred = scores(model, valid).select(\n        'row_id', 'group_id', 'label', 'score'\n    ).cache()\n    a, b = pr.evaluate(pred), roc.evaluate(pred)",'code_caption':'Extracto de ajuste y evaluación dentro de cada fold','code_source':'src/train.py; bucle de validación por candidato',
 'caption':'Captura real de los doce folds y los parámetros seleccionados',
 'after':'La consulta permite contrastar cv_folds.csv y selection_frozen.json con la tabla de comparación del informe. El F1 usado para escoger el umbral procede de predicciones fuera de fold; el test permanece separado de esa decisión.'},
'13 Validación':{
 'heading':'13 4 Evidencia de la verificación independiente','image':'validation',
 'intro':'El verificador recalcula métricas y áreas desde predicciones exportadas y comprueba integridad, particiones, exclusiones, ganador y recarga. La captura presenta los doce controles superados en la reproducción; no representa un entrenamiento con una biblioteca alternativa.',
 'code':"python3 scripts/verify_results.py",'code_caption':'Ejecución del verificador sobre los artefactos generados','code_source':'scripts/verify_results.py; se ejecuta dentro del workspace de reproducción',
 'caption':'Captura real del verificador y sus doce controles superados',
 'after':'Los controles aritméticos no eliminan las limitaciones temporales y de identificación de cliente. La prueba temporal fija se conserva por separado en temporal_sensitivity.json y predictions_temporal.csv; su captura también forma parte del paquete de evidencia.'},
'15 Resultados':{
 'heading':'15 3 Evidencia de las métricas exportadas','image':'test',
 'intro':'El CSV consultado contiene los dos puntos de operación de LR y RF y la línea base. TP, FP, FN y TN permiten reconstruir matrices; precision, recall, F1 y PR-AUC permiten contrastar la comparación del informe.',
 'code':"python3 scripts/show_evidence.py test",'code_caption':'Consulta de las métricas de prueba guardadas por el pipeline','code_source':'scripts/show_evidence.py; modo test; lectura de test_metrics.csv',
 'caption':'Captura real de las matrices y métricas finales consultadas en terminal',
 'after':'La reproducción obtuvo las mismas matrices del experimento base. La comparación automática admitió una tolerancia de 1e-9 para números de punto flotante; la diferencia máxima observada fue 6.66e-16. Los tiempos e identificadores pertenecen a ejecuciones diferentes y se mantienen separados.'}
}
def insert(section,new,code,fig,p):
 spec=SPECS.get(section)
 if not spec:return
 new(spec['heading'],force=True)
 p(spec['intro'])
 code(spec['code'],spec['code_caption'],spec['code_source'])
 fig('evidence_'+spec['image'],spec['caption'],PROOF+'/screenshots/'+spec['image']+'.png; terminal/'+spec['image']+'.typescript',6.15)
 if len(spec['code'].splitlines())<=3:p(spec['after'])
