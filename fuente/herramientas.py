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
# AvaTrade (Daniel, 29-dic-2026): bróker de CFD que se ANUNCIA, no una herramienta que usamos. Enlace y banner de AvaPartner para Chile (affsub1=CHILE).
# La imagen va en web/assets/afiliados/ porque la de tracking.avapartner.com no carga desde fuera (Cloudflare).
AVATRADE_AFF = ("https://tracking.avapartner.com/imp/click/?affid=241033&bannerid=37453&adTheme=827&affsub1=CHILE"
                "&campaign=248923&campaignName=Default%20Campaign&tag=241033")
# URL del iframe del video de AvaPartner (videoId 37595: cuadrado de 360×360, 30 s, en inglés con subtítulos en español). Vacío = no sale ni el video ni su título.
AVATRADE_VIDEO = ("https://tracking.avapartner.com/impression/?affid=241033&videoId=37595&adTheme=827&controls=true&muted=true&autoplay=false"
                  "&affsub1=CHILE&campaign=248923&campaignName=Default%20Campaign&tag=241033")
AVATRADE_RIESGO_PDF = "https://origin.avatrades.net/legal-docs/intl/risk-disclosure/es.pdf"
# Texto literal de la «Declaración de divulgación de riesgos» en español (punto 2.2) de Ava Trade Markets Ltd (BVI), la entidad que atiende a Chile.
AVATRADE_RIESGO = ("Operar con CFD y opciones sobre divisas conlleva riesgos y podría resultar en la pérdida de su capital. "
                   "Estos productos podrían no ser adecuados para todo inversionista. No invierta en este tipo de productos a menos que "
                   "sea plenamente consciente de los riesgos que conllevan.")
CMF = '<a href="https://www.cmfchile.cl" target="_blank" rel="noopener">CMF</a>'

TITULO = "Herramientas para seguir la bolsa"
DESC = ("Herramientas que usa AI Acciones Chile para seguir la Bolsa de Santiago, TradingView y Stock Analysis, "
        "y publicidad de AvaTrade, con avisos de riesgo.")


def enlace(url, programa, ubicacion, contenido, clase=""):
    c = f' class="{clase}"' if clase else ""
    return (f'<a href="{html.escape(url)}"{c} target="_blank" rel="sponsored noopener" '
            f'data-afiliado="{programa}" data-ubicacion="{ubicacion}">{contenido}</a>')


def avatrade():
    riesgo = f'<p class="riesgo"><b>{AVATRADE_RIESGO}</b> Solo para mayores de 18 años.</p>'
    img = ('<img src="../assets/afiliados/avatrade-250x250.jpg" width="250" height="250" '
           'alt="Publicidad de AvaTrade, bróker de CFD" loading="lazy">')
    video = ""
    if AVATRADE_VIDEO:
        video = f"""<div class="prose">
<h3>Mira cómo funciona la plataforma de AvaTrade</h3>
<p>Este video es un anuncio de AvaTrade, no un análisis nuestro.</p>
</div>
<div class="prose"><div class="herr-video"><iframe src="{html.escape(AVATRADE_VIDEO)}" title="Anuncio de AvaTrade: cómo funciona su plataforma" width="360" height="360" scrolling="no" loading="lazy" allow="fullscreen; encrypted-media; picture-in-picture" allowfullscreen></iframe></div></div>
"""
    return f"""<section class="herr" id="avatrade">
<h2>AvaTrade <span class="tag-publi">Publicidad</span></h2>
{riesgo}
<p class="herr-banner">{enlace(AVATRADE_AFF, "avatrade", "banner", img)}</p>
<p>{enlace(AVATRADE_AFF, "avatrade", "boton", "Ir al sitio de AvaTrade", "btn")}</p>
{video}{riesgo}
<div class="prose">
<p>AvaTrade es un bróker que ofrece contratos por diferencia (CFD) sobre divisas, acciones, índices y materias primas. Es un anunciante: no lo usamos para preparar nuestros videos ni fichas, y no tomamos datos de él.</p>
<h3>Qué debes saber antes</h3>
<ul>
<li><b>Con un CFD no compras la acción.</b> Es un contrato sobre la variación de su precio: no eres accionista ni dueño del activo.</li>
<li>Los CFD usan apalancamiento, que amplifica tanto las ganancias como las pérdidas. Puedes perder rápidamente el dinero que deposites.</li>
<li>A los clientes de Chile los atiende Ava Trade Markets Ltd, de las Islas Vírgenes Británicas, regulada por la Comisión de Servicios Financieros de ese territorio (licencia SIBA/L/13/1049). Confirma en el contrato con qué entidad abres la cuenta.</li>
<li>No nos consta que esa entidad esté inscrita ni autorizada en la {CMF} de Chile. Si no lo está, la CMF no la fiscaliza y no tendrías su protección ante un problema. Compruébalo en su sitio antes de abrir una cuenta.</li>
</ul>
<p><a href="{AVATRADE_RIESGO_PDF}" target="_blank" rel="noopener">Declaración de riesgos de AvaTrade en español (PDF)</a></p>
</div>
</section>"""


def cuerpo():
    tv, sa = TRADINGVIEW_AFF, STOCKANALYSIS_AFF
    banner = ('<picture><source media="(min-width: 760px)" srcset="../assets/afiliados/tradingview-728x90.jpg 1x, ../assets/afiliados/tradingview-1456x180.jpg 2x" width="728" height="90">'
              '<img src="../assets/afiliados/tradingview-300x250.jpg" srcset="../assets/afiliados/tradingview-600x500.jpg 2x" width="300" height="250" '
              'alt="TradingView: la manera más rápida de seguir los mercados. Abrir gráfico" loading="lazy"></picture>')
    return f"""<main class="wrap">
<section class="page-head"><p class="eyebrow">Herramientas</p><h1>{TITULO}</h1>
<p class="lede">TradingView y Stock Analysis son las herramientas que usamos para preparar nuestros videos y fichas, y puedes usarlas tú para seguir las acciones de la Bolsa de Santiago. La página incluye además publicidad de AvaTrade, un bróker que no usamos.</p></section>
<p class="publi"><b>Publicidad.</b> Esta página contiene enlaces de afiliado. AI Acciones Chile puede recibir una comisión si contratas un plan pagado de TradingView o Stock Analysis, que son herramientas que usamos, o si abres una cuenta en AvaTrade, que es un bróker que se anuncia aquí y no una herramienta que usamos. Las comisiones no cambian nuestros análisis, y nada de esta página es una recomendación de invertir.</p>
{avatrade()}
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
<li><b>Publicidad:</b> los enlaces de esta página son de afiliado. Ni AvaTrade, ni TradingView ni Stock Analysis han revisado ni patrocinado nuestros videos ni nuestros análisis.</li>
<li><b>No es asesoría:</b> el contenido es informativo y educativo. No es una recomendación de compra o venta de valores ni una asesoría de inversión personalizada. AI Acciones Chile no es un asesor de inversión ni un intermediario de valores, y no está inscrito en la Comisión para el Mercado Financiero ({CMF}) para prestar esos servicios.</li>
<li><b>Revisa quién te presta el servicio:</b> TradingView y Stock Analysis son herramientas de gráficos y datos, no corredoras; AvaTrade sí es un bróker, y opera desde el extranjero. Si abres una cuenta en él, o conectas otro bróker o una plataforma para invertir, comprueba antes en el sitio de la {CMF} que la entidad esté inscrita y autorizada en Chile (por ejemplo, en el registro de corredores de bolsa o en el Registro de Prestadores de Servicios Financieros de la Ley Fintec, Ley N° 21.521) y revisa las alertas de la CMF sobre entidades no autorizadas. Si la entidad opera desde el extranjero y no está inscrita en Chile, la CMF no la fiscaliza.</li>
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
         "inLanguage": "es-CL", "dateModified": "2026-12-29", "isPartOf": {"@id": "https://aiacciones.cl/#website"},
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


def seccion_afiliados(ruta, sec):
    """Reescribe la sección «Enlaces de afiliado» (de su <h2> al siguiente <h2>)."""
    p = os.path.join(WEB, ruta, "index.html")
    s = open(p, encoding="utf-8").read()
    s, n = re.subn(r'<h2 id="afiliados">.*?(?=<h2>)', lambda _: sec + "\n", s, count=1, flags=re.S)
    assert n == 1, f"{ruta}: falta la sección id=afiliados"
    open(p, "w", encoding="utf-8").write(s)


def legales():
    seccion_afiliados("aviso-legal", (
        '<h2 id="afiliados">Enlaces de afiliado y publicidad de AvaTrade</h2>\n<p>La página de <a href="../herramientas/index.html">Herramientas</a> contiene enlaces de afiliado, '
        'marcados como publicidad. Si contratas un plan pagado de TradingView o Stock Analysis desde ellos, AI Acciones Chile puede recibir una comisión, sin costo adicional para ti. '
        'Son herramientas que usamos, y no son corredoras ni asesores inscritos en la '
        f'{CMF}.</p>\n<p>El sitio también muestra publicidad de AvaTrade, un bróker de contratos por diferencia (CFD) que no usamos: podemos recibir una comisión si abres una cuenta '
        'desde nuestros enlaces. No somos representantes de AvaTrade, no recibimos dinero ni órdenes de sus clientes y su publicidad no es una recomendación de invertir. '
        'Los CFD son productos de alto riesgo, solo para mayores de 18 años, y con ellos no se compra el activo. No nos consta que la entidad que atiende a Chile, '
        'Ava Trade Markets Ltd (Islas Vírgenes Británicas), esté inscrita en la CMF.</p>\n<p>Las comisiones no influyen en nuestros análisis. '
        'Si vas a invertir, comprueba antes en el sitio de la CMF que la entidad esté autorizada en Chile.</p>'))
    video = (' El video de AvaTrade se carga desde un servidor externo, que recibe datos técnicos como tu dirección IP y puede usar sus propias cookies.'
             if AVATRADE_VIDEO else "")
    seccion_afiliados("privacidad", (
        '<h2 id="afiliados">Enlaces de afiliado</h2><p>Los enlaces a TradingView, Stock Analysis y AvaTrade llevan nuestro código de afiliado en la dirección, para que la plataforma '
        'sepa que llegas desde AI Acciones Chile. Este sitio no guarda cookies por ellos, y las imágenes de los anuncios están alojadas en nuestro servidor: al hacer clic pasas al sitio '
        'del proveedor (en el caso de AvaTrade, a través de su plataforma de afiliados AvaPartner), que aplica su propia política de privacidad y de cookies.'
        f'{video} Si aceptaste las cookies, Google Analytics cuenta el clic de forma agregada; si no, el modo de consentimiento de Google lo registra sin cookies ni identificadores.</p>'))


def mapa():
    p = os.path.join(WEB, "sitemap.xml")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"(<loc>https://aiacciones.cl/herramientas/</loc><lastmod>)[\d-]+", r"\g<1>2026-12-29", s)
    open(p, "w", encoding="utf-8").write(s)
    p = os.path.join(WEB, "llms.txt")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"(- \[Herramientas\]\(https://aiacciones.cl/herramientas/\): ).*", lambda m: f"{m.group(1)}{DESC} Contiene enlaces de afiliado.", s)
    open(p, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    pagina()
    legales()
    mapa()
    print("ok: web/herramientas/index.html")
