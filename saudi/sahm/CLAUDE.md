# Shorts «سهم X» de Saudi Arabia AI Stocks: instrucciones (plan de crecimiento elegido por Daniel el 5-dic-2026)

Por qué: YouTube Analytics (1-nov a 4-dic-2026) mostró que la búsqueda es lo único que trae público saudí, y lo que la gente escribe son
nombres de acciones («سهم جرير», «سابك», «سهم الانماء», «سهم ارامكو», «تحليل سهم الراجحي», «سهم معادن»). Los Shorts virales del feed
venían de Irak y Siria y no dejaban suscriptores. Así que cada Short analiza **una** de las 25 empresas y su título empieza por «سهم X».

Short vertical de 40-59 s, voz Azure ar-SA-HamedNeural (+8 %), ~95-110 palabras. Valen las reglas del canal: archivos en inglés terminados
en `-saudi`; contenido en árabe; cada post enlaza https://www.youtube.com/@SaudiArabiaAIStocks; LinkedIn lleva el Short como vídeo nativo con
3-4 datos + «الخلاصة» + «فيديو من إعداد قناة Saudi Arabia AI Stocks» + enlace del canal al final; Instagram como Reel; Facebook y Telegram también.

## Contenido (cuatro escenas)
1. `gancho`: «سهم X: <pregunta>», precio de cierre y variación en semana, mes y año (de `ficha.json`).
2. `grafico`: velas de ~6 meses (125), medias de 50 y 200 sesiones, un soporte y una resistencia. `datos_sahm.py` sugiere niveles (pivotes);
   **mira el gráfico** y elige los que se ven de verdad. Dilo como lectura del gráfico, nunca como predicción.
3. `cifras`: hasta 4 cajas. Al menos un dato fundamental **verificado**: último resultado trimestral (carpeta del proyecto
   `saudi-pipeline/companies/<id>/3T26/` o, desde enero, FY26), o en Argaam (`argaam.com/en/company/...` con curl). Más PER (TradingView),
   rentabilidad por dividendo si la hay, rango de 52 semanas. Fuente en `fuente`.
4. `fin`: `resumen` en 2 líneas cortas (las cifras al principio de línea se ven mal en árabe) + voz «الخلاصة… تابع القناة… محتوى تعليمي وليس توصية استثمارية».
Locución con cifras en palabras («ستة عشر ريالا وهللة واحدة»). Prohibido: «اشتر», precio objetivo, «فرصة», recomendar. `make_sahm.py` rechaza palabras.
Título: `سهم <X>: تحليل فني وأساسي | <dato clave> #Shorts` (≤100; `meta_sahm.py` exige que empiece por la búsqueda). Tags: «سهم X», «تحليل سهم X».

## Pasos de cada Short
1. Siguiente acción de `plan-saudi.json`: la primera, en su orden, sin carpeta `cola-sa/stock-<id>-*-short/` en la rama `youtube-cola` en esta vuelta
   (la cola manda: `hechos` puede ir por detrás de main si el PR de registro no está fusionado).
   Vueltas: la 1.ª fue del 6 al 22-dic-2026 (25/25); la 2.ª empezó el 22-dic-2026 con Jarir, así que en ella cuenta solo una carpeta con fecha ≥ 2026-12-22. `python3 saudi/sahm/datos_sahm.py <ticker> <scratch>/<id>` → velas + ficha.
2. Escribe `acciones/<id>-<fecha de publicación>/short.json` (ejemplo: `acciones/jarir-2026-12-06/`). `ultima_vela` = último cierre.
3. Preview: `AUD=<scratch> VELAS=<scratch>/<id>/velas.json python3 saudi/sahm/make_sahm.py <carpeta> preview` y mira los 4 PNG.
4. Commit y push del short.json a una rama `claude/**` → `sahm-saudi.yml` hace la voz (~1 min) en la rama `voz-saudi-sahm`.
   `git clone -q --depth 1 -b voz-saudi-sahm <repo> <scratch>/voz`.
5. Render con `VOZ_DIR=<scratch>/voz/<carpeta>` y `VELAS=...`; `meta_sahm.py <carpeta>` (con `VELAS`).
6. `SCRATCH=<scratch> bash saudi/sahm/encolar.sh <carpeta>` → `cola-sa/stock-<id>-<fecha>-short/`; entra solo en la playlist de la empresa.
   Copia mp4, portada, metadatos y posts a `/mnt/project-files/saudi-sahm/<base>/`. Apunta fecha e ID en `hechos` de `plan-saudi.json`.
**Ejecución de la mañana (sesión abierta):** el escáner da el precio en vivo; usa el cierre de la última vela completa y calcula
semana, mes y año desde las velas (no `Perf.*` del escáner). No subas `velas.json` al repo (se regenera). La cuota de Azure es compartida con Nabd: ~700 caracteres por Short.
**Antes de cada Short, trae `origin/main` a la rama de trabajo** (`git fetch origin main && git merge origin/main`): las reglas y el código
nuevos de otros hilos (afiliado, fotos…) llegan por main, y renderizar desde una rama vieja los deja fuera (pasó del 13 al 22-dic-2026).

## Enlace de afiliado y TradingView (regla permanente de Daniel, 11-dic-2026)
- La descripción de **cada vídeo nuevo** (vídeo largo y Short) lleva la línea de la landing de herramientas con su aviso de afiliado: `AFILIADO` de `saudi/diario/comun.py` (enlace `HERRAMIENTAS` = `https://aiacciones.es/saudi/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`). El generador de metadatos la pone solo y un `assert` impide encolar sin ella. No quitarla ni cambiar la UTM. No se tocan los vídeos ya publicados.
- Menciona TradingView en el vídeo (voz, pantalla o texto) **solo si el dato salió de TradingView**, como fuente («المصدر: TradingView»), y **nunca en tono de recomendación** (nada de «أفضل منصة», «ننصحك», «اشترك في TradingView», descuentos ni llamadas a la acción hacia la herramienta). Las llamadas a la acción del vídeo siguen siendo solo comentar y suscribirse al canal.
- La landing está en `saudi/landing/` (lee su README antes de tocarla). Este pipeline no la modifica; tampoco las landings de otros canales ni `espana/`.


## Foto de la empresa (regla permanente de Daniel, 13-dic-2026)
Cada vídeo de acciones lleva una foto libre de la empresa de la que habla, con crédito del autor (Wikimedia Commons CC0/PD/CC BY/CC BY-SA).
Biblioteca y pasos en `saudi/fotos/README.md`; si la empresa no tiene foto libre, la escena va sin foto. Busca la foto en Commons antes de
cada vídeo si la empresa aún no está en `saudi/fotos/fotos.json` (ni en `_sin_foto`).
En este Short la foto sale sola en la escena `cifras` (por el ticker de `simbolo`) y `meta_sahm.py` pone el crédito en la descripción.
