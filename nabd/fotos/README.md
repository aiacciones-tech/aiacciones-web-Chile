# Fotos de las empresas en los vídeos de Nabd Wall Street

Regla de Daniel (13-dic-2026, permanente): **cada vídeo de acciones lleva una foto de la empresa de la que habla.** Solo Wikimedia Commons con
licencia libre (CC0, dominio público, CC BY, CC BY-SA), con el crédito del autor (en pantalla bajo la foto cuando cabe, y siempre en la
descripción de YouTube). Si no hay una foto libre y clara de la empresa (sede, tienda, fábrica, producto), la escena sale sin foto: nunca fotos
de bancos de imágenes, prensa o webs de las empresas.

## Piezas
- `fotos.json` + `img/`: biblioteca `{"<TICKER>": {"archivo", "titulo", "autor", "licencia", "pagina", "y"}}` (`y` 0-1 = encuadre vertical).
  Hoy (13-dic-2026): AAPL, AMZN, AVGO, BRK, COST, GOOGL, JNJ, JPM, LLY, META, MSFT, NFLX, NVDA, ORCL, SPCX, TSLA, V, WMT, XOM.
  ORCL desde el 13-dic (sede de Markham, CC0). Sin foto libre clara: PLTR, MA, ANT (vuelve a buscar de vez en cuando con otras consultas).
- `fotos.py`: `foto()`, `tiene()`, `credito()`, `creditos_desc(tickers)` (bloque «📷 الصور» para la descripción) y
  `poner_foto(arr, ticker, x, y, w, h, alpha)` (pega con esquinas redondeadas y el crédito debajo). GOOG → GOOGL, BRK.B → BRK.
- Lo usan: `nabd/dividendos/` (cada escena), `nabd/calendario/` (fondo de cada empresa), `nabd/serie20/make_episodio.py` (portada),
  `nabd/fundamental/make_capitulo.py` (portada; también exprés y guías evergreen con `"foto"`), el diario `nabd/diario/make_video.py`
  (escenas «أسهم اليوم») y `make_short.py` (`"foto"` en el JSON del Short: fondo). Los generadores de metadatos añaden los créditos.
- Las acciones del diario suelen estar fuera de las 22: la biblioteca crece pidiendo las que falten (paso de cada CLAUDE.md).
- `commons.py` + `.github/workflows/fotos-Nabd.yml` + `pedir.sh`: el contenedor de Claude no llega a Wikimedia; la búsqueda y la descarga
  van por GitHub Actions, con cola propia (la de `fotos-cl/` la comparten los demás canales y cancela pedidos).

## Añadir una empresa
1. `bash nabd/fotos/pedir.sh buscar <id> <pedido.json> <scratch>/c` con `{"buscar": {"ORCL": ["Oracle headquarters Austin", "..."]}}`:
   deja `candidatos.json` y miniaturas (solo licencias libres y más de 900 px). Mira las miniaturas y el título del archivo: elige la que
   muestre claramente a esa empresa (logo o sede reconocible).
2. `bash nabd/fotos/pedir.sh bajar <id> <pedido.json> <scratch>/b` con `{"bajar": {"ORCL": "File:Nombre.jpg"}}`: deja `ORCL.jpg` (1280 px) y `creditos.json`.
3. Copia el jpg a `nabd/fotos/img/<ticker en minúsculas>.jpg`, añade la entrada a `fotos.json` con los datos de `creditos.json` y súbelo en tu PR.
