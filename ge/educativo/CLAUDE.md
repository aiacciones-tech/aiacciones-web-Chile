# Serie educativa «Charttechnik einfach erklärt» de Wall Street auf Deutsch: instrucciones (Daniel, 18-nov-2026)

Vídeos educativos de análisis técnico en alemán: **un concepto por vídeo**, explicado sobre el **gráfico real** de una acción conocida de EE. UU.
(Nvidia, Apple…). Piloto: Folge 1, «Unterstützung und Widerstand» con Nvidia. Valen todas las reglas de `ge/diario/CLAUDE.md`
(Keine Anlageberatung, transparencia IA, secretos `_GE`, todo lo que se entrega termina en `-GE`, solo se toca `ge/`, `*-GE.yml` y `cola-ge/`).
Instrucciones en español; lo que ve y oye el público, en alemán («Sie»).

> **Enlace de herramientas (afiliado), Daniel 11-dic-2026, permanente:** la descripción de cada vídeo nuevo lleva el enlace a `https://aiacciones.es/wallstreet/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas` con el aviso «*Affiliate-Link (Werbung)». Lo ponen solos los generadores de metadatos (`HERRAMIENTAS` en `ge/diario/comun.py`); no lo quites. En la locución o en pantalla, TradingView solo se nombra si el dato salió de ahí, como fuente y nunca en tono de recomendación. Ver `ge/landing/README.md`.

Plan de temas (orden propuesto): 1 Unterstützung und Widerstand (NVDA) · 2 Gleitende Durchschnitte und 200-Tage-Linie ·
3 Trendlinien und Trendkanäle · 4 Handelsvolumen · 5 RSI · 6 MACD · 7 Kerzenmuster · 8 Chartformationen (Schulter-Kopf-Schulter, Doppelboden) ·
9 Kurslücken (Gaps) · 10 Bollinger-Bänder. La acción de ejemplo se elige porque su gráfico enseña bien el concepto (Apple, Microsoft, Tesla, Amazon…).

## Reglas de contenido
- Educación, no previsión: se describen zonas y patrones del pasado; la situación actual va como **condiciones** («Sollte der Kurs … erreichen, wird sich zeigen …»),
  nunca como previsión, Kursziel ni recomendación. La acción es «nur ein Beispiel». Sin «günstig/teuer».
- Toda cifra dicha sale de las velas de TradingView (`velas.json`) y coincide con la pantalla; cálculos propios «berechnet», zonas «eingezeichnet».
  No se explican las causas de un movimiento salvo con fuente publicada y atribuida.
- Los esquemas (`tipo: esquema`) llevan «Schematische Darstellung, keine echten Kursdaten».
- `ultima_vela`: la última sesión **cerrada** (la vela del día en curso de velas.json puede ser intradía).

## Piezas
- `video.json` por lección en `lecciones/<base>/`: base, folge, simbolo (TradingView), ticker, nombre, tema, ultima_vela, escenas, info, miniatura.
  Escenas (`tipo`): `portada`, `esquema` (modo sr / rollentausch / fehlausbruch / trendkanal / kerze / muster / sks / doppelboden), `puntos` (≤5 [título, texto]), `grafico` (desde, hasta, zonas
  [{de, a, texto, color}], marcas [{fecha, tipo techo|suelo, texto}], nota, volumen, ultimo, animar_velas), `fin` (claves ≤4, siguiente).
  `capitulo` en una escena = capítulo de YouTube y tramo de la barra de progreso. Para un tema nuevo que necesite otro dibujo (medias, RSI…),
  se añade una opción a `s_grafico` o un tipo nuevo en `make_leccion.py`.
- `.github/workflows/educativo-GE.yml`: al subir `video.json` a una rama `claude/ge-educativo-*`, pide las velas (solo la primera vez, se congelan)
  y genera la voz Azure de-DE-ConradNeural (mismo recurso y secretos que el diario) en `<base>/` de la rama `voz-ge-educativo`.
- `niveles.py <velas.json> [ventana] [tolerancia %] [sesiones]`: pivotes y zonas candidatas con toques y fechas, para escribir el guion.
- Escena `grafico`: `medias` [20, 50, 200] (GD simples, berechnet) y `simbolo`+`nombre`+`ticker` para otra acción (añádela a `simbolos_extra`; pide `velas_n` 700 para la GD 200).
- Escena `grafico`: `lineas` [{de:[fecha,precio], a:[fecha,precio], hasta, paralela:[fecha,precio], color, texto}]: línea de tendencia entre dos
  anclas (pueden caer antes de `desde`), prolongada a trazos hasta `hasta`; `paralela` dibuja el canal. Las anclas deben existir en velas.json.
- Escena `grafico`, volumen (Folge 4): `vol_grande` (panel de volumen alto), `vol_media` 50 (media del volumen, berechnet, con sesiones previas)
  y `vol_marcas` [{fecha, texto}] (barra dorada con su texto, p. ej. «4,6-fach»). La miniatura dibuja el volumen si la escena lleva `vol_grande`.
- Escena `grafico`, RSI (Folge 5): `rsi: true` cambia el panel de volumen por el RSI 14 de Wilder (berechnet, con zonas 70/30); `rsi_marcas` [{fecha, texto}]
  y `rsi_lineas` [{de, a, color}] (línea entre dos valores del RSI, para divergencias; en el precio, una `lineas` con los cierres).
- Escena `grafico`, MACD (Folge 6): `macd: true` cambia el panel de volumen por el MACD 12/26/9 (EMA desde la primera vela de velas.json, berechnet):
  MACD-Linie azul, Signallinie naranja, histograma y Nulllinie; `macd_marcas` [{fecha, texto, color teal|neg|gold}] marcan cruces (punto y línea vertical
  también en el precio; texto vacío = solo el punto). La miniatura dibuja el MACD si la escena de `miniatura.grafico` lleva `macd`.
- Velas (Folge 7): `esquema` con `modo` `kerze` (anatomía de una vela verde y una roja) o `muster` (Hammer, Doji, Sternschnuppe, Engulfing);
  en `grafico`, `velas_marcas` [{fecha, n, texto, pos arriba|abajo, color}] enmarca `n` velas que acaban en `fecha`. `volumen: false` deja velas grandes.
- Formaciones (Folge 8): `esquema` con `modo` `sks` (Schulter-Kopf-Schulter) o `doppelboden`, con Nackenlinie y rechnerisches Kursziel.
  En el gráfico real, Nackenlinie y Kursziel son `lineas` horizontales (dos anclas con el mismo precio; `texto_en` fecha para colocar el texto).
- Foto de la empresa (Daniel, 13-dic-2026, permanente; biblioteca `ge/fotos/`): la portada lleva la foto de `foto` o `ticker` con su crédito;
  en una escena `grafico`, `foto: true` (o un ticker) pone una foto pequeña abajo a la derecha del precio (requiere `ultimo: false`).
  `meta_leccion.py` añade los créditos con enlace a la descripción. Sin foto libre en la biblioteca, sale sin foto.
- Voz: `ge/diario/voz_frases.py` ya no parte la frase en «am 6. Oktober» (día con punto + mes); no hace falta escribir las fechas con letras.
- `make_leccion.py <carpeta> [preview]` (con `AUD`, `VELAS`, `VOZ_DIR`): 4-9 min, control de calidad, escribe mp4, times.json y guion.
- `meta_leccion.py <carpeta>`: meta de YouTube (language de), posts de Telegram, X, LinkedIn, TikTok e Instagram (Reel), miniatura (gráfico de la escena `miniatura.grafico`).
- `encolar.sh <carpeta>`: `cola-ge/<base>/` en `youtube-cola`; `youtube-GE.yml` sube, `telegram-GE.yml` y `buffer-GE.yml` publican.

## Pasos
1. Crea `lecciones/<base>/video.json` con simbolo y `"escenas": []`; súbelo a `claude/ge-educativo-<fecha>` (pide las velas, ~1 min); clona `voz-ge-educativo`.
2. `python3 niveles.py <clon>/<base>/velas.json` y mira los datos; escribe el guion: **~830 palabras ≈ 6 min** (calibrado: 836 palabras dieron 6:00 con Azure, ~139 palabras/min).
3. `AUD=<scratch> VELAS=<clon>/<base>/velas.json python3 make_leccion.py <carpeta> preview`: mira TODOS los PNG.
4. Sube `video.json` otra vez (genera la voz, 2-4 min); `git pull` del clon; render con `VOZ_DIR=<clon>/<base>`; `meta_leccion.py`.
5. `SCRATCH=<scratch> bash encolar.sh <carpeta>`; copia mp4, miniatura, meta, guion y posts a `/mnt/project-files/ge-educativo/<base>/`.

## Títulos para la búsqueda (desde el 6-dic-2026, plan de crecimiento aprobado por Daniel)
La serie es lo que mejor retiene del canal (44-58 % visto), pero casi nadie la encuentra. En YouTube se busca «<término> erklärt», «Chartanalyse»,
«Charttechnik für Anfänger» y «<empresa> Aktie». `info.titulo` (≤ 100 caracteres): **«<Término> einfach erklärt: <Empresa> Aktie im Chart | Charttechnik für Anfänger (Folge N)»**,
p. ej. «RSI einfach erklärt: Microsoft Aktie im Chart | Charttechnik für Anfänger (Folge 5)». `info.tags` incluye «<Término> erklärt», «<Término> Indikator»
(si lo es), «Chartanalyse», «Charttechnik für Anfänger», «technische Analyse lernen» y «<Empresa> Aktie». La primera frase de `info.resumen` dice qué
aprenderá el espectador con esas palabras.
