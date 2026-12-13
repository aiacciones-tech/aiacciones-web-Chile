# Fotos de las empresas en los vídeos de @AIStocksUAE (biblioteca común del canal)

Regla de Daniel (13-dic-2026, permanente): **cada vídeo de acciones lleva una foto de la empresa de la que habla.** Solo fotos de Wikimedia
Commons con licencia libre (CC0, dominio público, CC BY, CC BY-SA), con el autor y la licencia en pantalla y en la descripción. Si una empresa
no tiene una foto libre que la muestre de verdad (sede, planta, flota, productos, un proyecto suyo reconocible), su escena va sin foto: nunca
fotos de bancos de imágenes, de la prensa ni de las webs de las empresas.

Una sola biblioteca para todo el canal (diario, serie fundamental, calendario, dividendos...): no crees otra; añade aquí las empresas que falten.

## Piezas
- `fotos.json`: `{"<TICKER>": {"archivo": "img/<ticker>.jpg", "titulo": "File:...", "autor", "licencia", "pagina" (URL de la ficha en Commons), "y", "que"}}`.
  Ticker = el de TradingView sin mercado (`EMAAR`, `FAB`, `ADNOCGAS`...). `y` (0-1) es el encuadre vertical del recorte; `que`, qué se ve.
- `fotos.py`: `tiene(ticker)`, `foto(ticker, w, h)` (recorte RGB o `None`), `pegar(arr, ticker, x, y, w, h, radio=, alpha=, degradado=)`,
  `credito(ticker)` (pantalla, en latín), `credito_ar(ticker)`, `credito_desc(ticker)` y `creditos_desc([tickers])` (descripción). Acepta `DFM:EMAAR` o `EMAAR`.
- Vídeo diario: `comun.con_foto()`; ver «Foto de la empresa» en `eau/diario/README.md`. Short de dividendos: `eau/dividendos/make_short.py`.
- Hoy en la biblioteca: EMAAR, EMIRATESNBD, DIB, SALIK, DTC, TECOM, AIRARABIA, ETISALAT, AGILITY. Buscadas sin foto libre clara (13-dic-2026):
  filiales de ADNOC, FAB, ADCB, ADIB, ALDAR, BOROUGE, EMPOWER, PARKIN, du (EITC), Mashreq y DEWA (solo una oficina sin rótulo).

## Añadir una empresa
La sesión de Claude no llega a Wikimedia; la búsqueda y la descarga se hacen en GitHub Actions. Dos caminos (mismo filtro de licencias, `fotos-cl/commons.py`):
- **`eau/fotos/pedir.sh`** (desde una rama `claude/...`, workflow `fotos-eau.yml`; usa `commons_eau.py`, con User-Agent conforme a Wikimedia y
  reintentos: el 13-dic-2026 Wikimedia devolvió 429 a la versión sin ellos). Sube el pedido en la rama actual: bórralo de `pedidos/` antes del PR.
- `fotos-cl/pedir.sh` (workflow de Chile, sin tocar sus archivos), con ids que empiecen por `eau-`.

1. `bash eau/fotos/pedir.sh buscar eau-<id> <pedido.json> <scratch>/c` con `{"buscar": {"ALDAR": ["Aldar headquarters Abu Dhabi"]}}`: deja
   `candidatos.json` y miniaturas (solo licencias libres, más de 900 px). Mira las miniaturas y elige la que muestre claramente a la empresa.
2. `bash eau/fotos/pedir.sh bajar eau-<id> <pedido.json> <scratch>/b` con `{"bajar": {"ALDAR": "File:Nombre.jpg"}}`: deja `ALDAR.jpg` (1280 px) y `creditos.json`.
3. Copia el jpg a `img/<ticker en minúsculas>.jpg`, añade la entrada a `fotos.json` con los datos de `creditos.json`, comprueba el recorte
   (`y`) y súbelo en un PR.
