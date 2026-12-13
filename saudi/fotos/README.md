# Fotos de las empresas en los vídeos de Saudi Arabia AI Stocks

Regla permanente de Daniel (13-dic-2026): **cada vídeo de acciones lleva una foto de la empresa de la que habla** (si se habla del dividendo
de Aramco, sale una foto de Aramco). Solo fotos con licencia libre de **Wikimedia Commons** (CC0, dominio público, CC BY, CC BY-SA), con autor y
licencia en pantalla y en la descripción. Si una empresa no tiene una foto libre que la muestre claramente (sede, sucursal, planta, flota,
productos con su marca), **su escena va sin foto**. Nada de logotipos sueltos, retratos de directivos, bancos de imágenes, prensa ni webs de empresas.

## Piezas
- `fotos.json`: `{"<ticker>": {"archivo": "img/<ticker>.jpg", "empresa", "titulo", "autor", "licencia", "pagina", "y"}}` (`y` 0-1 = encuadre vertical;
  ticker de Tadawul, p. ej. `2222`, o de EE. UU. para el calendario). `_sin_foto`: `{ticker: "AAAA-MM-DD"}` ya buscadas sin resultado (repetir la
  búsqueda a los 90 días).
- `fotos.py`: `hay(t)`, `foto(t, w, h)`, `poner(arr, t, x, y, w, h)` (pega la foto con la tira de crédito), `credito(t)`, `creditos([t...])` (para descripciones).
- `commons.py`: búsqueda y descarga en Commons (solo licencias libres, más de 900 px). El contenedor llega a Commons; si da 429, espera y repite
  (el script ya reintenta), no lances varias copias.

## Dónde se usa (13-dic-2026)
- `saudi/dividendos/` (gancho y cada escena `pago`), `saudi/sahm/` (escena `cifras`, foto de la acción del Short), `saudi/calendario/`
  (escena `empresa`, clave `foto` o el ticker), `saudi/diario/make_short.py` (escena `cifra` con `"foto": ticker` cuando trata de una sola empresa),
  vídeos de resultados (`/mnt/project-files/saudi-pipeline/make-video-saudi.py`: diapositiva de título; `"photo"` o `thumbnail.ticker`, y
  `enqueue-saudi.sh` añade el crédito a la descripción). Ese pipeline lee esta carpeta del clon del repo o, si no está, la copia
  `/mnt/project-files/saudi-pipeline/photos-saudi/` (cópiala de nuevo cuando añadas fotos).
- Vídeo diario largo y vídeos exprés: hablan del mercado entero, sin escena de una sola empresa. Si algún día una escena se centra en una
  empresa, usa `fotos.poner` igual que en los demás.

## Añadir una empresa
1. `python3 -I saudi/fotos/commons.py buscar <pedido.json> <scratch>/c` con `{"buscar": {"4190": ["Jarir Bookstore", "مكتبة جرير"]}}`:
   deja `candidatos.json` (título, licencia, autor, descripción) y miniaturas. **Mira las miniaturas y la descripción**: tiene que ser esa empresa
   (ojo con homónimos: «Deir Jarir» es un pueblo, «SABB» un motor, «MESC» otras cosas).
2. `python3 -I saudi/fotos/commons.py bajar <pedido.json> <scratch>/b` con `{"bajar": {"4190": "File:Nombre.jpg"}}`: deja `4190.jpg` (1280 px) y `creditos.json`.
3. Copia el jpg a `img/`, añade la entrada a `fotos.json` con los datos de `creditos.json` (+ `empresa` en árabe) y súbelo con el vídeo.
   Si no hay ninguna válida, apunta el ticker en `_sin_foto`.
