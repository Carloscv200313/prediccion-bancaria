# Instrucciones para el agente de IA — Trabajo Aplicativo de Big Data

## Misión
Implementar un proyecto académico reproducible de clasificación binaria para predecir la suscripción a depósitos bancarios a plazo mediante Bank Marketing (UCI), utilizando Docker, Hadoop/HDFS, Apache Spark y PySpark MLlib. Preparar evidencias verificables para un informe técnico Word y un artículo científico.

## Orden de lectura
1. `01_REQUISITOS_Y_DATASET.md`: alcance, requisitos y diccionario.
2. `02_ARQUITECTURA_Y_PIPELINE.md`: diseño, ETL, EDA y ejecución.
3. `03_MACHINE_LEARNING.md`: experimentos y evaluación.
4. `04_INFORME_Y_PLAN.md`: documentación, tareas, pruebas y aceptación.

## Reglas obligatorias del agente
- Antes de codificar, inspecciona el repositorio y lee el PDF original `Lineamientos Trabajo_Aplicativo_Big_Data_2026-1.pdf` y la captura de requisitos. Extrae literalmente sus encabezados, rúbrica, formatos y restricciones en una matriz de trazabilidad. Si contradicen estas especificaciones, prevalece la profesora. Estos MD son un plan, no una transcripción del PDF: no fue posible reabrirlo al prepararlos.
- Trabaja por etapas: especificación → plan → implementación → pruebas → evidencias → documentación. Registra decisiones, supuestos, bloqueos y cambios en `docs/DECISIONS.md`.
- No inventes métricas, referencias, capturas, ejecución de comandos ni contribuciones de compañeros. Todo resultado debe provenir de una ejecución real. Marca como pendiente lo que no puedas ejecutar.
- Utiliza Spark para el procesamiento principal y MLlib para los modelos; no sustituyas silenciosamente HDFS/Spark por pandas o scikit-learn. Pandas se admite para pequeñas tablas agregadas o gráficos.
- Mantén el CSV original intacto, registra origen, tamaño exacto, SHA-256, conteo de registros y licencia verificada. No generes registros sintéticos para alcanzar los requisitos.
- Target: `y` (yes=1, no=0). No uses `duration` para el modelo principal. No ajustes transformadores ni hiperparámetros con el conjunto de prueba.
- No subas secretos, contraseñas, modelos pesados ni datos innecesarios al repositorio. Usa versiones compatibles y fijas; verifica documentación oficial antes de elegir imágenes Docker.
- Prioriza una solución local reproducible en Ubuntu con Docker Compose; no requieras servicios de pago. No agregues aplicación web, microservicios ni streaming salvo que la rúbrica lo exija.
- No declares que el dataset es masivo: es un ejercicio académico de procesamiento distribuido con volumen moderado.
- Al finalizar cada fase, entrega archivos modificados, comandos ejecutados, resultados de pruebas y pendientes. Conserva trazabilidad entre figuras/tablas del informe y sus archivos fuente.
