# Short diario «cifra chiave» (@aiazioniitalia)

Daniel (22-dic-2026): publicar sin pedirle permiso. Un Short de lunes a viernes, **publicado entre las 18:30 y las 19:30 de Milán**
(tras el cierre de la Borsa a las 17:30), automático y sin revisión previa. Lo lanza la tarea programada «Short diario (Italia)».
Plantilla de formato: `italia/shorts/enel-9m26/short.json` (los guiones anteriores al 27-dic usan el arranque viejo). Reglas generales y del gancho: `italia/CLAUDE.md`.

## Elegir el tema
- Una empresa del FTSE MIB (Euronext Milan). Mira `historial.json`: no repitas empresa en 10 días ni el mismo tema nunca.
- Prioridad: (1) noticia con cifras de los últimos días (trimestrale, dividendo o acconto, buyback, OPA/OPS, aumento di capitale, movimiento
  fuerte con causa conocida, guidance); (2) si no hay, los últimos resultados de una empresa del FTSE MIB aún no tratada. Primeras candidatas:
  Intesa Sanpaolo, UniCredit, Enel, Eni, Stellantis, Generali, Leonardo, Prysmian, Moncler, Poste Italiane, Terna.
- Cada cifra en **dos fuentes** (comunicado de la empresa, Teleborsa, Il Sole 24 Ore, Milano Finanza, Forbes Italia, Reuters, Borsa Italiana,
  Calcio e Finanza, FinanzaOnline). Lo de una sola fuente va a `verificacion.fuera`. Nada calculado presentado como dato.

## Guion (`italia/shorts/<id>/short.json`)
- `id`: `<empresa>-<tema>` en minúsculas (`isp-9m26`, `eni-buyback-dic26`).
- Escenas (regla «Arranque directo» de `italia/CLAUDE.md`, 27-dic-2026): `gancho` (cifra + contraste en una frase de 5-7 s, sin
  presentación de Luca), 3 `cifra`/`kpis` con `n` (≤ 6 s de voz cada una), `fin` con el cierre fijo «Sono Luca, presentatore con IA…».
  Total 35-45 s.
- En pantalla, formato italiano (`1.896 mln €`, `39,7%`, `+13%`); en `voz`, números en letras.
- Colores: `verde` subida, `rojo` bajada, `azzurro` neutro.
- `"foto"`: ticker de `italia/fotos/fotos.json`; si falta, búscala y bájala con `italia/pedir.sh` (ver `italia/CLAUDE.md`). Sin foto libre clara, sin foto.
- `youtube`: `"privacy": "public"`, título con la cifra y `#Shorts`; descripción como la de Ferrari (cifras, fuentes, crédito de la foto, Luca IA,
  aviso legal) y, antes de la frase de Luca, el bloque «Strumenti e pubblicità» + «Pubblicità: …» de `italia/CLAUDE.md`
  (obligatorio; texto vigente desde el 30-dic-2026; nunca mencionar AvaTrade). TradingView en el vídeo solo si el dato salió de ahí, nunca como recomendación.
- `redes`: `facebook`, `instagram`, `threads` (máx. 500, sin `{youtube}`). LinkedIn usa el de Facebook.

## Publicar (sin depender de main)
1. `python3 italia/shorts/make_short_it.py italia/shorts/<id>/short.json preview` y mira los PNG.
2. Añade la línea a `historial.json`; commit y push a `claude/italia-arranque` (o a main si ya está fusionada).
3. A la hora de publicar: `git push origin HEAD:refs/heads/publicar-it-<id>` → `publicar-italia.yml` (YouTube público, Reel en Facebook y en las
   redes ya conectadas a Buffer, Telegram si hay bot). No sube dos veces el mismo título.
4. Comprueba el run (`gh api repos/aiacciones-tech/aiacciones-web-chile/actions/runs?branch=publicar-it-<id>`, logs del job). Si falla por
   duración, acorta y vuelve a empujar la rama con un commit nuevo. Pasa a Daniel el enlace del Short en una línea.
