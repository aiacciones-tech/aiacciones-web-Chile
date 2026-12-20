# Dividendos de la semana (Short semanal, @aiaccionesmexico)

Pedido por Daniel el 13-dic-2026. Short vertical 9:16 de 45-60 s, presentado por Mateo (presentador con IA, voz es-MX-JorgeNeural +5 %).
Sale **cada domingo entre las 12:00 y las 14:00 de Ciudad de México, automático y sin revisión previa**, con los pagos de lunes a viernes
de la semana que empieza. Si esa semana no paga ninguna acción, **no se publica** (se avisa a Daniel en una línea).

## Contenido
- Solo acciones mexicanas de la BMV y BIVA (nada de FIBRAs, CKDs, ETF ni emisoras extranjeras del SIC). Primero las del S&P/BMV IPC.
- Escenas de `short.json` (con `"plantilla": "dividendos"`):
  1. `gancho`: «Soy Mateo, presentador con IA de AI Acciones México. Esta semana paga dividendos [la más importante]… y [N] empresas más de la Bolsa Mexicana.» (`top`, `n_mas`).
  2. `pago`, una por empresa que paga de lunes a viernes (IPC primero, luego por fecha de pago): monto por acción (una o dos tarjetas),
     tipo (exhibición, ordinario/extraordinario o «En efectivo» si las fuentes no lo dicen), nota breve, «Compra hasta» (día hábil anterior
     al excupón: en México la liquidación es T+1) y fecha de pago, fuente.
  3. `lista` «Ya anunciados»: pagos de las semanas siguientes ya anunciados (máx. 4).
  4. `lista` «Ya pagaron»: los que pagaron la semana anterior (máx. 4).
  5. `fin`: «Son datos, no recomendación. Sigue el canal para ver los dividendos de cada semana.»
- Cada monto y cada fecha deben coincidir en **al menos dos fuentes**: avisos de derechos de la BMV o BIVA (EMISNET, `bmv.com.mx/docs-pub/derechos/`),
  CNBV, comunicados de la emisora, Investing.com México, El Economista, El Financiero, Expansión, dividendosmx.com, ingresopasivo.mx.
  Lo que no esté verificado se deja fuera y se apunta en `"verificacion"."fuera"`. Nunca se inventa.
- Dividendos fijados en dólares (p. ej. Cemex): se muestra el monto en US$ y «se paga en pesos».
- Montos con punto decimal y comas de miles (formato mexicano). En la voz, montos en palabras y redondeados («casi sesenta y cinco centavos»).
- Sin rentabilidad por dividendo ni frases del tipo «aún estás a tiempo»: son datos, no recomendaciones.

## Foto de cada empresa (regla de Daniel, 13-dic-2026, para todos los vídeos de acciones de México)
- Clave `"foto"` (clave de `mexico/fotos/fotos.json`) en el gancho, en cada `pago` y en cada fila de las listas.
- Solo Wikimedia Commons con licencia libre (CC0, dominio público, CC BY, CC BY-SA) y con crédito: en pantalla (`fotos_mx.credito`) y en la
  descripción (`fotos_mx.creditos_descripcion`). Sin foto libre y clara de la empresa, la escena va sin foto.
- Para añadir empresas (usa el `fotos-cl/pedir.sh` de main: el resultado sale en la rama `fotos-cl-res-<id>`): `bash fotos-cl/pedir.sh buscar mx-<id> <pedido.json> <scratch>/c` con `{"buscar": {"CLAVE": ["consulta", ...]}}`,
  mira las miniaturas, y `bash fotos-cl/pedir.sh bajar mx-<id>b <pedido.json> <scratch>/b` con `{"bajar": {"CLAVE": "File:...jpg"}}`.
  Copia el jpg a `mexico/fotos/img/<clave>.jpg` y añade la entrada a `fotos.json` con los datos de `creditos.json` (`y` = encuadre vertical).
  (Se usa el workflow `fotos-chile.yml` solo como buscador de Wikimedia; no toca nada de Chile.)

## Descripción de YouTube
Lista de pagos, fuentes, créditos de las fotos, el enlace de afiliado con su aviso
(`https://aiacciones.es/mexico/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`), la frase de Mateo (IA, voz sintética)
y el aviso «Son datos, no recomendación de inversión». `subir_short.py` marca el vídeo como contenido sintético.

## Pasos (cada domingo)
1. Trabaja en la rama `claude/dividendos-mexico` (o en main si ya está fusionada). Copia `mexico/shorts/dividendos-2026-12-14/` a
   `mexico/shorts/dividendos-<lunes>/` y cambia `short.json` (escenas, `youtube`, `redes`, `verificacion`). Threads máx. 500 y SIN `{youtube}` (en Threads sale como Reel y Buffer no sustituye el marcador; solo Telegram lo sustituye).
2. `pip install matplotlib imageio-ffmpeg numpy pillow` y `AUD=<scratch> python3 mexico/dividendos/make_dividendos_mx.py <dir>/short.json preview`; mira los PNG.
3. Commit y push de la rama. Prueba sin subir: `gh api -X POST repos/aiacciones-tech/aiacciones-web-Chile/actions/workflows/short-mexico.yml/dispatches -f ref=<rama> -f inputs[id]=dividendos-<lunes> -f inputs[subir]=no -f inputs[redes]=no`
   (falla si pasa de 59.5 s; acorta las locuciones).
4. Entre las 12:00 y las 14:00 de CDMX, el mismo dispatch con `subir=si` y `redes=si`: YouTube público + Reel en Facebook e Instagram,
   Threads (Buffer de México) y Telegram. Si ya son las 14:00, no se publica y se avisa a Daniel.
5. Comprueba `mexico/shorts/dividendos-<lunes>/` en la rama `redes-mexico` (youtube.json, buffer-*.json, telegram.json) y avisa a Daniel en el hilo
   «Publicar Short semanal de dividendos» con el enlace (la URL del Short sale en el log del paso de YouTube).
