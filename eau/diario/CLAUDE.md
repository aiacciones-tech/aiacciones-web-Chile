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
