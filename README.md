# Trabajo Aplicativo de Big Data — Bank Marketing

**[Abrir el informe web interactivo](https://carloscv200313.github.io/prediccion-bancaria/)**

Informe principal: `output/Informe_Big_Data_Bank_Marketing.docx`.

Repositorio: https://github.com/Carloscv200313/prediccion-bancaria. Para obtener el proyecto:

```bash
git clone https://github.com/Carloscv200313/prediccion-bancaria.git
cd prediccion-bancaria
```

Se incluyen el código, el informe, las figuras, los agregados y el portal web. Los datos oficiales se adquieren con el script indicado abajo; los modelos, dependencias, temporales y copias de resultados procesados se regeneran. El paquete `output/Evidencias_Big_Data.zip` conserva las evidencias completas de la ejecución entregada. El ZIP de distribución de la página es una copia local adicional y no se versiona; sus archivos están en `web-bank-marketing/`.

El experimento corregido de la raíz usa Docker, Hadoop/HDFS 3.2.1 y Spark 3.5.1/MLlib. El aporte recibido en `bigdata-bank/` se conserva intacto y no debe confundirse con el pipeline de la raíz.

## Ejecución

Requisitos: Ubuntu, Docker Engine y Compose; acceso a Internet para adquirir imágenes y UCI. La ejecución probada anuncia un worker con 2 cores/3 GiB y utiliza un executor de 2 GiB y driver de 2 GiB. El host debe disponer de memoria adicional para Hadoop, JVM y Docker. Solo se publican interfaces en localhost.

```bash
python3 scripts/download_data.py
docker compose build
bash scripts/run_pipeline.sh
bash scripts/capture_evidence.sh
```

El original oficial en `data/source/` usa `;`. El original recibido en la raíz usa `,`. Ambos se conservan; el manifiesto comprueba contenido idéntico. La adquisición registra la fecha nueva si se vuelve a ejecutar.

El lanzador genera ETL/EDA, validación de 4 configuraciones × 3 folds, pipelines finales LR/RF y test, sensibilidad temporal LR fija, gráficos desde agregados Spark y verificación independiente. `src/plot_results.py` también puede ejecutarse por separado dentro de spark-client para regenerar figuras sin reentrenar.

```bash
docker compose exec -T spark-client python3 /workspace/src/plot_results.py
python3 scripts/verify_results.py
```

El pipeline sustituye resultados en `/bank/curated`, `/bank/validation`, `/bank/models`, `/bank/exports` y `artifacts/`. Para conservar otra ejecución, copiar los artefactos y cambiar las rutas o el nombre de proyecto antes de reentrenar. No elimina ni modifica los archivos recibidos en `bigdata-bank/`.

## Protocolo

- `y`: yes=1/no=0. `duration` y `campaign` fuera de features.
- Conservar unknown, outliers válidos y filas duplicadas auditadas.
- Separación 80/20 aproximada por hash de perfil de predictores; misma huella nunca cruza conjuntos ni folds. No es una estratificación exacta ni identifica clientes.
- Codificación y escalado ajustados en cada entrenamiento del fold. Sin pesos de clase ni imputaciones globales.
- Selección por media de PR-AUC; umbral por F1 de scores fuera de fold. Ambas decisiones fijadas antes del test.
- Mismos test y baseline para ambas familias. Scores y matrices exportados.
- Sensibilidad separada: LR con regParam=0.1 y umbral 0.5; último 20 % del orden original como test. Se excluyen del entrenamiento perfiles presentes en el periodo posterior.
- Replicación HDFS 1, un único equipo físico; no afirmar alta disponibilidad ni volumen masivo.

## Entregables y evidencia

- `artifacts/processed/bank_processed.csv`: CSV exportado por Spark.
- `artifacts/metrics/`: fuentes, calidad, particiones, CV, umbrales, selección, predicciones, métricas, sensibilidad y verificaciones.
- `artifacts/tables/`: agregaciones EDA Spark.
- `artifacts/figures/`: gráficos reproducibles desde tablas agregadas.
- `artifacts/evidence/`: contenedores, versiones, fsck, bloques, archivos HDFS y hashes de código.
- `artifacts/logs/`: logs de ejecución y de incidencias corregidas.
- `artifacts/metrics/report_lineage.csv`: trazabilidad de las figuras y tablas del informe.
- HDFS `/bank/models/LR` y `/bank/models/RF`: pipelines persistidos y recargados; no se incorporan modelos pesados al repositorio.

## Informe Word

El generador `scripts/build_report.py` utiliza python-docx y datos ya calculados; no reentrena. La ejecución de autoría de esta sesión usa el Python del runtime de documentos y su renderer empaquetado. Para regenerar fuera de Codex se necesita Python con python-docx, y LibreOffice/Poppler para revisión visual. La generación del documento es una etapa de edición, no procesamiento de datos de origen.

La estructura conserva los 18 apartados de `TA_BIGDATA.pdf`, los nombres y la portada. El archivo `config/participation.json`, si se proporciona, debe mapear los cinco nombres completos a sus porcentajes reales y sumar 100. Sin este archivo, la última página señala que los porcentajes están por completar. No se inventan contribuciones. La rúbrica original y la plantilla del artículo científico no están disponibles: no se consideran verificadas a partir del PDF de informe.

## Detención y reinicio

```bash
docker compose stop
docker compose start
```

Los volúmenes permanecen. Evitar `down -v`, que elimina el almacenamiento persistente. No hay Jupyter ni servicio de predicción publicado.

## Evidencias incorporadas en el informe

El Word incluye capturas reales junto a datos, arquitectura, ETL, EDA, modelos, ajuste, validación y resultados. El anexo C documenta el cierre del lanzador completo y el anexo D relaciona los 18 apartados con sus evidencias. Ver `docs/EVIDENCIAS.md`.

La reproducción independiente completa quedó en `artifacts/evidence/reproduction_run/`, proyecto `ta-bank-proof`: salida 0, doce controles de verificación y doce comprobaciones de comparación satisfactorios. Las mismas matrices y métricas se obtuvieron dentro de tolerancia 1e-9. Los logs y resultados originales permanecen separados de los de la reproducción. Las capturas de lectura posterior de archivos se identifican como consultas, no como ejecuciones históricas de esos procesos.

El paquete `output/Evidencias_Big_Data.zip` incluye las capturas originales, sus transcripciones, resultados, datos necesarios, código y documentación de origen. Excluye herramientas temporales de escritorio, modelos pesados y borradores anteriores.

## Informe web interactivo

El portal en [web-bank-marketing](web-bank-marketing/README.md) reúne los 18 apartados del Word, figuras, tablas, anexos y exploradores de resultados reales. Abrir `web-bank-marketing/dist/index.html` o ejecutar `docker compose -f web-bank-marketing/compose.yaml up -d --build` y entrar en http://localhost:8088.

Publicación privada: https://bank-marketing-informe-interactivo.jauntydish5.chatgpt.site. Copia descargable: `output/Pagina_Web_Bank_Marketing.zip`.
