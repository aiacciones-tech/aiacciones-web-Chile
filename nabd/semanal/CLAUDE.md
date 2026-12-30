# Nabd Wall Street · largo semanal «قصة الأسبوع في وول ستريت» (Daniel, 30-dic-2026)

Sustituye al diario largo, que casi nadie veía (0-5 vistas por vídeo y ~54 s de media). **Un vídeo a la semana, publicado el viernes a las
10:00 de Riad**, con la sesión del jueves. Lo prepara la **sesión diaria del jueves** (tarea programada del diario, 21:47 UTC), además de sus
tres Shorts. Si el jueves no hay sesión en EE. UU., lo prepara la del miércoles (`encolar.sh` lo deja igual para el viernes). Todo automático, sin revisión previa. Reglas del canal: archivos entregados terminan en `-Nabd`; contenido en árabe.

**Sin HeyGen** (Daniel, 30-dic-2026): ni avatar ni presentador. **Siempre con fotos** (biblioteca `nabd/fotos/`) y con la paleta de color
`"paleta": "semanal"` (azul con acento naranja, `nabd/diario/tema.py`).

## Enfoque (lo que Daniel aprobó)
- **Una historia, no un repaso.** Una pregunta como «لماذا هوت نايكي وماذا بعد؟». El resto de la semana, en un minuto al final (escena `puntos`).
- **Tema ya probado:** amplía el Short de la semana con más vistas. Lanza `diagnostico-Nabd.yml` (workflow_dispatch, `dias=7`), lee
  `diagnosticos/<hoy>/diagnostico-Nabd.json` de la rama `estadisticas-nabd` y elige, entre los Shorts de la semana, el de más vistas cuya historia
  dé para 5-6 minutos (empresa, oro/petróleo/dólar o historia de dinero). Si los datos aún no llegan, el movimiento más grande de la semana de
  una marca conocida.
- **Título de búsqueda:** la pregunta tal como la escribiría la gente en YouTube («لماذا انخفض سهم نايكي»، «سعر الذهب اليوم لماذا يرتفع»), ≤ 100 caracteres, sin fecha delante.
- **Arranque directo:** la cifra o el conflicto en los primeros 10 segundos, sin saludo ni presentación (la marca va después, en una frase).
- **Cuerpo:** qué pasó (cifras), por qué (fuentes del día), qué significa para el inversor del Golfo, y escenarios solo como condiciones
  («إذا… فقد…»), nunca previsiones ni recomendaciones.
- **Duración:** 5-6 minutos, ~560-650 palabras (Azure ~1,85 palabras/s). `make_capitulo.py` acepta 300-480 s en modo guía.

## Piezas (motor de la serie fundamental en «modo guía», como `nabd/evergreen/`)
- Carpeta `nabd/semanal/<fecha del viernes>/` con `video.json` (escenas portada, puntos, cuenta, cascada, barras, kpis, formula, fin; ver
  `nabd/fundamental/CLAUDE.md`, «Piezas») y estos campos: `"base": "semana-<fecha del viernes>"`, `"serie": "قصة الأسبوع في وول ستريت"`,
  `"etiqueta": "قصة الأسبوع"`, `"cadencia": "قصة جديدة كل جمعة"`, `"hashtag_serie": "#قصة_الأسبوع"`,
  `"serie_txt": "«قصة الأسبوع في وول ستريت»: كل جمعة قصة واحدة من السوق الأمريكي بالأرقام وماذا تعني للمستثمر في الخليج."`,
  `"paleta": "semanal"`, `"foto": "<TICKER o clave de nabd/fotos/fotos.json>"` (y `"foto"` por escena si cambia de empresa).
- `short.json` (paleta `semanal`, misma foto, ~30-40 palabras, `"max_s": 38`): la pregunta del título y «القصة كاملة على قناتنا».
- Los Shorts del jueves (que salen el viernes 13:00, 16:45 y 21:00) terminan con «قصة الأسبوع على قناتنا اليوم» en el `cta` del fin.

## Pasos (sesión del jueves, después de los tres Shorts)
1. Elige la historia (arriba), investiga (fuentes del día y de la semana; cada cifra con su fuente) y escribe `video.json` y `short.json`.
2. Preview: `AUD=<scratch> python3 nabd/fundamental/make_capitulo.py nabd/semanal/<fecha> preview`; mira TODOS los PNG (nada cortado ni
   solapado, cifras iguales a la voz, la foto no tapa el texto).
3. Voz: sube `video.json` a una rama `claude/nabd-semanal-<fecha>` desde main y lanza `voz-Nabd.yml` (workflow_dispatch, `modo=generar`,
   `fecha=nabd/semanal/<fecha>`, **`avatar=no`**); clona `voz-nabd` y usa `VOZ_DIR=<clon>/<fecha>`. Si falla, Piper y dilo.
4. Render con `VOZ_DIR`; Short con `nabd/diario/make_short.py nabd/semanal/<fecha>/short.json`; `python3 nabd/fundamental/meta_capitulo.py nabd/semanal/<fecha>`.
5. Copia mp4, Short, miniatura, srt, meta y posts a `/mnt/project-files/nabd-semanal/<fecha>/`.
6. Encolar: `SCRATCH=<scratch> bash nabd/semanal/encolar.sh nabd/semanal/<fecha>` (vídeo el próximo viernes 10:00 de Riad, Short el sábado 10:00;
   calcula el viernes solo, también si lo prepara la sesión del miércoles).
7. Commit de los json (sin mp4/png/srt) en el PR del día y **fusiónalo tú** (regla de Daniel). Entra solo en la playlist «قصة الأسبوع في وول ستريت».
8. En el resumen: tema elegido y por qué (vistas del Short), duración, voz y hora programada.

## Medición (Daniel, 30-dic-2026)
Cuatro viernes (1, 8, 15 y 22 de enero de 2027). Si no pasa de unas **30 vistas por vídeo y 2 minutos vistos de media**, se quita.
