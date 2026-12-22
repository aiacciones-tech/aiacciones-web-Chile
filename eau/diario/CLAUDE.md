# Vídeo diario de EAU (@AIStocksUAE): notas para Claude

Desde la sesión del lunes 7-dic-2026 rige la sección **«Crecimiento»** de `README.md` (Daniel, 6-dic-2026): conclusión en la primera frase
(`video.json`/`short.json` → `conclusion`), título del Short con la cifra clave al principio, suscripción con motivo (automática), el Short
enlaza al vídeo largo (automático) y, cuando haya una historia con fuente, un Short «سهم اليوم» de una empresa (`short-sahm.json` + `info.sahm`).
Prevalece sobre el texto de la tarea programada donde difieran: el guion largo queda en ~400-415 palabras (máx. 300 s) y la respuesta en el hilo
incluye también el enlace del Short «سهم اليوم» si lo hubo. Facebook sigue deshabilitado.

**Landing de herramientas (Daniel, 11-dic-2026):** cada descripción nueva (vídeo largo, Short y «سهم اليوم») lleva el enlace
https://aiacciones.es/uae/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas con el aviso de afiliado. Lo pone solo
`gen_meta.py` (`HERR_LINEA` en `comun.py`). TradingView se nombra solo como fuente de los datos, nunca en tono de recomendación.
No toques `eau/landing/` desde esta tarea (ver `eau/landing/README.md`).

**Foto de la empresa (Daniel, 13-dic-2026, permanente):** donde el vídeo habla de una empresa concreta (Short «سهم اليوم», escenas `cifra` de
empresa del Short y la noticia principal del largo) va su foto de `eau/fotos/` con crédito en pantalla y en la descripción: `"foto": "<TICKER>"`
en la escena del Short y `noticias.foto` en `video.json`. Solo Commons con licencia libre; sin foto libre, sin foto. Detalles en «Foto de la empresa» de `README.md`.
