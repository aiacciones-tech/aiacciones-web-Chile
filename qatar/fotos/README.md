# Fotos de las empresas en los vídeos de Qatar AI Stocks

Regla de Daniel (13-dic-2026, permanente): **cada vídeo de acciones lleva una foto de la empresa de la que habla** (vídeos de resultados,
«سهم اليوم», calendario semanal, dividendos de la semana, serie fundamental, serie técnica, vídeos exprés...). Solo fotos de **Wikimedia Commons
con licencia libre** (CC0, dominio público, CC BY, CC BY-SA), con autor y licencia en pantalla y en la descripción de YouTube. Si una empresa no
tiene una foto libre y clara (sede, planta, flota, tienda, proyecto), su escena va **sin foto**: nunca logos, bancos de imágenes, prensa o webs
de las empresas sin licencia explícita, ni fotos de otra empresa con nombre parecido (p. ej. Vodafone del Reino Unido para Vodafone Qatar).

## Piezas
- `fotos.json`: biblioteca `{"<TICKER>": {"archivo": "img/<ticker>-qatar.jpg", "titulo", "autor", "licencia", "pagina", "y"}}` (`y` 0-1 = encuadre vertical).
- `fotos.py`:
  - `aplicar(fotograma, escena, t)`: si la escena trae `"foto": "<TICKER>"`, pone la foto detrás del contenido, solo en las zonas amplias de fondo
    (texto, franjas y gráficos quedan intactos), oscurecida y fundida, con el crédito en letra pequeña (Shorts: arriba a la derecha; vídeo horizontal:
    mitad izquierda, crédito abajo). `"foto_caja": [x0, y0, x1, y1]` (fracciones, desde arriba) cambia la zona.
    Ya está conectado en `diario/make_short.py` (Short del día, «سهم اليوم» y Short de la serie fundamental), `calendario/make_calendario.py`,
    `dividendos/make_dividendos.py`, `fundamental/make_capitulo.py`, `educativo/make_leccion.py` y `educativo/make_short_leccion.py`.
  - `con_creditos(descripción, tickers_de(escenas))`: añade «📷 الصور ...» con autor, licencia y enlace antes del enlace final al canal. Ya lo usan
    `diario/gen_meta.py` («سهم اليوم»), `calendario/gen_meta_calendario.py`, `dividendos/gen_meta_dividendos.py`, `fundamental/meta_capitulo.py` y `educativo/meta_leccion.py`.
- Vídeos de resultados por empresa (pipeline del proyecto, fuera del repo): `make_qa.py` pone la foto de `spec["ticker"]` en la escena `titulo` (y en toda
  escena con `"foto"`) leyendo `FOTOS_DIR` (por defecto `/home/user/aiacciones-web-chile/qatar/fotos`); `encolar_qa.sh` añade los créditos.
- `commons_qatar.py` + `.github/workflows/fotos-qatar.yml` + `pedir.sh`: el contenedor de Claude no llega a Wikimedia, así que la búsqueda y la
  descarga se hacen en GitHub Actions (con reintentos ante los 429 de Wikimedia).

## Qué escena lleva foto
- Shorts y vídeos de **una** empresa: la primera escena (gancho/título) y las escenas que hablan de ella.
- Varias empresas (calendario, dividendos): `"foto"` en la escena de cada empresa; en las listas, `"foto"` en cada fila (miniatura).
- Vídeos del índice (resumen diario/semanal) no llevan foto salvo en una escena dedicada a una sola empresa.

## Añadir una empresa (cuando falte su foto)
1. `bash qatar/fotos/pedir.sh buscar <id> <pedido.json> <scratch>/c` con `{"buscar": {"QNBK": ["QNB headquarters Doha", "..."]}}`: deja
   `candidatos.json` y miniaturas (solo licencias libres y más de 900 px). Míralas y elige una que muestre claramente a ESA empresa.
2. `bash qatar/fotos/pedir.sh bajar <id> <pedido.json> <scratch>/b` con `{"bajar": {"QNBK": "File:Nombre.jpg"}}`: deja `QNBK.jpg` (1280 px) y `creditos.json`.
3. Guarda el jpg como `img/<ticker>-qatar.jpg`, añade la entrada a `fotos.json` con los datos de `creditos.json` y súbelo con el resto del vídeo.

Estado (13-dic-2026): con foto ABQK, BLDN, BRES, GISS, MERS, ORDS, QFLS, QGTS, UDCD. Sin foto libre clara (buscado): QNBK (solo logos), QIBK, IQCD,
MARK, CBQK, QEWS, DUBK, MPHC, QIIK, QAMC, QNNS, VFQS, QATI, IGRD, MCCS, QNCD, GWCS. Vuelve a buscar con otras palabras (árabe, nombre del edificio).
