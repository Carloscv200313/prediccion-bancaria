# Decisiones y pendientes

## 2026-11-30 — Recepción del aporte del equipo

- El usuario confirma que no existen un informe Word ni código previo fuera del aporte recién recibido; su elaboración forma parte del trabajo pendiente.
- Usar `Documentacion_Trabajo_Big_Data/` como planificación más reciente del equipo. Clasificación incluida; regresión y clustering siguen pendientes de confirmación con la docente.
- Conservar `bigdata-bank/`, su ZIP y los CSV recibidos como evidencia del aporte. No atribuir porcentajes ni autoría individual de secciones sin información del equipo.
- Conservar ambos CSV raw intactos. Son idénticos por SHA-256 y utilizan coma; configurar el lector en lugar de convertirlos innecesariamente. El usuario permite una conversión si fuera necesaria.
- Los resultados recibidos son preliminares: existe un log de ejecución, pero el pipeline no se ha reproducido en esta sesión. No presentarlos como resultados de una ejecución propia ni como evaluación definitiva.
- Corregir en una futura implementación la separación de entrenamiento/prueba, el ajuste de transformaciones y pesos dentro de entrenamiento/folds, y la selección de modelo mediante validación. No seleccionar por test.
- El PDF oficial continúa ausente. `AGENTS.md` exige leerlo antes de codificar; se avanza con inspección, especificación y auditoría, sin modificar todavía la implementación.
- Docker y Compose están disponibles: daemon 29.7.2 y Compose v5.5.0. La validación de configuración Compose pasa; esto no demuestra servicios operativos.

Ver `docs/AUDITORIA_APORTE.md` para evidencias, riesgos y siguientes etapas.

## 2026-11-30 — Lectura de TA_BIGDATA.pdf

- Inspeccionadas visualmente las tres páginas y extraído el texto con Poppler. El archivo es la base de informe que aporta el usuario: portada, introducción y 18 apartados. Usar su orden literal en el informe final y conservar los datos reales de portada.
- La afirmación anterior de que no había un borrador queda actualizada: ahora sí existe este borrador PDF; continúa sin existir un Word editable en la carpeta.
- Creada `docs/requirements/TRACEABILITY.md` y conservada extracción en `docs/requirements/TA_BIGDATA_texto.txt`.
- Distinguir la base de informe recibida del PDF original de lineamientos. El segundo sigue ausente; no considerar que este archivo confirma rúbrica, extensión, plantilla del artículo o tres tareas obligatorias. No borrar este pendiente ni atribuirle requisitos ausentes.
- El texto inicial del informe usa clasificación, consistente con el alcance inicial del equipo. Conservar ese alcance hasta recibir una instrucción distinta; regresión y clustering no se dan por obligatorios.

## 2026-11-30 — Ejecución corregida e informe

- El usuario autoriza terminar el informe con el PDF disponible como estructura. Se continúa con clasificación binaria y se documenta que no se ha recibido la rúbrica original. No se agregan tareas de regresión o clustering sin un objetivo independiente.
- Descargada distribución UCI y verificada CC BY 4.0 en su ficha. CSV oficial: 5 834 924 bytes, SHA-256 `74adfc578bf77a7ff4bb1ba4a9f8709d9e3c6907342959c2c8416847e0afb4d8`. Sus filas y orden coinciden exactamente con el CSV recibido, aunque este usa comas.
- Implementación corregida en raíz, `src/`, `config/`, `scripts/`; aporte `bigdata-bank/` sin cambios. Docker independiente `ta-bank`, interfaces en localhost, sin Jupyter.
- Fijados Spark 3.5.1 y Hadoop 3.2.1 mediante versiones/digests. La documentación pública de Spark consultada es 3.5.7 (rama 3.5); se verificaron APIs y parámetros con la ejecución real 3.5.1.
- NumPy y pandas/Arrow son dependencias de importación de MLlib; el procesamiento principal, correlaciones, tasas y exportaciones completas se ejecutan con Spark. Matplotlib consume tablas agregadas dentro de Docker. El Word se edita con el runtime de documentos, fuera del cómputo analítico.
- Preservar unknown, extremos y los 12 duplicados excedentes; cero eliminaciones y cero rechazados. Excluir duration y campaign del vector; esta última exclusión es conservadora por disponibilidad temporal.
- Grid acotado: LR regParam 0.01/0.1 (L2), RF 30 árboles y profundidades 5/8. Tres folds agrupados, sin pesos. Se reduce el grid orientativo de los MD para un experimento local verificable; no se afirma optimización exhaustiva.
- Separación por hash de perfil sin target, aproximadamente 80/20, no estratificación exacta: train 32 873, test 8 315. Los folds también agrupan perfiles. Cero solapamientos de huellas; esto no acredita independencia de clientes.
- Selección por PR-AUC media: RF profundidad 8, 0.4607527. Umbral RF 0.20 elegido en OOF por F1; ningún ajuste posterior con test. En prueba: PR-AUC 0.4490949; ROC-AUC 0.7908435; TP 475, FP 593, FN 417, TN 6 830; F1 0.4846939.
- Sensibilidad temporal separada, sin usar la selección principal: LR fijo regParam=0.1 y umbral 0.5. Primeras 32 950 filas como periodo inicial; excluir 13 filas con perfiles presentes en las últimas 8 238. Test temporal con 2 540 positivos, ROC-AUC 0.7030158 y recall 0.1137795. No comparar PR-AUC temporal con la principal como si la prevalencia fuera igual.
- Los modelos LR/RF fueron guardados y recargados desde HDFS antes de evaluar. Verificador independiente recalcula métricas y áreas exactas desde los CSV sin entrenar con sklearn. Doce controles superados.
- Corregidas incidencias reales: librerías faltantes de la imagen base, cuantiles con enteros en API que requiere doubles y espera de HDFS con grep -q/pipefail. Los logs fallidos se conservan separados; no se consideran ejecuciones válidas.
- Detectada replicación solicitada 3 por el cliente Spark pese al default 1 del NameNode. Se fija `spark.hadoop.dfs.replication=1` para nuevas escrituras y se ejecuta setrep a 1 sobre /bank existente. Fsck y reporte final: cero bloques ausentes, corruptos o con replicación insuficiente.
- El navegador rechazó acceso a la UI local; no se insistió ni se simularon capturas. Se usan logs, reportes CLI de HDFS, versiones e identificadores de aplicaciones como evidencia. Capturas de interfaces pendientes si fueran exigidas por una rúbrica adicional.
- Word desarrollado con 18 apartados, referencias, anexos y última página de participación. No inventar los porcentajes: se solicitó acuerdo real al equipo y se conservan como pendientes si no llega respuesta. El artículo científico no se elabora en esta fase de cierre del informe solicitado; su plantilla sigue pendiente.
- Revisión final del Word: 43 páginas, 18 apartados numerados, 12 figuras y 21 tablas. Índice contrastado con el PDF renderizado; todas las páginas inspeccionadas visualmente. Se corrigieron bordes heredados de título, transparencia del escudo extraído del PDF, cortes de tablas y espaciado de referencias. QA en `artifacts/metrics/report_qa.json`.
- Después de capturar evidencia se detuvieron solamente los cinco servicios de `ta-bank` para liberar recursos. Se conservaron los volúmenes y los modelos en HDFS. Reinicio: `docker compose start`.

## 2026-12-01 — Código explicativo de los modelos de datos

- El usuario pide reforzar con código los modelos conceptual, lógico y físico. Se amplían únicamente esos apartados del informe; no se alteran ETL, predicciones, métricas ni configuración de ejecución.
- Modelo conceptual: añadir una representación declarativa Mermaid del mismo diagrama en `docs/models/conceptual.mmd`, diferenciada de un proceso de entrenamiento o de creación de tablas. El diagrama raster existente conserva su fuente real `src/plot_results.py`.
- Modelo lógico: mostrar el esquema de entrada y el tipado real de `src/etl_eda.py`, con explicación de row_id, DoubleType, categorías y label. Los fragmentos dependen del archivo completo y se identifican como extractos, sin fingir programas independientes.
- Modelo físico: mostrar rutas y escrituras reales, montajes/volúmenes de Compose y comandos de inspección ya ejecutados, enlazados con los reportes HDFS conservados.
- El usuario confirma que completará personalmente los porcentajes de participación. No se solicita nuevamente esa información ni se asignan cifras.
- Antes de regenerar, se comprobó que el Word coincidía con el hash de la versión previamente revisada; no había ediciones manuales que preservar. Se conserva una copia previa en `tmp/model_code_revision/`.
- Cierre de la ampliación: 46 páginas, 18 apartados, 12 figuras, 21 tablas y cinco bloques de código. El índice corresponde a la nueva paginación. El extracto lógico conserva los nodos AST y su orden respecto del ETL; el código de procesamiento, la configuración y los resultados numéricos permanecen idénticos por hash.
- Revisadas visualmente las tres páginas añadidas y el índice; los cuerpos de todas las páginas originales son idénticos píxel a píxel a la versión revisada anterior, salvo la renumeración del pie. Evidencia en `artifacts/metrics/report_qa.json` y `artifacts/evidence/documentation_revision.json`.

## 2026-12-01 — Evidencias por apartado y reproducción completa

- El usuario solicita evidencia de cada trabajo descrito, incluidas capturas de terminal y código en los demás apartados técnicos. Se amplía el Word con ocho páginas de evidencia por etapa y anexos de reproducción y correspondencia.
- Se crea `artifacts/evidence/reproduction_run/workspace`, una copia del código y configuración de procesamiento, y se ejecuta el lanzador completo bajo `COMPOSE_PROJECT_NAME=ta-bank-proof`. Sus red y volúmenes son independientes; los datos/resultados base no se sobrescriben.
- El lanzador completo termina con código 0. ETL, modelado, sensibilidad temporal, figuras y verificador quedan ejecutados consecutivamente. Esto cierra el pendiente anterior de probar el script final completo en una ejecución.
- Comparación posterior: mismas particiones, matrices, selección y umbrales; métricas del test principal dentro de 1e-9, diferencia máxima 6.66e-16. Doce comprobaciones de comparación superadas, además de los doce controles del verificador de resultados. Los tiempos e IDs no se igualan artificialmente.
- Once capturas principales reales de xterm, obtenidas en una pantalla Xvfb aislada con GDK; nueve se incorporan al informe. No se redibujan salidas ni se simulan interfaces. Los lectores de JSON/CSV quedan identificados como consultas posteriores a los archivos de la reproducción. Se conservan transcripciones, dimensiones y hashes.
- Herramientas de captura extraídas localmente en tmp a partir de paquetes públicos; no se instala software global ni se cambia la configuración del escritorio. El servidor de pantalla y los terminales propios se cierran después de capturar.
- El proyecto Docker de prueba se detiene conservando sus volúmenes. El original ta-bank no se modifica y permanece detenido. No se tocan servicios de otros proyectos.
- Fuentes de la matriz de 18 apartados en `section_evidence.csv`; código y capturas se enlazan desde `report_lineage.csv`. Introducción, problema y estado del arte se sustentan mediante fuentes y diseño; no se les atribuye una ejecución inexistente. Trabajo futuro se mantiene como propuesta.
- Cierre documental de la versión con evidencias: 57 páginas, 18 apartados, 21 figuras (12 analíticas y nueve capturas), 22 tablas y 13 bloques de código. Matriz de correspondencia de 18 filas. Índice y páginas revisados; no hay páginas vacías.
- Se conserva el directorio analítico con sus quince PNG originales; el Word carga las capturas directamente desde evidence/reproduction_run/screenshots para no alterar el conteo del programa de gráficos en futuras ejecuciones.

## 2026-12-02 — Portal interactivo solicitado por el usuario

- El usuario solicita expresamente una página web que reúna todos los puntos detallados del informe, imágenes, gráficos e interacción. Esta instrucción amplía el alcance anterior, que no contemplaba una aplicación web. Se crea un portal estático; no se cambian Spark, HDFS, modelos ni resultados.
- Fuente narrativa: `output/Informe_Big_Data_Bank_Marketing.docx`, SHA-256 `1567a2908619bb8f4be1ae110a095c5ec69482c4ba7f57d26be5b57081595667`. Extracción ordenada: 18 apartados y 6 capítulos complementarios, 21 figuras, 22 tablas y 364 bloques. Se conservan los 13 fragmentos rotulados de código, además del hash monoespaciado y los comandos del anexo.
- `web-bank-marketing/build.py` copia imágenes del Word y agregados CSV reales. El explorador distingue claramente categorías de la muestra completa, métricas finales de prueba y grilla OOF de entrenamiento. El deslizador recorre resultados existentes; no reentrena ni optimiza con prueba.
- Portal sin dependencias de CDN y utilizable sin conexión desde `dist/index.html`. Incluye índice, búsqueda sin acentos, imágenes ampliables, código copiable, tablas, impresión y descargas de Word/ZIP intactos.
- Servidor opcional en Docker Compose separado del cómputo analítico. Imagen oficial Python comprobada en https://hub.docker.com/_/python y descargada realmente; versión 3.11.14-slim-bookworm y digest `sha256:65a93d69fa75478d554f4ad27c85c1e69fa184956261b4301ebaf6dbb0a3543d`. Puerto ligado únicamente a 127.0.0.1:8088. Sin paquetes Python adicionales.
- Pruebas: sintaxis JavaScript válida; configuración Compose válida; construcción y arranque reales; HTTP 200. Catorce comprobaciones funcionales en jsdom 26.1.0 superadas. Incluyen las cuatro configuraciones de modelos y los 26 puntos OOF. No se confunde DOM simulado con navegador real.
- La revisión visual está pendiente: el intento de conectar Chrome informó que la aplicación requiere una política de red y actualización. No se sustituyó por otra automatización de navegador ni se inventaron capturas. Resultado explícito en `dist/data/site-validation.json`.
- Se prepara publicación privada mediante Sites y entrega local; el registro de publicación se conserva en `artifacts/evidence/web_delivery/` una vez completado. No se modifica la visibilidad a pública.
- Cierre de publicación: la primera subida Git devolvió HTTP 403 al caducar el acceso temporal. Se renovó la credencial del mismo sitio, se reconciliaron los cambios remotos y la nueva subida finalizó correctamente. No se conservan credenciales en archivos.
- Sites confirmó `succeeded` para la publicación privada del commit `680a6d6a0a32e93e285fcd4c5f2ac5e4b5c77d5a`: https://bank-marketing-informe-interactivo.jauntydish5.chatgpt.site. Recibo completo sin secretos: `artifacts/evidence/web_delivery/deployment.json`.
- Entrega local: `output/Pagina_Web_Bank_Marketing.zip` (19 674 429 bytes; CRC comprobado), con fuentes y portal sin conexión. Contenedor web activo en http://localhost:8088. Verificados los 45 archivos servidos: HTTP 200 y tamaños coincidentes. El servidor temporal de desarrollo fue detenido; permanece únicamente el contenedor de entrega.
- Archivos principales añadidos: `web-bank-marketing/dist/{index.html,app.js,styles.css,report-data.js}`, imágenes y fuentes locales, CSV y manifiestos, descargas, `build.py`, `verify.cjs`, `Dockerfile`, `compose.yaml`, `README.md` y `DESIGN.md`. Actualizados README general y este registro. Pendiente únicamente revisión visual con navegador, por el bloqueo documentado; la publicación y las pruebas funcionales están completadas.

## 2026-12-02 — Publicación en GitHub autorizada

- El usuario solicita incorporar el proyecto en `https://github.com/Carloscv200313/prediccion-bancaria.git` y usar `main`. Se verificó que el repositorio estaba vacío y que la cuenta conectada tenía permiso de escritura.
- Se prepara un repositorio Git en la raíz para el código académico, Docker, documentación, informe, evidencias y portal. El historial Git independiente del portal para Sites se conserva localmente; el padre incorpora sus archivos normales, sin crear un submódulo dependiente de Sites.
- Se amplía `.gitignore` para excluir temporales, dependencias, secretos locales, modelos y copias derivadas de datos y entregables. Se conserva el CSV original recibido, requerido por el verificador de procedencia; no se modifican sus bytes. Las copias originales del aporte siguen en disco.
- No se reentrenan modelos por publicar archivos. Se comprueban la selección de archivos, ausencia de secretos reconocibles, ausencia de archivos superiores a 100 MiB y coherencia de la configuración Compose. Las comprobaciones analíticas y funcionales previas permanecen documentadas.

## 2026-12-02 — Entrada de GitHub Pages

- El usuario informa que Pages muestra el README. La API confirma publicación desde `main` y `/`, con construcción legacy; no existía `index.html` en la raíz. El portal en `/web-bank-marketing/dist/` ya respondía HTTP 200 y contenía el título correcto.
- Se añade `index.html` en la raíz con redirección relativa y enlace de respaldo al portal existente. Se añade `.nojekyll` para servir los archivos estáticos directamente. Se conserva la configuración de Pages y el contenido del informe; no se duplican los assets ni se requiere un workflow adicional.
- Se incorpora el enlace de Pages al inicio del README. La comprobación del despliegue debe confirmar el nuevo índice, el HTML del portal y los assets con HTTP 200. La revisión se realiza por HTTP, sin afirmar pruebas visuales de navegador.
