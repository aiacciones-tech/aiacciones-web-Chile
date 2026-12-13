# Fotos de las empresas en los vídeos de @AIStocksUAE (biblioteca común del canal)

Regla de Daniel (13-dic-2026, permanente): **cada vídeo de acciones lleva una foto de la empresa de la que habla.** Solo fotos de Wikimedia
Commons con licencia libre (CC0, dominio público, CC BY, CC BY-SA), con el autor y la licencia en pantalla y en la descripción. Si una empresa
no tiene una foto libre que la muestre de verdad (sede, planta, flota, productos, un proyecto suyo reconocible), su escena va sin foto: nunca
fotos de bancos de imágenes, de la prensa ni de las webs de las empresas.

Una sola biblioteca para todo el canal (diario, serie fundamental, calendario, dividendos...): no crees otra; añade aquí las empresas que falten.

## Piezas
- `fotos.json`: `{"<TICKER>": {"archivo": "img/<ticker>.jpg", "titulo": "File:...", "autor", "licencia", "pagina" (URL de la ficha en Commons), "y"}}`.
  Ticker = el de TradingView sin mercado (`EMAAR`, `FAB`, `ADNOCGAS`...). `y` (0-1) es el encuadre vertical del recorte.
- `fotos.py`: `foto(ticker, w, h)` (recorte RGB o `None`), `credito(ticker)` (pantalla, en latín), `credito_ar(ticker)`, `credito_desc(ticker)`
  y `creditos_desc([tickers])` (líneas para la descripción). Acepta `DFM:EMAAR` o `EMAAR`.
- Vídeo diario: `comun.con_foto()`; ver «Foto de la empresa» en `eau/diario/README.md`.

## Añadir una empresa
La sesión de Claude no llega a Wikimedia: se usa el workflow de fotos de Chile (`fotos-cl/pedir.sh`, sin tocar sus archivos), con ids que empiecen por `eau-`.
1. `bash fotos-cl/pedir.sh buscar eau-<id> <pedido.json> <scratch>/c` con `{"buscar": {"ALDAR": ["Aldar headquarters Abu Dhabi"]}}`: deja
   `candidatos.json` y miniaturas (solo licencias libres, más de 900 px). Mira las miniaturas y elige la que muestre claramente a la empresa.
2. `bash fotos-cl/pedir.sh bajar eau-<id> <pedido.json> <scratch>/b` con `{"bajar": {"ALDAR": "File:Nombre.jpg"}}`: deja `ALDAR.jpg` (1280 px) y `creditos.json`.
3. Copia el jpg a `img/<ticker en minúsculas>.jpg`, añade la entrada a `fotos.json` con los datos de `creditos.json` y súbelo en un PR.
