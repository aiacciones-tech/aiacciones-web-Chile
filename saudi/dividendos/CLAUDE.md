# «توزيعات الأسبوع» de Saudi Arabia AI Stocks: instrucciones (Daniel, 13-dic-2026)

Short vertical 9:16 de 45-59 s, todo en árabe, voz Azure ar-SA-HamedNeural (+8 %). Sale **cada domingo entre las 12:00 y las 14:00 de Riad,
automático y sin revisión previa**. Daniel pidió «de lunes a viernes»; en Arabia Saudita la semana de Tadawul es **de domingo a jueves**, así que
el Short cubre esa semana (domingo = día de publicación, en plena sesión). Si en la semana no paga dividendos ninguna acción, **no se publica**
(se dice en el hilo del proyecto y listo).

## Contenido
- Solo acciones saudíes de Tadawul (mercado principal, TASI). Nomu y fondos fuera. **Primero las grandes del TASI**: las 25 que sigue el canal
  (`/mnt/project-files/saudi-pipeline/calendar-FY26-saudi.json`) van antes que el resto; después, por fecha de pago y tamaño. Máximo 6 escenas `pago`.
- Escenas (`semanas/<base>/short.json`, base `dividends-week-<domingo>`):
  1. `gancho`: «N شركات تصرف أرباحاً نقدية» + las más conocidas (`titular`, `otras`, `lista`, `foto` = ticker de la principal).
  2. `pago`, **una empresa por escena** (en orden: grandes del TASI primero, luego por fecha de pago): `nombre`, `latino` (nombre inglés de
     Mubasher), `ticker`, `foto`, `importe` (ريال por acción), `tipo_div` (نقدي / نقدي مرحلي / استثنائي · periodo), `limite` (fecha de
     **الأحقية**: hay que tener la acción al cierre de ese día), `pago` (inicio del **صرف**), `nota` opcional.
  3. `lista` «توزيعات معلنة قادمة»: pagos ya anunciados de las próximas ~3 semanas (máx. 4; importe y fecha de pago).
  4. `lista` «صُرفت الأسبوع الماضي»: lo pagado de domingo a jueves de la semana anterior (máx. 4).
  5. `fin`: «تابع القناة لتوزيعات كل أسبوع. محتوى إعلامي، وليس توصية استثمارية.»
- Voz ~85-95 palabras (≈56-58 s); cifras en palabras («خمس هللات», «نصف ريال»). La voz da importe y día; las fechas completas van en pantalla.
- Prohibido: rentabilidad por dividendo, «اشتر», «فرصة», «لا يزال أمامك وقت» y similares (`make_dividendos.py` lo comprueba). Son datos.

## Datos: dos fuentes, nunca inventar
1. `python3 saudi/dividendos/datos_dividendos.py <domingo> <scratch>/cand.json`: lee la **مفكرة de Argaam** (curl; eventos «صرف أرباح نقدية» y
   «أحقية»), el detalle de cada evento (mercado, importe) y lo **contrasta con las notas de Mubasher** (prensa financiera, que cita el anuncio de la
   empresa en Tadawul): `verificado: true` si importe, fecha de pago y fecha de أحقية coinciden.
2. Lo que salga `verificado: false`: lee `mubasher[].texto` (o busca la nota de Mubasher/Asharq/Al Eqtisadiah/Saudi Gazette/Arab News) y compruébalo
   a mano. Si no aparece en **dos fuentes** (bolsa/regulador o prensa financiera) con el mismo importe y fechas, **fuera** (anótalo en `fuentes` con
   `"entra": false`). saudiexchange.sa y la CMA bloquean curl desde el contenedor.
3. `fuentes` de short.json: una fila por dato con `fuente1`, `fuente2` y `url` (el generador falla si falta alguna).

## Foto de cada empresa (regla de Daniel del 13-dic-2026, todos los vídeos de acciones)
Clave `"foto"` (ticker) en el gancho y en cada `pago`. Solo fotos libres de `saudi/fotos/` (Wikimedia Commons CC0/PD/CC BY/CC BY-SA, crédito
del autor en pantalla y en la descripción, lo pone `meta_dividendos.py`). Para una empresa nueva, busca antes en Commons (`saudi/fotos/README.md`);
si no hay una foto libre que muestre claramente a la empresa, **la escena va sin foto** (y se apunta en `_sin_foto` de `fotos.json`).

## Pasos de cada domingo (tarea programada)
1. `git fetch` y trabaja en la rama `claude/saudi-dividendos` (o `main` si ya está fusionada). Domingo = hoy.
2. `datos_dividendos.py` y verificación (arriba). Sin pagos verificados en la semana → no se publica; dilo en una línea y termina.
3. Fotos de las empresas nuevas (`saudi/fotos/README.md`). Escribe `semanas/<base>/short.json` (copia la semana anterior).
4. Preview: `AUD=<scratch> python3 saudi/dividendos/make_dividendos.py <carpeta> preview`; mira TODOS los PNG.
5. Commit y push del short.json a la rama → `dividendos-saudi.yml` (~30 s) deja la voz en la rama `voz-saudi-dividendos`:
   `git clone -q --depth 1 -b voz-saudi-dividendos <repo> <scratch>/voz`.
6. Render: `AUD=<scratch> VOZ_DIR=<scratch>/voz/<base> python3 saudi/dividendos/make_dividendos.py <carpeta>` (la línea `voz: azure` lo confirma;
   falla si pasa de 59 s; bajo 44 s alarga el cierre). `python3 saudi/dividendos/meta_dividendos.py <carpeta>`.
7. Copia mp4, portada, metadatos, posts y short.json (como `data-<base>-saudi.json`) a `/mnt/project-files/saudi-dividendos/<base>/`.
8. `SCRATCH=<scratch> bash saudi/dividendos/encolar.sh <carpeta>`: espera a las 12:02 de Riad y no publica desde las 14:00 (exit 3 → avisar a Daniel).
   Encola `cola-sa/<base>-short/` en `youtube-cola`: YouTube (público, portada), X, Threads, Facebook, LinkedIn (vídeo nativo), TikTok,
   Instagram (Reel) y Telegram. Comprueba `resultado.json` y los `buffer*.json`. Sin PR semanal (Daniel no quiere fusionar PRs cada semana).

## Enlace de afiliado y TradingView (regla permanente de Daniel, 11-dic-2026)
- La descripción lleva `AFILIADO` de `saudi/diario/comun.py` (lo pone `meta_dividendos.py`; `encolar.sh` comprueba la UTM). No quitarla.
- Este Short no usa datos de TradingView: no se menciona.
