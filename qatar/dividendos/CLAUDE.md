# Qatar AI Stocks · Short semanal «توزيعات الأسبوع» (dividendos de la semana)

Pedido por Daniel el 13-dic-2026 (mismo texto que en sus otros canales, adaptado a Qatar). Estas instrucciones prevalecen sobre el texto de la tarea programada donde difieran.

## Formato
- Short vertical 9:16, **45-60 s** (pedido explícito; no aplica el tope de 30 s de los Shorts del diario), todo en árabe, voz del canal (Piper `ar_JO-kareem-medium`, `../diario/comun.py`).
- Se publica **cada domingo entre las 12:00 y las 14:00 de Doha, automático y sin revisión previa**. Semana cubierta: la semana bursátil de la QSE que empieza ese domingo (domingo a jueves).
- Contenido (solo acciones de la Bolsa de Qatar; primero las del índice QE):
  1. `gancho`: la empresa más importante que paga esta semana y su **cifra por acción desde el primer fotograma** (regla de la cifra clave en los primeros 2 s) y «و N شركات أخرى». Si solo hay anuncios, el gancho es el anuncio principal.
  2. `pago`, una escena por empresa que paga de domingo a jueves (orden: índice QE primero, luego por fecha): monto por acción en riales, tipo (نهائي / مرحلي / خاص), fechas (الاستحقاق = día de registro/جمعية; الدفع si se conoce, si no «عبر إيداع»), fuente.
  3. `lista` «أعلنت هذا الأسبوع» (anuncios nuevos: propuestas del consejo o aprobaciones de la junta aún no pagadas; máx. 4) y `lista` «وزّعت الأسبوع الماضي» (pagados la semana anterior; máx. 4).
  4. `fin`: «تابع القناة لتوزيعات كل أسبوع» + aviso.
- **Si no hay ni pagos esta semana ni anuncios nuevos verificados, no se publica** (se dice en el hilo). Lectura de Daniel: «si en la semana no hay dividendos, no se publica».
- Foto de cada empresa (regla de Daniel del 13-dic-2026): `"foto": "<TICKER>"` en el gancho y en cada `pago`, y en cada fila de las listas. Sin foto libre en `../fotos/fotos.json`, sin foto (ver `../fotos/README.md`; puedes añadir una antes de renderizar).
- Sin rentabilidad por dividendo ni frases del tipo «لا يزال أمامك وقت» o «اشترِ»: son datos, no recomendaciones.

## Datos (verificar; no inventar)
- Cada monto y fecha en **al menos dos fuentes** (bolsa/regulador o prensa financiera): disclosures de qe.com.qa, Argaam (argaam.com/qa-ar), الراية raya.com, الشرق al-sharq.com, Peninsula, Gulf Times, QNA, CNBC عربية, Mubasher; Stock Analysis / Stock Events como apoyo. Si no coinciden o solo hay una, se quita.
  Las búsquedas en árabe encuentran lo que las inglesas no («توزيع أرباح نقدية» + empresa, «الجمعية العامة» + «توزيع»).
- Temporadas en Qatar: la mayoría paga una vez al año tras su junta (febrero-abril; propuestas del consejo con los resultados anuales a finales de enero-febrero) y algunas pagan a cuenta en julio-septiembre (QNB, Industries Qatar, Ooredoo, Nakilat, MPHC, QAMC...). En octubre-enero lo normal es que no haya nada: entonces no se publica.
- Montos en ريال قطري por acción. Si el anuncio da un % del nominal (1 ريال), conviértelo (45% = 0.45) y dilo así solo si coincide en dos fuentes.

## Pasos de cada domingo (antes de las 12:00 de Doha)
1. Investiga: pagos de domingo a jueves de esta semana, anuncios nuevos de los últimos 7 días, pagos de la semana anterior.
2. Si no hay nada verificado: no publiques, escribe una línea en el hilo «Crear Short semanal de dividendos» y termina.
3. Copia `ejemplo-2026-03-08/dividendos.json` a `semanas/<domingo AAAA-MM-DD>/dividendos.json`; quita `"ejemplo"`, cambia `semana`, `cabecera`
   («توزيعات الأسبوع · من X إلى Y <mes>»), `out` (`short-dividendos-<semana>-qatar.mp4`), `fuente` y las escenas. La voz lee números en palabras; la pantalla, con dígitos.
4. `AUD=<scratch> python3 make_dividendos.py semanas/<semana>/dividendos.json preview` y mira TODOS los PNG; luego sin `preview` (falla si pasa de 60 s; bajo 45 s alarga el cierre).
5. `python3 gen_meta_dividendos.py semanas/<semana>` → meta del Short (con enlace de herramientas y créditos de fotos), posts (X, Threads, TikTok, Instagram, Telegram) y guion, todos `-<semana>-qatar`.
6. Copia la carpeta (mp4 incluido) a `/mnt/project-files/qatar-ai-stocks/dividendos/<semana>/`. El mp4 no se sube al repo.
7. `SCRATCH=<scratch> DESDE=1202 HASTA=1400 bash encolar.sh semanas/<semana>` (espera a las 12:02 de Doha; desde las 14:00 no publica y sale con código 3: avísalo en el hilo).
8. Mensaje en el hilo con el enlace del Short y las empresas; PR con `semanas/<semana>/` (sin el mp4) para que Daniel lo fusione.

Dependencias: `pip install piper-tts "matplotlib>=3.11" imageio-ffmpeg pillow numpy arabic-reshaper python-bidi`.
Reglas de siempre: archivos terminan en `-qatar`; todo post enlaza al canal de YouTube; la descripción lleva la línea `HERR` (`../diario/herramientas_qatar.py`) con aviso de afiliado.
