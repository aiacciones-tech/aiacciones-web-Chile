# Vídeos evergreen de búsqueda «دليل المستثمر في السوق السعودية» de Saudi Arabia AI Stocks: instrucciones (Daniel, 24-nov-2026)

Vídeos en árabe que responden a lo que la gente busca en YouTube sobre la bolsa saudí (cómo invertir, dividendos, Nomu, OPVs, TASI...),
para atraer tráfico de búsqueda durante meses. **Dos por semana: martes y viernes** (elección de Daniel). Plan de 12 temas en `plan-saudi.json`
(temas y palabras clave sacados de las sugerencias de búsqueda de YouTube con gl=SA). Tarea programada trig_01M5aTXESZzQDWNaguZV2kQ9,
martes y viernes 12:41 Riad; Daniel aprobó la guía 1 (publicada el 24-nov-2026: YouTube RFEq1z8Kv2A, Short iBQeYG2sBI0) y la publicación automática. Valen las reglas del canal: archivos entregados en
inglés y terminados en `-saudi`; contenido en árabe; cada post enlaza https://www.youtube.com/@SaudiArabiaAIStocks; LinkedIn lleva el Short
como vídeo nativo con 3-4 datos + conclusión y «فيديو من إعداد قناة Saudi Arabia AI Stocks»; Facebook con el enlace al canal; Instagram como Reel.

## Tandas continuas (Daniel, 1-ene-2027)
- La tanda 1 (guías 1-12) terminó el 1-ene-2027. Daniel pidió seguir «con otras tandas»: tandas continuas de 12 guías, martes y viernes.
- **Siempre acciones saudíes** (Tadawul/Nomu) en ejemplos, tablas y gráficos; nada de EE. UU. ni de otros mercados del Golfo.
- Cuando no quede ninguna guía `pendiente`, la misma tarea prepara la tanda siguiente: 12 temas nuevos sacados de las sugerencias de YouTube
  (`suggestqueries.google.com/complete/search?client=firefox&ds=yt&gl=SA&hl=ar`), sin repetir temas ya publicados ni los de la serie técnica
  «التحليل الفني ببساطة», con los mismos excluidos; los añade a `plan-saudi.json` (campo `tanda`) en el PR de esa guía y publica la primera.
- Avisa a Daniel en el hilo solo si algo falla o al terminar cada tanda (una línea con la lista de la siguiente).

## Reglas de contenido
- Educación, no recomendación: nada de «اشترِ», precios objetivo ni «أفضل سهم» como consejo. En listas (p. ej. dividendos) son datos con
  fuente y fecha, no una selección. `make_guia.py` rechaza algunas palabras.
- Cada dato (horarios, límites, normas, cifras de empresas) con fuente oficial (CMA, Saudi Exchange, la empresa) o dos fuentes que coincidan;
  si no se confirma, fuera. Las normas cambian: el aviso final dice que los datos son a la fecha del vídeo.
- Excluidos: zakat y «الأسهم النقية» (cuestiones religiosas) y tutoriales de apps de bancos o brókers concretos (se dice «شركة وساطة مرخصة»).
- Locución: cifras en palabras, nombres latinos en letras árabes («ساودي أرابيا إيه آي ستوكس», «تريدينغ فيو»).
- Título de YouTube = la pregunta que la gente escribe (campo `palabra_clave`) + promesa clara; sin año si el contenido no caduca.

## Piezas (saudi/evergreen/, reutiliza voz y render de saudi/educativo/)
- `guias/<base>/video.json`: base (`eg-NN-<tema>`), numero, tema, tema_corto, palabra_clave, simbolo opcional (p. ej. `TADAWUL:TASI` con
  velas_n 6000 = desde 2002), ultima_vela, escenas, short, info (con `titulo_b` para la prueba A/B), miniatura (con `gancho` para la miniatura B). Ejemplo completo: `guias/eg-01-how-to-invest/`.
  Escenas: `portada` (etiqueta, sub, indice ≤5), `puntos` (≤5 [título, texto], fuente), `tabla` (columnas, anchos, filas ≤7, resaltar, fuente),
  `historico` (línea semanal de muchos años con marcas {fecha, campo h|l|c, texto, dx, dy}), `grafico` (velas diarias), `fin` (claves ≤4, siguiente).
  Short: `titulo` (pregunta), `tarjeta` (titulo, lineas ≤5), `historico` (grafico: id de la escena larga), `fin`; < 59 s (~75-90 palabras).
- `.github/workflows/evergreen-saudi.yml`: al subir `video.json` a una rama `claude/**`, velas (si hay simbolo) y voz Azure frase a frase
  en `<base>/` de la rama `voz-saudi-evergreen`.
- `make_guia.py <carpeta> [preview]`, `make_short_guia.py <carpeta> [preview]` (con `AUD`, `VELAS`, `VOZ_DIR`), `meta_guia.py <carpeta>`.
- `encolar.sh <carpeta>`: `cola-sa/guide-<base>/` y `-short/` en `youtube-cola` (con `ab.json` + `miniatura-b.png` para la prueba A/B de
  `saudi/ab-saudi.md`); desde ahí todo se publica solo y el vídeo entra en la playlist «دليل المستثمر في السوق السعودية» (`saudi/playlists/`).

## Pasos de cada guía (martes y viernes)
1. Primera guía `pendiente` de `plan-saudi.json`. Verifica los datos en la web (fuentes oficiales) y escribe `guias/<base>/video.json`
   (~800-850 palabras ≈ 6:30-7:00 con Azure; el Short ~75).
2. Preview: `AUD=<scratch> VELAS=<velas.json> python3 saudi/evergreen/make_guia.py <carpeta> preview` (y el Short); mira TODOS los PNG.
3. Commit y push a `claude/saudi-evergreen-<fecha>` → `evergreen-saudi.yml` (2-4 min). `git clone -q --depth 1 -b voz-saudi-evergreen <repo> <scratch>/voz`.
4. Render con `VOZ_DIR=<scratch>/voz/<base>` y `VELAS=<scratch>/voz/<base>/velas.json`; `meta_guia.py`.
5. `SCRATCH=<scratch> bash saudi/evergreen/encolar.sh <carpeta>`; copia mp4, Short, miniatura, metadatos, guion y posts a
   `/mnt/project-files/saudi-evergreen/<base>/`.
6. Marca la guía `publicada` (IDs) en `plan-saudi.json`, añade la entrada a `saudi/crecimiento/mejoras-saudi.json`
   (`{"tipo": "evergreen", "video": "<id>", "desde": "<fecha>", "nota": "<palabra_clave>"}`, lo lee el informe semanal) y abre o actualiza el PR.

## Enlace de afiliado y TradingView (regla permanente de Daniel, 11-dic-2026)
- La descripción de **cada vídeo nuevo** (vídeo largo y Short) lleva la línea de la landing de herramientas con su aviso de afiliado: `AFILIADO` de `saudi/diario/comun.py` (enlace `HERRAMIENTAS` = `https://aiacciones.es/saudi/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`). El generador de metadatos la pone solo y un `assert` impide encolar sin ella. No quitarla ni cambiar la UTM. No se tocan los vídeos ya publicados.
- Menciona TradingView en el vídeo (voz, pantalla o texto) **solo si el dato salió de TradingView**, como fuente («المصدر: TradingView»), y **nunca en tono de recomendación** (nada de «أفضل منصة», «ننصحك», «اشترك في TradingView», descuentos ni llamadas a la acción hacia la herramienta). Las llamadas a la acción del vídeo siguen siendo solo comentar y suscribirse al canal.
- La landing está en `saudi/landing/` (lee su README antes de tocarla). Este pipeline no la modifica; tampoco las landings de otros canales ni `espana/`.
