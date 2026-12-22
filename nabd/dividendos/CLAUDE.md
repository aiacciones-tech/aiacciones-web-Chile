# Nabd Wall Street · Short semanal «توزيعات الأسبوع» (dividendos de la semana)

> **Enlace de herramientas (afiliados), Daniel 11-dic-2026, permanente:** la descripción lleva la línea `HERRAMIENTAS_CORTA` de
> `nabd/diario/comun.py` (la pone `meta_dividendos.py`; no la quites). TradingView/Stock Analysis en la locución solo si el dato salió de ahí,
> nunca en tono de recomendación.

Pedido por Daniel el 13-dic-2026 (texto genérico para varios canales, adaptado a Nabd). Estas instrucciones prevalecen sobre el texto de la tarea
programada donde difieran.

**Qué es:** Short vertical 9:16 de 45-60 s, en árabe, voz Azure `ar-SA-HamedNeural`, que sale **cada domingo entre las 12:00 y las 14:00 de
Riad** (se programa a las 12:05 = 09:05 UTC), automático y sin revisión. **Si de lunes a viernes no se paga ningún dividendo de la lista, NO se
publica** (`make_dividendos.py` lo rechaza) y se avisa en el resumen.

**Qué entra:**
- Acciones: solo las 22 que sigue el canal (`nabd/serie20/datos_tv.py`), todas del S&P 500 → van primero, ordenadas por capitalización.
  Las que reparten: NVDA, MSFT, AAPL, GOOGL, META, AVGO, JPM, LLY, WMT, ORCL, V, MA, XOM, COST, JNJ (BRK, AMZN, TSLA, NFLX, PLTR no pagan).
- ETF de los grandes índices (Daniel, 13-dic-2026): **SPY (S&P 500), QQQ (Nasdaq 100), DIA (Dow Jones) e IWM (Russell 2000)**, en ese orden,
  en una escena `lista` «صناديق المؤشرات هذا الأسبوع» cuando tengan fecha ex, último día de compra o pago esa semana. Sus importes se declaran
  1-2 días antes de la fecha ex: si el domingo no están en dos fuentes, se ponen solo las fechas («قيمة التوزيع تُعلن قرب الموعد»).
  Calendarios oficiales: State Street (SPY y DIA, PDF `SPDR_Dividend_Distribution_Schedule.pdf`), Invesco (QQQ), iShares (IWM).
- Secciones: 1) `pago` con `seccion: "semana"` = lo que se paga de lunes a viernes; 2) `seccion: "limite"` = su último día para comprar cae
  esa semana; 3) `seccion: "nuevo"` = anuncios nuevos (declarados en los últimos 7 días; subidas del dividendo, sobre todo); 4) `lista`
  «صُرفت الأسبوع الماضي» con lo pagado de lunes a viernes de la semana anterior. Máximo ~4 escenas `pago` para no pasar de 60 s.
- **Cada dato en al menos dos fuentes** (nota de la empresa / 8-K de la SEC / IR, y un calendario o prensa: Hargreaves Lansdown
  `hl.co.uk/.../dividends`, DivvyDiary `divvydiary.com/calendar/AAAA-Mmm`, Market Chameleon, Dividend Vision, Snowball, Nasdaq, Finviz).
  Se anotan en `fuentes_dato` (lista; el generador exige ≥2 en cada `pago`). Lo que solo esté en una fuente se quita. Nunca inventes.
- Fechas: en EE. UU. (T+1) fecha ex = fecha de registro; el **último día para comprar** (آخر يوم للشراء) es el día hábil anterior; lo
  calcula `make_dividendos.py` (festivos NYSE en `FESTIVOS`; añade los de años nuevos). Escribe `registro` (y `ex` si difiere) y `pago`.
- **Foto de la empresa** en cada escena (regla de Daniel del 13-dic-2026): clave `"foto": "<TICKER>"` de `nabd/fotos/fotos.json`; sin foto
  libre la escena sale sin foto. El crédito va bajo la foto, en el cierre y en la descripción (lo pone `meta_dividendos.py`). Ver `nabd/fotos/README.md`.
- Nada de rentabilidades ni «aún estás a tiempo»: datos, no recomendaciones. Aviso «محتوى إعلامي، وليس توصية استثمارية.» en voz, pantalla y textos.

**Guion** (árabe estándar, números en palabras, frases cortas: Hamed habla despacio, ~2,3 palabras/s): gancho (~5 s, la destacada) →
una escena por empresa (~6-9 s) → ETF (~8 s) → «صُرفت الأسبوع الماضي» (~6 s) → cierre «تابع القناة لتوزيعات كل أسبوع. محتوى إعلامي، وليس توصية استثمارية.»
Título con gancho y cifra en `"titulo"` (p. ej. «توزيعات الأسبوع: ألفابت تصرف 0.22$ وبرودكوم ترفع توزيعها 11%»), sin la fecha al inicio.

## Pasos de cada domingo (tarea programada 06:17 UTC = 09:17 Riad)
0. Lee este archivo. `pip install matplotlib arabic_reshaper python-bidi imageio-ffmpeg`. Rama `claude/nabd-dividendos-<lunes>` desde main.
   `<base>` = `dividendos-<fecha del lunes>`.
1. Busca en la web (WebSearch/WebFetch) los dividendos de las 15 que pagan y de los 4 ETF: pagos de lunes a viernes, fechas límite de la
   semana, declaraciones de los últimos 7 días, y lo pagado la semana anterior. Dos fuentes por dato.
2. Copia `semanas/dividendos-2026-12-14/video.json` a `semanas/<base>/video.json` y cámbialo. Si no hay pagos de lunes a viernes: no
   publiques, no abras PR de vídeo y dilo en el resumen.
3. Preview: `AUD=<scratch> python3 nabd/dividendos/make_dividendos.py <carpeta>/video.json preview` y mira TODOS los PNG (cortes, solapes,
   cifras al revés por el bidi: escribe «إس آند بي 500», no «S&P 500», dentro de frases árabes).
4. Fotos que falten: `nabd/fotos/README.md` (pedir.sh buscar/bajar). Sin foto libre clara, sin foto.
5. Voz: sube la carpeta a tu rama y lanza `voz-Nabd.yml` (workflow_dispatch en tu rama) con `modo=generar`, `fecha=nabd/dividendos/semanas/<base>`,
   `avatar=no`; tarda ~1 min. Clona `voz-nabd` y `VOZ_DIR=<clon>/<base>`. Sin voz Azure, Piper (dilo en el resumen).
6. Render: `AUD=<scratch> VOZ_DIR=... python3 nabd/dividendos/make_dividendos.py <carpeta>/video.json` (44-59,5 s; si no, ajusta la locución
   y regenera la voz). `python3 nabd/dividendos/meta_dividendos.py <carpeta>/video.json`. Mira fotogramas del MP4.
7. Copia el mp4, la portada, meta, posts y `guion-<base>-Nabd.md` a `/mnt/project-files/nabd-dividendos/<base>/` (todo termina en -Nabd).
8. Publica: `SCRATCH=<scratch> bash nabd/dividendos/encolar.sh nabd/dividendos/semanas/<base>` (lo deja en `espera-nabd/` para las 09:05 UTC
   y lanza `liberar-Nabd.yml`; termina enseguida). Después de las 09:05 UTC comprueba `cola-nabd/<base>-short/resultado.json` en `youtube-cola`.
9. Commit de `video.json`, meta, posts y guion (no mp4 ni png), PR a main y **fusiónalo tú** (regla de Daniel, 20-nov-2026).
10. Resumen corto en español: enlace del Short, duración, voz, qué entró y qué se quitó por no estar en dos fuentes.

No choca con el calendario de resultados (domingo 16:00 UTC, `nabd/calendario/`): el domingo no hay diario y el tope es de 9 subidas en 24 h.
Facebook y Threads siguen fuera (Daniel, 22-nov-2026).
