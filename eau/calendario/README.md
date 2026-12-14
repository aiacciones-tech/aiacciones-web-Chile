# «تقويم النتائج الأسبوعي» (calendario semanal de resultados) de @AIStocksUAE

Formato pedido por Daniel el 22-nov-2026: un Short vertical 9:16 de 45 a 60 s, todo en árabe, cada **domingo entre las 18:00 y las 20:00
de Dubái** (las bolsas de EAU abren el lunes). Cuenta las 5-7 empresas más relevantes que reportan de lunes a viernes: primero las de
ADX y DFM y después las grandes de EE. UU. que más mueven el mercado, en orden cronológico.

## Guion (`<fecha del domingo>/short.json`, escenas de `make_short.py`)
1. `gancho` (~3-5 s): **la conclusión primero** (Daniel, 6-dic-2026, tras el análisis de YouTube Analytics: la gente se va en los
   primeros segundos). La voz dice el reporte más importante con su cifra clave: «أهم تقرير هذا الأسبوع: برودكوم، والمتوقع إيرادات
   نحو خمسة وثلاثين مليارًا، ومعها ثلاث شركات أمريكية». En pantalla, el campo `cifra` del gancho (obligatorio; p. ej.
   «إيرادات متوقعة 34.9 مليار$») va debajo del ticker.
2. `local`: ADX y DFM. Si no hay resultados de empresas grandes (fuera de temporada), se dice y se añade algún hecho verificado de la semana
   (dividendos, juntas) del calendario de DFM/ADX. Nunca se inventa.
3. `empresa` (una por compañía, 6-8 s): nombre y ticker, día y antes de la apertura / después del cierre (con la hora de EAU), BPA ajustado
   de consenso e ingresos de consenso. En pantalla van las dos cifras; en la voz, el BPA (y los ingresos solo de la principal) para no pasar de 60 s.
   Si falta una estimación verificada, se quita la línea; si la compañía solo da guía, se rotula «توجيه الشركة».
4. `fin`: suscripción **con un motivo concreto** (Daniel, 6-dic-2026): `cta` «اشترك لتحليل كل تقرير فور صدوره» (más largo se sale de la pantalla) y en la voz
   «اشترك ليصلك تقويم النتائج كل أحد وتحليل كل تقرير فور صدوره». `make_short.py` se niega a renderizar sin «اشترك» ni `cifra`. Canal, aviso «محتوى إعلامي، وليس توصية استثمارية.» y, si hay empresas de EE. UU.,
   recomendación de **Nabd Wall Street** https://www.youtube.com/@NabdWallStreet (Daniel, 22-nov-2026).

Voz: ~90-95 palabras en total (el gancho con la cifra y el cierre con «اشترك» suman unas 35: las empresas van más cortas). Azure Hamdan a +12% lee ~1,7 palabras/s; 94 palabras ≈ 55-58 s con las pausas.

## Título de YouTube (`titulo_short` en `info.json`)
Con la **cifra clave al inicio** y sin empezar por la fecha ni por «تقويم» (Daniel, 6-dic-2026: los Shorts con la cifra en el título
son los que más se ven). Plantilla: «[empresa principal] [cifra clave] [día] | تقويم النتائج [semana] #Shorts», p. ej.
«برودكوم 34.9 مليار$ متوقعة الأربعاء | تقويم النتائج 7-11 ديسمبر #Shorts». `gen_meta.py` lo comprueba.

## Foto de la empresa (Daniel, 13-dic-2026, permanente)
Cada escena de empresa (y el gancho, con la empresa principal) lleva `"foto": "<TICKER>"` (ticker sin mercado: `AVGO`, `EMAAR`, `FAB`).
La foto sale de la biblioteca común del canal `eau/fotos/` (`foto(ticker, w, h)`, `credito(ticker)` en pantalla y `creditos_desc(tickers)` en la descripción; la mantiene el hilo del vídeo diario):
solo Wikimedia Commons con licencia libre (CC0, dominio público, CC BY, CC BY-SA), con el crédito del autor en pantalla (debajo de la foto)
y en la descripción (`gen_meta.py`). Si el ticker no está en la biblioteca, añádelo en ella (pasos de `fotos-cl/README.md`, con un id
que empiece por `eau-`); si no hay una foto libre y clara de la empresa, la escena sale sin foto. Nunca fotos de prensa, bancos de imágenes
o webs sin licencia explícita.

## Enlace de afiliado en la descripción (Daniel, 11-dic-2026)
`gen_meta.py` añade a la descripción de YouTube la landing del canal `https://aiacciones.es/uae/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`
con el aviso de que es un enlace de afiliado (ver `eau/landing/README.md`). En el vídeo solo se nombra TradingView o Stock Analysis si el dato
salió de ahí (hoy el consenso sale de Earnings Whispers, LSEG y TipRanks, así que no se nombra) y nunca en tono de recomendación.

## Datos (solo verificados en la web)
- Fechas y horas: comunicado de cada empresa (IR) o calendario de Nasdaq `https://api.nasdaq.com/api/calendar/earnings?date=AAAA-MM-DD`
  (se lee con el navegador del ordenador de Daniel; el contenedor no llega). El BPA de Nasdaq/Zacks a veces no es el ajustado:
  usa el consenso ajustado de las previas (Earnings Whispers, Barchart, LSEG vía prensa) y cítalo en pantalla.
- ADX/DFM: calendario de acciones corporativas de DFM (`dfm.ae/the-exchange/news-disclosures/corporate-actions`) y prensa (Gulf News, Al Bayan, Argaam).

## Pasos de cada domingo
1. Copia la carpeta de la semana anterior a `eau/calendario/<fecha del domingo>/` y cambia `short.json` e `info.json`.
2. `AUD=<scratch> python3 make_short.py <dir>/short.json preview` y revisa los PNG.
3. Commit y push de `short.json` a la rama `claude/...`: `voz-eau.yml` genera la voz Azure `ar-AE-HamdanNeural` (~1 min) en `<fecha>/`
   de la rama `voz-eau`. Clave: `AZURE_SPEECH_KEY_EAU` o, si no existe, la de Nabd (plan F0 compartido; esto gasta ~700 caracteres/semana).
4. Desde la raíz del repo (dentro de `eau/calendario` `git archive`/`git show` con `rama:ruta` no encuentra la carpeta y sale Piper sin avisar): `git fetch origin voz-eau && git archive origin/voz-eau <fecha> | tar -x -C <scratch>/voz` y
   `VOZ_DIR=<scratch>/voz/<fecha> AUD=<scratch> python3 make_short.py <dir>/short.json` (sale con error si pasa de 60 s; avisa si baja de 45).
   Si Azure falla, sin `VOZ_DIR` sale con Piper (más lenta: acorta la voz) y se dice en el hilo.
5. `python3 gen_meta.py <dir>`: meta del Short y posts de X, LinkedIn, TikTok, Instagram, Telegram y Threads, todos `-UAE`.
6. Copia los entregables a `/mnt/project-files/aistocksuae/calendario-semanal/<fecha>/` y `SCRATCH=<scratch> bash encolar.sh <dir>`.

Reglas: enlace al canal en todos los posts; LinkedIn con el Short como video nativo, 3-4 datos + conclusión, «فيديو من إعداد قناة AI Stocks UAE»
y al final el enlace al canal; nada de comprar/vender ni precio objetivo.
