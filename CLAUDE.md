# Notas para sesiones de Claude

- **AIAcciones Chile, TikTok EN PAUSA (Daniel, 18-dic-2026):** ya no se publica en la cuenta vieja de TikTok (0 vistas). Prevalece sobre el texto de
  las tareas programadas de Chile (resultados nocturnos, diario IPSA, serie fundamental, calendario y dividendos): no escribas ni encoles post-tiktok.txt
  (si se encola, `scripts/buffer.py` lo marca "pausado" y no lo manda), no esperes `buffer-tiktok.json` y no menciones TikTok en correos ni mensajes.
  Se reactiva cuando Daniel conecte la cuenta nueva @aiaccioneschile1 a Buffer: variable del repo `BUFFER_TIKTOK_CHILE=activo` y quitar esta nota.
- **Nabd Wall Street, vídeo diario:** desde el 10-nov-2026 el vídeo dura 8-10 minutos con voz Azure. Antes de empezar la tarea
  diaria, lee `nabd/diario/CLAUDE.md`: sus instrucciones sustituyen a las del texto de la tarea programada donde difieran
  (ya no valen "~230 palabras / máx. 180 s" ni `ejemplo-2026-11-06/` como plantilla; la plantilla es `nabd/diario/ejemplo-2026-11-09/`).
- **Wall Street auf Deutsch (canal alemán, código `ge`), vídeo diario:** las instrucciones vigentes están en `ge/diario/CLAUDE.md` y prevalecen
  sobre el texto de su tarea programada. Desde el 25-nov-2026 sale por la mañana (Berlín) con la sesión de la noche anterior, más 2 Shorts extra a las 12:15 y 15:05. Desde el 6-dic-2026 dura ~5 min (600-680 palabras) y abre con la escena de gancho `s_gancho`. Ese canal solo toca `ge/`, sus workflows `*-GE.yml` y `cola-ge/`; lee los datos de `datos-diario-nabd`
  sin modificarlos. Sus secretos de GitHub terminan en `_GE`.
- **Arabia Saudita (@SaudiArabiaAIStocks, `saudi/diario/`), vídeo diario:** desde el 18-nov-2026 la voz es Azure `ar-SA-HamedNeural` (workflow `voz-saudi.yml`,
  rama `voz-saudi`, `VOZ_DIR`). Antes de empezar, lee `saudi/diario/CLAUDE.md`: prevalece sobre el texto de la tarea programada donde difieran.
  Desde el 6-dic-2026 la primera frase es la conclusión del día y el título empieza por «تحليل السوق السعودي اليوم» (sección «Crecimiento» de ese archivo).
- **Voz de AIAcciones Chile (diario IPSA, videos de resultados y Shorts):** desde el 18-nov-2026 es Azure `es-CL-LorenzoNeural` (elección de Daniel);
  Piper solo de respaldo. Antes de renderizar, lee `voz-cl/README.md`: `bash voz-cl/pedir.sh <id> <dir> <fuentes>` y luego el render de siempre con
  `PYTHONPATH=<repo>/voz-cl/shim VOZ_DIR=<dir>`. Prevalece sobre "voz Piper" en el texto de las tareas programadas de Chile.
  Desde el 19-nov-2026 Lorenzo va un 5% más rápido (Daniel, para acortar los videos): el mismo guion del diario dura ~265 s. No alargues el guion
  para llegar a 280 s: en el diario valen 255-320 s (unos 4:15-5:00), aunque la tarea programada diga 280-320.
- **Arabia Saudita, serie educativa semanal «التحليل الفني ببساطة» (sábados):** instrucciones y pasos en `saudi/educativo/CLAUDE.md`
  (prevalecen sobre el texto de su tarea programada). Plan de temas en `saudi/educativo/plan-saudi.json`.
- **AI Stocks UAE, serie semanal de análisis fundamental (`eau/fundamental/`):** un capítulo cada sábado (~18:00 EAU) y su segundo Short el martes (desde el 6-dic-2026: conclusión primero, `espera-eau/` + `liberar-EAU.yml`). Antes de cada capítulo lee
  `eau/fundamental/CLAUDE.md`: prevalece sobre el texto de su tarea programada donde difieran.
- **Qatar AI Stocks, serie semanal de análisis fundamental (`qatar/fundamental/`):** un capítulo cada sábado (~18:00 Doha). Antes de cada capítulo lee
  `qatar/fundamental/CLAUDE.md`: prevalece sobre el texto de su tarea programada donde difieran.
- **AIAcciones Chile, serie semanal «Análisis fundamental en simple» (`fundamental-cl/`):** un capítulo cada domingo (~10:00 Santiago) desde el 6-dic-2026,
  en español con la voz Lorenzo. Antes de cada capítulo lee `fundamental-cl/CLAUDE.md`: prevalece sobre el texto de su tarea programada donde difieran.
- **Qatar AI Stocks, serie semanal de análisis técnico «التحليل الفني ببساطة» (`qatar/educativo/`):** empieza cuando termine la serie fundamental
  (enero de 2027). Antes de cada lección lee `qatar/educativo/CLAUDE.md`: prevalece sobre el texto de su tarea programada donde difieran.
- **Nabd Wall Street, serie semanal «التحليل الأساسي ببساطة» (sábados, `nabd/fundamental/`):** análisis fundamental con cifras reales de empresas de EE. UU.
  Antes de cada capítulo lee `nabd/fundamental/CLAUDE.md`: prevalece sobre el texto de su tarea programada donde difieran.
- **Bahrain AI Stocks, serie educativa semanal «التحليل الفني ببساطة» (sábados, desde el 28-nov-2026):** instrucciones en `bahrain/educativo/CLAUDE.md`
  (prevalecen sobre el texto de su tarea programada). Plan de 10 temas en `bahrain/educativo/plan-lessons-bahrain.json`.
- **Qatar AI Stocks, Short semanal «تقويم النتائج الأسبوعي» (`qatar/calendario/`):** cada sábado entre las 20:00 y las 21:00 de Doha.
  Antes de cada Short lee `qatar/calendario/CLAUDE.md`: prevalece sobre el texto de su tarea programada donde difieran.
- **Qatar AI Stocks, Short semanal «توزيعات الأسبوع» (dividendos de la semana, `qatar/dividendos/`, pedido de Daniel del 13-dic-2026):** domingos 12:00-14:00 Doha,
  automático y sin revisión; solo acciones de la QSE (índice QE primero) con datos en dos fuentes; sin dividendos en la semana, no se publica.
  Lee `qatar/dividendos/CLAUDE.md` antes de cada edición: prevalece sobre el texto de su tarea programada.
- **Qatar AI Stocks, foto de la empresa en cada vídeo de acciones (13-dic-2026, Daniel, permanente):** biblioteca y pasos en `qatar/fotos/README.md`
  (solo Wikimedia Commons con licencia libre y crédito; sin foto libre, sin foto). Qatar usa su propio workflow `fotos-qatar.yml`.
- **Bahrain AI Stocks, Short semanal «تقويم النتائج الأسبوعي» (sábados 20:00-21:00 Manama, `bahrain/calendar/`):** voz Azure `ar-BH-AliNeural`.
  Antes de cada semana lee `bahrain/calendar/CLAUDE.md`: prevalece sobre el texto de su tarea programada donde difieran.
- **Wall Street auf Deutsch, Short semanal «Wochenkalender der Quartalszahlen» (domingos 18:00-20:00 Berlín, `ge/calendario/`):** calendario de resultados
  de las 22 acciones del canal. Antes de cada Short lee `ge/calendario/CLAUDE.md`: prevalece sobre el texto de su tarea programada donde difieran.
- **Nabd Wall Street, Short semanal «تقويم النتائج الأسبوعي» (domingos, 19:00-21:00 Riad, `nabd/calendario/`):** calendario de resultados de las 22 acciones
  del canal. Antes de cada Short lee `nabd/calendario/CLAUDE.md`: prevalece sobre el texto de su tarea programada donde difieran.
- **AIAcciones España, crecimiento del canal de YouTube (desde el 24-nov-2026):** cifra clave en títulos y miniaturas con prueba A/B
  (`ab-espana.yml`), conclusión en los primeros 15 s, segundo Short del diario programado (`canal-espana.yml`), listas de reproducción y
  enlaces al siguiente vídeo. Lee `espana/crecimiento-youtube.md` antes de cualquier vídeo de España: prevalece sobre las tareas programadas.
- **AIAcciones España, directo «El IBEX de la semana, en directo» (viernes 17:45 Madrid, lo emite Daniel):** diapositivas y guion con
  `espana/directo/make_slides.py`. Antes de cada viernes lee `espana/directo/CLAUDE.md`: prevalece sobre el texto de su tarea programada.
- **AIAcciones España, resultados anuales 2026 (enero-marzo de 2027, periodo `FY26`):** calendario e instrucciones en `espana/resultados-anuales/`.
  Lee `espana/resultados-anuales/CLAUDE.md` antes de cada vídeo de resultados anuales: prevalece sobre el texto de las tareas programadas de resultados.
- **AIAcciones España, Short semanal «Calendario semanal de resultados» (domingos 18:00-20:00 Madrid, `espana/semanal/`):** antes de cada
  edición lee `espana/semanal/CLAUDE.md`: prevalece sobre el texto de su tarea programada donde difieran.
  Si sale la variante «Dividendos de la semana», cada escena de empresa lleva su foto libre con crédito (Daniel, 13-dic-2026; biblioteca `fotos-es/`).
- **Wall Street auf Deutsch, Short diario «DAX am Abend» (prueba desde el 24-nov-2026, `ge/dax/`):** L-V tras el cierre de Xetra (18:30-20:00 Berlín).
  Antes de cada Short lee `ge/dax/CLAUDE.md`: prevalece sobre el texto de su tarea programada donde difieran.
- **Arabia Saudita, playlists de YouTube (por empresa, sector y formato):** se crean y rellenan solas tras cada subida (`scripts/playlists-saudi.py`,
  paso de `youtube-saudi.yml`). Detalles en `saudi/playlists/CLAUDE.md`; las carpetas nuevas de `cola-sa/` deben seguir los nombres que allí se listan.
- **Arabia Saudita, directos en momentos clave (Fed, OPEP+, presupuesto, resultados anuales; `saudi/directos/`):** directo automático emitido desde
  GitHub Actions (`directo-saudi.yml`). Antes de cada directo lee `saudi/directos/CLAUDE.md`: prevalece sobre el texto de su tarea programada.
- **Arabia Saudita, pruebas A/B de miniatura y título (desde el 24-nov-2026):** los videos largos del diario y de la serie educativa llevan una variante B
  (`ab.json` + `miniatura-b.png` en su carpeta de `cola-sa/`). `scripts/ab-saudi.py` (workflow `ab-saudi.yml`, 08:10 UTC) las alterna por días y deja
  la ganadora; el estado está en `cola-sa/<slug>/ab-estado.json` de `youtube-cola`. Detalles en `saudi/ab-saudi.md`.
- **Arabia Saudita, vídeos evergreen de búsqueda «دليل المستثمر في السوق السعودية» (martes y viernes, `saudi/evergreen/`):** instrucciones en
  `saudi/evergreen/CLAUDE.md` (prevalecen sobre el texto de su tarea programada). Plan de 12 temas en `saudi/evergreen/plan-saudi.json`.
- **Qatar AI Stocks, vídeos de resultados por empresa (desde la temporada de enero de 2027):** llevan interpretación (motores, lectura,
  valoración frente al sector y riesgos). Antes de cada empresa lee `qatar/resultados/instrucciones-qatar.md` y el README del pipeline del proyecto.
- **Bahrain AI Stocks, voz Piper (diario, Shorts, serie educativa, vídeos de resultados):** desde el 2-dic-2026 va un 5% más rápida (Daniel):
  `LENGTH_SCALE` 0.76 en `bahrain/daily-bahrain/common-bahrain.py` (antes 0.8) y 0.9 en el respaldo Piper del calendario y en los vídeos de resultados
  (antes 0.95). La voz Azure Ali del calendario semanal sigue en +15% (Daniel no quiso cambiarla).
- **Nabd Wall Street, crecimiento (5-dic-2026, Daniel):** diario de ~5 min, 3 Shorts al día y publicación a horas del Golfo (`espera-nabd/` +
  `liberar-Nabd.yml`; ver `nabd/diario/CLAUDE.md`). Vídeos evergreen de búsqueda martes y viernes 19:00 Riad: lee `nabd/evergreen/CLAUDE.md`
  (prevalece sobre el texto de su tarea programada). Playlists automáticas: `scripts/playlists-Nabd.py`.
- **Arabia Saudita, Shorts «سهم X» por acción (`saudi/sahm/`, desde el 6-dic-2026):** cada Short analiza una de las 25 empresas y su título empieza por
  «سهم X» (búsquedas reales del canal). Antes de cada uno lee `saudi/sahm/CLAUDE.md`: prevalece sobre el texto de su tarea programada.
- **Qatar AI Stocks, crecimiento del canal (5-dic-2026, Daniel):** de domingo a miércoles solo Shorts (el del día + «سهم اليوم»); el vídeo largo pasa a
  resumen semanal los jueves; títulos con gancho, sin la fecha al inicio; listas automáticas (`listas-qatar.yml`). Antes del diario de Qatar lee
  `qatar/diario/CLAUDE.md`: prevalece sobre el texto de su tarea programada y sobre el README donde difieran.
- **AIAcciones Chile, herramientas de afiliado en los videos (6-dic-2026, Daniel, permanente):** en los videos de resultados, el diario IPSA y la serie
  fundamental, una frase breve AL FINAL de la locución de los videos largos («…tienes el enlace en la descripción») y una nota discreta en pantalla;
  en los Shorts solo texto en pantalla, sin voz. SOLO TradingView o Stock Analysis y solo si el dato salió de ahí; nunca en tono de recomendación. Descripción con la línea de `aiacciones.cl/herramientas/` con UTM. Lee
  `herramientas-yt/mencion-herramientas.md`: prevalece sobre el texto de las tareas programadas de Chile. El comentario con el enlace lo publica solo
  `herramientas-yt-chile.yml` (la API no permite fijarlo).
- **AI Stocks UAE, vídeo diario (`eau/diario/`), crecimiento (6-dic-2026, Daniel):** conclusión en la primera frase, cifra clave en el título del Short,
  suscripción con motivo, Short enlazado al largo y Short «سهم اليوم» por empresa. Antes de cada sesión lee `eau/diario/CLAUDE.md`: prevalece sobre el texto
  de su tarea programada donde difieran.
- **Landings de herramientas (afiliados) de los canales en carpetas de aiacciones.es (11-dic-2026, Daniel):** cada canal tiene la suya en `<carpeta>/landing/`,
  independiente de las demás y de aiacciones.es: aiacciones.es/nabd/ (`nabd/`), aiacciones.es/saudi/ (`saudi/`), aiacciones.es/uae/ (`eau/`),
  aiacciones.es/qatar/ (`qatar/`), aiacciones.es/bahrain/ (`bahrain/`), aiacciones.es/uaedividends/ (`uaeen/`), aiacciones.es/wallstreet/ (`ge/`) y aiacciones.es/mexico/ (`mexico/`).
  Se publica sola con `landing-<sufijo>.yml` al fusionar cambios en su carpeta. Lee `<carpeta>/landing/README.md` antes de tocarla; cada canal
  solo toca su propia landing. El enlace para las descripciones de sus vídeos es `https://aiacciones.es/<carpeta-web>/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`.
- **AIAcciones Chile, Short semanal «Dividendos de la semana» (`dividendos-cl/`, pedido de Daniel del 13-dic-2026):** dividendos que pagan las acciones
  chilenas de lunes a viernes, los ya anunciados y los pagados la semana anterior; voz Lorenzo, 45-60 s. Lee `dividendos-cl/README.md` antes de cada episodio.
- **AIAcciones Chile, foto de la empresa en cada video de acciones (13-dic-2026, Daniel, permanente):** si se habla de una empresa, sale una foto
  de ella. Solo Wikimedia Commons con licencia libre y crédito en pantalla; sin foto libre, el video sale sin foto. Biblioteca y pasos en `fotos-cl/README.md`.
- **Arabia Saudita, Short semanal «توزيعات الأسبوع» (domingos 12:00-14:00 Riad, `saudi/dividendos/`, pedido de Daniel del 13-dic-2026):** dividendos que pagan
  las acciones de Tadawul de domingo a jueves, los ya anunciados y los pagados la semana anterior; una empresa por escena, dos fuentes por dato.
  Lee `saudi/dividendos/CLAUDE.md` antes de cada episodio: prevalece sobre el texto de su tarea programada.
- **Arabia Saudita, foto de la empresa en cada vídeo de acciones (13-dic-2026, Daniel, permanente):** foto libre de Wikimedia Commons con crédito;
  sin foto libre, la escena sale sin foto. Biblioteca y pasos en `saudi/fotos/README.md` (la usan dividendos, «سهم X», calendario, Short del diario y resultados).
- **AI Stocks UAE, foto de la empresa en cada vídeo de acciones (13-dic-2026, Daniel, permanente):** biblioteca común del canal en `eau/fotos/`
  (diario, serie fundamental, calendario, dividendos); solo Wikimedia Commons con licencia libre y crédito. Lee `eau/fotos/README.md`; no crees otra biblioteca para EAU.
- **Nabd Wall Street, Short semanal «توزيعات الأسبوع» (domingos 12:00-14:00 Riad, `nabd/dividendos/`, pedido de Daniel del 13-dic-2026):** dividendos
  de las acciones del canal y de los ETF SPY, QQQ, DIA e IWM; cada dato en dos fuentes; sin pagos en la semana no se publica. Lee `nabd/dividendos/CLAUDE.md`
  antes de cada episodio: prevalece sobre el texto de su tarea programada.
- **Nabd Wall Street, foto de la empresa en cada vídeo de acciones (13-dic-2026, Daniel, permanente):** solo Wikimedia Commons con licencia libre y
  crédito del autor; sin foto libre, la escena va sin foto. Biblioteca y pasos en `nabd/fotos/README.md` (workflow `fotos-Nabd.yml`, no el de Chile).
- **Wall Street auf Deutsch, Short semanal «Dividenden der Woche» (domingos 12:00-14:00 Berlín, automático, `ge/dividendos/`, Daniel 13-dic-2026):**
  dividendos de las 22 acciones del canal y de los ETF SPY, QQQ, DIA e IWM. Lee `ge/dividendos/CLAUDE.md` antes de cada edición. Desde el mismo día,
  cada vídeo de acciones del canal alemán lleva una foto libre de la empresa (Wikimedia, con crédito): biblioteca y pasos en `ge/fotos/README.md`.
- **UAE Stocks & Dividends (@UAEDividends, canal inglés `uaeen/`), Short semanal «UAE Dividends This Week» (pedido de Daniel del 13-dic-2026):** domingos
  12:00-14:00 EAU, automático y sin revisión; pagos de DFM y ADX de lunes a viernes, anuncios nuevos y lo pagado la semana anterior, presentado por Oliver.
  Lee `uaeen/dividendos/README.md` antes de cada episodio. Foto de la empresa en todos los vídeos del canal: `uaeen/fotos/README.md`.
- **AI Stocks UAE, Short semanal «توزيعات الأسبوع» (dividendos de la semana, `eau/dividendos/`, pedido de Daniel del 13-dic-2026):** domingos 12:00-14:00 EAU,
  automático; sin dividendos verificados en dos fuentes, no se publica. Lee `eau/dividendos/README.md`. Fotos libres de las empresas de ADX/DFM: módulo
  compartido `eau/fotos/` (lo pueden usar todos los generadores de EAU).
