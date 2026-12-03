# Resumen de la conversación – Trabajo Aplicativo de Big Data

## 1. Contexto y propósito
Se está preparando el Trabajo Aplicativo del curso **Big Data (2026-I)**. La profesora solicita un proyecto aplicado que evidencie el uso de Docker, Hadoop, Spark y técnicas de Machine Learning, además de ETL, modelado de datos, análisis y conclusiones.

## 2. Tema y dataset elegidos
El tema propuesto es la predicción de suscripción de depósitos bancarios mediante campañas de telemarketing, usando **Bank Marketing** del UCI Machine Learning Repository.

- Fuente oficial: https://archive.ics.uci.edu/dataset/222/bank%2Bmarketing
- Archivo elegido: `bank-additional-full.csv`.
- Registros esperados: 41,188.
- Variables de entrada: 20.
- Variable objetivo: `y`.
- Formato: CSV, separado por punto y coma (`;`).
- Tamaño aproximado reportado: 5.5 MB.

Antes de entregar, se debe comprobar que el archivo descargado sea esa versión y que sus dimensiones y tamaño cumplan los requisitos de la profesora.

## 3. Variable objetivo y alcance inicial
La variable objetivo es **`y`**:
- `yes`: el cliente aceptó contratar el depósito bancario a plazo.
- `no`: el cliente no lo aceptó.

El planteamiento inicial es un problema de **clasificación binaria**.

Los modelos inicialmente considerados son:
- Regresión logística.
- Random Forest.

**Aclaración metodológica importante:** la regresión logística es un algoritmo de clasificación, no un modelo de regresión numérica. Por tanto, comparar regresión logística con Random Forest cubre dos clasificadores, pero no una tarea independiente de regresión.

La variable `duration` representa la duración de la llamada. Si se pretende predecir la aceptación antes de realizar la llamada, debe excluirse porque su valor solo se conoce después de la interacción. Esta decisión debe explicarse para evitar fuga de información.

## 4. Título de trabajo propuesto
“Desarrollo de un sistema predictivo basado en tecnologías Big Data y Machine Learning para identificar la probabilidad de suscripción de depósitos bancarios mediante campañas de telemarketing”.

El título puede ajustarse al confirmar el alcance definitivo.

## 5. Arquitectura propuesta
Flujo conceptual:

`Dataset CSV → Docker → Hadoop/HDFS → Apache Spark/PySpark → ETL y EDA → Machine Learning → Resultados`

Esta es una arquitectura propuesta, no evidencia de que los servicios ya hayan sido ejecutados. Se necesitan capturas, logs, comandos y archivos generados para demostrar la implementación real.

## 6. Estructura del informe técnico solicitada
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

## 7. Entregables de la profesora
- Artículo científico.
- Informe técnico completo de 30 páginas o más.
- Código fuente.
- Datos procesados.

El artículo científico tiene un máximo de 12 páginas y debe seguir el formato BIOTECH & ENGINEERING indicado en los lineamientos. La última página del informe técnico debe incluir el porcentaje de participación de cada integrante, consensuado por el equipo.

## 8. Estado del trabajo
En la conversación se generó un borrador de informe Word y se mencionó un archivo de código PySpark. Sin embargo, no se habían ejecutado el CSV ni el entorno Docker/Hadoop/Spark para obtener resultados experimentales.

Por ello, no deben presentarse métricas, gráficos ni resultados de entrenamiento como reales hasta que se obtengan mediante ejecución. El borrador requiere revisión, ejecución del pipeline y actualización con evidencias.

## 9. Decisión metodológica pendiente
El plan actual contempla únicamente clasificación. Si la profesora exige los tres tipos de tareas (clasificación, regresión y clustering), será necesario ampliar el proyecto:

- **Clasificación:** mantener `y` como target y comparar regresión logística y Random Forest.
- **Regresión:** seleccionar y justificar una variable objetivo numérica; entrenar modelos de regresión y evaluarlos con MAE, RMSE y R².
- **Clustering:** segmentar clientes sin variable objetivo, justificar variables y algoritmo y evaluar los grupos, por ejemplo, con Silhouette Score y Davies-Bouldin Index.

Todavía no se ha elegido una variable numérica para regresión ni el algoritmo o las variables definitivas para clustering.
