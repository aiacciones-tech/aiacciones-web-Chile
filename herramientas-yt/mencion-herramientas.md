# Mención de herramientas de afiliado en los videos (Daniel, 2026-12-06, permanente)

Daniel aprobó nombrar dentro del video la herramienta que se usó, para llevar visitas a https://aiacciones.cl/herramientas/.
Aplica a: videos de resultados (rutina nocturna), diario IPSA y serie «Análisis fundamental en simple». Video largo; en el Short es opcional.

## Qué herramientas
- SOLO las de nuestros programas de afiliados: **TradingView** y **Stock Analysis** (Daniel: "solo de los programas de afiliados de nosotros").
  Nunca nombres como "herramienta" otras fuentes (MarketScreener, Investing, CMF, etc.); esas siguen solo en la línea de fuentes.
- Solo si es verdad: TradingView si el gráfico o el precio salen de TradingView (precios de cierre de web/assets/mercado.json, velas del
  diario, datos.json de la serie); Stock Analysis si ese múltiplo o dato salió de Stock Analysis. Si no se usó, no se menciona.

## Cómo
- Narración: UNA frase breve y natural, una vez por video, en la escena donde aparece el dato. Ejemplos:
  "Este gráfico lo armamos con datos de TradingView." · "Los múltiplos de valoración los sacamos de Stock Analysis."
  · "El precio de cierre viene de TradingView; el enlace a las herramientas que usamos está en la descripción."
- Pantalla: en esa misma escena, una nota pequeña y discreta, p. ej. "Gráfico: TradingView" o "Múltiplos: Stock Analysis"
  (en la línea de fuente o en una esquina, color atenuado). Sin logos de las marcas.
- Nunca suena a recomendación: nada de "te recomiendo", "la mejor plataforma", "contrata", "para invertir mejor", ni descuentos.
  Es una cita de la fuente, no un anuncio. Sin comprar/vender ni precio objetivo (NCG 502).

## Descripción y comentario (automáticos)
- Descripción: "🛠️ Herramientas que usamos (con enlaces de afiliado): https://aiacciones.cl/herramientas/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas"
  tras la línea de la ficha. diario/gen_meta.py y fundamental-cl/meta_capitulo.py ya la ponen; en resultados escríbela tú.
- Comentario del canal con el enlace (utm_medium=comentario) y el aviso de afiliado: lo publica solo el workflow
  herramientas-yt-chile.yml (4 veces al día) en todo video público desde el 6-dic-2026. La API de YouTube no permite fijarlo;
  Daniel lo fija a mano en Studio si quiere. Ese workflow también agrega la línea de la descripción si faltara.
