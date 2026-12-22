# Dividendos de la semana (Short semanal, @aiaccioneschile)

Pedido por Daniel el 13-dic-2026. Short vertical 9:16 de 45-60 s, voz Azure `es-CL-LorenzoNeural` (`../voz-cl/`), mismo estilo que el
«Calendario semanal de resultados» (`../calendario-cl/`). Sale los **domingos entre las 12:00 y las 14:00 de Chile, automático y sin revisión** (elección de Daniel, 13-dic-2026), con los pagos de lunes a viernes de la semana que empieza.

## Contenido
- Solo acciones chilenas de la Bolsa de Santiago, primero las del IPSA. Menos empresas está bien; sin dividendos en la semana, no se publica.
- Escenas (`short.json`):
  1. `gancho`: "Esta semana paga dividendos [la más importante]… y [N] empresas más de la bolsa chilena." (`top`, `n_mas`).
  2. `pago`, una por empresa que paga de lunes a viernes (en orden de pago): monto por acción (una o dos tarjetas: tipos o series),
     tipo (provisorio, definitivo, eventual), nota breve, fecha límite y fecha de pago, fuente.
  3. `lista` «Ya anunciados»: los pagos de las semanas siguientes que ya se anunciaron (máx. 4).
  4. `lista` «Ya pagaron»: los que pagaron la semana anterior (máx. 4).
  5. `fin`: "Sigue el canal para los dividendos de cada semana."
- Cada monto y fecha se comprueba en dos fuentes: hechos esenciales CMF (o su nota en Diario Estrategia), calendario de la Bolsa de Santiago
  (trii.cl lo publica), Dividendera, findata.cl y `fuente/divs.json`. Si no coinciden o hay una sola fuente, se saca. Nunca se inventa.
- Dividendos fijados en dólares: se muestra el monto en US$ ("se paga en pesos") salvo que el monto en pesos coincida en dos fuentes.
- Foto de cada empresa (regla de Daniel del 13-dic-2026): clave `"foto"` (ticker de `fotos-cl/fotos.json`) en el gancho, en cada `pago` y en cada fila
  de las listas. Sin foto libre en la biblioteca, la escena sale sin foto. Ver `../fotos-cl/README.md`.
- Sin rentabilidad por dividendo ni frases del tipo "aún estás a tiempo": son datos, no recomendaciones.

## Pasos
1. Copia `semanas/2026-12-14/` a `semanas/<lunes>/` y cambia `short.json`, `textos.md` y los archivos de publicación
   (`meta-short.json`, `post-instagram.txt`, `post-threads.txt` con `{youtube}` y máx. 500, `post-telegram.txt`).
2. `AUD=<scratch> python3 dividendos-cl/make_dividendos.py <dir>/short.json preview` y revisa los PNG.
3. `bash voz-cl/pedir.sh dividendos-<lunes> <scratch>/voz <dir>/short.json`
4. `PYTHONPATH=<repo>/voz-cl/shim VOZ_DIR=<scratch>/voz AUD=<scratch> python3 dividendos-cl/make_dividendos.py <dir>/short.json`
   (falla si pasa de 60 s; bajo 45 s alarga el cierre). `python3 voz-cl/voz_cl.py resumen <scratch>/voz` debe decir 0 con Piper.
5. Copia el mp4 y `textos.md` a `/mnt/project-files/dividendos-semana/<lunes>/`.
6. Publicación: `SCRATCH=<scratch> bash dividendos-cl/encolar.sh dividendos-cl/semanas/<lunes>` (YouTube público y, tras la subida,
   Instagram y Threads por Buffer y Telegram; TikTok en pausa desde el 18-dic-2026). Franja: `DESDE=1202 HASTA=1400` (hora de Chile). Antes de las 12:02 espera; desde las 14:00 no publica y se avisa a Daniel.
