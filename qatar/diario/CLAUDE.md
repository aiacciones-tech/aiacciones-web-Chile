# Qatar AI Stocks, diario: plan de crecimiento (Daniel, 5-dic-2026)

Prevalece sobre el texto de la tarea programada «Vídeo diario de la Bolsa de Qatar» y sobre el README donde difieran.
Motivo (datos de YouTube Analytics, semana 28-nov a 4-dic): el 97% de las vistas son Shorts, el 85% llega desde el feed de Shorts,
la duración media es de 17 s y los 20 vídeos largos diarios sumaban 76 vistas. Los Shorts con cifra o frase fuerte en el título
(Woqod 353 vistas, «أعلى إغلاق منذ يوليو» 241) superan con mucho a los que empiezan con la fecha (20-70).

## Qué sale cada día de sesión
| Día (Doha) | YouTube | Redes |
|---|---|---|
| Domingo a miércoles | Short del día (`short.json`) + Short «سهم اليوم» (`short-accion.json`) | X, Threads, LinkedIn, Telegram, TikTok e Instagram con el Short del día; TikTok e Instagram también con el de la acción |
| Jueves | **Resumen semanal largo** (`video.json` con `"semanal": true`, ~5 min) + Short del día + Short «سهم اليوم» | Igual, con el vídeo largo en X, Threads, LinkedIn y Telegram |

De domingo a miércoles **no se hace `video.json` ni se ejecuta `make_video.py`**. `gen_meta.py` y `encolar.sh` lo detectan solos (no hay
`video-bolsa-<fecha>-qatar.mp4`): los posts de X, Threads, LinkedIn y Telegram van en la carpeta del Short y la descripción del Short enlaza el
último resumen semanal (`{video:bolsa-<jueves anterior>}`). `info.json` sigue necesitando `resumen`, `claves`, `claves_cortas`, `x`, `tiktok`, etc.
(no `titulo` ni `capitulos`). Las noticias y los motivos se siguen buscando cada día para el Short y los posts.

## Títulos con gancho (obligatorio, `gen_meta.py` lo comprueba)
- Empiezan con la cifra o la frase fuerte del día; la fecha NO va en los primeros 30 caracteres ni el título empieza con «بورصة قطر اليوم».
  La fecha va en la descripción. Ejemplos: «قطر تسجل أعلى إغلاق منذ يوليو #Shorts», «مقدام القابضة +7.23% اليوم: ماذا تقول الأرقام؟ #Shorts»,
  resumen semanal: «بورصة قطر تربح +2.69% في أسبوع وتغلق عند أعلى مستوى منذ يوليو | ملخص الأسبوع 29 نوفمبر - 3 ديسمبر».
- Si el día no tiene titular fuerte, usa el valor que más se movió o el nivel técnico más claro (cruce, máximo de N meses). Nunca clickbait falso.

## Primeros 3 segundos
- Short: la primera escena lleva `"gancho"` (1-2 líneas, ≤16 caracteres por línea) que se ve EN GRANDE desde el primer fotograma; la fecha va
  pequeña arriba. La voz empieza por el gancho, no por «بورصة قطر، جلسة ...». Sin `"pregunta"` (el gancho la sustituye).
- Vídeo semanal: `video.json` → `"gancho"` (frase corta con la cifra, ≤40 caracteres) y `"semana_txt"` («29 نوفمبر - 3 ديسمبر 2026»);
  la voz de `s_title` abre con el gancho y adelanta qué viene, en ≤ 25 palabras. `info.json` → `miniatura.gancho` (≤22 caracteres).
- Pantalla final del Short: una sola frase de voz (≈5 s en total), p. ej. «ملخص الأسبوع الكامل على قناتنا. محتوى تعليمي، وليس نصيحة استثمارية.»

## Short «سهم اليوم» (`short-accion.json`, mismo formato de escenas que `short.json`)
- Candidata: `tecnico.py` → `accion_dia` (mayor movimiento absoluto con más de 5 millones de riales negociados). Puedes elegir otra con noticia
  del día si es más interesante; nunca un valor con menos de 1 millón negociado.
- Escenas: `titulo` (con `gancho`, p. ej. «+7.23% في جلسة\nواحدة: لماذا؟»; `indices` = [[nombre (ticker), cambio, «X.XX ريال», color]]),
  `cifra` (hoy / semana / mes del escáner), `kpis` (RSI, distancia a SMA50 o SMA200, distancia al máximo de 52 semanas), `fin`.
  Motivo solo si está publicado ese día; si no, «لم نجد خبرًا محددًا في الصحافة». Datos, no señales; nada de comprar/vender.
- `out`: `short-accion-<fecha>-qatar.mp4`. `info.json` → `"accion": {nombre, ticker, titulo (con #Shorts), resumen, tiktok, fuentes}`.
  `gen_meta.py` escribe `meta-accion-*` y `post-tiktok/instagram-accion-*`; `encolar.sh` lo sube después del Short del día (`cola-qa/accion-<fecha>-short`).

## Resumen semanal de los jueves
- `"semanal": true`: la portada muestra la variación de la semana en grande; `s_movers` usa el rendimiento de la semana (`Perf.W` del escáner).
  Revisa los 5 y 5: `Perf.W` puede salir distorsionado por ampliaciones o acciones gratuitas (p. ej. Baladna, 2-dic-2026); explícalo en `motivos`.
- Noticias, factores y agenda: los de la semana (no solo del jueves). Mismas 10 escenas y tope de 300 s. Ejemplo: `ejemplo-2026-12-03-semanal/`.

## Listas de reproducción
`listas-qatar.yml` (cada día 13:07 UTC) mete los vídeos de `cola-qa/` en sus listas (`scripts/listas-qatar.py`). Las carpetas nuevas deben
seguir los nombres que allí se listan (`bolsa-<fecha>[-short]`, `accion-<fecha>-short`, ...).

## Llegar al público de Qatar (Daniel, 6-dic-2026)
Analytics (31-oct a 3-dic): casi todas las vistas vienen de Argelia, Marruecos, Siria, Arabia Saudí y Yemen; Qatar no sale entre los primeros países.
Telegram es la única red externa que trae vistas.
- **Palabras clave:** `gen_meta.py` añade «| أسهم قطر» a los títulos sin «قطر», pone «📊 أسهم قطر · بورصة قطر (سوق الدوحة)» al inicio de cada
  descripción y las etiquetas `KW_TAGS` (سوق الدوحة، الأسهم القطرية، الاستثمار في قطر...). Aun así, escribe los títulos pensando en búsquedas
  de Qatar: nombre de la empresa en árabe tal como se busca (QNB → بنك قطر الوطني, Ooredoo → أوريدو), «بورصة قطر», «سهم ...».
- **Martes: Short regional** en lugar de «سهم اليوم» (mismo `short-accion.json`, mismo slug `accion-<fecha>-short`): un tema que interese en todo
  el Golfo y el mundo árabe, contado desde Qatar. Ideas: بورصة قطر مقابل أسواق الخليج هذا الأسبوع (con los índices del Golfo de `mercado.json` → `tv`),
  النفط والغاز المسال وأثرهما على أسهم قطر, أعلى عوائد التوزيعات في بنوك قطر والخليج (solo cifras publicadas), الفائدة الأمريكية وبنوك الخليج.
  El título lleva «قطر» y «الخليج». `info.json` → `accion` con `nombre` = el tema (p. ej. «بورصة قطر والخليج») y `tags` propias. Mismas reglas: cifras con fuente, nada de comprar/vender.
- **Texto para reenviar:** `gen_meta.py` escribe `post-whatsapp-<fecha>-qatar.txt`. Al final, cambia `{short}` y `{accion}` por los enlaces de YouTube,
  guárdalo en `/mnt/project-files/qatar-ai-stocks/diario/<fecha>/` y pégalo en la respuesta del día dentro de un bloque de código, para que Daniel
  lo copie y lo reenvíe a mano en grupos de WhatsApp y Telegram de Qatar (no se publica solo).
- Medición: el informe semanal de los viernes (`estadisticas-qatar.yml`) da vistas y fuentes de tráfico; compara con la semana del 28-nov (411 vistas, 0 suscriptores).

- **Enlace de herramientas (afiliado) en la descripción (Daniel, 11-dic-2026):** toda descripción de YouTube (vídeo largo y Short) lleva la línea `HERR` de `qatar/diario/herramientas_qatar.py` (https://aiacciones.es/qatar/ con UTM y aviso de afiliado en árabe), antes del enlace final al canal; los generadores la ponen con `con_herramientas()`. En la locución y en pantalla, TradingView solo se nombra si el dato salió de ahí (como fuente) y nunca en tono de recomendación.

## Ajustes de la semana 2 (Daniel, 12-dic-2026)
Informe del 11-dic: 952 vistas (+132%), pero la duración media bajó a 12 s.
- **Shorts de 25-30 s** (`make_short.py` corta a 30 s; `short.json` → `"max_dur"` solo si hace falta de verdad): 4 escenas (`titulo`, una `cifra`,
  una `kpis`, `fin`), unas 45-55 palabras de voz en total. La cifra clave y el gancho se ven desde el primer fotograma y la voz los dice en los
  2 primeros segundos (la primera frase, ≤ 8 palabras, ya es el gancho). Pantalla final: una frase de ≤ 7 palabras.
- **«سهم اليوم»**, por orden de preferencia: (1) `accion_contra_mercado` de `tecnico.py` si se mueve ≥ 2% (sube en día de caídas o baja en día
  de subidas), (2) una acción líquida con noticia publicada ese día, (3) `accion_dia` (el mayor movimiento). Di en el gancho por qué es
  interesante («+3.28% في يوم تراجع فيه 34 سهمًا»), como el de Al Meera (183 vistas, el mejor «سهم اليوم» de la semana).
- Los Shorts con récord en el título («6 جلسات متتالية لأول مرة منذ يوليو 2025», «أعلى إغلاق منذ يونيو») fueron los mejores: busca siempre el récord o la racha del día.

- **Foto de la empresa (Daniel, 13-dic-2026, permanente):** toda escena que hable de una empresa concreta lleva `"foto": "<TICKER>"` (biblioteca `qatar/fotos/fotos.json`, solo Wikimedia Commons con licencia libre y crédito; el renderizador la pone con `fotos.aplicar` y el generador de textos añade los créditos a la descripción). Si la empresa no tiene foto libre, búscala con `qatar/fotos/pedir.sh` (ver `qatar/fotos/README.md`); si no hay ninguna clara, la escena va sin foto.

- **«سهم اليوم»:** `"foto"` con el ticker en la escena `titulo` y en las escenas de esa acción de `short-accion.json`. El Short del día y el vídeo semanal hablan del índice: sin foto, salvo una escena dedicada a una sola empresa.
