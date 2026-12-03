# Bank Marketing — Informe interactivo

Portal estático del informe académico. Incluye íntegros los 18 apartados, referencias, anexos, 21 figuras, 22 tablas, código y descargas del Word y del paquete de evidencias. Los gráficos interactivos consumen agregados y métricas ya ejecutados; no se entrena en el navegador.

## Abrir

Abrir `dist/index.html` directamente, incluso sin conexión. Para servir por HTTP:

```bash
python3 -m http.server 8088 --bind 127.0.0.1 --directory web-bank-marketing/dist
```

Entrar en http://127.0.0.1:8088. Si la terminal se encuentra dentro de esta carpeta, usar `--directory dist`.

## Docker

Desde esta carpeta:

```bash
docker compose up -d --build
```

Entrar en http://localhost:8088. Para detener: `docker compose down`.

## Actualizar el contenido

Desde la raíz del proyecto, ejecutar `build.py` con Python y `python-docx` instalado. Extrae el contenido en el orden del Word, copia imágenes y archivos originales y escribe `dist/report-data.js`. Conserva `index.html`, `app.js` y `styles.css`.

El manifiesto `dist/data/site-build.json` registra el SHA-256 del documento fuente y los conteos. Los CSV descargables conservan sus valores originales. El sitio requiere JavaScript para navegar y contiene fuentes locales para funcionar sin CDN.

La publicación privada de Sites se identifica en `.openai/hosting.json`. La portada no acredita cumplir una rúbrica adicional que no se haya recibido.

## Validación

Se ejecutaron 14 comprobaciones funcionales con jsdom 26.1.0 y se verificaron HTTP 200 y el contenedor en ejecución. Informe de comprobación: `dist/data/site-validation.json`. La revisión visual en navegador está pendiente por un bloqueo de conexión de la aplicación; no se han generado capturas ficticias.

Para repetir la comprobación DOM desde la raíz del proyecto:

```bash
npm install --prefix tmp/site-qa --no-save --package-lock=false jsdom@26.1.0
node web-bank-marketing/verify.cjs
```

El contenedor utiliza la [imagen oficial de Python](https://hub.docker.com/_/python), con versión y digest fijados en el Dockerfile. Su tarea es servir archivos estáticos; el procesamiento distribuido permanece en el Compose principal.
