# Fotos de empresas de ADX y DFM (módulo compartido de los videos de @AIStocksUAE)

Regla de Daniel (13-dic-2026, todos los videos de acciones): **cada video lleva una foto de la empresa de la que habla**. Solo fotos de
Wikimedia Commons con licencia libre (CC0, dominio público, CC BY, CC BY-SA), con autor y licencia en pantalla y en la descripción.
Si no hay una foto libre y clara de la empresa (sede, planta, flota, productos, su activo emblemático), la escena sale sin foto: nunca
fotos de bancos de imágenes, de la prensa o de la web de la empresa.

## Uso desde cualquier generador de `eau/` (diario, calendario, fundamental, resultados, dividendos)
```python
sys.path.insert(0, os.path.join(HERE, "..", "fotos")); import fotos
fotos.tiene("EMAAR")                       # ¿hay foto?
fotos.pegar(arr, "EMAAR", x, y, w, h)      # pega la foto recortada (esquinas redondeadas, degradado abajo) en un fotograma RGB
fotos.foto("EMAAR", w, h)                  # o el recorte como array, o None
fotos.credito("EMAAR")                     # crédito corto para pantalla (obligatorio si sale la foto)
fotos.creditos_desc(["EMAAR", "DEWA"])     # bloque de créditos para la descripción de YouTube
```
Lo usa `eau/dividendos/make_short.py` (y su `gen_meta.py` para los créditos). La clave es el ticker de ADX/DFM.

## Biblioteca
`fotos.json`: `{"<TICKER>": {"archivo": "img/<TICKER>.jpg", "titulo", "autor", "licencia", "pagina", "y", "que"}}`
(`y` 0-1 = encuadre vertical del recorte; `que` = qué se ve, en una línea). Imágenes de 1280 px en `img/`.

## Añadir una empresa
El contenedor de Claude no llega a Wikimedia: la búsqueda y la descarga las hace GitHub Actions (`.github/workflows/fotos-eau.yml`, que usa
`fotos-cl/commons.py` de Chile a través de `commons_eau.py`). Desde una rama `claude/...`:
1. `bash eau/fotos/pedir.sh buscar <id> <pedido.json> <scratch>/c` con `{"buscar": {"EMAAR": ["Emaar Properties", "Emaar Square"]}}`:
   deja `candidatos.json` y miniaturas `EMAAR-<n>.jpg` (solo licencias libres y más de 900 px de ancho). Mira las miniaturas y elige una
   que muestre claramente a la empresa (su logotipo, sede o activo propio; no una vista genérica de la ciudad).
2. `bash eau/fotos/pedir.sh bajar <id> <pedido.json> <scratch>/b` con `{"bajar": {"EMAAR": "File:Nombre.jpg"}}`: deja `EMAAR.jpg` y `creditos.json`.
3. Copia el jpg a `img/`, añade la entrada a `fotos.json` con los datos de `creditos.json` y súbelo con el resto. Borra los pedidos de `pedidos/` antes del PR.
