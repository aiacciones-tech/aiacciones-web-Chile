# Short diario «cifra clave» (@aiaccionesmexico)

Pedido por Daniel el 10-dic-2026: un Short al día, automático y sin revisión previa, con el formato de «cifra clave» del Short de
Grupo México 3T26 (95.7 % de retención): una cifra grande de gancho y 3-4 cifras numeradas. Lo lanza la tarea programada
«Short diario (México)» de lunes a sábado; el domingo ya sale el Short de dividendos (mexico/dividendos/, rama claude/dividendos-mexico).

## Elegir el tema
- Una emisora mexicana de la BMV o BIVA (nada de FIBRAs, ETF ni emisoras extranjeras del SIC), primero las del S&P/BMV IPC.
- Mira `historial.json`: no repitas emisora en los últimos 10 días ni el mismo tema nunca.
- Prioridad: (1) noticia con cifras de los últimos días (reporte trimestral, dividendo, recompra, oferta, emisión, cambio en el IPC,
  movimiento fuerte de la acción con causa conocida); (2) si no hay, el último reporte trimestral de una emisora del IPC aún no tratada.
- Cada cifra debe coincidir en **al menos dos fuentes** (reporte o aviso en BMV/BIVA/EMISNET, comunicado de la emisora, El Economista,
  El Financiero, Expansión, DPL News, Reuters, Investing México, La Jornada...). Lo que solo esté en una fuente queda fuera
  (apúntalo en `"verificacion"."fuera"`). Nunca se inventa ni se calcula una cifra que luego se presente como dato de la fuente.

## Guion (`mexico/shorts/<id>/short.json`, copia de `mexico/shorts/amx-3t26/short.json`, cambiando la 1.ª escena a `gancho`)
- `id`: `<emisora>-<tema>` en minúsculas (p. ej. `amx-3t26`, `femsa-recompra-dic26`).
- **REGLA DEL GANCHO (Daniel, 19-dic-2026).** Los Shorts con saludo al inicio retenían ~12 % (la gente los pasaba en 5-7 s); el de Grupo México,
  con la cifra en grande desde el arranque, 96 %. Desde ahora la primera escena es `"tipo": "gancho"` (no `titulo`):
  1. La cifra va en el segundo 0, en grande (`big`) y **dicha en voz como primeras palabras**: «Más 81 por ciento. Eso ganó la dueña de OXXO este trimestre.» Nada de saludo antes.
  2. Justo después, una pregunta o contraste (`pregunta`, también en voz): «¿De dónde salió tanto?», «¿Y por qué la acción no sube igual?».
  3. Mateo se presenta DESPUÉS, hacia el segundo 3: «Soy Mateo, presentador con IA de AI Acciones México, y te lo explico en cuatro cifras.» Toda la voz del gancho en ≤ 10 s (unas 30 palabras): walmex-3t26-diario tuvo 14.5 s y el Short quedó en 58.9 s, al borde del límite.
     El rótulo «MATEO · presentador virtual con IA · voz sintética» está en pantalla desde el primer fotograma (lo pone el render).
  4. Movimiento en el primer segundo: el render cuenta la cifra hasta su valor y hace zoom sobre la foto (necesita `"foto"`).
  - `titulo` en el gancho = frase MUY corta de 2 líneas (máx. ~20 caracteres por línea a fontsize 66; mira el preview) que explica la cifra («Eso ganó la dueña\nde OXXO en el 3T26»); `big_label` corto («utilidad neta vs. 3T25»).
- Escenas: `gancho`, 3-4 `cifra`/`kpis` con `n`, `fin`.
- La voz del `fin`: «Son datos, no recomendación. AI Acciones México
  no tiene posiciones en las empresas analizadas. Suscríbete para ver más acciones de la Bolsa Mexicana.»
- Total 45-55 s (el render falla si pasa de 59 s; amx-3t26 quedó en 59.0 s justo, apunta a ~50): cada locución de 1-2 frases cortas. Números con comas de miles y punto decimal.
- `"foto"`: clave de `mexico/fotos/fotos.json` (regla de Daniel: foto libre de la empresa con crédito). Si falta, búscala con
  `bash fotos-cl/pedir.sh buscar mx-<id> <pedido.json> <scratch>/c` y `... bajar ...` (ver mexico/fotos y mexico/dividendos/README.md).
  Elige una foto que muestre claramente a la empresa (tienda, planta, sede con el logo, flota). Sin foto libre clara, quita `"foto"`.
- `youtube`: `"privacy": "public"`, título con `#Shorts`, descripción con las cifras, fuentes, crédito de la foto (título del archivo, autor,
  licencia, URL), el enlace de afiliado con su aviso, la frase de Mateo (IA, voz sintética) y «Son datos, no recomendación».
- `redes`: `facebook`, `instagram` y `threads` (máx. 500 y SIN `{youtube}`). LinkedIn usa el de Facebook.

## Publicar
1. `python3 mexico/shorts/make_short_mx.py mexico/shorts/<id>/short.json preview` y mira los PNG de `aud/` (no se suben: están en .gitignore).
2. Añade la línea a `historial.json`, commit y push a la rama `claude/short-diario-mexico`.
3. `gh api -X POST repos/aiacciones-tech/aiacciones-web-Chile/actions/workflows/short-mexico.yml/dispatches -f ref=claude/short-diario-mexico -f "inputs[id]=<id>" -f "inputs[subir]=si" -f "inputs[redes]=si"`
4. Comprueba el run (si falla por duración, acorta y relanza). La URL sale en el log del paso de YouTube y en `mexico/shorts/<id>/youtube.json`
   de la rama `redes-mexico`.
