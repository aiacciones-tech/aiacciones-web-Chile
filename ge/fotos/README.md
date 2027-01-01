# Fotos de las empresas en los vídeos de Wall Street auf Deutsch

Regla de Daniel (13-dic-2026, permanente): **cada vídeo de acciones lleva una foto de la empresa de la que habla**. Solo fotos de Wikimedia Commons
con licencia libre (CC0, dominio público, CC BY, CC BY-SA), con autor y licencia en pantalla y en la descripción (con el enlace a la página del
archivo). Si no hay una foto libre y clara de la empresa (sede, tienda, fábrica, producto), la escena sale sin foto. Sin caras de personas
(estilo del canal) y nunca fotos de prensa, bancos de imágenes o webs de las empresas.

## Piezas
- `fotos.json`: `{"<TICKER>": {"archivo": "img/<ticker>.jpg", "titulo", "autor", "licencia", "pagina", "y"}}` (`y` 0-1 = encuadre vertical).
- `fotos.py`: `foto(ticker, ancho, alto)` (recorte listo para pegar), `credito(ticker)` (pantalla) y `creditos_desc([tickers])` (descripción).
- `commons.py` + `.github/workflows/fotos-GE.yml` + `pedir.sh`: el contenedor de Claude no llega a Wikimedia; búsqueda y descarga en GitHub Actions.

## Biblioteca (13-dic-2026)
18 de las 22 (+ TTWO y BMY del Tagesbericht del 15-dic, PFE del 16-dic; RHM del DAX del 16-dic; JBL, AMD, MU y WDC del 17-dic; MRNA del 18-dic; NKE del 19-dic; GM del 22-dic; CDNS y GILD del 23-dic; DLTR y RCL del 29-dic; FCX del 1-ene): AAPL, AMZN, AVGO, COST, GOOGL, JNJ, JPM, LLY, META, MSFT, NFLX, NVDA, ORCL, SPCX, TSLA, V, WMT, XOM.
Sin foto libre clara (se buscó): BRK (Kiewit Plaza no es solo de Berkshire), MA, PLTR, ANT. Los ETF no llevan foto.

## Añadir una empresa
1. `bash ge/fotos/pedir.sh buscar <id> <pedido.json> <scratch>/c` con `{"buscar": {"SAP": ["SAP headquarters Walldorf"]}}`: deja `candidatos.json`
   y miniaturas (solo licencias libres, más de 900 px). Elige la que muestre claramente a la empresa.
2. `bash ge/fotos/pedir.sh bajar <id> <pedido.json> <scratch>/b` con `{"bajar": {"SAP": "File:Nombre.jpg"}}`: deja `SAP.jpg` (1280 px) y `creditos.json`.
3. Copia el jpg a `ge/fotos/img/<ticker>.jpg` y añade la entrada a `fotos.json` con los datos de `creditos.json`.
(Antes de fusionar el PR que trae `fotos-GE.yml`, usa `BASE=<rama>`; Wikimedia limita a veces con 429: `commons.py` reintenta.)
