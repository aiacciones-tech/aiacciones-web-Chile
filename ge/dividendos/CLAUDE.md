# «Dividenden der Woche» de Wall Street auf Deutsch: instrucciones de la rutina (Daniel, 13-dic-2026)

Short vertical 9:16 de **45 a 60 s**, todo en alemán, voz Azure `de-DE-ConradNeural`. Sale **cada domingo entre las 12:00 y las 14:00 de Berlín,
automático y sin revisión previa** (elección de Daniel). Instrucciones en español; lo que ve y oye el público, en alemán. Valen las reglas de
`ge/diario/CLAUDE.md` (Keine Anlageberatung, transparencia IA, secretos `_GE`, solo se toca `ge/`, `*-GE.yml` y `cola-ge/`) y el enlace de
herramientas (afiliado) que pone solo `meta_dividendos.py` (`HERRAMIENTAS` de `ge/diario/comun.py`).

## Contenido
- **Solo las 22 acciones del canal** (las de `ge/serie20/CLAUDE.md`: NVDA, MSFT, AAPL, GOOGL, AMZN, META, AVGO, TSLA, BRK, JPM, LLY, WMT, ORCL, V, MA,
  XOM, NFLX, COST, JNJ, PLTR, ANT, SPCX) **y los ETF de los grandes índices: SPY, QQQ, DIA, IWM** (Daniel, 13-dic-2026). Ninguna otra.
  No pagan dividendo: AMZN, TSLA, BRK, NFLX, PLTR, ANT, SPCX.
- Escenas (`dividendos.json`):
  1. `gancho` (~7 s): lo más importante de la semana (quién paga + la noticia: subida, recorte o extraordinario). `foto` = ticker.
  2. `pago`, uno por valor que **paga de lunes a viernes** (orden de pago; máx. 4): importe por acción en $ y € (`eur`, tipo de cambio de
     `fx/fx-<fecha>.json` de la rama `datos-extra-ge`), tipo (`Quartalsdividende`, `Sonderdividende`, `Quartalsausschüttung des ETF`), Zahltag
     y Stichtag o Ex-Tag. ETF con importe aún sin fijar: `"betrag": "Betrag folgt"`, `"fijo": false` y la última distribución en `nota`.
  3. `lista` (máx. 4 filas cada una): «Neu angekündigt» (anuncios de la semana pasada, con la subida en `extra`), «Demnächst fällig» (pagos ya
     fijados de las próximas semanas y ex-días de ETF), «Letzte Woche gezahlt».
  4. `fin`: voz exacta «Folge dem Kanal für die Dividenden jeder Woche. Keine Anlageberatung. Nur zu Informationszwecken.»
- **Cada dato en al menos dos fuentes** (nota de la empresa o 8-K de la SEC, calendario del emisor del ETF, prensa financiera, Dividend Vision,
  Market Chameleon, Nasdaq). Si solo hay una o no coinciden, se quita. Nunca se inventa. Fuentes por ticker en `verificacion.<T>.fuentes`
  (`make_dividendos.py` se niega a renderizar con menos de 2).
- **Si de lunes a viernes no paga ninguno de los 26, no se publica** (el control de calidad lo impide).
- Sin rentabilidad por dividendo ni frases tipo «noch kaufen»: datos, no recomendaciones.
- Calibrado 13-dic: 96 palabras = 52,8 s con Azure Conrad. Más de ~105 palabras pasa de 60 s.

## Foto de la empresa (regla de Daniel del 13-dic-2026, permanente)
Clave `"foto"` (ticker de `ge/fotos/fotos.json`) en el gancho, en cada `pago` y en cada fila de las listas; el crédito sale en pantalla y en la
descripción (lo pone `meta_dividendos.py`). Sin foto libre en la biblioteca, sin foto. Los ETF no llevan foto. Ver `ge/fotos/README.md`.

## Pasos (cada domingo; la tarea programada arranca ~10:15 Berlín)
1. Busca en la web los dividendos de los 26 valores: pagos de lunes a viernes, anuncios de la semana anterior, pagos ya fijados de las 3 semanas
   siguientes y lo pagado la semana anterior. ETF: SPY y DIA (calendario SPDR de State Street), QQQ (Invesco), IWM (iShares) — el importe se fija
   1-2 días antes del ex-día.
2. Copia `semanas/2026-12-13/dividendos.json` a `semanas/<domingo>/` y reescribe fecha, semana, rango, kurs, fuente, verificacion y escenas.
3. `AUD=<scratch> LOGOS_DIR=<clon datos-extra-ge>/logos python3 ge/dividendos/make_dividendos.py <dir>/dividendos.json preview` y mira los PNG.
4. Sube `dividendos.json` a la rama `claude/ge-dividendos-<domingo>`: `dividendos-voz-GE.yml` deja la voz en la rama `voz-ge-dividendos` (1-2 min).
   Clónala y `AUD=<scratch> LOGOS_DIR=... VOZ_DIR=<clon>/<domingo> python3 ge/dividendos/make_dividendos.py <dir>/dividendos.json`.
5. `python3 ge/dividendos/meta_dividendos.py <dir>` (YouTube, TikTok, Instagram, Threads, Telegram).
6. Copia mp4, miniatura, meta y posts a `/mnt/project-files/ge-dividendos/<domingo>/`. No subas el mp4 al repo.
7. `SCRATCH=<scratch> bash ge/dividendos/encolar.sh <dir>` (espera a las 12:00 de Berlín; desde las 14:00 no publica y hay que avisar a Daniel)
   → `cola-ge/dividenden-<domingo>/`; `youtube-GE.yml` lo sube y `telegram-GE.yml`/`buffer-GE.yml` publican. Cupo: prioridad media (`ge/cupo.py`).
8. Resumen corto en español para Daniel con el enlace.
