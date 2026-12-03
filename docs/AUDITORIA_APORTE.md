# Auditoría del aporte bigdata-bank

Fecha de revisión: 2026-11-30, zona America/Lima.

## Alcance y evidencia recibida

Se inspeccionaron Compose, Dockerfile, configuración HDFS, lanzador, cuatro archivos Python, informe ETL, tablas de resultados y cierre del log de modelado. Hay siete figuras EDA, un CSV procesado y resultados de dos clasificadores. No hay informe Word ni artículo. No se ejecutaron ETL, EDA ni entrenamiento en esta revisión.

`output/modelado.log` registra Spark 3.5.1, conexión a master y worker, métricas y cierre con código 0. Sus marcas de tiempo son del 2026-12-01; no se ha confirmado la zona horaria de origen. Esto es evidencia recibida del equipo, no reproducción local ni comprobación independiente de la configuración exacta usada.

## Comprobaciones realizadas

| Comprobación | Resultado |
|---|---|
| Comparación de raw raíz y `bigdata-bank/data/raw/` | Idénticos, 4 928 744 bytes cada uno |
| SHA-256 de ambos raw | `0aaedb5064cab322e74b295bffb02300cf18711e1735d2dcdc2fcc0b5324dcbc` |
| Inspección estructural previa del raw | Coma; 41 188 registros, 21 columnas; no=36 548, yes=4 640 |
| Cinco CSV raíz frente a sus salidas en `bigdata-bank/output/` | Idénticos byte a byte |
| `ast.parse` sobre cuatro fuentes Python | Sin errores de sintaxis; no comprueba ejecución ni dependencias |
| Recalcular accuracy, precision, recall y F1 con TP/FP/FN/TN | Coinciden con ambos CSV, tolerancia absoluta 1e-12 |
| Tamaño de test según matrices | 8 211 en ambos modelos, con 912 positivos |
| `docker compose -f bigdata-bank/docker-compose.yml config --quiet` | Código 0 |
| `docker compose version` | v5.5.0 |
| `docker info --format '{{.ServerVersion}}'` | 29.7.2 |

El informe ETL recibido reporta 41 188 entradas y 41 176 salidas tras eliminar 12 duplicados; no es un conteo obtenido aquí por ejecución del ETL.

## Resultados recibidos, preliminares

Fuente: `bigdata-bank/output/results/comparacion_modelos.csv`.

| Modelo | Accuracy | Precision positiva | Recall positivo | F1 positivo | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Random Forest | 0.851297 | 0.390813 | 0.606360 | 0.475290 | 0.787062 |
| Regresión logística | 0.825478 | 0.342408 | 0.620614 | 0.441326 | 0.777275 |

La línea base siempre-no tendría accuracy 0.888929 en este test, calculada a partir de las matrices recibidas, y recall positivo 0. Esto ilustra por qué accuracy no basta; no invalida por sí solo los clasificadores ni acredita utilidad operativa. No se recalculó ROC-AUC: faltan scores de predicción para verificarlo independientemente.

## Hallazgos que requieren corrección

1. **Preparación antes de separar datos:** ETL calcula modas y límites IQR sobre todos los registros. Si se mantienen estas transformaciones, deben ajustarse dentro de entrenamiento y de cada fold. Conservar `unknown` y valores extremos válidos es la opción inicial del plan original.
2. **Pesos antes de separar:** modelado calcula proporciones usando también las etiquetas de test. Calcular pesos dentro de cada train/fold o comenzar por una comparación sin pesos.
3. **Selección mediante test:** el script ordena por ROC-AUC de test y anuncia un modelo final. Seleccionar con validación; congelar modelo y umbral antes de la evaluación final. Añadir PR-AUC por el desequilibrio y conservar baseline.
4. **Duplicados y separación:** se eliminan duplicados completos automáticamente y luego se usa `randomSplit`, sin agrupación por predictores ni estratificación explícita. Auditar justificación, conflictos y solapamientos; conservar un manifiesto de particiones. La semilla no sustituye esta evidencia.
5. **Cambios semánticos:** recortar edad/campaign/duration altera observaciones antes del análisis. Justificar cualquier recorte. El indicador adicional de contacto previo ayuda a interpretar `pdays=0`, pero debe documentarse el reemplazo de 999.
6. **EDA y exportación:** se recoge el dataset completo en pandas y se calcula allí la correlación y tasas. Mover agregaciones, correlaciones y exportación principal a Spark; limitar pandas a pequeñas tablas agregadas para gráficos. Añadir denominadores a tasas.
7. **Disponibilidad de variables:** `duration` está correctamente excluida del modelo. Sigue pendiente revisar disponibilidad de `campaign` y variables macroeconómicas al momento de predicción.
8. **Reproducción:** dependencias Python sin versiones fijas; servicios sin healthchecks; espera de DataNode sin tiempo límite; lanzador depende del directorio de trabajo. Verificar imágenes y compatibilidad en documentación oficial antes de cambiarlas. Preservar volúmenes HDFS.
9. **Acceso al entorno:** Compose publica puertos en todas las interfaces y Jupyter sin token. Limitar interfaces a localhost y ajustar acceso antes de levantar servicios con esta configuración.
10. **Evidencia faltante:** parámetros ganadores, resultados por combinación/fold, PR-AUC, predicciones con score, resúmenes de partición, manifiesto de versiones, licencia y procedencia verificada. Los modelos guardados en HDFS no vienen incluidos como archivos locales en el aporte.
11. **Interpretación:** coeficientes absolutos de logística pierden signo; presentar coeficientes con signo, categorías de referencia y escalado. No equiparar su magnitud directamente con importancia RF.

## Orden de continuación

1. Obtener PDF y plantilla oficial; confirmar alcance de tareas y matriz de requisitos.
2. Verificar procedencia/licencia y comparar raw con distribución UCI, conservando el aporte recibido.
3. Preparar una versión corregida, con configuración fija y protocolo experimental explícito.
4. Ejecutar Docker/HDFS/Spark, registrar comandos, pruebas, logs y resultados nuevos separados de los recibidos.
5. Elaborar informe Word y artículo desde figuras/tablas verificadas, con trazabilidad a fuentes y sin contribuciones inventadas.

Esta revisión crea solamente documentación de auditoría y decisiones; no cambia el código, los datos ni los resultados del compañero.
