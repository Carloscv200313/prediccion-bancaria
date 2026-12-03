# 01 — Requisitos, problema y datos

## Tema propuesto
Desarrollo de un modelo predictivo basado en tecnologías Big Data y Machine Learning para identificar la probabilidad de suscripción de depósitos bancarios mediante campañas de telemarketing.

## Problema y objetivos
Las campañas bancarias pueden dedicar recursos a contactos que no terminan en contratación. Se busca estimar la probabilidad de respuesta positiva con información disponible al momento de decidir un contacto; el modelo apoya la priorización, no concede créditos ni determina elegibilidad.

Objetivo general: desarrollar y evaluar un pipeline distribuido de procesamiento y clasificación de los registros de marketing bancario.

Objetivos específicos:
1. Ingerir y almacenar datos originales en HDFS mediante un entorno Docker reproducible.
2. Caracterizar la calidad, distribución y relaciones de los atributos mediante ETL y EDA con Spark.
3. Entrenar y validar regresión logística y Random Forest, comparándolos con una línea base.
4. Evaluar las predicciones con métricas adecuadas al desequilibrio de clases y documentar limitaciones.

Pregunta: ¿Qué desempeño alcanzan los modelos de clasificación para identificar clientes que suscriben un depósito, utilizando información disponible antes de finalizar la llamada?
Hipótesis de trabajo (no resultado): al menos un modelo puede mejorar la detección de suscriptores frente a la línea base mayoritaria. Comparar empíricamente; no afirmar superioridad previa.

## Dataset seleccionado
- Fuente: UCI Machine Learning Repository, Bank Marketing, https://archive.ics.uci.edu/dataset/222/bank%2Bmarketing
- Archivo exacto: `bank-additional-full.csv`, dentro de la distribución `bank-additional`. No confundir con `bank-full.csv` ni `bank-additional.csv` (muestra reducida).
- Dimensiones esperadas: 41 188 registros, 20 predictores, una variable objetivo; CSV separado por punto y coma, cabecera presente, campos entrecomillados.
- Tamaño estimado: 5,5 MB descomprimido; medir bytes reales y reportar MB decimales y MiB.
- Unidad de análisis: registro de contacto/campaña de marketing bancario; no asumir cliente único, no hay ID de cliente confiable en el archivo.
- Referencia fundacional: Moro, S., Cortez, P., & Rita, P. (2014). A data-driven approach to predict the success of bank telemarketing. Decision Support Systems, 62, 22–31. DOI: 10.1016/j.dss.2014.03.001. Verificar metadatos y licencia en la fuente.

## Requisitos académicos recuperados de la revisión previa
| Requisito | Plan de cumplimiento |
|---|---|
| 10 000–50 000 filas | 41 188 esperadas; comprobar |
| Al menos cinco variables independientes | 20 originales; 19 candidatas al modelo principal |
| Una variable objetivo | y, binaria |
| CSV de 2–10 MB | Aproximadamente 5,5 MB; comprobar |
| Fuente autorizada | UCI |
| Docker, Hadoop, Spark, ETL, EDA y modelado | Implementación y evidencia por fase |
| Informe técnico mínimo 30 páginas, 18 apartados | Word siguiendo índice literal del PDF |
| Artículo máximo 12 páginas, formato BIOTECH & ENGINEERING | Obtener plantilla y seguirla |
| Código fuente y datos procesados | Entregar repositorio y exportaciones CSV |
| Porcentajes de participación en última página | Solicitar contribuciones reales |

Nota: requisitos recuperados de la conversación anterior. La captura y el PDF no pudieron reabrirse por error de acceso; verificar cada fila y cualquier requisito adicional antes de dar por cumplida la rúbrica.

## Diccionario completo esperado
| Campo | Tipo | Significado y tratamiento |
|---|---|---|
| age | entero | Edad, revisar rango |
| job | categórico | Ocupación, conservar unknown |
| marital | categórico | Estado civil |
| education | categórico | Nivel educativo |
| default | categórico | Incumplimiento crediticio |
| housing | categórico | Préstamo hipotecario |
| loan | categórico | Préstamo personal |
| contact | categórico | Medio de contacto |
| month | categórico | Mes del contacto |
| day_of_week | categórico | Día de la semana |
| duration | entero | Duración de llamada en segundos; excluir del modelo principal |
| campaign | entero | Número de contactos en campaña actual, incluye contacto actual |
| pdays | entero | Días desde contacto previo; 999 indica ausencia de contacto previo |
| previous | entero | Contactos en campañas anteriores |
| poutcome | categórico | Resultado campaña anterior |
| emp.var.rate | decimal | Tasa de variación de empleo |
| cons.price.idx | decimal | Índice de precios al consumidor |
| cons.conf.idx | decimal | Índice de confianza del consumidor |
| euribor3m | decimal | Euribor a tres meses |
| nr.employed | decimal | Indicador de empleo |
| y | categórico | Target: yes=1, no=0 |

La clase positiva es yes. Se esperan aproximadamente 4 640 positivos y 36 548 negativos (verificar al ingerir). No interpretar probabilidades como causalidad. El dataset es histórico y su generalización a otros países, bancos o años no está demostrada.

## Alcance temporal de predicción
Definir la predicción inmediatamente antes de un contacto planificado: `contact`, `month`, `day_of_week` y el número ordinal del contacto pueden conocerse si están planificados. Si `campaign` solo está disponible después del contacto o resume contactos futuros, excluirlo o usar únicamente el conteo previo verificable. Verificar disponibilidad de indicadores macroeconómicos al instante de decisión; evitar revisiones futuras. No inventar fechas exactas ni IDs.
