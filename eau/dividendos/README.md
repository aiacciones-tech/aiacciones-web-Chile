# «توزيعات الأسبوع» (dividendos de la semana) de @AIStocksUAE

Pedido de Daniel del 13-dic-2026 (texto común a todos sus canales, aplicado aquí a ADX y DFM). Short vertical 9:16 de **45 a 60 s**, todo en
árabe, con la voz Piper del canal (`ar_JO-kareem`, la de `eau/diario/comun.py`). Se publica **cada domingo entre las 12:00 y las 14:00 de EAU,
automático y sin revisión previa**. **Si de lunes a viernes no se paga ningún dividendo verificado, no se publica** (se dice en el hilo y listo).

## Contenido (`<fecha del domingo>/short.json`, escenas de `make_short.py`)
1. `gancho`: la conclusión con su cifra en los primeros segundos (Daniel, 6-dic-2026): la empresa más importante que paga (FADGI/DFMGI
   primero, si no la de mayor importe total) con `cifra` (p. ej. «0.0517 درهم للسهم الأربعاء») y `mas` («وشركتان أخريان»). `foto` = ticker.
2. `pago`, **una empresa por escena**, en orden de pago (lunes a viernes) y con las del índice principal primero el mismo día:
   `nombre`, `ticker` («ADNOCGAS · ADX»), `indice` («فوتسي أبوظبي» / «مؤشر سوق دبي» o vacío), `monto` por acción («0.0517 AED»; con los
   decimales oficiales, nunca el redondeo de la web de la bolsa), `clase` (توزيع نقدي مرحلي / نهائي / خاص, أسهم منحة), `sub` (periodo),
   `fechas` = [["آخر يوم شراء للاستحقاق", "…"], ["تاريخ الدفع", "…"]], `nota` (fuentes en pantalla), `fuentes` (lista, **mínimo dos
   distintas**), `foto` y `voz`. `destacado: true` en la del gancho.
3. `lista` «أُعلن حديثًا» (anuncios nuevos de la semana, aún sin pagar; máx. 4) y `lista` «دُفعت الأسبوع الماضي» (pagos de la semana
   anterior; máx. 4). Cada fila: `nombre`, `detalle`, `monto`, `fecha`, `foto`, `fuentes` (dos). Si una lista queda vacía, se quita la escena.
4. `fin`: suscripción con motivo (`cta` y `voz` con «اشترك ليصلك …»), canal y aviso «محتوى إعلامي، وليس توصية استثمارية.».

`make_short.py` se niega a renderizar si falta la cifra del gancho, si el cierre no pide la suscripción, si no hay ninguna escena `pago`
o si un dato no tiene dos fuentes distintas. Nada de rentabilidades por dividendo ni frases tipo «aún estás a tiempo»: son datos, no recomendaciones.

Voz: Piper a `LENGTH_SCALE` 0.8 es lenta (~2 palabras/s): unas 90-100 palabras en total. Escenas `pago` de 8-12 palabras
(«الأربعاء: أدنوك للغاز، توزيع نقدي مرحلي بخمسة فلوس للسهم.»); con 4-5 pagos, las listas se quedan solo en pantalla con una frase corta.
Si pasa de 60 s el render falla (acorta la voz); si baja de 45 s alarga solo el cierre.

## Fotos (regla de Daniel del 13-dic-2026)
Cada escena con empresa lleva su foto libre de Wikimedia Commons con crédito en pantalla (y en la descripción, lo hace `gen_meta.py`).
Biblioteca compartida de EAU en `../fotos/` (ver su README). Sin foto libre clara de la empresa, la escena sale sin foto (el render lo avisa).

## Datos: solo lo que aparece en dos fuentes
- **Bolsa** (el contenedor no llega; se leen con el navegador del ordenador de Daniel):
  ADX `https://www.adx.ae/en/investors/investors-information/dividend-distribution` (tabla: junta, importe redondeado, último día para
  participar, ex-date, cierre de registro, pago) y DFM `https://www.dfm.ae/the-exchange/news-disclosures/corporate-actions`
  (filtro mes: «Dividends Payment Date», «Last Entitlement Date»; cada fila abre el detalle).
- **Segunda fuente**: el comunicado de la empresa (ADX/DFM disclosures o su web de inversores) o la prensa financiera (Argaam, Mubasher,
  Zawya, The National, Khaleej Times, Al Khaleej, Gulf News). Fechas o importes que no coinciden, o que solo están en una fuente: fuera.
- Importes en fils pasados a dirhams (8.03 فلس = 0.0803 درهم). Dividendos fijados en dólares (p. ej. empresas de ADNOC con valor nominal en
  US$): el importe en dirhams solo si sale en dos fuentes; si no, el de dólares con «يُدفع بالدرهم».
- Solo acciones de ADX y DFM (no Nasdaq Dubai, ni fondos, ETF ni sukuk).

## Pasos de cada domingo
1. Lee las tablas de ADX y DFM para la semana lunes-viernes que empieza, la anterior y los anuncios nuevos; verifica cada dato en una segunda fuente.
   Si no hay pagos verificados de lunes a viernes: no se publica; dilo en el hilo en una línea (con lo que se miró) y termina.
2. Crea `eau/dividendos/<fecha del domingo>/` con `short.json` e `info.json` (formato de abajo; copia la semana anterior si existe).
3. Fotos: para cada ticker sin entrada en `../fotos/fotos.json`, sigue `../fotos/README.md` (buscar, mirar las miniaturas, bajar) antes del render.
4. `AUD=<scratch> python3 eau/dividendos/make_short.py <dir>/short.json preview` y revisa los PNG (foto, textos, cifras).
5. `AUD=<scratch> python3 eau/dividendos/make_short.py <dir>/short.json` y `python3 eau/dividendos/gen_meta.py <dir>`.
6. Copia el mp4 y los textos (todos terminan en `-UAE`; nunca ZIP) a `/mnt/project-files/aistocksuae/dividendos-semana/<fecha>/`.
7. `SCRATCH=<scratch> bash eau/dividendos/encolar.sh <dir>`: espera a las 12:02 de EAU, publica (YouTube público; X, LinkedIn con el Short
   nativo, TikTok, Instagram y Threads por Buffer; Telegram) y anota el id en `ids.txt`. Desde las 14:00 de EAU no publica: avísale a Daniel.
8. Commit de la carpeta (sin el mp4) en una rama `claude/...` y PR.

`info.json`: `fecha`, `semana_txt` («14 - 18 ديسمبر 2026»), `elaborado`, `titulo_short` (**cifra clave al inicio**, nunca la fecha ni
«توزيعات الأسبوع» primero: «أدنوك للغاز 0.0517 درهم للسهم الأربعاء | توزيعات الأسبوع 5-9 يناير #Shorts»), `gancho`, `linkedin`
(`datos` 3-4 + `conclusion`), `fuentes`, `tags`, `hashtags`.

Reglas del canal que aplica `gen_meta.py`: enlace al canal en todos los posts; LinkedIn con el Short como video nativo, 3-4 datos + conclusión,
«فيديو من إعداد قناة AI Stocks UAE» y el canal al final; en la descripción, la landing `https://aiacciones.es/uae/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas`
con el aviso de afiliado (no se nombra TradingView en el video: los datos salen de la bolsa); créditos de las fotos; nada en Facebook.
