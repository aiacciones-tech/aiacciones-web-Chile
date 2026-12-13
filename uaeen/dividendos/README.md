# UAE Dividends This Week (Short semanal, @UAEDividends)

Pedido por Daniel el 13-dic-2026 (misma plantilla que el Short de dividendos de Chile, `../../dividendos-cl/`). Short vertical 9:16 de
45-60 s, en inglés, presentado por **Oliver** (IA) con voz Piper `en_GB-northern_english_male-medium` a +5% (`length_scale` 0.95; cuando haya
`AZURE_SPEECH_KEY_UAEEN`, `en-GB-RyanNeural`). Sale los **domingos entre las 12:00 y las 14:00 de EAU (UTC+4), automático y sin revisión**
(elección de Daniel), con los pagos de lunes a viernes de la semana que empieza. **Si de lunes a viernes no paga ninguna empresa, no se publica.**

## Contenido
- Solo empresas emiratíes de DFM y ADX: fuera fondos/ETF (SUKUK, USTBILL, CHADX…), Nasdaq Dubai y extranjeras con doble cotización
  (Agility, GFH, Sudatel, Saudia, bancos de Kuwait/Qatar/Bahréin, Air Arabia sí es local…). Ante la duda, mira el país de la sede. Primero las del índice principal:
  FTSE ADX General (FADGI) y DFM General (DFMGI). Menos empresas está bien.
- Escenas (`short.json`, ver `semanas/plantilla/`):
  1. `gancho`: abre con la frase obligatoria de los Shorts, "I'm Oliver, AI presenter of UAE Stocks and Dividends." y sigue
     "This week [la más importante] pays its dividend… and [N] more companies on the Dubai and Abu Dhabi exchanges." (`top`, `n_mas`).
  2. `pago`, una por empresa que paga de lunes a viernes (en orden de pago): importe por acción en AED (una o dos tarjetas: p. ej.
     interim + special), tipo (final, interim, quarterly, special), nota breve, **last day to buy** (= *last entitlement date*, el último día para
     comprar y cobrar) y fecha de pago, fuentes.
  3. `lista` «Newly announced»: pagos ya anunciados para las semanas siguientes (máx. 4).
  4. `lista` «Paid last week»: lo que pagó la semana anterior (máx. 4).
  5. `fin`: "Follow the channel for UAE dividends every Sunday."
- El rótulo fijo "Oliver · AI virtual presenter · synthetic voice" va en todas las escenas (lo pone el script).
- Sin rentabilidad por dividendo ni frases tipo "still time to buy": son datos, no recomendaciones.
- Importes: en AED con hasta 4 decimales; en la voz, en fils ("twelve fils per share"). DFM anuncia en % del nominal y escribe «fils» cuando
  son dírhams (`0.12 fils per share` = AED 0.12 = 12 fils). La tabla de ADX redondea a 2 decimales (0.045 sale 0.05): el importe exacto, del
  anuncio de la empresa o de la prensa.

## Fuentes y verificación (regla de Daniel: dos fuentes o fuera)
- Fuente 1, la bolsa: `semana/semana-<lunes>.json` de la rama `datos-uaeen`, que deja el workflow `dividendos-semana-UAEEN.yml`
  (domingos 08:30 EAU) leyendo el calendario de acciones corporativas de DFM (api2.dfm.ae) y la tabla de dividendos de ADX.
  Campos: `esta_semana`, `anunciados`, `semana_pasada`, `errores`.
- Fuente 2, con WebSearch/WebFetch: la prensa financiera (Zawya, Gulf News, The National, Khaleej Times, WAM, Argaam, Al Bayan,
  Emarat Al Youm), la SCA, o el propio anuncio de la empresa en la bolsa (para DFM, el `adjunto`/`enlace` del JSON es la resolución publicada).
  Stock Analysis / Stock Events valen solo para cuadrar el importe exacto, no como segunda fuente.
- Importe **y** fechas deben coincidir en las dos. Si no coinciden o solo hay una, la empresa se saca. Nunca se inventa.
- Si `errores` no está vacío para una bolsa, sus empresas solo entran si dos fuentes de prensa coinciden.

## Foto de la empresa (regla de Daniel del 13-dic-2026, para todos los vídeos del canal)
Clave `"foto"` (ticker de `../fotos/fotos.json`) en el gancho, en cada `pago` y en cada fila de las listas. Solo Wikimedia Commons con
licencia libre (CC0, dominio público, CC BY, CC BY-SA) y crédito en pantalla y en la descripción. Sin foto libre, la escena va sin foto.
Añadir una empresa: `../fotos/README.md`.

## Pasos (cada domingo, en la sesión programada)
0. `git clone --depth 1 -b datos-uaeen …` y lee `semana/semana-<lunes>.json`. Si no está o es viejo (el workflow corre a las 04:30 UTC),
   lánzalo: `gh api -X POST repos/aiacciones-tech/aiacciones-web-chile/actions/workflows/dividendos-semana-UAEEN.yml/dispatches -f ref=main`
   y espera ~3 min. Si `esta_semana` está vacío y la prensa tampoco trae pagos de lunes a viernes: **no se publica**; termina avisando a Daniel en una línea.
1. Verifica cada empresa (sección anterior). Si tras verificar no queda ninguna de lunes a viernes, no se publica.
2. Fotos: para cada ticker sin entrada en `../fotos/fotos.json`, búscala (`../fotos/README.md`). Si no hay una clara y libre, sin foto.
3. Copia `semanas/plantilla/` a `semanas/<lunes>/` y rellena `short.json`, `meta-short.json` (título ≤100, `privacy` public, descripción con
   las fuentes, los créditos de las fotos, el enlace de herramientas con su aviso de afiliado y "Information only, not investment advice.")
   y, si quieres, `post-telegram.txt`.
4. `AUD=<scratch> python3 uaeen/dividendos/make_dividendos-UAEEN.py <dir>/short.json preview` y mira los PNG (textos que no se salgan).
5. `pip install piper-tts imageio-ffmpeg matplotlib` y `VOICE=<onnx> AUD=<scratch> python3 uaeen/dividendos/make_dividendos-UAEEN.py <dir>/short.json`
   (falla si pasa de 60 s: acorta las frases; por debajo de 45 s alarga el cierre). La voz: `uaeen-pipeline/voice/` de los archivos del
   proyecto o, si no está, `vits-piper-en_GB-northern_english_male-medium` de las releases de k2-fsa/sherpa-onnx (HuggingFace da 403).
6. Copia el mp4 a `/mnt/project-files/videos-uaeen/dividendos-semana/<lunes>/` si existe la carpeta del proyecto.
7. Publicación: `DESDE=1202 HASTA=1400 bash uaeen/dividendos/encolar-UAEEN.sh uaeen/dividendos/semanas/<lunes>` (espera a las 12:02 de EAU;
   desde las 14:00 no publica y hay que avisar a Daniel). Después, PR con `semanas/<lunes>/` (sin el mp4) y las fotos nuevas.
