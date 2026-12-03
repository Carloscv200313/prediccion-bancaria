# Matriz de trazabilidad del informe

Fuente inspeccionada: `TA_BIGDATA.pdf`, tres páginas, texto extraído y revisión visual de las tres páginas. Transcripción de apoyo: `TA_BIGDATA_texto.txt`. El usuario identifica este PDF como la base del informe que se debe entregar. No es una rúbrica ni el documento original de lineamientos mencionado en AGENTS.md.

Los títulos entre comillas se transcriben literalmente. Las evidencias y los destinos son un plan; su presencia en esta tabla no acredita cumplimiento. El informe Word está en `output/Informe_Big_Data_Bank_Marketing.docx`; su verificación de paginación consta en `artifacts/metrics/report_qa.json`.

| ID | Encabezado literal | Página | Desarrollo y archivos fuente previstos | Verificación / evidencia | Estado |
|---|---|---:|---|---|---|
| I01 | “Introducción” | 2 | Conservar y revisar el texto inicial del PDF; incorporar alcance previo al contacto y citas verificadas | Texto coherente con datos y ejecución final | Borrador recibido |
| I02 | “Planteamiento del problema” | 2 | Problema, pregunta, objetivos y delimitación en informe | Correspondencia con target y disponibilidad de predictores | Pendiente |
| I03 | “Estado del arte” | 2 | Antecedentes académicos verificados en informe | Autores, DOI y referencias contrastados | Pendiente |
| I04 | “Descripción de datos” | 2 | Raw, manifiesto de procedencia, esquema y diccionario | Hash, tamaño, registros, columnas, licencia y fuente | Verificación local parcial; procedencia pendiente |
| I05 | “Arquitectura Big Data” | 2 | Compose, Dockerfile, configuración HDFS y diagrama | Servicios listos, lectura/escritura HDFS y tarea Spark real | Aporte recibido; reproducción pendiente |
| I06 | “Modelo conceptual” | 2 | Diagrama del registro de contacto y grupos de atributos | Sin entidades o claves no respaldadas por datos | Pendiente |
| I07 | “Modelo lógico” | 2 | Esquema, atributos, dominios y reglas | Coherencia con ETL y diccionario | Pendiente |
| I08 | “Modelo físico” | 3 | Rutas HDFS, CSV/Parquet y volúmenes Docker | Inspección de almacenamiento ejecutado | Diseño recibido; verificación pendiente |
| I09 | “ETL” | 3 | `bigdata-bank/src/02_etl.py`, versión corregida futura y reporte de calidad | Reconciliación, esquema, cuarentena y ausencia de ajuste con test | Aporte auditado; correcciones pendientes |
| I10 | “EDA” | 3 | `bigdata-bank/src/03_eda.py`, tablas y figuras | Agregaciones Spark, denominadores, interpretación y fuentes | Figuras recibidas; revisión/reproducción pendientes |
| I11 | “Construcción de modelos” | 3 | `bigdata-bank/src/04_modelado.py`, baseline y pipelines | Exclusión de duration, y y label de predictores; ajuste solo en train/folds | Dos clasificadores recibidos; correcciones pendientes |
| I12 | “Ajuste de hiperparámetros” | 3 | Configuración y resultados por combinación/fold | Selección por validación; guardar parámetros ganadores | CV recibida; trazabilidad incompleta |
| I13 | “Validación” | 3 | Manifiestos de partición y métricas | Test independiente, solapamientos y proporciones auditados | Pendiente de corregir y ejecutar |
| I14 | “Comparación de modelos” | 3 | Tablas de validación y prueba, baseline, PR-AUC y ROC-AUC | Misma tarea y particiones; selección sin test | Tabla preliminar recibida |
| I15 | “Resultados” | 3 | Métricas, matrices, curvas y tiempos con fuentes | Reproducción local y consistencia aritmética | Métricas recibidas consistentes; ejecución pendiente |
| I16 | “Discusión” | 3 | Interpretación, errores, sesgos y limitaciones | Afirmaciones sustentadas sin causalidad injustificada | Pendiente |
| I17 | “Conclusiones” | 3 | Respuesta a objetivos según evidencia final | Sin superioridad o utilidad anticipadas | Pendiente |
| I18 | “Trabajo a futuro” | 3 | Extensiones y validación temporal/externa | Separar propuestas de trabajo ejecutado | Pendiente |

## Portada recibida (página 1)

- “UNIVERSIDAD NACIONAL TECNOLÓGICA DE LIMA SUR”.
- “FACULTAD DE INGENIERÍA DE SISTEMAS COMPUTACIONALES”.
- “CARRERA PROFESIONAL DE INGENIERÍA DE SISTEMAS”.
- Título: “Predicción de suscripción de depósitos bancarios mediante Machine Learning”.
- “Curso: Big Data”.
- “DIRIGIDO POR EL DOCENTE”: Myrna Manco Caycho.
- “PRESENTADO POR LOS ESTUDIANTES”: Calderón Vega Carlos Sebastián; Carruitero Pablo Ana Daniela; Custodio Martinez Alondra Janeth; Lopez Rodriguez Jesus Inocencio; Lozada Ñaupas Luis David.
- “Villa El Salvador”, “2026”.

Se conservarán los nombres tal como aparecen en el PDF. No se infieren roles ni porcentajes. Formato observado: tamaño carta (612 × 792 puntos), portada institucional con escudo, texto negro, tipografía con serif y cuerpo de introducción justificado. Estas son características del archivo recibido, no restricciones de una rúbrica. No se han deducido tamaños exactos de fuente ni márgenes obligatorios.

## Requisitos de otras fuentes y aspectos no resueltos

| ID | Texto o requisito | Fuente | Tratamiento / estado |
|---|---|---|---|
| C01 | “9. Desarrollo del Modelo Analítico” / “Se deberá implementar al menos un modelo de:” / “Clasificación.” / “Regresión.” / “Clustering.” | Captura compartida por el usuario en la conversación | Transcripción literal; la captura no dice «uno de cada uno». Alcance inicial de clasificación; exigencia de las tres tareas pendiente |
| U01 | “Todo debe estar en entorno docker.” | Instrucción directa del usuario | Procesamiento y modelos en contenedores, con HDFS y Spark conforme al plan; pendiente de reproducción |
| P01 | Informe técnico de 30 páginas o más | Planificación del equipo | Requisito de trabajo conservado; no aparece en este PDF |
| P02 | Artículo máximo 12 páginas, formato BIOTECH & ENGINEERING | Planificación del equipo | Requisito de trabajo conservado; plantilla y lineamientos no recibidos |
| P03 | Participación en última página | Planificación del equipo | Porcentajes pendientes de datos reales del equipo; no aparece en este PDF |
| P04 | Dataset 10 000–50 000 filas, ≥5 predictores, target y CSV 2–10 MB | Planificación del equipo | CSV local: 41 188 filas, 20 predictores y target, 4.928744 MB; cumplimiento formal pendiente de lineamientos originales y procedencia |

No se identifican en `TA_BIGDATA.pdf` una rúbrica de puntuación, norma bibliográfica, mínimo de páginas, especificaciones del artículo ni obligación explícita de las tres tareas analíticas. No atribuir esos requisitos a este archivo.


## Cierre de ejecución e informe

Los 18 apartados están desarrollados en el Word final, con 12 figuras, 21 tablas y fuentes en `artifacts/metrics/report_lineage.csv`. La revisión inicial de estados de la tabla anterior se conserva como registro del punto de partida; el estado de cierre se resume aquí.

- I01–I03: redactados con antecedentes y fuentes verificadas.
- I04: procedencia UCI, licencia, hash, esquema y dimensiones comprobados.
- I05–I08: arquitectura ejecutada, modelos de datos documentados y rutas HDFS verificadas.
- I09–I10: ETL/EDA corregidos y ejecutados con Spark; cero rechazados, figuras desde agregados.
- I11–I14: dos familias, baseline, 12 ajustes de validación, umbrales OOF y test independiente; sensibilidad temporal fija adicional.
- I15: predicciones y métricas reales, consistencia de matrices y áreas verificada independientemente.
- I16–I18: discusión, conclusiones y extensiones sustentadas en el experimento.
- P01: Word supera 30 páginas; 46 tras incorporar código explicativo de los modelos de datos.
- P02: artículo y plantilla fuera de esta fase del informe; pendientes.
- P03: nombres reales incorporados; porcentajes por confirmar con el equipo.
- C01: solo clasificación implementada, conforme al alcance inicial. La obligación de las tres tareas no se infiere.

No se certifica una rúbrica que no ha sido recibida. Las evidencias de ejecución son logs y reportes de comandos; no se presentan capturas de UI no obtenidas.


## Ampliación explicativa de los modelos de datos

- I06: diagrama conceptual y código declarativo Mermaid equivalente, con correspondencia de grupos de atributos; `docs/models/conceptual.mmd`.
- I07: fragmento real del esquema y conversiones PySpark, contrastado por AST con `src/etl_eda.py`.
- I08: fragmentos de escritura HDFS/Parquet, montajes y volúmenes de Compose y comandos de inspección; fuentes `src/common.py`, `src/etl_eda.py`, `compose.yaml` y `scripts/capture_evidence.sh`.
- Cinco bloques de código explicados, añadidos a la trazabilidad por tipo `code`, sin cambiar métricas, figuras ni tablas.
- El usuario completará personalmente los porcentajes; no bloquean esta revisión documental.


## Versión con evidencia visible por etapa

El Word incorpora nueve capturas reales del terminal de una reproducción independiente completa. Hay once capturas principales con hashes y transcripciones en el paquete. Los apartados técnicos añaden código y referencias a resultados; el anexo D relaciona los 18 apartados con sus fuentes. Consultar `artifacts/metrics/section_evidence.csv`.

El lanzador completo se ejecutó en ta-bank-proof con salida cero. Las doce comprobaciones de comparación pasaron: mismas particiones, matrices, parámetros y umbrales, y métricas dentro de 1e-9. Se preservan las evidencias de las dos ejecuciones y se identifican las consultas posteriores a archivos. La rúbrica adicional y el artículo científico conservan su estado anterior; esta ampliación corresponde al informe técnico y sus evidencias.

Estado actual del informe con evidencias: 57 páginas, 21 figuras, 22 tablas, 13 bloques de código y 18 filas de correspondencia. Nueve capturas reales incorporadas y once principales conservadas en el paquete. El índice fue contrastado con la última renderización; no quedan páginas vacías.
