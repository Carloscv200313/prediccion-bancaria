# 04 — Plan de ejecución, informe y artículo

## Fases y criterios de cierre
| Fase | Tarea | Evidencia mínima |
|---|---|---|
| 0 | Leer captura/PDF y crear trazabilidad | Requisitos literales, mapa de entregables y pendientes |
| 1 | Descargar dataset y validar requisitos | CSV original, fuente, hash, tamaño, conteo y diccionario |
| 2 | Configurar infraestructura | Compose, versiones, HDFS y Spark operativos, logs/capturas |
| 3 | ETL y modelado de datos | Esquema, diagramas, reportes de calidad, CSV y Parquet |
| 4 | EDA | Tablas y figuras reproducibles con interpretación |
| 5 | ML y validación | Baseline, dos modelos, CV, métricas, umbral y modelos guardados |
| 6 | Auditoría | Pruebas, reproducción desde cero y verificación de fuga |
| 7 | Redacción | Word, artículo, referencias, anexos y contribuciones reales |

## Organización del informe técnico
Mínimo 30 páginas según revisión previa; se mencionaron 18 apartados. La siguiente lista es un mapa provisional de contenidos, NO el índice literal oficial. Sustituir títulos y orden por los del PDF en fase 0; no agregar capítulos que contradigan la plantilla.

1. Carátula institucional: universidad, facultad/escuela, curso, título, docente, integrantes, ciclo y fecha (datos por confirmar).
2. Índice automático, figuras y tablas cuando corresponda.
3. Resumen y palabras clave; abstract si se exige.
4. Introducción y contexto de marketing bancario.
5. Planteamiento, formulación y delimitación del problema.
6. Objetivos, justificación e hipótesis si corresponde.
7. Marco teórico y antecedentes: Big Data, HDFS, Spark, ETL, clasificación, métricas, literatura del caso.
8. Metodología (propuesta: CRISP-DM, ajustar a la exigida).
9. Descripción, procedencia, diccionario y calidad inicial del dataset.
10. Arquitectura Big Data: diagrama, servicios, configuración, recursos y justificación.
11. Modelado conceptual, lógico y físico de los datos.
12. ETL: extracción, transformación, carga, decisiones y auditoría.
13. EDA: figuras, tablas e interpretación.
14. Desarrollo de modelos: features, separación, baseline, algoritmos e hiperparámetros.
15. Validación y resultados: CV, métricas, matrices, curvas, comparación y tiempos.
16. Discusión, limitaciones, ética, conclusiones, recomendaciones y trabajo futuro.
17. Referencias verificadas y anexos de código/evidencias según índice oficial.
18. Participación grupal al final: porcentajes reales acordados, sumando 100%.

Distribución orientativa: introducción/problema/objetivos 4–5 páginas; marco teórico 4–5; metodología/datos 4–5; arquitectura/modelado/ETL 7–9; EDA 4–5; ML/resultados/discusión 7–9; conclusiones/referencias/anexos según rúbrica. Confirmar si portada/anexos cuentan para el mínimo. No rellenar páginas con capturas redundantes.

## Artículo científico
Máximo 12 páginas, formato BIOTECH & ENGINEERING según revisión previa. Obtener y respetar plantilla original (columnas, fuentes, márgenes, encabezados, idiomas, citas). Estructura tentativa: título, autores/afiliación reales, resumen, palabras clave, introducción, metodología, resultados, discusión, conclusiones y referencias. Usar solo resultados verificados del informe y evitar duplicar anexos extensos. Verificar qué documentos o formatos adicionales pide la docente.

## Estilo y referencias
Word editable, texto negro, diseño académico sobrio, títulos jerárquicos, tablas legibles, imágenes sin cortes y numeración de figuras/tablas. No inventar carátula, docente ni integrantes. Verificar normas bibliográficas de la profesora; usar APA 7 solo como propuesta si no hay norma indicada. Citar UCI, artículo de Moro et al., documentación oficial de Hadoop/Spark/Docker correspondiente a las versiones reales y artículos académicos pertinentes. Buscar antecedentes reales y comprobar DOI, fecha, autores y enlace; no afirmar que una fuente reciente es obligatoria sin revisar la rúbrica.

## Matriz de trazabilidad a crear
`docs/requirements/TRACEABILITY.md`: una fila por requisito literal con fuente (PDF página o captura), interpretación, archivo de implementación, prueba, evidencia, sección del informe, estado (pendiente/en curso/verificado/bloqueado). No marcar verificado sin evidencia. Registrar diferencias entre requisitos y propuestas del agente.

## Multiagentes opcionales
Orquestador: mantiene contratos de esquema, plan y dependencias. Agente infraestructura: Compose/HDFS/Spark. Agente datos: ingestión, ETL y EDA. Agente ML: pipeline y validación. Agente documentación: Word, artículo y referencias a partir de artefactos. Agente QA: verifica criterios y reproduce. No permitir escrituras simultáneas al mismo archivo; entregar cambios pequeños y revisar antes de integrar. El orquestador resuelve decisiones transversales y registra resultados.

## Lista final de aceptación
- [ ] Requisitos oficiales contrastados con PDF y captura completos.
- [ ] Dataset exacto, procedencia, hash, licencia y dimensiones verificados.
- [ ] README con instalación, comandos reales, reinicio seguro y ejecución completa.
- [ ] HDFS y Spark operan realmente; resultados y logs conservados.
- [ ] ETL auditable; esquema y conteos reconciliados.
- [ ] EDA con gráficos y tablas interpretados sin causalidad injustificada.
- [ ] Modelos reproducibles, baseline, CV y test independiente sin fuga de información.
- [ ] Resultados numéricos reales, comparables y vinculados a archivos fuente.
- [ ] Informe Word de extensión y estructura exigidas, artículo en plantilla oficial.
- [ ] Código, CSV procesado, referencias válidas y porcentajes reales de contribución.

## Entrega del agente por fase
Indicar objetivo, archivos creados/editados, comandos probados, salida real, pruebas superadas/fallidas, limitaciones y siguiente fase. No continuar silenciosamente ante una contradicción con la rúbrica o fallo que invalide resultados.
