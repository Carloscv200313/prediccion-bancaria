# Planificación – Trabajo Aplicativo de Big Data

## 1. Objetivo general propuesto
Desarrollar un flujo reproducible de almacenamiento, procesamiento y análisis de datos con Docker, Hadoop/HDFS y Apache Spark, para estudiar y modelar la respuesta de clientes a campañas de telemarketing bancario mediante técnicas de Machine Learning.

## 2. Alcance: confirmado y pendiente
### Alcance inicial
Clasificación binaria para predecir la variable `y` del dataset Bank Marketing. Se propone comparar regresión logística y Random Forest.

### Confirmación pendiente con la profesora
Consultar si se exige implementar clasificación, regresión y clustering, o si basta con al menos uno de esos tipos.

**No confundir:** la regresión logística es un clasificador. No sustituye una tarea de regresión con target numérico.

## 3. Dataset y verificaciones
Fuente: UCI Machine Learning Repository – Bank Marketing.  
Enlace: https://archive.ics.uci.edu/dataset/222/bank%2Bmarketing  
Archivo esperado: `bank-additional-full.csv`.

Valores esperados:
- 41,188 registros.
- 20 variables de entrada.
- Una variable objetivo (`y`).
- CSV separado por `;`.
- Tamaño aproximado reportado: 5.5 MB.

Antes de procesar:
1. Descargar el archivo de la fuente oficial.
2. Conservar una copia original sin modificar.
3. Verificar versión, nombre, número de filas y columnas.
4. Comprobar el tamaño del CSV.
5. Confirmar el esquema, los tipos y los valores de `y`.
6. Registrar fecha de descarga y referencia de la fuente.

La profesora solicita entre 10,000 y 50,000 registros, al menos cinco variables independientes, una variable objetivo y un CSV de aproximadamente 2 a 10 MB.

## 4. Tareas analíticas

### A. Clasificación – incluida en el alcance inicial
- Target: `y`.
- Clases: `yes` y `no`.
- Modelos propuestos: regresión logística y Random Forest.
- Métricas: Accuracy, Precision, Recall, F1-Score, matriz de confusión y ROC-AUC.
- Revisar el desequilibrio de clases; no interpretar Accuracy de forma aislada.
- Si la predicción se realiza antes de la llamada, excluir `duration` para evitar fuga de información.

### B. Regresión – solo si se exige
Seleccionar una variable objetivo numérica existente en el dataset después de revisar su significado, distribución, calidad y utilidad. No se ha seleccionado todavía.

Después:
- Definir predictores y target.
- Separar entrenamiento y prueba.
- Entrenar modelos de regresión apropiados.
- Ajustar hiperparámetros y validar.
- Evaluar con MAE, RMSE y R².
- Interpretar errores y limitaciones.

No reutilizar la regresión logística como si fuera regresión numérica.

### C. Clustering – solo si se exige
- Objetivo: identificar segmentos de clientes similares.
- Seleccionar y justificar variables.
- Preparar variables numéricas y categóricas.
- Escalar variables cuando corresponda.
- Elegir y justificar algoritmo y número de grupos.
- Perfilar los clusters.
- Evaluar con Silhouette Score y Davies-Bouldin Index, cuando corresponda.
- Explicar aplicaciones y limitaciones.

El algoritmo, número de clusters y variables todavía están pendientes.

## 5. Arquitectura técnica
Flujo:

`CSV original → Docker → Hadoop/HDFS → Spark/PySpark → ETL/EDA → Machine Learning → Resultados`

### Docker
Definir servicios, red, volúmenes, variables de entorno y versiones. Guardar los archivos de configuración y comandos.

### Hadoop/HDFS
Crear directorios, cargar datos originales y procesados, verificar rutas y guardar evidencia de almacenamiento.

### Spark/PySpark
Leer el CSV indicando encabezados y `sep=';'`; validar esquema y tipos; ejecutar ETL, EDA y modelos; persistir resultados.

La arquitectura dibujada no demuestra por sí sola que el entorno esté implementado: se requieren evidencias reales de ejecución.

## 6. Modelado de datos
- **Conceptual:** representar los conceptos del dominio y sus relaciones según los campos disponibles.
- **Lógico:** definir atributos, tipos lógicos, identificadores disponibles y reglas. No inventar identificadores o relaciones ausentes.
- **Físico:** documentar formatos, rutas HDFS, estructura de carpetas, volúmenes Docker y particiones si se justifican y se implementan.

## 7. ETL
1. Extracción del CSV.
2. Inspección de esquema, conteos y valores.
3. Limpieza de duplicados y formatos inválidos.
4. Identificación y tratamiento justificado de valores faltantes.
5. Análisis de outliers y decisión documentada.
6. Transformación de tipos y codificación de categóricas.
7. Escalado cuando corresponda.
8. Creación de nuevas variables solo si se justifican.
9. Integración de otras fuentes solo si realmente se incorporan.
10. Carga de los datos procesados en la ubicación definida.

Registrar conteos antes y después de cada etapa.

## 8. EDA
Incluir:
- Estadísticos descriptivos.
- Distribuciones y frecuencias.
- Histogramas y boxplots.
- Correlaciones apropiadas.
- Análisis de valores faltantes.
- Calidad y consistencia.
- Distribución de `y`.
- Visualizaciones con interpretación escrita.

Los gráficos deben generarse a partir de la ejecución real.

## 9. Modelos, ajuste y validación
Para cada tarea:
1. Definir variables de entrada y objetivo.
2. Dividir entrenamiento y prueba.
3. Evitar fuga de información.
4. Construir el pipeline de preparación y modelado.
5. Entrenar modelos candidatos.
6. Ajustar hiperparámetros.
7. Aplicar validación cruzada cuando corresponda.
8. Guardar parámetros, semillas y métricas.
9. Seleccionar el modelo con criterios explícitos.

Comparar modelos que resuelvan la misma tarea. No comparar directamente métricas de clasificación con métricas de regresión o clustering.

## 10. Resultados y discusión
Incluir solamente resultados obtenidos mediante ejecución:
- Métricas por modelo.
- Tablas comparativas.
- Matrices de confusión y curvas pertinentes.
- Importancia de variables o interpretaciones disponibles.
- Perfiles de clusters, si se realiza clustering.
- Limitaciones, errores y posibles sesgos.
- Aplicaciones para la organización.

Distinguir resultados observados, interpretación y propuestas futuras. No anticipar métricas ni afirmar que un modelo es superior antes de ejecutar la comparación.

## 11. Estructura obligatoria del informe
1. Introducción.
2. Planteamiento del problema.
3. Estado del arte.
4. Descripción de datos.
5. Arquitectura Big Data.
6. Modelo conceptual.
7. Modelo lógico.
8. Modelo físico.
9. ETL.
10. EDA.
11. Construcción de modelos.
12. Ajuste de hiperparámetros.
13. Validación.
14. Comparación de modelos.
15. Resultados.
16. Discusión.
17. Conclusiones.
18. Trabajo a futuro.

## 12. Entregables finales
- Informe técnico de 30 páginas o más.
- Artículo científico de máximo 12 páginas en formato BIOTECH & ENGINEERING.
- Código fuente.
- Datos procesados.
- Evidencias de Docker, Hadoop/HDFS y Spark.
- Porcentaje de participación de cada integrante en la última página, acordado por el equipo.

## 13. Orden recomendado de ejecución
1. Consultar a la profesora si exige las tres tareas.
2. Descargar y verificar el dataset.
3. Definir alcance final y, si aplica, target numérico de regresión.
4. Diseñar arquitectura y modelos de datos.
5. Levantar Docker, Hadoop/HDFS y Spark.
6. Ejecutar y documentar ETL.
7. Ejecutar EDA y generar gráficos.
8. Entrenar, ajustar y validar modelos.
9. Comparar y documentar resultados reales.
10. Redactar discusión, conclusiones y trabajo futuro.
11. Preparar artículo, código y datos procesados.
12. Completar integrantes y porcentajes.
13. Revisar extensión y todos los entregables.

## 14. Pendientes
- Confirmación de la profesora sobre clasificación, regresión y clustering.
- Descarga y verificación de `bank-additional-full.csv`.
- Selección justificada de target numérico, si se exige regresión.
- Definición de variables y algoritmo para clustering, si se exige.
- Ejecución real de Docker/Hadoop/Spark.
- Obtención de métricas, gráficos y evidencias.
- Nombres, roles y porcentajes de participación del equipo.
