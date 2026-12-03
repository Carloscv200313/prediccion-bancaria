# 03 — Modelos, validación y experimentos

## Diseño experimental
Clasificación supervisada binaria. Positivo: suscripción yes. Comparar baseline mayoritario, LogisticRegression y RandomForestClassifier de PySpark MLlib. GBT es opcional únicamente si hay tiempo o la rúbrica lo exige. Mantener la misma partición y protocolo para todos.

## Separación y prevención de fuga
- Propuesta inicial: 80% entrenamiento, 20% prueba, semilla 42; estratificar por clase y verificar proporciones y conteos. Si hay duplicados exactos, aplicar separación por grupos de huellas para no repartirlos; registrar limitaciones de estratificación agrupada.
- El dataset completo adicional está documentado como ordenado temporalmente. Conservar el orden original mediante identificador de fila estable obtenido durante la ingestión si se va a realizar un holdout cronológico; Spark no garantiza orden de lectura sin un identificador explícito. Reportar sensibilidad con último 20% como prueba temporal si el orden se confirma. No inventar timestamps ni asumir que random split estima rendimiento futuro.
- Separar test antes de ajustar indexadores, imputadores, escaladores, pesos de clase o seleccionar hiperparámetros. No usar test para escoger el modelo ni el umbral.
- `duration` fuera de features principales. `y` y `label` no entran en el vector. Revisar disponibilidad temporal de `campaign`, indicadores económicos y demás atributos (ver 01).

## Pipeline MLlib
1. Codificar target explícitamente como DoubleType, yes=1 y no=0; no usar un indexador que pueda invertir clases.
2. StringIndexer para predictores categóricos (`handleInvalid='keep'`), OneHotEncoder para logística. Para RF usar una representación categórica compatible y verificar `maxBins` si se usan índices; one-hot es una alternativa para mantener comparabilidad. No representar categorías nominales como números ordenados sin tratamiento.
3. Imputer de numéricas si aparecen faltantes reales, ajustado solo en train/fold. VectorAssembler con lista explícita de predictores. StandardScaler opcional para logística; no necesario para RF.
4. Encapsular preprocesamiento y estimador en Pipeline; ajustar cada fold de validación desde cero.
5. Calcular pesos inversos por clase en train (dentro de cada fold si se validan modelos ponderados); comparar sin pesos y con pesos usando `weightCol` si la versión lo soporta. No balancear test. Si no es viable reproducir pesos por fold con CrossValidator, implementar bucle manual y explicar.

## Hiperparámetros (propuestos, ajustar por recursos)
| Modelo | Parámetros |
|---|---|
| Regresión logística | regParam: 0, 0.01, 0.1; elasticNetParam: 0, 0.5; maxIter: 100 |
| Random Forest | numTrees: 30, 60; maxDepth: 5, 10; featureSubsetStrategy: auto; seed: 42 |

Usar 3 folds de validación cruzada estratificada o agrupada, con foldCol si la versión de Spark lo admite. Selección primaria por PR-AUC debido al desequilibrio. Registrar combinaciones, tiempos, score por fold y promedio. Para reducir consumo, usar grids pequeños y paralelismo limitado. Cualquier cambio queda en DECISIONS.md.

## Umbral y evaluación
Baseline siempre predice no: accuracy esperada cercana a 88,7% en distribución original, pero recall positivo cero; calcular valor real en test. No confundir accuracy alta con buen rendimiento.

Comparar:
- Accuracy=(TP+TN)/N.
- Precision positiva=TP/(TP+FP).
- Recall positivo=TP/(TP+FN).
- F1 positivo=2*precision*recall/(precision+recall).
- ROC-AUC y PR-AUC con scores continuos, no etiquetas binarias. En Spark usar BinaryClassificationEvaluator configurado con `areaUnderROC` y `areaUnderPR`; documentar método y no confundir PR-AUC con average precision.
- Matriz de confusión con filas real y columnas predicho, orden [no, yes]; especificidad y balanced accuracy como complemento.
- Tiempo entrenamiento, inferencia y tamaño modelo si es medible.

Calcular precision/recall/F1 de la clase positiva a partir de conteos, no reportar F1 ponderado de Spark como F1 positivo. Tratar divisiones por cero explícitamente. Probar umbral 0.5; explorar umbrales únicamente en validación (por ejemplo maximizar F1 positivo o lograr recall mínimo justificado). Congelar modelo y umbral antes de evaluar test una sola vez. Los scores no necesariamente son probabilidades calibradas, especialmente con pesos; si se presenta calibración, hacerlo con validación independiente.

## Interpretación y limitaciones
Regresión logística: coeficientes con nombres de features, categorías de referencia y escalado; RF: importancia de variables y advertencia de sesgo de la medida. No inferir efectos causales. Analizar errores FP/FN y consecuencias de priorizar clientes incorrectamente. Evaluar diferencias de recall y falsos positivos por grupos de edad si el tamaño es suficiente, sin usar el sistema para excluir personas ni afirmar equidad a partir de un solo indicador.

## Salidas esperadas (no son resultados ejecutados)
- `split_summary.json`, `cv_results.csv`, `test_metrics.csv`, `confusion_matrix.csv`, `predictions.csv` (label, score, prediction, identificador técnico sin datos personales innecesarios).
- Curvas ROC y PR, matriz de confusión por modelo, tabla de comparación, gráficos de importancia.
- PipelineModel guardado y recargable; esquema de entrada y prueba de inferencia de ejemplo.
- Semillas, configuración, versiones, duración, commits y limitaciones.

## Criterio de aceptación
Todas las métricas son calculadas por código reproducible sobre datos reales; los modelos comparten test, las transformaciones se ajustan en train y el informe distingue validación de prueba. No imponer una exactitud arbitraria ni fabricar resultados para cumplir una hipótesis.
