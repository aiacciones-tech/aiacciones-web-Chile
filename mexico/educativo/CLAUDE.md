# Serie semanal «Bolsa explicada fácil» de AI Acciones México: instrucciones (Daniel, 12-dic-2026)

Un concepto por capítulo, **alternando análisis técnico (impares) y fundamental (pares)**, siempre con **Grupo México** (BMV:GMEXICO/B en
TradingView; sin la barra no existe), la mayor empresa de la BMV por capitalización (≈1.56 billones de pesos al 11-dic-2026). ~6 min, español
neutro mexicano, voz de Mateo (es-MX-JorgeNeural +8 %, presentador con IA; intro «Hola, soy Mateo, presentador con IA de AI Acciones México.»,
Short «Soy Mateo, presentador con IA de AI Acciones México»), marca B Tricolor, fotos con licencia libre. **Domingo 10:00 de CDMX**, del 13-dic-2026
al 14-feb-2027 (plan en `plan-mexico.json`, aprobado por Daniel el 12-dic-2026). Port de `espana/educativo/` (técnico) con escenas cifras/tabla/barras
para el fundamental (ver también `fundamental-cl/` como referencia de guion fundamental). Trabajo en la rama `claude/mexico-educativo` (no hace falta main:
los workflows se lanzan con push a `claude/**`).

## Reglas
- Educativo, nunca recomendación: `make_leccion.py` rechaza comprar/vender/recomendar/precio objetivo/barata/cara/subirá/bajará/oportunidad.
  Situación actual como condiciones. Aviso de riesgo en voz (final), en pantalla (fin) y en la descripción (lo pone `meta_leccion.py`).
- Toda cifra dicha sale de `velas.json`/`capitalizacion.json` (TradingView), del reporte oficial de Grupo México o de Stock Analysis (múltiplos), y coincide con la pantalla.
- Afiliados (Daniel): en voz SOLO TradingView («los datos de estos gráficos salen de TradingView», no «lo hice en TradingView»: no es exacto) y
  Stock Analysis («los múltiplos vienen de Stock Analysis»), breve, solo si el dato salió de ahí. Enlace https://aiacciones.es/mexico/ con «enlace de
  afiliado» en descripción y comentario (`comentario-fijado-<base>.txt`; la API publica el comentario pero NO lo fija: Daniel lo fija a mano).
- Cifras en formato mexicano (1,234.56); `voz_leccion.hablar()` las pasa a palabras («punto» decimal). Femenino en letras («doscientas sesiones»).
- Fotos: solo Wikimedia Commons con CC0/dominio público/CC BY/CC BY-SA (`fotos_commons.py` en el workflow con "fotos_buscar" en video.json),
  copiadas a `fotos/` con `fotos.json`; crédito en pantalla y en la descripción (automático). Escena `foto` (pantalla completa con datos) y
  clave `foto` en portada, fin y título del Short.
- LinkedIn: Short nativo con 3-4 datos + conclusión, «Vídeo elaborado por AI Acciones México» y enlace al canal al final (`post-linkedin-<base>.txt`).
  A 12-dic-2026 LinkedIn NO estaba conectado; desde el 14-dic-2026 sí (otra cuenta de Buffer, secreto BUFFER_MX_TOKEN2): el paso de redes publica el Short también en LinkedIn.

## Pasos (sábado: preparar; domingo: redes)
1. Capítulo = el de `plan-mexico.json` con fecha de mañana. Si `redes-mexico:mexico/educativo/<base>/ids.json` ya existe, ya está subido: nada que hacer.
2. `lecciones/<base>/video.json` (copia la estructura de `at-01-gmexico`; `ultima_vela` = viernes; `publicar_utc` = domingo 16:00Z), push → workflow
   `educativo-mexico.yml` deja velas, capitalización y voz en la rama `voz-mexico-educativo/<base>/`. Mira datos con `niveles.py` y escribe el guion
   (~1,000 palabras ≈ 6 min; Short ~110 palabras < 59 s). Push otra vez para la voz.
3. Render: `FOTOS_DIR=mexico/educativo/fotos AUD=<tmp> VELAS=<voz>/<base>/velas.json VOZ_DIR=<voz>/<base> python3 make_leccion.py <carpeta> [preview]`,
   igual `make_short_leccion.py`; mira TODOS los PNG del preview. `meta_leccion.py <carpeta>`.
4. Commit de mp4, miniatura, meta y posts + `publicar.txt` = `youtube` → `publicar-educativo-mexico.yml` sube vídeo y Short programados y los añade a
   la lista «Bolsa explicada fácil» (PLDcNIivt5_mQ). `reemplazar` borra la versión programada (si sigue privada) y sube la nueva; `lista` repara la lista.
5. Domingo 10:06: `publicar.txt` = `redes` → comentario, Facebook (enlace), Threads, Telegram y Reel del Short en Facebook e Instagram. Registros en `redes-mexico`.
   Marca el capítulo como publicado en `plan-mexico.json`. Si es el 10, avisa a Daniel: «Publicado el último capítulo de la serie» con los enlaces.

## Cambio del 22-dic-2026 (decisión de Daniel)
Desde el 3-ene-2027 «Bolsa explicada fácil» pasa a ser un curso de 20 lecciones que produce otro hilo. Aquí solo queda el **capítulo 3
(27-dic-2026), solo sobre tendencia y directrices** (el volumen va en otra lección del curso; cuenta como lección 12). En su cierre no se anuncia
el capítulo 4. Los capítulos 4-10 de `plan-mexico.json` están en estado `sustituido`: **no se preparan ni se publican**. Tras las redes del
27-dic se borran las tareas programadas del sábado y del domingo de esta serie.

## Gráficos: capturas de TradingView (Daniel, 22-dic-2026)
Ya no se descargan velas ni capitalización de TradingView con programas (sus condiciones lo prohíben; `datos_leccion.py` ya no se ejecuta).
Los gráficos son **capturas** con el logo de TradingView visible:
- `capturas/<base>.json` (lista de capturas: `"pagina": "chart"`, `simbolo`, `intervalo` D/W/M, `rango_boton` 1Y/5Y/All…) → push a claude/** →
  `capturas-tv-mexico.yml` (tarda ~10 min, casi todo instalar Chromium) deja los PNG en `capturas/<base>/` de la rama voz-mexico-educativo.
  El widget embebido de TradingView NO muestra acciones de la BMV («símbolo no disponible»): usar `"pagina": "chart"`.
- Escena `captura` (vídeo y Short): `captura` (archivo), `recorte` [x0,y0,x1,y1] en píxeles (que siga viéndose el logo de TradingView, abajo
  a la izquierda), `trazos` [{x1,y1,x2,y2,color}] y `rotulos` [{x,y,texto,color}] en píxeles de la imagen recortada. Render con `CAPTURAS_DIR=<dir>`.
  Miniatura: `"captura"` en `miniatura` (en vez de `foto`). Las cifras dichas tienen que leerse en la captura (eje de precios); sin cálculos de indicadores.
