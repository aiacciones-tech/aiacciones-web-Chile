# AI Azioni Italia (@aiazioniitalia): instrucciones vigentes

Canal de YouTube de bolsa italiana (Borsa Italiana / FTSE MIB), réplica de AI Acciones México (`mexico/`). Con Daniel, en español;
el contenido del canal (vídeos, títulos, descripciones, redes), en italiano natural de Italia.
Este canal solo toca `italia/`, sus workflows `*-italia.yml` y sus secretos `*_IT_*`. Fusionar en `main` necesita el visto bueno
explícito de Daniel en el hilo.

Estado (22-dic-2026): fase 0, montaje. Presentador decidido por Daniel (22-dic-2026): **Luca**, voz `it-IT-DiegoNeural` +5 % (no Giulia/Isabella).
Canal creado como AI Azioni Italia (@aiazioniitalia). Daniel (22-dic-2026): **publicar sin pedirle permiso**; fusionar en main sigue
necesitando su OK (dijo «Todavía no»). Mientras tanto se publica con workflows que se lanzan por push a ramas (no necesitan main).
Formatos en marcha: Short diario L-V 18:30-19:30 Milán (`italia/diario/README.md`) y «Dividendi della settimana» los domingos
12:00-14:00 Roma (`italia/dividendi/README.md`). Secretos verificados: YT_IT_* (subida y estadísticas), BUFFER_IT_TOKEN (solo Facebook
conectado). Falta TELEGRAM_IT_BOT_TOKEN e Instagram/Threads/LinkedIn en Buffer (se saltan solos hasta que existan).

## Piezas

| Pieza | Qué hace |
|---|---|
| `marca/make_marca.py` | Logo (fondo transparente), foto de perfil, banner de YouTube y bienvenida. Paleta: verde #009246, bianco, rosso #CE2B37, azzurro #2E86DE (acento; México usa oro), fondo #0B101A. |
| `shorts/<id>/short.json` | Guion del Short, mismo formato que México (`gancho`, `cifra`, `kpis`, `fin`, `youtube`, `redes`, `verificacion`). |
| `shorts/voz_it.py` | Voz con edge-tts (`voz` y `rate` del JSON). |
| `shorts/make_short_it.py` | Render 9:16 (copia del de México con gancho y foto). Cifras en formato italiano: `1.896`, `39,7%`. `preview` saca PNG en `aud/`. Falla si pasa de 59 s. |
| `youtube/subir_short.py` | Subida con `YT_IT_*`, `containsSyntheticMedia`, idioma `it`; se niega si el token no es de un canal con «Itali» en el nombre. `verificar` solo comprueba el token. |
| `buffer/buffer_it.py`, `buffer/textos_short.py` | Facebook (reel), Instagram (reel), Threads y LinkedIn vía Buffer (`BUFFER_IT_TOKEN`, `BUFFER_IT_TOKEN2`, variables `BUFFER_CANAL_*_IT`). |
| `telegram/telegram_it.py` | Canal de Telegram (`TELEGRAM_IT_BOT_TOKEN`, variable opcional `TELEGRAM_CHANNEL_IT`, por defecto @aiazioniitalia). |
| `fotos/fotos_it.py`, `fotos/fotos.json`, `fotos/img/` | Biblioteca de fotos libres de Wikimedia Commons por ticker (RACE, ISP…), con autor, licencia y página. |
| `pedir.sh` + `voz/voz_pedido.py` | Desde el contenedor (que no llega ni a edge-tts ni a Wikimedia): pide voces o fotos a GitHub Actions y espera el resultado. |

Secretos nuevos de Italia: el repo llegó al límite de 100 secretos (22-dic-2026), así que van al **entorno `italia`**
(Settings → Environments → italia); los workflows `publicar-`, `short-`, `verifica-` y `prueba-telegram-italia.yml` lo declaran (`environment: italia`).

Workflows: `short-italia.yml` (voz → render → subida → Buffer → Telegram; `workflow_dispatch` con `id`, `subir`, `redes`),
`buffer-italia.yml` (verificar/publicar una carpeta de `italia/buffer/`), `verifica-italia.yml` (comprueba YouTube, Buffer y Telegram
sin publicar), y dos que se lanzan por push y por eso funcionan sin estar en `main`: `voz-italia.yml` (ramas `voz-it-pedido-*`) y
`fotos-italia.yml` (ramas `fotos-it-pedido-*`, usa `fotos-cl/commons.py` en solo lectura). Los de `workflow_dispatch` solo se pueden
lanzar cuando existen en `main`.

## Voz

edge-tts solo tiene hoy dos voces italianas: `it-IT-DiegoNeural` (masculina) e `it-IT-IsabellaNeural` (femenina). Giuseppe y Elsa
devuelven el mismo audio que Diego e Isabella (comprobado el 21-dic-2026). Para ver la lista: `{"listar": "it-"}` en un pedido de voz.
Mientras Daniel no confirme cómo lee Diego las cifras con punto y coma, la `voz` lleva los números en letras
(«milleottocentonovantasei milioni», «trentanove virgola sette per cento»); en pantalla, formato italiano.

## Flujo de un Short

**Arranque directo (Daniel, 27-dic-2026; vale para todos los Shorts nuevos, también los del curso).** Con los datos hasta el 23-dic
la gente veía 16 s de media (un tercio del Short) y casi todo llega del feed de Shorts. Por eso:
- Primer fotograma = cifra real y titular ya visibles (el render ya no cuenta desde menos ni funde; solo se mueve el zoom de la foto).
- Voz del gancho 5-7 s (12-18 palabras): la cifra como primeras palabras + el contraste o la consecuencia en la misma frase, sacado de
  las cifras verificadas, p. ej. «Sei miliardi di utile in nove mesi per Enel, ma in Italia i margini scendono.» Nada de preguntas
  genéricas («Da dove arriva?») ni presentación de Luca al inicio. En pantalla, `pregunta` = ese contraste en ≤ 6 palabras.
- 3 cifras (no 4), voz de cada escena ≤ 6 s (12-15 palabras), sin repetir el gancho. Total 35-45 s.
- Cierre (voz ≤ 10 s, es la frase fija): «Sono Luca, presentatore con IA di AI Azioni Italia. Sono dati, non una raccomandazione. Iscriviti per la
  prossima azione.» La IA queda dicha en voz (cierre), en el rótulo de pantalla desde el segundo 0, en la descripción y con la marca de
  contenido sintético. «Non ha posizioni nelle società analizzate» queda en pantalla y en la descripción.
- Sin clickbait: el contraste tiene que ser verdad con las cifras de dos fuentes; nunca «da comprare», «occasione», «sottovalutata».


1. Guion en `italia/shorts/<id>/short.json` (plantilla de formato: `enel-9m26`). Gancho, cifras y cierre según «Arranque directo», abajo.
2. Cada cifra en dos fuentes (Teleborsa, Il Sole 24 Ore, Milano Finanza, Forbes Italia, Reuters, comunicados); lo de una sola fuente va
   a `verificacion.fuera`. Nada calculado presentado como dato.
3. Foto: `bash italia/pedir.sh fotos-buscar <id> <pedido> <dir>`, mirar las miniaturas, `fotos-bajar`, copiar a `fotos/img/<ticker>.jpg`
   y añadir la entrada a `fotos.json`. Sin foto libre clara, sin `"foto"`. Nunca logos.
4. `python3 italia/shorts/make_short_it.py italia/shorts/<id>/short.json preview` y revisar los PNG.
5. Para oírlo entero antes de publicar: `bash italia/pedir.sh voz <id> italia/shorts/<id>/short.json italia/shorts/<id>/voz` y render sin
   `preview` (el mp4 queda local; `voz/`, `aud/` y `*.mp4` están en `.gitignore`).
6. Publicar: `git push origin HEAD:refs/heads/publicar-it-<id>` (workflow `publicar-italia.yml`). Cuando esté en `main`, también vale
   `short-italia.yml` por `workflow_dispatch`. Pruebas: `prueba-it-<id>` (solo YouTube), `buffer-it-<carpeta>` (Buffer), `verifica-it-*` (cuentas).

Descripción de YouTube: cifras, fuentes, crédito de la foto, el bloque de herramientas (la landing https://aiacciones.es/italia está
publicada desde el 26-dic-2026; texto exacto, con `&` normales, justo antes de la frase de Luca):

```
Strumenti e pubblicità: https://aiacciones.es/italia/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas
Pubblicità: la pagina contiene link di affiliazione. Se sottoscrivi un piano a pagamento o apri un conto, possiamo ricevere una commissione. Sono dati, non una raccomandazione.
```

Bloque vigente desde el 30-dic-2026 (la landing lleva también un anuncio de AvaTrade). En el vídeo, TradingView se menciona solo si el dato
salió de ahí, y nunca como recomendación. AvaTrade no se menciona nunca en los vídeos de análisis ni en sus descripciones (Daniel). Después, la frase de Luca (IA, voz sintética), «Contenuto a scopo informativo ed educativo. Non costituisce
consulenza finanziaria né sollecitazione all'investimento» y «Sono dati, non una raccomandazione». Nunca «da comprare», «occasione»,
«sottovalutata», precios objetivo propios ni recomendaciones (CONSOB / MiFID II / MAR).

## Curso (lecciones con vídeo largo y Short)

Desde la lección 3, el Short sigue «Arranque directo» (arriba): gancho de 5-7 s con la cifra del ejemplo antes que el concepto, 3 escenas de cifras,
35-45 s en total. En el cierre, la invitación al vídeo completo sustituye a «Iscriviti…» y se mantienen «Sono Luca, presentatore con IA di AI Azioni
Italia» y «Sono dati, non una raccomandazione». `corso-02-ricavi-utile/short.json` vale solo como plantilla de formato (su gancho es del estilo antiguo).

Cada lección tiene un vídeo largo (`videos/<id>/video.json`, render `videos/make_video_it.py`, 5-8 min) y un Short (`shorts/<id>/short.json`)
que es su gancho: el cierre invita a ver el largo y la descripción lleva `{largo}`, que el workflow cambia por su enlace. Todos los ejemplos, con
empresas de Piazza Affari. En la voz, «P/E» se escribe «P E» («P/E» y «pi e» suenan a «piedi»). El render deja `capitulos.txt` para la descripción.
Publicar sin estar en `main`: push a `corso-it-<id>` (`corso-italia.yml`): largo, Short y lista de reproducción; no repite títulos ya subidos.
Si falla la lista o la miniatura: push a `corso-repaso-it-<id>` (no sube vídeos). Las miniaturas propias necesitan el canal verificado.
Facebook y LinkedIn (Daniel, 22-dic-2026: también el curso; LinkedIn usa el texto de `redes.facebook` si no hay `redes.linkedin`): con el largo ya publicado, cambiar `{largo}` por su enlace en `short.json`, incluido
`redes.facebook`, y push a `publicar-it-<id>`: no vuelve a subir el Short a YouTube y publica el Reel.
Telegram (Daniel, 22-dic-2026): desde la lección 2 sale con ese mismo push a `publicar-it-<id>`, que declara `environment: italia` (ahí está el secreto).
Cada lección lleva `redes.telegram` propio, con `{largo}` (se cambia a mano igual que en `redes.facebook`) y `{youtube}` (Short, lo pone el script): sin él
usaría el texto de Instagram («link in bio»). `corso-` y `corso-repaso-italia.yml` solo tocan YouTube y no necesitan el entorno. La lección 1 no se manda.
Herramientas de afiliado en el curso (Daniel, 22-dic-2026): desde la lección 3, la descripción de cada vídeo nuevo, largo y Short, lleva este bloque
antes de la frase de Luca (la página abre desde el 26-dic-2026; comprobarlo antes de cada lección y, si no abre, publicar sin el bloque):

    Strumenti e pubblicità: https://aiacciones.es/italia/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas
    Pubblicità: la pagina contiene link di affiliazione. Se sottoscrivi un piano a pagamento o apri un conto, possiamo ricevere una commissione. Sono dati, non una raccomandazione.

La herramienta (TradingView) se menciona en el vídeo solo si el dato salió de ahí, y nunca como recomendación.
AvaTrade (anuncio en esa página desde el 30-dic-2026) no se menciona nunca en los vídeos ni en sus descripciones (Daniel, 29-dic-2026).
