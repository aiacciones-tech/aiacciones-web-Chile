# Mención de herramientas de afiliado en los videos (Daniel, 2026-12-06, permanente)

Daniel aprobó nombrar en los videos la herramienta que se usó, para llevar visitas a https://aiacciones.cl/herramientas/.
Ajuste del 7-dic-2026 (Daniel): igual que en España, una frase al FINAL de los videos largos y en los Shorts solo texto en pantalla.
Aplica a: videos de resultados (rutina nocturna), diario IPSA, serie «Análisis fundamental en simple» y sus Shorts.

## Qué herramientas
- SOLO las de nuestros programas de afiliados: **TradingView** y **Stock Analysis** (Daniel: "solo de los programas de afiliados de nosotros").
  **AvaTrade nunca** (Daniel, 29-dic-2026): se anuncia en la web, pero no se nombra ni aparece en los videos, Shorts ni sus descripciones.
  Nunca nombres como "herramienta" otras fuentes (MarketScreener, Investing, CMF, etc.); esas siguen solo en la línea de fuentes.
- Solo si es verdad: TradingView si el gráfico o el precio salen de TradingView (precios de cierre de web/assets/mercado.json, velas del
  diario, datos.json de la serie); Stock Analysis si un múltiplo o dato salió de Stock Analysis. Si no se usó, no se nombra.

## Cómo
- Video largo, locución: UNA frase breve, al FINAL (escena de cierre, antes de la despedida), una sola vez. Ejemplos:
  «Los datos y gráficos de este video salen de TradingView; tienes el enlace en la descripción.»
  «Los precios vienen de TradingView y los múltiplos de Stock Analysis; tienes el enlace en la descripción.»
  En el diario va al final de fin.voz de video.json; en la serie, al final de la locución de la escena fin.
- Video largo, pantalla: una línea discreta en la escena final. Ya está en el código del diario (diario/make_video.py) y de la serie
  (fundamental-cl/make_capitulo.py): «Datos y gráficos: TradingView · enlace de afiliado en la descripción». En los videos de resultados,
  agrégala tú en la escena final de make_video_voz.py (color atenuado, pequeña), nombrando solo lo que se usó.
- Shorts: SOLO texto en pantalla, sin voz. Diario: ya en diario/make_short.py. Resultados: en la escena fin de la spec pon
  "herramientas": "TradingView" (o "TradingView y Stock Analysis"); /mnt/project-files/shorts/make_short.py muestra
  «Datos: … (enlace en la descripción)». No agregues nada a la "voz" del Short.
- Nunca suena a recomendación: nada de "te recomiendo", "la mejor plataforma", "contrata", "para invertir mejor", ni descuentos.
  Es una cita de la fuente, no un anuncio. Sin comprar/vender ni precio objetivo (NCG 502). Sin logos de las marcas.

## Descripción y comentario (automáticos)
- Descripción: "🛠️ Herramientas que usamos (con enlaces de afiliado): https://aiacciones.cl/herramientas/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas"
  tras la línea de la ficha. diario/gen_meta.py y fundamental-cl/meta_capitulo.py ya la ponen; en resultados escríbela tú.
- Comentario del canal con el enlace (utm_medium=comentario) y el aviso de afiliado: lo publica solo el workflow
  herramientas-yt-chile.yml (varias veces al día) en todo video público desde el 6-dic-2026. La API de YouTube no permite fijarlo;
  Daniel lo fija a mano en Studio si quiere. Ese workflow también agrega la línea de la descripción si faltara.
