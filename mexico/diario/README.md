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

## Guion (`mexico/shorts/<id>/short.json`, copia de `mexico/shorts/amx-3t26/short.json`)
- `id`: `<emisora>-<tema>` en minúsculas (p. ej. `amx-3t26`, `femsa-recompra-dic26`).
- Escenas: `titulo` (gancho con `big` = la cifra clave y «N cifras para entenderlo»), 3-4 `cifra`/`kpis` con `n`, `fin`.
- Voz del gancho empieza por «Soy Mateo, presentador con IA de AI Acciones México.» La del `fin`: «Son datos, no recomendación. AI Acciones México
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
