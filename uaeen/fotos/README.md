# Fotos de las empresas en los vídeos de @UAEDividends

Regla de Daniel (13-dic-2026, para todos los vídeos de acciones del canal): **cada vídeo lleva una foto de la empresa de la que habla**
(si se habla del dividendo de Emaar, sale una foto de Emaar). Solo Wikimedia Commons con licencia libre (CC0, dominio público, CC BY,
CC BY-SA), con autor y licencia en pantalla y en la descripción. Si no hay una foto libre y clara de la empresa (sede, planta, flota,
productos, un proyecto suyo reconocible), el vídeo sale sin foto: nunca bancos de imágenes, prensa o webs de empresas sin licencia explícita.
Es independiente de `fotos-cl/` (Chile): mismo sistema, carpeta y ramas propias.

## Piezas
- `fotos.json`: biblioteca `{"<TICKER>": {"archivo": "img/<ticker>.jpg", "titulo", "autor", "licencia", "pagina", "y"}}` (`y` 0-1 = encuadre vertical).
  Ticker = símbolo de DFM/ADX (EMAAR, ADNOCGAS…).
- `fotos.py`: `foto(ticker, ancho, alto)` y `credito(ticker)` ("Photo: autor, licencia (Wikimedia Commons)"). Lo usa `../dividendos/`.
- `commons.py` + `.github/workflows/fotos-UAEEN.yml` + `pedir.sh`: el contenedor de Claude no llega a Wikimedia, así que la búsqueda y la
  descarga se hacen en GitHub Actions (ramas `fotos-uaeen-pedido-<id>` y `fotos-uaeen-res`).

## Añadir una empresa
1. `bash uaeen/fotos/pedir.sh buscar <id> <pedido.json> <scratch>/c` con `{"buscar": {"EMAAR": ["Emaar Properties", "Burj Khalifa Emaar"]}}`:
   deja `candidatos.json` y miniaturas (solo licencias libres y más de 900 px de ancho). Mira las miniaturas y elige una que muestre
   claramente a la empresa (para un edificio famoso, solo si es suyo y se dice en la escena).
2. `bash uaeen/fotos/pedir.sh bajar <id> <pedido.json> <scratch>/b` con `{"bajar": {"EMAAR": "File:Nombre.jpg"}}`: deja `EMAAR.jpg` (1280 px) y `creditos.json`.
3. Copia el jpg a `uaeen/fotos/img/`, añade la entrada a `fotos.json` (con los datos de `creditos.json`) y súbelo con el vídeo.
