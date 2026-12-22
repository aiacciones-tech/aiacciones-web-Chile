# Página /herramientas/ de aiacciones.cl con enlaces de afiliado (Daniel, 6-dic-2026). Copia el patrón de España
# (espana/build.py, PRs #344 y #345) con avisos según la normativa chilena (CMF).
# Usa web/nosotros/index.html como plantilla (cabecera, pie, Analytics, consentimiento) y escribe web/herramientas/index.html.
# Agrega también la sección de afiliados al Aviso legal y a la Política de privacidad (idempotente).
# uso: python3 fuente/herramientas.py && python3 scripts/hornear.py web
# Cada enlace lleva rel="sponsored" y data-afiliado: web/assets/app.js manda el evento "clic_afiliado" a Analytics.
import html, json, os, re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(RAIZ, "web")
TRADINGVIEW_AFF = "https://www.tradingview.com/?aff_id=1176842"
STOCKANALYSIS_AFF = "https://stockanalysis.com/pro/?ref=danielCL"
CMF = '<a href="https://www.cmfchile.cl" target="_blank" rel="noopener">CMF</a>'

TITULO = "Herramientas para seguir la bolsa"
DESC = ("Herramientas que usa AI Acciones Chile para seguir la Bolsa de Santiago, como TradingView y Stock Analysis, "
        "con avisos de publicidad y de riesgo.")


def enlace(url, programa, ubicacion, contenido, clase=""):
    c = f' class="{clase}"' if clase else ""
    return (f'<a href="{html.escape(url)}"{c} target="_blank" rel="sponsored noopener" '
            f'data-afiliado="{programa}" data-ubicacion="{ubicacion}">{contenido}</a>')


def cuerpo():
    tv, sa = TRADINGVIEW_AFF, STOCKANALYSIS_AFF
    banner = ('<picture><source media="(min-width: 760px)" srcset="../assets/afiliados/tradingview-728x90.jpg 1x, ../assets/afiliados/tradingview-1456x180.jpg 2x" width="728" height="90">'
              '<img src="../assets/afiliados/tradingview-300x250.jpg" srcset="../assets/afiliados/tradingview-600x500.jpg 2x" width="300" height="250" '
              'alt="TradingView: la manera más rápida de seguir los mercados. Abrir gráfico" loading="lazy"></picture>')
    return f"""<main class="wrap">
<section class="page-head"><p class="eyebrow">Herramientas</p><h1>{TITULO}</h1>
<p class="lede">Las herramientas que usamos para preparar nuestros videos y fichas, y que puedes usar tú para seguir las acciones de la Bolsa de Santiago.</p></section>
<p class="publi"><b>Publicidad.</b> Esta página contiene enlaces de afiliado. Si contratas un plan pagado desde ellos, AI Acciones Chile puede recibir una comisión, sin costo adicional para ti. Solo incluimos herramientas que usamos, y la comisión no cambia nuestros análisis.</p>
<section class="herr">
<h2>TradingView</h2>
<p class="herr-banner">{enlace(tv, "tradingview", "banner", banner)}</p>
<div class="prose">
<p>TradingView es una plataforma de gráficos y datos de mercado que funciona en el navegador y en el celular. De ella salen los precios de cierre que ves en la cinta y en las fichas de este sitio, los índices IPSA e IGPA de nuestro video diario de la bolsa y los gráficos del curso de <a href="../analisis-tecnico/index.html">análisis técnico</a>.</p>
<h3>Qué puedes hacer con ella</h3>
<ul>
<li>Ver el gráfico de cualquier acción de la Bolsa de Santiago (por ejemplo, Banco de Chile es <b>BCS:CHILE</b> y Falabella es <b>BCS:FALABELLA</b>) y de bolsas de otros países.</li>
<li>Agregar los indicadores que explicamos en el curso: medias móviles, RSI, MACD, bandas de Bollinger y volumen.</li>
<li>Dibujar soportes, resistencias y líneas de tendencia, y guardar tus gráficos.</li>
<li>Armar listas de seguimiento y alertas de precio.</li>
</ul>
<h3>Planes</h3>
<p>Tiene un plan gratuito, suficiente para seguir nuestros videos, y planes pagados con más indicadores por gráfico, más alertas y datos sin retraso. Los precios y lo que incluye cada plan los fija TradingView y pueden cambiar: revísalos en su sitio antes de contratar.</p>
<p>{enlace(tv, "tradingview", "boton", "Abrir TradingView", "btn")}</p>
<h3>Cómo practicar el curso</h3>
<p>Abre el gráfico diario de BCS:CHILE, agrega la media móvil de 200 sesiones y el RSI de 14 y compáralo con lo que explicamos en el curso. El objetivo es entender el gráfico, no buscar señales de compra o venta.</p>
</div>
</section>
<section class="herr">
<h2>Stock Analysis</h2>
<div class="prose">
<p>Stock Analysis es un sitio de datos fundamentales de empresas que cotizan en bolsas de todo el mundo, incluida la de Santiago. Lo usamos como fuente de algunos múltiplos de nuestras <a href="../acciones/index.html">fichas por empresa</a>, como el precio sobre valor libro, el ROE o el rendimiento del flujo de caja libre, siempre con la fecha del dato.</p>
<h3>Qué puedes hacer con ella</h3>
<ul>
<li>Revisar el estado de resultados, el balance y el flujo de caja de cada empresa, con años y trimestres anteriores.</li>
<li>Ver múltiplos de valoración y cómo han cambiado, y el historial de dividendos.</li>
<li>Filtrar empresas con su buscador de acciones (screener) y comparar varias a la vez.</li>
</ul>
<h3>Planes</h3>
<p>El sitio se puede usar gratis con límites. El plan pagado, Stock Analysis Pro, amplía el historial de datos, las descargas y el buscador. Los precios y lo que incluye cada plan los fija Stock Analysis y pueden cambiar: revísalos en su sitio antes de contratar.</p>
<p>{enlace(sa, "stockanalysis", "boton", "Ver Stock Analysis Pro", "btn")}</p>
</div>
</section>
<section class="aviso-cl"><h2>Avisos importantes</h2><ul>
<li><b>Publicidad:</b> los enlaces de esta página son de afiliado. Ni TradingView ni Stock Analysis han revisado ni patrocinado nuestros videos ni nuestros análisis.</li>
<li><b>No es asesoría:</b> el contenido es informativo y educativo. No es una recomendación de compra o venta de valores ni una asesoría de inversión personalizada. AI Acciones Chile no es un asesor de inversión ni un intermediario de valores, y no está inscrito en la Comisión para el Mercado Financiero ({CMF}) para prestar esos servicios.</li>
<li><b>Revisa quién te presta el servicio:</b> TradingView y Stock Analysis son herramientas de gráficos y datos, no corredoras. Si desde ellas conectas un bróker o una plataforma para invertir, comprueba antes en el sitio de la {CMF} que la entidad esté inscrita y autorizada en Chile (por ejemplo, en el registro de corredores de bolsa o en el Registro de Prestadores de Servicios Financieros de la Ley Fintec, Ley N° 21.521) y revisa las alertas de la CMF sobre entidades no autorizadas. Si la entidad opera desde el extranjero y no está inscrita en Chile, la CMF no la fiscaliza.</li>
<li><b>Riesgo:</b> invertir en acciones implica riesgo, incluida la pérdida del capital invertido. Los productos apalancados, como los CFD o el trading con margen, son complejos y pueden hacerte perder dinero rápidamente, incluso más de lo invertido. Las rentabilidades pasadas no garantizan rentabilidades futuras, y el análisis técnico no predice la evolución del precio.</li>
<li><b>Tus datos:</b> al hacer clic en un enlace pasas al sitio del proveedor, que aplica su propia política de privacidad y de cookies. Más información en la <a href="../privacidad/index.html#afiliados">Política de privacidad</a>.</li>
</ul></section>
<p class="small">Última actualización: diciembre 2026.</p>
</main>"""


def pagina():
    t = open(os.path.join(WEB, "nosotros", "index.html"), encoding="utf-8").read()
    full = f"{TITULO} · AI Acciones Chile"
    url = "https://aiacciones.cl/herramientas/"
    t = re.sub(r"<title>.*?</title>", f"<title>{full}</title>", t, count=1)
    for k in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        t = re.sub(rf'<meta {k} content="[^"]*">', f'<meta {k} content="{DESC}">', t, count=1)
    for k in ('property="og:title"', 'name="twitter:title"'):
        t = re.sub(rf'<meta {k} content="[^"]*">', f'<meta {k} content="{full}">', t, count=1)
    t = t.replace("https://aiacciones.cl/nosotros/", url)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#page", "url": url, "name": full, "headline": TITULO, "description": DESC,
         "inLanguage": "es-CL", "dateModified": "2026-12-06", "isPartOf": {"@id": "https://aiacciones.cl/#website"},
         "publisher": {"@id": "https://aiacciones.cl/#org"}, "image": "https://aiacciones.cl/assets/logo-aiacciones-chile.png"},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Inicio", "item": "https://aiacciones.cl/"},
            {"@type": "ListItem", "position": 2, "name": "Herramientas", "item": url}]}]}
    t = re.sub(r'<script type="application/ld\+json">.*?</script>',
               lambda _: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>", t, count=1, flags=re.S)
    t = t.replace(' aria-current="page"', "")
    t = re.sub(r'<main class="wrap">.*?</main>', lambda _: cuerpo(), t, count=1, flags=re.S)
    os.makedirs(os.path.join(WEB, "herramientas"), exist_ok=True)
    open(os.path.join(WEB, "herramientas", "index.html"), "w", encoding="utf-8").write(t)


def legales():
    p = os.path.join(WEB, "aviso-legal", "index.html")
    s = open(p, encoding="utf-8").read()
    if 'id="afiliados"' not in s:
        sec = ('<h2 id="afiliados">Enlaces de afiliado</h2>\n<p>La página de <a href="../herramientas/index.html">Herramientas</a> contiene enlaces de afiliado '
               '(TradingView y Stock Analysis), marcados como publicidad: si contratas un plan pagado desde ellos, AI Acciones Chile puede recibir una comisión, '
               'sin costo adicional para ti. Solo incluimos herramientas que usamos, y la comisión no influye en nuestros análisis. Esas plataformas no son '
               f'corredoras ni asesores inscritos en la {CMF}: si vas a invertir, hazlo a través de una entidad autorizada en Chile.</p>\n<h2>Propiedad del contenido</h2>')
        s = s.replace("<h2>Propiedad del contenido</h2>", sec, 1)
        s = s.replace("Última actualización: octubre 2026.", "Última actualización: diciembre 2026.")
        open(p, "w", encoding="utf-8").write(s)
    p = os.path.join(WEB, "privacidad", "index.html")
    s = open(p, encoding="utf-8").read()
    if 'id="afiliados"' not in s:
        sec = ('<h2 id="afiliados">Enlaces de afiliado</h2><p>Los enlaces de la página de <a href="../herramientas/index.html">Herramientas</a> llevan nuestro '
               'código de afiliado en la dirección, para que la plataforma sepa que llegas desde AI Acciones Chile. Este sitio no guarda cookies por ellos: al '
               'hacer clic pasas al sitio del proveedor (TradingView o Stock Analysis), que aplica su propia política de privacidad y de cookies. Si aceptaste '
               'las cookies, Google Analytics cuenta el clic de forma agregada; si no, el modo de consentimiento de Google lo registra sin cookies ni identificadores.</p>\n<h2>Formulario de contacto</h2>')
        s = s.replace("<h2>Formulario de contacto</h2>", sec, 1)
        s = s.replace("Última actualización: septiembre 2026.", "Última actualización: diciembre 2026.")
        open(p, "w", encoding="utf-8").write(s)


def mapa():
    p = os.path.join(WEB, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    if "aiacciones.cl/herramientas/" not in s:
        s = s.replace("</urlset>", "  <url><loc>https://aiacciones.cl/herramientas/</loc><lastmod>2026-12-06</lastmod><priority>0.6</priority></url>\n</urlset>", 1)
        open(p, "w", encoding="utf-8").write(s)
    p = os.path.join(WEB, "llms.txt")
    s = open(p, encoding="utf-8").read()
    if "aiacciones.cl/herramientas/" not in s:
        s = s.replace("- [Quiénes somos]", f"- [Herramientas](https://aiacciones.cl/herramientas/): {DESC} Contiene enlaces de afiliado.\n- [Quiénes somos]", 1)
        open(p, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    pagina()
    legales()
    mapa()
    print("ok: web/herramientas/index.html")
