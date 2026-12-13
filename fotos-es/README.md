# Fotos de las empresas en los vídeos de @AIAccionesEspaña

Regla de Daniel (13-dic-2026): en el Short «Dividendos de la semana» (variante del Short del domingo, ver `espana/semanal/CLAUDE.md`)
**cada escena de empresa lleva una foto de esa empresa**. Solo fotos de Wikimedia Commons con licencia libre (CC0, dominio público,
CC BY, CC BY-SA), con autor y licencia en pantalla y en la descripción. Si no hay una foto libre que muestre claramente a la empresa
(sede, planta, tiendas, flota, productos), la escena va sin foto: nunca fotos de bancos de imágenes, de la prensa o de webs de las empresas.

## Piezas
- `fotos.json`: biblioteca `{"<TICKER>": {"archivo": "img/<ticker>.jpg", "titulo", "autor", "licencia", "pagina", "y"}}` (`y` 0-1 = encuadre vertical).
  Ya tiene las empresas del IBEX 35 que tenían una foto libre clara (13-dic-2026).
- `fotos.py`: `foto(ticker, ancho, alto)` (recorte listo para pegar), `credito(ticker)` (pantalla) y `credito_largo(ticker)` (descripción).
  Lo usa `espana/semanal/make_short_cal.py` (clave `"foto"` de cada empresa = ticker).
- `commons.py` + `.github/workflows/fotos-espana.yml` + `pedir.sh`: el contenedor de Claude no llega a Wikimedia, así que la búsqueda y la
  descarga se hacen en GitHub Actions (mismo esquema que la voz Azure).

## Añadir una empresa
1. `bash fotos-es/pedir.sh buscar <id> <pedido.json> <scratch>/c` con `{"buscar": {"LOG": ["Logista", "Logista Leganés"]}}`: deja `candidatos.json`
   y miniaturas (solo licencias libres y más de 900 px de ancho). Mira las miniaturas y elige la que muestre claramente a la empresa
   (su sede, su planta, su logotipo en un edificio, su flota...). Sin una así, no se pone foto.
2. `bash fotos-es/pedir.sh bajar <id> <pedido.json> <scratch>/b` con `{"bajar": {"LOG": "File:Nombre.jpg"}}`: deja `LOG.jpg` (1280 px) y `creditos.json`.
3. Copia el jpg a `fotos-es/img/<ticker en minúsculas>.jpg`, añade la entrada a `fotos.json` (con los datos de `creditos.json`) y súbelo por PR.
