# ⚠️ INSTRUCCIONES VIGENTES DE LA TAREA DIARIA (10-nov-2026) — LEER ANTES DE NADA

> **Foto de la empresa (Daniel, 13-dic-2026, permanente):** cada vídeo de acciones lleva una foto libre de la empresa de la que habla (Wikimedia Commons, CC0/dominio público/CC BY/CC BY-SA, con el crédito del autor en pantalla y en la descripción). La pone sola `make_video.py` en cada escena «أسهم اليوم» (ticker de `acciones`; `"foto"` para otro) y `gen_meta.py` añade los créditos. En los Shorts de una empresa («سهم اليوم», «لماذا تحرك السهم؟») pon `"foto": "<TICKER>"` en `short-2.json`/`short-3.json`: sale de fondo con su crédito. Si la empresa no está en `nabd/fotos/fotos.json`, pídela con `nabd/fotos/pedir.sh` (ver `nabd/fotos/README.md`, ~3 min) y súbela en tu PR; si no hay una foto libre clara o no llega a tiempo, el vídeo sale sin foto (nunca fotos sin licencia libre).

> **Enlace de herramientas (afiliados), Daniel 11-dic-2026, permanente:** la descripción de cada vídeo y Short nuevo lleva
> `https://aiacciones.es/nabd/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas` con el aviso en árabe de que es un
> enlace de afiliado (rellenado solo por el generador de metadatos con `HERRAMIENTAS_LINEA`/`HERRAMIENTAS_CORTA` de `nabd/diario/comun.py`;
> no lo quites ni lo dupliques en info.json). Si la descripción pasa de 5000 caracteres, `ajustar_desc()` acorta otras líneas, nunca el enlace.
> En la locución y en pantalla, menciona TradingView (o Stock Analysis) **solo si el dato salió de ahí** («بيانات من TradingView») y **nunca en
> tono de recomendación** (nada de «أفضل منصة», «اشترك», descuentos). Landing: `nabd/landing/` (lee su README antes de tocarla).

Desde el 10-nov-2026 el vídeo diario dura **8 a 10 minutos** (manual de Daniel). Estas instrucciones **sustituyen** a las del texto
de la tarea programada allí donde difieran: ya **no** valen "~230 palabras", "máx. 180 s", ni la voz Piper como primera opción,
ni `ejemplo-2026-11-06/` como plantilla (esa carpeta solo redirige aquí; la plantilla es `ejemplo-2026-11-09/`).
`make_video.py` rechaza vídeos de menos de 450 s o más de 630 s. Daniel lo aprobó en el hilo del vídeo largo (10-nov-2026).

**Sin HeyGen (Daniel, 30-dic-2026: «no uses HeyGen»):** ya no hay presentador IA ni correo del avatar. `voz-Nabd.yml` no lo genera; nunca lo lances con `avatar=si`.

**🆕🆕 DESDE LA SESIÓN DEL 30-DIC-2026 (Daniel) — prevalece sobre TODO lo de abajo donde difiera:**
1. **Ya no hay vídeo largo diario.** El largo es semanal: «قصة الأسبوع في وول ستريت», viernes 10:00 de Riad, lo prepara la sesión del **jueves**
   siguiendo `nabd/semanal/CLAUDE.md` (si el jueves no hay sesión, la del miércoles). Cada sesión (lunes a viernes) hace **solo los tres Shorts**:
   `info.json` con `"sin_largo": true` (plantilla `ejemplo-tematica/info.json`), **sin** `video.json`, sin `voz-Nabd.yml`, sin `make_video.py`,
   sin miniatura. Pasos: datos (paso 1 de abajo, igual) → tres JSON de Short → preview de cada uno (uno a uno) → `make_short.py` → `gen_meta.py`
   (en modo «solo Shorts» escribe metas y posts; X y Telegram van con el Short 1) → `encolar.sh` (cada Short lleva `sin_largo.txt`) → copia a
   `/mnt/project-files/nabd-diario/<fecha>/` → commit de `info.json` y los tres JSON en el PR del día y fusiónalo.
2. **Prueba de temática de dos semanas (sesiones del 30-dic-2026 al 13-ene-2027):** un Short de cada tema al día (luego se queda el que más
   vistas y suscriptores traiga):
   | Short | Archivo | Sale (Riad) | Tema | `paleta` | `foto` |
   |---|---|---|---|---|---|
   | 1 | `short.json` | 13:00 | «الذهب والنفط والدولار»: el que más se movió de Brent/WTI (`TVC:UKOIL`/`TVC:USOIL`), oro (`TVC:GOLD`) y dólar (`TVC:DXY`) en `mercado.json["tv"]`; por qué (noticia con fuente) y qué significa para el Golfo o el bolsillo, en una frase con hechos (nunca previsiones). | `materias` | `OIL`, `GOLD` o `DOLLAR` |
   | 3 | `short-3.json` | 16:45 | «لماذا تحرك السهم؟» de una **marca famosa** (Tesla, Apple, Nvidia, Amazon, Meta, Google, Microsoft, Netflix, Nike, Coca-Cola, McDonald's, Disney, Starbucks, Pfizer, Boeing, Walmart, Costco…): la que más se movió con noticia, mejor si ≥ 2 %. | `marcas` | su ticker |
   | 2 | `short-2.json` | 21:00 | «قصص المال»: la siguiente historia sin usar de `historias-Nabd.json` (quiebras, fraudes y fortunas). Comprueba cada cifra con una fuente web y cítala; marca `"usada": "<fecha>"`. No depende del día de bolsa. | `historias` | la de la historia |
   Plantillas: `ejemplo-tematica/` (`short-materias.json`, `short-marcas.json`, `short-historia.json`, `info.json`). Todo lo de abajo sobre la
   duración de los Shorts sigue valiendo (30-45 palabras, `"max_s": 38`, gancho con cifra primero). `titular` del fin sin signo «-» suelto.
   El fin dice «تابعنا كل يوم» (materias), «التقرير الكامل على قناتنا» (marcas) o «قصة جديدة كل يوم على قناتنا» (historias); el jueves, los tres:
   «قصة الأسبوع على قناتنا اليوم».
3. **Siempre con fotos y en color (Daniel, 30-dic-2026: «usa fotos» y «más bonitos y coloridos»):** cada JSON de Short lleva `"paleta"` y
   `"foto"`; `make_short.py` pinta el fondo con el color del tema y la foto integrada (`tema.py`) y pone el crédito. Si la clave no está en
   `nabd/fotos/fotos.json`, pídela con `nabd/fotos/pedir.sh` (ver su README); si no hay foto libre clara, usa `NYSE`.
4. Donde abajo se hable del vídeo largo diario, del avatar, de `video.json`, de la miniatura o del «video 7:30», ya no aplica.

**🆕 CAMBIO DE ENFOQUE (Daniel, 5-dic-2026) — prevalece sobre todo lo de abajo donde difiera:**
- **Diario de ~5 minutos** (antes 8-10): `make_video.py` acepta 240-400 s. Objetivo 4:45-5:45 con Azure, unas **600-680 palabras** en total.
  Mismas 17 escenas y 5 acciones, pero cada locución mucho más corta: una idea por escena, cifras clave, sin repetir lo que se ve en pantalla.
  Escenarios: 1-2 frases por índice. Donde abajo diga «8-10 min», «950-1.050 palabras» o «7:30-10:30», vale esto.
- **Tres Shorts al día de ~30 s** (Daniel, 12-dic-2026, tras la primera semana de datos: los Shorts «¿por qué se movió X?» son los que más se ven
  —Tesla 301 vistas— y la retención bajó al 26 %). Mismo guion y datos (`make_short.py`, escenas `titulo`/`cifra`/`kpis`/`fin`):
  **3-4 escenas, 30-45 palabras en total (fin incluido), objetivo 25-35 s**. Cada JSON lleva `"max_s": 38`: `make_short.py` falla si pasa de ahí;
  acorta la voz, no quites el campo. Una idea por escena, sin repetir lo que se lee en pantalla.
  | Short | Archivo | Sale (Riad) | Contenido |
  |---|---|---|---|
  | 1 | `short.json` → `short-bolsa-<fecha>-Nabd.mp4` | 13:00 | Índices y el dato más fuerte del día (titulo + 1-2 escenas + fin). |
  | 2 «لماذا تحرك السهم؟» | `short-2.json` → `short-2-bolsa-<fecha>-Nabd.mp4` | 21:00 | La acción más llamativa de las 5: por qué se movió (noticia con fuente). No repetir la del Short 1 si hay otra. |
  | 3 «لماذا تحرك السهم؟» | `short-3.json` → `short-3-bolsa-<fecha>-Nabd.mp4` | 16:45 | **Otra** acción distinta de la del Short 2, preferiblemente en sentido contrario (si la 2 sube, una que baje). Mismo formato. La fecha en pantalla es la del día de publicación. |
  Ya **no** se hace el Short «مستويات اليوم» (niveles técnicos): fue el que menos se vio (15-44 vistas). Los niveles siguen en el vídeo largo.
  Título de los Shorts 2 y 3: «لماذا قفزت/هوت <empresa> <cifra>%؟ <dato o causa corta> #Shorts». La escena 1 dice el movimiento con la cifra y
  termina en «لماذا؟»; la escena 2 da la causa con su fuente; fin corto («التقرير الكامل على قناتنا. ليست نصيحة استثمارية.»). En `titular`, el signo va en palabra («تهوي 10%», no «-10%»): el bidi lo descoloca.
  Plantilla: `ejemplo-shorts-extra/` (`short-2.json`, `short-3.json` y el bloque `shorts_extra` de `info.json`; sus cifras son solo ilustrativas:
  usa siempre las del día). `gen_meta.py` escribe `meta-short<n>-…` y los posts de TikTok/Instagram; `encolar.sh` los deja en espera con su hora.
  Ejecuta `make_short.py` para los tres JSON (preview primero, uno a uno) y copia los tres Shorts a /mnt/project-files/nabd-diario/<fecha>/.
- **Títulos de Shorts**: gancho + cifra + pregunta o contraste, ≤ 70 caracteres más « #Shorts».
- **Primeros segundos (datos de YouTube Analytics, 5-dic-2026):** en el diario la gente se iba a los ~14 s (2 % visto) y los Shorts se veían
  un 39 % de media (26 % la semana del 7-dic, con Shorts más largos) (los mejores, 58 %, abren con la cifra). Por eso: `s_title` **empieza por el gancho con la cifra más fuerte** («إنفيديا تقفز
  واحدًا وثلاثين في المئة…»), y el saludo y la fecha van después, en una frase corta («…هذا هو التقرير اليومي من نبض وول ستريت لجلسة…»). En los
  tres Shorts, la primera frase de la primera escena es el gancho con la cifra (nada de «وول ستريت، جلسة…» delante) y la pregunta del título se
  responde en la escena 1.
- Vídeos evergreen de búsqueda (2 por semana): van aparte, en `nabd/evergreen/` (no son parte de esta tarea).

**Hora de publicación (Daniel, 5-dic-2026): mañana del Golfo.** `encolar.sh` ya NO sube al momento: deja el video y el Short en
`espera-nabd/` de youtube-cola y termina enseguida («programado»). `liberar-Nabd.yml` (cada 20 min) sube cada pieza a su hora de `publicar.txt`: video 7:30 de Riad,
Shorts 13:00, 16:45 y 21:00; Telegram y Buffer salen a esas horas. Por eso en el paso 7 **no** esperes resultado.json ni lances
youtube-Nabd.yml modo=subir (eso lo publicaría de madrugada). `encolar.sh` lanza `liberar-Nabd.yml`, que duerme hasta la hora
de cada pieza; si dice «no pude lanzar liberar-Nabd.yml», lánzalo tú (workflow_dispatch en main): el cron de GitHub llega con horas de retraso. En el resumen y en el correo del avatar pon «programado: video 7:30, Shorts
13:00, 16:45 y 21:00 de Riad» y el enlace del canal (https://www.youtube.com/@nabdwallstreet) en lugar del enlace del video.

**Títulos y miniatura (plan de crecimiento, 5-dic-2026):** el título empieza por el gancho (qué pasó, con la cifra más fuerte), no por
«وول ستريت اليوم (fecha)». Escríbelo así en info.json: `"titulo": "<gancho con cifra> | وول ستريت <día> <mes>"` y
`"titulo_short": "<gancho> | وول ستريت <día> <mes> #Shorts"`; si llega con el formato antiguo, gen_meta.py lo reordena solo.
En `info.json["miniatura"]` puedes poner `"gancho"` (2-4 palabras, p. ej. «إنفيديا تنهار») que sale en grande arriba; si falta, se usa
la primera parte de `"sub"` (antes del ·). Las playlists se rellenan solas tras cada subida (scripts/playlists-Nabd.py).

> Prepara y publica el vídeo diario en árabe de Wall Street del canal Nabd Wall Street (نبض وول ستريت, id UCRU3n034y5dJBEGnhAKjhfQ): el programa «التقرير اليومي», de 8 a 10 minutos, según el manual de producción de Daniel (10-nov-2026). Daniel aprobó (9-nov-2026) publicarlo automáticamente y en público cada día de sesión, sin revisión previa. No quiere ningún paso manual.
>
> Repo: aiacciones-tech/aiacciones-web-Chile. Usa nabd/diario/ de main. Sigue nabd/diario/README.md al pie de la letra ("Guion", "Voz", "Pasos de cada día" y "Reglas"). Solo toca nabd/, sus workflows y cola-nabd/.
>
> 1. Datos: busca hoy (fecha de Nueva York) datos/mercado-<fecha>.json en la rama datos-diario-nabd. GitHub retrasa a veces el cron: si no está, lanza tú el workflow datos-diario-Nabd.yml (workflow_dispatch en main) y espera a que termine. Si la última vela no es de hoy (festivo o fin de semana), termina sin publicar nada.
> 2. Copia ejemplo-2026-11-09/ (sin mercado.json, mp4, png, md, csv, meta ni post) a nabd/diario/<fecha>/ y pon el mercado.json del día. Ejecuta tecnico.py: cifras, medias 20/50/200, escenarios, sectores, macro, aportación al Dow, grandes del Nasdaq 100 y candidatas.
> 3. Investiga las noticias de la sesión de hoy (Yahoo Finance live blog, CNBC, Reuters, The Closing Print, StockTitan; Fed, BLS, BEA, Tesoro, SEC EDGAR y notas de resultados cuando existan): qué pasó, por qué, sectores, y elige 5 acciones de las candidatas por su relevancia (resultados, noticia, volumen inusual), no solo por el %. Solo lo publicado hoy; si no hay motivo, «لا يوجد خبر محدد في الصحافة». Nunca inventes una cifra, noticia ni nivel: los niveles técnicos y los escenarios salen de tecnico.py. Agenda de la próxima sesión con hora de Nueva York (la de La Meca se calcula sola).
> 4. Reescribe video.json (17 escenas: locución en árabe estándar con números en palabras, entre 7:30 y 10:30 min; objetivo 8-10, unas 950-1.050 palabras con Azure), info.json (sin capítulos: salen solos) y short.json (< 59 s). Diferencia hechos, opiniones y escenarios; escenarios siempre como condiciones, nunca previsiones. Sin recomendaciones de compra/venta.
> 5. Voz (Azure ar-SA-HamedNeural, secretos ya configurados): sube nabd/diario/<fecha>/video.json a la rama claude/nabd-diario-<fecha> (creada desde main); voz-Nabd.yml genera la voz (unos 2 min) y la deja en <fecha>/ de la rama voz-nabd: clónala y usa VOZ_DIR=<clon>/<fecha>. Si cambias la locución después, vuelve a subir video.json y espera la voz nueva. Si el workflow dice que falta el secreto AZURE_SPEECH_KEY_NABD o falla, sigue con Piper (make_video.py lo hace solo sin VOZ_DIR) y dilo en el resumen.
> 6. Render: preview primero y mira TODOS los PNG (textos cortados, solapes, cifras que no cuadren con la locución); luego make_video.py (con VOZ_DIR si hay voz de Azure), make_short.py y gen_meta.py. Si el control de calidad de make_video.py falla, corrige la causa; no lo saltes. Piper ar_JO-kareem-medium está en /mnt/project-files/nabd-pipeline/voice/.
> 7. Publica: SCRATCH=<scratch> bash nabd/diario/encolar.sh nabd/diario/<fecha>. Si en 10 min no aparece resultado.json, lanza el workflow youtube-Nabd.yml con modo=subir.
> 8. Copia el vídeo, el Short, la miniatura, el meta, guion-<fecha>-Nabd.md y datos-<fecha>-Nabd.csv a /mnt/project-files/nabd-diario/<fecha>/ (todos los nombres terminan en -Nabd). Haz commit de video.json, info.json y short.json del día (no del mercado.json, que ya está en datos-diario-nabd) en la rama claude/nabd-diario-<fecha> y abre PR.
> 9. Termina con un resumen corto en español: enlaces de YouTube del vídeo y el Short, duración, voz usada (Azure o Piper), si salieron públicos, y cualquier fallo.

