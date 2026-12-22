# Serie semanal «التحليل الأساسي ببساطة» (análisis fundamental, fácil) de AI Stocks UAE: instrucciones (Daniel, 18-nov-2026)

Vídeos educativos en árabe, **un concepto de análisis fundamental por vídeo**, explicado sobre las **cifras reales** de una empresa de ADX o DFM.
Unos 6 minutos, con subtítulos (quemados y `.srt`), miniatura y Short. Misma voz y marca que el canal (Piper `ar_JO-kareem-medium`, colores y logo
de `eau/diario/comun.py`). **Un capítulo cada sábado hacia las 18:00 de EAU** (no choca con el diario, lun-vie 16:17, ni con los resultados, días laborables).
Daniel autorizó (18-nov-2026) que, tras el capítulo 1, los siguientes se publiquen solos. Instrucciones en español; lo que ve y oye el público, en árabe.

Plan de 10 temas en `plan.json` (empresa sugerida, se puede cambiar si otra enseña mejor el concepto o tiene resultados más recientes):
1 ingresos y beneficio neto (Emaar) · 2 márgenes (ADNOC Distribution) · 3 PER (e&) · 4 deuda (Aldar) · 5 flujo de caja libre (ADNOC Gas) ·
6 dividendos (DEWA) · 7 ROE (FAB) · 8 balance (Air Arabia) · 9 valoración P/VC y EV/EBITDA (ADNOC Drilling) · 10 todo junto (Emaar frente a Aldar).

## Reglas de contenido
- Educación, nunca recomendación: nada de comprar/vender, precio objetivo, «barata/cara» ni «oportunidad». La empresa es «مجرد مثال للشرح».
  `make_capitulo.py` para si la locución lleva palabras de recomendación.
- **Toda cifra sale de un informe oficial** (cuentas auditadas, resultados trimestrales, nota de prensa de la empresa) **o de TradingView** (`datos.json`),
  y la de pantalla coincide con la de la voz. Lo de la prensa, atribuido («حسب غلف نيوز»). Cálculos propios «محسوب»; porcentajes calculados con las cifras
  completas, no con las redondeadas (en `cuenta`, `v` lleva las cifras exactas en miles de millones y se muestran con 1 decimal).
- TradingView normaliza las cuentas: sus «ingresos» pueden no coincidir con los de la empresa (Emaar 2025: 50,8 frente a 49,6 mil millones de AED).
  En pantalla manda el informe oficial; TradingView sirve para series de varios años, ratios y comprobar. Ojo: en el escáner los campos sin `_h`
  vienen en USD (`fundamental_currency_code`), los históricos `_fy_h` / `_fq_h` en AED.
- Bidi: en texto árabe, porcentajes con «بالمئة» (no «(+40%)»); las líneas de `fuente` empiezan por una palabra árabe; sin comillas «» en pantalla.
- El cierre pide suscribirse con un motivo concreto (`SUB_*`, automático; ver «Crecimiento del canal»).

## Piezas
- `capitulos/<base>/video.json`: base, capitulo_n, simbolo, simbolos_extra, documentos [{id, url}], ticker, nombre, tema, publicar (fecha), fuente_general,
  escenas, info (titulo, titulo_short, resumen, fuentes, x, hashtags, hashtags_short, tags, linkedin {datos 3-4, conclusion}), miniatura (etiqueta, titulo, sub, cifras, pie).
  Escenas (`tipo`): `portada`, `puntos` (≤5 [título, texto]), `cuenta` (columnas, filas [{t, v, tipo ingreso|resta|sub|final|nota, d}], variación calculada),
  `cascada` (pasos [{t, v, tipo total|resta|suma}], de derecha a izquierda), `barras` (categorias, series), `kpis` (≤4 {big, label, sub, color}),
  `formula` (formula, ejemplo [[texto, resultado]]), `fin` (claves ≤4, siguiente). `capitulo` = capítulo de YouTube y tramo de la barra de progreso.
- `.github/workflows/datos-fundamental-eau.yml`: al subir `video.json` a una rama `claude/**` pide a TradingView las cifras (`datos_fundamental.py`, ~3 min,
  se congelan) y descarga los `documentos` (PDF o web → texto, `docs_fundamental.py`) a `<base>/` de la rama `datos-fundamental-eau`.
  El contenedor no llega a dfm.ae, adx.ae, nasdaqdubai ni a TradingView; GitHub Actions sí. Para añadir documentos: edita `documentos` y vuelve a subir.
- `make_capitulo.py <carpeta> [preview]` (con `AUD`): 5:00-7:30, control de calidad; escribe `<base>-UAE.mp4`, `subtitulos-<base>-UAE.srt`, times.json y guion.
- `../diario/make_short.py <carpeta>/short.json`: el Short (<59 s; escenas titulo, kpis, cifra, fin; voz muy corta, Piper es lento).
- `meta_capitulo.py <carpeta>`: meta de YouTube (vídeo y Short), posts de X, Facebook, LinkedIn (Short nativo), TikTok, Instagram y Telegram, miniatura.
- `encolar.sh <carpeta>`: `cola-eau/<base>/` y `<base>-short/` en `youtube-cola` (límite de ~10 subidas/24 h compartido).

## Crecimiento del canal (Daniel, 6-dic-2026, a partir de YouTube Analytics: 96 % de las vistas vienen de Shorts, el vídeo largo se abandona en 30 s)
Obligatorio desde el capítulo 4 (`make_capitulo.py` y `meta_capitulo.py` lo comprueban):
- **Conclusión primero:** la portada lleva `gancho` (la conclusión con la cifra clave, ≤40 caracteres, se ve desde el segundo 0) y su `voz` empieza
  por esa conclusión con su cifra (≤22 palabras); el saludo y «هذا محتوى تعليمي» van después. Ej.: «ديون الدار الصافية X مليار درهم، فهل هي كثيرة؟».
- **Títulos para la búsqueda:** el título del vídeo largo empieza por el concepto (`tema`), p. ej. «الديون والرافعة المالية: كيف تقرأ ديون شركة؟ مثال الدار | …»;
  `resumen` (primera línea de la descripción) nombra el concepto y la empresa. El título del Short lleva la cifra clave.
- **Short → vídeo largo:** la primera línea de la descripción de cada Short es «▶️ الحلقة كاملة: {video:<base>}» (lo pone `meta_capitulo.py`).
- **Suscripción con motivo:** el cierre (voz, pantalla y descripciones) dice por qué suscribirse: «كل سبت مفهوم مالي جديد بأرقام شركة إماراتية»
  (`SUB_*` de `comun_fund.py`, automático). En el Short, la escena `fin` usa `"nombre": "الحلقة كاملة في الوصف"` y `"cta": "اشترك: كل سبت مفهوم مالي جديد"`, y su voz lo dice.
- **Segundo Short por capítulo (Short B):** otra cifra clave del mismo capítulo, en `short-b.json` (`"out": "short-b-<base>-UAE.mp4"`) e `info.short_b`
  {titulo (con cifra), resumen, x}. `encolar.sh` lo deja solo en `espera-eau/<base>-b-short/` (vía `encolar_b.sh`) y `liberar-EAU.yml` lo publica
  el martes siguiente a las 18:00 EAU (YouTube, TikTok e Instagram; sin LinkedIn ni Telegram). Para otra hora: `bash encolar_b.sh <carpeta> <ISO UTC>`.

## Página de herramientas y afiliados (Daniel, 11-dic-2026, permanente)
- Toda descripción nueva (vídeo largo, Short A y Short B) lleva el enlace https://aiacciones.es/uae/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas
  con su aviso de afiliado (`HERR_DESC` de `comun_fund.py`, lo pone `meta_capitulo.py`). No lo quites ni lo cambies de tono.
- En el vídeo, nombra TradingView solo si la cifra mostrada salió de ahí (`datos.json`), como fuente y en tono neutro («المصدر: TradingView»),
  nunca como recomendación («أفضل منصة», «ننصح», descuentos). Si todas las cifras son del informe oficial, no se nombra.
- La página vive en `eau/landing/` (lee su README antes de tocarla; normalmente no hace falta). No toques las landings de otros canales ni `espana/`.

## Foto de la empresa (Daniel, 13-dic-2026, permanente)
- Cada vídeo lleva una foto de la empresa de la que habla: en la portada del vídeo largo (izquierda, con el crédito «Photo: autor, licencia,
  Wikimedia Commons» debajo) y crédito con enlace a la ficha de Commons en las descripciones (`foto_empresa`, `credito_foto*` de `comun_fund.py`).
- La biblioteca es la común del canal, `eau/fotos/` (fotos.json + img/, la mantiene el hilo del diario; clave = ticker sin mercado, p. ej. `ALDAR`).
  Solo Wikimedia Commons con licencia libre (CC0, dominio público, CC BY, CC BY-SA). Si la empresa del capítulo no está, búscala con
  `bash fotos-cl/pedir.sh buscar ...` (ver `fotos-cl/README.md`), elige una foto que muestre claramente la empresa (sede, planta, flota, proyecto)
  y añádela a `eau/fotos/` en la rama del capítulo. Sin foto libre y clara, el vídeo sale sin foto (`make_capitulo.py` lo hace solo).
- En los Shorts (A y B), la escena `titulo` (con un solo índice) o una `cifra` sin barras lleva `"foto": "<TICKER>"` si la empresa está en `eau/fotos/`
  (`../diario/make_short.py` pinta la foto con su crédito). Además, `"sin_cta": true` y `"aviso"` propio en cada short.json de la serie.

## Pasos de cada sábado
1. Siguiente capítulo de `plan.json` que no esté en `/mnt/project-files/aistocksuae/fundamental/`. Busca (WebSearch) el último informe oficial de la empresa
   (cuentas anuales auditadas y, si hay, las últimas trimestrales; feeds.dfm.ae, adx.ae, candidocs.nasdaqdubai.com, web de relación con inversores).
2. Crea `capitulos/<base>/video.json` con simbolo, documentos y `"escenas": []`; súbelo a la rama de trabajo `claude/...` y espera el workflow;
   clona `datos-fundamental-eau` y lee `datos.json` y `docs/*.txt` (busca la cuenta de resultados, el balance o el flujo de caja según el tema).
3. Escribe el guion: **~540 palabras ≈ 6:15** (calibrado: 593 palabras dieron 6:40 con Piper a LENGTH_SCALE 0.8, ~1,6 palabras/s más pausas). Repite el
   concepto del capítulo anterior en una frase y anuncia el siguiente. Números en palabras en la voz; en pantalla, dígitos occidentales.
4. `AUD=<scratch> python3 make_capitulo.py <carpeta> preview` y mira TODOS los PNG (RTL, nada cortado ni solapado con el subtítulo); render; Short A y Short B (preview y render); `meta_capitulo.py`.
5. Copia mp4, Short, miniatura, srt, guion, meta y posts a `/mnt/project-files/aistocksuae/fundamental/<base>/`; `SCRATCH=<scratch> bash encolar.sh <carpeta>`;
   commit de los json del capítulo (sin mp4/png) en la rama de trabajo. Mensaje corto en el hilo: enlaces, duración, a qué hora sale el Short B y cualquier fallo.
