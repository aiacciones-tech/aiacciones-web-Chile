# Vídeos evergreen de búsqueda «دليل المستثمر الخليجي في الأسهم الأمريكية» de Nabd Wall Street (Daniel, 5-dic-2026)

> **Foto de la empresa (Daniel, 13-dic-2026, permanente):** cada vídeo de acciones lleva una foto libre de la empresa de la que habla (Wikimedia Commons, CC0/dominio público/CC BY/CC BY-SA, con el crédito del autor en pantalla y en la descripción). Si una guía trata de una empresa concreta, pon `"foto": "<TICKER>"` en su `video.json` (sale en la portada con su crédito; `make_capitulo.py`). Las guías generales no la necesitan. Si la empresa no está en `nabd/fotos/fotos.json`, pídela con `nabd/fotos/pedir.sh` (ver `nabd/fotos/README.md`, ~3 min) y súbela en tu PR; si no hay una foto libre clara o no llega a tiempo, el vídeo sale sin foto (nunca fotos sin licencia libre).

> **Enlace de herramientas (afiliados), Daniel 11-dic-2026, permanente:** la descripción de cada vídeo y Short nuevo lleva
> `https://aiacciones.es/nabd/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas` con el aviso en árabe de que es un
> enlace de afiliado (rellenado solo por el generador de metadatos con `HERRAMIENTAS_LINEA`/`HERRAMIENTAS_CORTA` de `nabd/diario/comun.py`;
> no lo quites ni lo dupliques en info.json). Si la descripción pasa de 5000 caracteres, `ajustar_desc()` acorta otras líneas, nunca el enlace.
> En la locución y en pantalla, menciona TradingView (o Stock Analysis) **solo si el dato salió de ahí** («بيانات من TradingView») y **nunca en
> tono de recomendación** (nada de «أفضل منصة», «اشترك», descuentos). Landing: `nabd/landing/` (lee su README antes de tocarla).

Plan de crecimiento: el canal no crecía porque solo publicaba noticias del día (nadie las busca días después). Estos vídeos responden a lo que
la gente del Golfo busca en YouTube sobre la bolsa de EE. UU. y atraen tráfico de búsqueda durante meses. **Dos por semana: martes y viernes,
publicados a las 19:00 de Riad** (elección de Daniel); su Short sale al día siguiente a las 10:00 de Riad. Todo automático, sin revisión previa.
Plan de 12 temas en `plan-Nabd.json` (tema y palabras clave de búsqueda). Reglas del canal: lo que se entrega termina en `-Nabd`; contenido en
árabe; instrucciones en español; misma voz (Azure ar-SA-HamedNeural) y marca que el resto del canal.

## Reglas de contenido
- Educación, nunca recomendación: nada de comprar/vender, «أفضل سهم», precios objetivo ni bróker concreto (se dice «شركة وساطة مرخصة»).
  `make_capitulo.py` para si la locución lleva palabras de recomendación.
- Cada dato (horarios, impuestos, normas, cifras) con fuente oficial (NYSE, Nasdaq, IRS, la Fed, SEC, el emisor del ETF) o dos fuentes que
  coincidan; si no se confirma, fuera. Las normas cambian: la tarjeta final y la descripción dicen que los datos son a la fecha del vídeo.
- Guía 10 (ETF y sharía): solo describe las metodologías publicadas (AAOIFI, índices S&P/Dow Jones Islamic) y datos de los ETF con su fuente;
  nunca un juicio propio de halal/haram ni una lista de «acciones halal» como consejo.
- Horarios: di siempre el horario de invierno y el de verano (EE. UU. cambia la hora; el Golfo no).
- Locución: cifras en palabras; nombres latinos en letras árabes. En pantalla, dígitos occidentales; porcentajes con «بالمئة» en texto árabe.
- Título de YouTube = la pregunta que la gente escribe (`palabra_clave`) + promesa clara, sin año si no caduca, ≤ 100 caracteres.

## Piezas (reutiliza el motor de la serie fundamental en «modo guía»)
- `guias/<base>/video.json` como los de `nabd/fundamental/capitulos/` (ver `nabd/fundamental/CLAUDE.md`, «Piezas»: escenas portada, puntos,
  cuenta, cascada, barras, kpis, formula, fin) pero con estos campos de guía, que activan el modo guía (sin empresa, 5-8 minutos):
  `"serie": "دليل المستثمر الخليجي في الأسهم الأمريكية"`, `"etiqueta": "الدليل الأول"` (ordinal en palabras: الأول، الثاني…),
  `"cadencia": "فيديو جديد كل ثلاثاء وجمعة"`, `"hashtag_serie": "#دليل_المستثمر_الخليجي"`,
  `"serie_txt": "سلسلة «دليل المستثمر الخليجي في الأسهم الأمريكية»: فيديو كل ثلاثاء وجمعة يجيب عن سؤال يبحث عنه المستثمر في الخليج عن السوق الأمريكي."`.
  No lleva `nombre`, `ticker`, `simbolo` ni `capitulo_n` (si un tema usa una empresa de ejemplo, puedes poner `nombre`).
- Voz: `voz-Nabd.yml` (workflow_dispatch, modo=generar, fecha=`nabd/evergreen/guias/<base>`, avatar=no) → `<base>/` de la rama `voz-nabd`.
- Render: `AUD=<scratch> [VOZ_DIR=<clon>/<base>] python3 nabd/fundamental/make_capitulo.py <carpeta> [preview]` (300-480 s);
  Short con `nabd/diario/make_short.py <carpeta>/short.json`; `python3 nabd/fundamental/meta_capitulo.py <carpeta>`.
- `bash nabd/evergreen/encolar.sh <carpeta>`: deja vídeo, Short y posts en `espera-nabd/` de `youtube-cola` con su hora (vídeo 19:00 de Riad del
  día, Short 10:00 del día siguiente); `liberar-Nabd.yml` los sube y lanza Telegram y Buffer. Entran solos en la playlist de la serie.

## Pasos de cada martes y viernes (tarea programada)
1. Primera guía `pendiente` de `plan-Nabd.json`. Investiga en la web (fuentes oficiales) y escribe `guias/<base>/video.json`:
   **~620-700 palabras ≈ 6 min**; empieza respondiendo la pregunta en los primeros 15 segundos; termina anunciando la guía siguiente.
   Short (`short.json`, ~80 palabras, < 59 s, escenas titulo/cifra/kpis/fin, la pregunta en el título).
2. Preview del vídeo y del Short; mira TODOS los PNG (nada cortado ni solapado, sin cifras que no cuadren con la voz).
3. Rama `claude/nabd-evergreen-<fecha>` desde main; sube `video.json`; lanza `voz-Nabd.yml` y clona `voz-nabd` (si falta tu carpeta, relánzalo).
4. Render con `VOZ_DIR` (si la voz falla, Piper y dilo); Short; `meta_capitulo.py`.
5. Copia mp4, Short, miniatura, srt, guion, meta y posts a `/mnt/project-files/nabd-evergreen/<base>/`.
6. `SCRATCH=<scratch> bash nabd/evergreen/encolar.sh <carpeta>` (antes de las 19:00 de Riad; si ya pasó, sale en la siguiente pasada de liberar).
7. Marca la guía `programada` con la fecha en `plan-Nabd.json`; commit de los json (sin mp4/png/srt), PR y **fusiónalo tú** (regla de Daniel).
8. Termina con un resumen corto en español: tema, duración, voz, hora programada y cualquier fallo. Si no quedan guías pendientes, no publiques
   nada y dilo en una línea (Daniel decidirá nuevos temas).
