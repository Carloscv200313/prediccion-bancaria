# Evidencias del informe de Big Data

El informe enlaza los 18 apartados con fuentes bibliográficas, diagramas, código y archivos generados. Las etapas experimentales incluyen capturas reales de terminal, con comandos y consultas a resultados identificadas como tales.

## Archivos de consulta

- `artifacts/metrics/section_evidence.csv`: matriz de los 18 apartados.
- `artifacts/metrics/report_lineage.csv`: origen de cada figura, tabla y bloque de código del Word.
- `artifacts/evidence/reproduction_run/screenshots/manifest.json`: once capturas principales y hashes.
- `artifacts/evidence/reproduction_run/screenshots/*.png`: capturas originales, sin redibujar salidas.
- `artifacts/evidence/reproduction_run/terminal/*.typescript`: transcripciones reales de las consultas capturadas.
- `artifacts/evidence/reproduction_run/launcher_exit_code.txt`: código de salida del lanzador completo; valor observado 0.
- `artifacts/evidence/reproduction_run/comparison.json`: comparación independiente entre la reproducción y el experimento base.
- `artifacts/evidence/reproduction_run/workspace/artifacts/`: resultados y logs de la reproducción.

## Qué acredita cada tipo de evidencia

Una captura del terminal registra una salida visible de comandos reales. Cuando muestra un lector de JSON/CSV, acredita la consulta del archivo y se identifica como tal; no se presenta como una captura histórica del momento de entrenamiento. Los logs, IDs de aplicación y modelos persistidos respaldan la ejecución que produjo esos archivos.

Los gráficos se generaron con Matplotlib desde agregaciones Spark. No se emplearon capturas fabricadas, imágenes generadas por IA o valores inventados. Las capturas corresponden a ventanas reales de xterm en una pantalla Xvfb aislada, capturadas por sus píxeles con GDK. Esta pantalla evitó registrar otras aplicaciones del usuario. Las herramientas de captura se extrajeron temporalmente en `tmp/terminal-tools`; no se modificó el escritorio ni se instalaron paquetes globales.

## Reproducción completa

La prueba adicional utilizó el proyecto Docker `ta-bank-proof`, su propia red y volúmenes HDFS nuevos. Se ejecutó el mismo lanzador completo de la raíz, desde una copia del workspace. El script terminó con código 0, incluidos ETL/EDA, validación, modelos, sensibilidad temporal, figuras y verificación.

La comparación confirmó las mismas particiones, matrices, hiperparámetros y umbrales. Las áreas y demás métricas coinciden dentro de 1e-9; la diferencia máxima del test principal fue 6.66e-16. Tiempos e IDs de aplicaciones son distintos y se conservan por ejecución. Los archivos base del informe no fueron sustituidos.

Para revisar o repetir el procesamiento principal, seguir `README.md`. Las capturas documentan la ejecución adicional y no requieren reproducir una interfaz gráfica para entrenar los modelos. El workspace de prueba conserva una instantánea de los archivos que utilizó. La generación del informe actualizado utiliza el código de la raíz.

Ambos proyectos Docker quedaron detenidos, con volúmenes conservados. No se modificaron los servicios de otros proyectos del equipo anfitrión.
