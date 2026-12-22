# Fotos de las empresas en los videos de AIAcciones Chile

Regla de Daniel (13-dic-2026, permanente): **cada video de acciones lleva una foto de la empresa de la que se habla** (si se habla del dividendo
de SK, sale una foto de SK). Solo fotos de Wikimedia Commons con licencia libre (CC0, dominio público, CC BY, CC BY-SA), con autor y licencia
en pantalla y en la descripción. Si no hay una foto libre y clara de la empresa (planta, oficinas, productos, flota), el video sale sin foto:
nunca fotos de bancos de imágenes, de la prensa o de webs de las empresas sin licencia explícita.

## Piezas
- `fotos.json`: biblioteca `{"<TICKER>": {"archivo": "img/<ticker>.jpg", "titulo", "autor", "licencia", "pagina", "y"}}` (`y` 0-1 = encuadre vertical).
- `fotos.py`: `foto(ticker, ancho, alto)` (recorte listo para pegar) y `credito(ticker)`. Lo usan `dividendos-cl/` y `calendario-cl/`
  (clave `"foto"` de cada escena = ticker; las filas de las listas también).
- `commons.py` + `.github/workflows/fotos-chile.yml` + `pedir.sh`: el contenedor de Claude no llega a Wikimedia, así que la búsqueda y la
  descarga se hacen en GitHub Actions (mismo esquema que la voz Azure).

## Añadir una empresa
1. `bash fotos-cl/pedir.sh buscar <id> <pedido.json> <scratch>/c` con `{"buscar": {"SK": ["Sigdo Koppers", "Enaex"]}}`: deja `candidatos.json`
   y miniaturas (solo licencias libres y más de 900 px de ancho). Mira las miniaturas y elige la que muestre claramente a la empresa.
2. `bash fotos-cl/pedir.sh bajar <id> <pedido.json> <scratch>/b` con `{"bajar": {"SK": "File:Nombre.jpg"}}`: deja `SK.jpg` (1280 px) y `creditos.json`.
3. Copia el jpg a `fotos-cl/img/`, añade la entrada a `fotos.json` (con los datos de `creditos.json`) y súbelo con el resto del video.
