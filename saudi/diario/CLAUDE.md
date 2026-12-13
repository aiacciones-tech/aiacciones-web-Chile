# Video diario de Arabia Saudita (@SaudiArabiaAIStocks): notas para la sesión diaria

**Voz Azure desde el 18-nov-2026 (pedido de Daniel).** Estas notas prevalecen sobre el texto de la tarea programada donde difieran
(si dice "voz Piper", ya no es la primera opción). Sigue `README.md` → "Pasos de cada día", pasos 4 a 6:

1. Con `video.json` y `short.json` del día listos, haz commit y push de los dos a tu rama `claude/...`. `voz-saudi.yml` genera la voz
   `ar-SA-HamedNeural` (unos 2 min) en `<fecha>/` de la rama `voz-saudi`. Mira el run en Actions ("Voz Azure del video diario (Arabia Saudita)").
2. `git clone -q --depth 1 -b voz-saudi https://github.com/aiacciones-tech/aiacciones-web-Chile.git <scratch>/voz`
   y renderiza con `VOZ_DIR=<scratch>/voz/<fecha>` en `make_video.py` y `make_short.py`. La línea `listo ... | voz:` dice si salió todo con Azure.
3. Si cambias una locución, vuelve a hacer push del json y espera el run nuevo (solo pide a Azure las escenas cambiadas).
4. Si el workflow falla o falta la clave, renderiza sin `VOZ_DIR` (Piper, como antes) y dilo en el resumen.
5. La voz de Azure (rate +8%) es más rápida que Piper: el guion del 17-nov (433 palabras) dura 252 s con Azure y 297 s con Piper.
   Para unos 5 minutos escribe unas 500-530 palabras de locución; respeta el máximo de 330 s.

La clave es el plan gratuito de Azure compartido con Nabd Wall Street (500.000 caracteres/mes; este canal gasta ~3.200 por sesión).
No regeneres la voz sin necesidad.

## Prueba A/B de miniatura y título (desde el 24-nov-2026, pedido de Daniel)
Cada video largo lleva una variante B que `scripts/ab-saudi.py` (workflow `ab-saudi.yml`) alterna por días con la A y luego deja la ganadora.
En `info.json` escribe también:
- `titulo_b` (≤100 caracteres): estilo «gancho», el titular del día primero y la fecha al final,
  p. ej. «تاسي يعكس اتجاهه بعد 10,000 وجرير -8% | الأسهم السعودية اليوم 23 نوفمبر 2026». Mismos datos que el título A, nada inventado.
- `miniatura.gancho` (≤26 caracteres si es posible): la frase grande de la miniatura B (la variación de TASI va debajo, enorme).
Si faltan, `gen_meta.py` los saca de `miniatura.sub`. `gen_meta.py` escribe `miniatura-b-<fecha>-SA.png` y `ab-<fecha>-SA.json`;
`encolar.sh` los copia a la cola (`miniatura-b.png`, `ab.json`). Mira también la miniatura B antes de encolar.

## Crecimiento: arranque y títulos de búsqueda (desde el 6-dic-2026, Daniel eligió el plan del 5-dic)
YouTube Analytics (1-nov a 4-dic) mostró que el vídeo largo pierde a la mitad del público en el primer 10 % y que la gente que llega
por búsqueda escribe «تحليل السوق السعودي اليوم», «تحليل الاسهم السعودية», «تحليل المؤشر العام للسوق السعودي», «تاسي», «الاسهم السعودية».
Por eso, cada día:
1. **Primera frase = la conclusión del día** (en `voz.s_title`, y lo mismo en la primera escena del Short): qué hizo TASI, la cifra y el porqué
   en una sola frase, sin saludo ni fecha delante. Después, en una frase, qué viene en el vídeo («وفي نهاية الفيديو: المستويات الفنية التي
   تحدد اتجاه الجلسة القادمة»). La fecha va después, no al principio.
   Antes: «السوق السعودية، جلسة الخميس الثالث من ديسمبر، آخر جلسات الأسبوع. ارتفع مؤشر تاسي…»
   Ahora: «تاسي يرتفع للجلسة الخامسة على التوالي ويختم الأسبوع بمكاسب ثلاثة في المئة، بقيادة أكوا والبنوك. وفي نهاية الفيديو، المستويات
   الفنية التي تحدد اتجاه الأسبوع القادم. جلسة الخميس، الثالث من ديسمبر…»
2. **Título A** (`info.titulo`, ≤100 caracteres) empieza por la búsqueda: `تحليل السوق السعودي اليوم <día> <mes> <año>: تاسي <±x.xx%> إلى <nivel> | <titular corto>`.
   El título B (estilo «gancho») sigue igual. **Título del Short**: `تحليل السوق السعودي اليوم <día> <mes>: <titular> #Shorts`.
3. **Etiquetas**: incluye siempre «تحليل السوق السعودي اليوم», «تحليل الاسهم السعودية», «تحليل المؤشر العام للسوق السعودي», «تاسي», «الاسهم السعودية».
Mismos datos de siempre: nada inventado, la cifra del título debe coincidir con la del vídeo.

## Enlace de afiliado y TradingView (regla permanente de Daniel, 11-dic-2026)
- La descripción de **cada vídeo nuevo** (vídeo largo y Short) lleva la línea de la landing de herramientas con su aviso de afiliado: `AFILIADO` de `saudi/diario/comun.py` (enlace `HERRAMIENTAS` = `https://aiacciones.es/saudi/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`). El generador de metadatos la pone solo y un `assert` impide encolar sin ella. No quitarla ni cambiar la UTM. No se tocan los vídeos ya publicados.
- Menciona TradingView en el vídeo (voz, pantalla o texto) **solo si el dato salió de TradingView**, como fuente («المصدر: TradingView»), y **nunca en tono de recomendación** (nada de «أفضل منصة», «ننصحك», «اشترك في TradingView», descuentos ni llamadas a la acción hacia la herramienta). Las llamadas a la acción del vídeo siguen siendo solo comentar y suscribirse al canal.
- La landing está en `saudi/landing/` (lee su README antes de tocarla). Este pipeline no la modifica; tampoco las landings de otros canales ni `espana/`.

## Foto de la empresa (regla permanente de Daniel, 13-dic-2026)
Cada vídeo de acciones lleva una foto libre de la empresa de la que habla, con crédito del autor (Wikimedia Commons CC0/PD/CC BY/CC BY-SA).
Biblioteca y pasos en `saudi/fotos/README.md`; si la empresa no tiene foto libre, la escena va sin foto. Busca la foto en Commons antes de
cada vídeo si la empresa aún no está en `saudi/fotos/fotos.json` (ni en `_sin_foto`).
En el Short del diario, una escena `cifra` que trate de UNA empresa lleva `"foto": "<ticker>"` (sin `barras`): la foto sale donde irían las barras y `gen_meta.py` pone el crédito. El vídeo largo habla del mercado entero y no lleva fotos de empresas.
