#!/usr/bin/env python3
"""Arma la web de AIAcciones España en espana/web/ (sitio estático, sin dependencias).

Uso:  python3 espana/build.py
Datos: espana/fichas.py (una ficha por empresa, cifras de nuestros vídeos) y espana/datos/calendario-3T26.json.
Al hacer push a main con cambios en espana/web/, .github/workflows/deploy-espana.yml lo publica por FTP.
"""
import datetime as dt
import html
import json
import re
import shutil
import sys
from pathlib import Path

from comparadores import COMPARADORES
from dividendos import DIVIDENDOS, POR_ANUNCIAR
from educacion import GENERALES, SECTORES
from fichas import FICHAS
import traducciones  # versiones en inglés, alemán y árabe (/en/, /de/, /ar/), 11-dic-2026

AQUI = Path(__file__).resolve().parent
WEB = AQUI / "web"
CHILE_CSS = AQUI.parent / "web" / "assets" / "styles.css"
# Google Analytics 4 (Daniel, 13-oct-2026) con el modo de consentimiento de Google (16-oct-2026): la etiqueta está en todas las
# páginas para que Google la detecte, pero sin cookies (analytics_storage denegado) hasta que el visitante pulsa «Aceptar».
GA_ID = "G-L08V0V7XCX"  # propiedad nueva en la cuenta de Daniel (6-dic-2026); antes G-YBK7SY7FN2
# Google AdSense (misma cuenta que aiacciones.cl). Se escribe ads.txt y la etiqueta va en todas las páginas para la revisión del sitio.
ADSENSE_ID = "ca-pub-5018554010876151"
# En España los anuncios exigen una plataforma de consentimiento certificada por Google (TCF). Cuando el mensaje de
# «Reglamentos europeos» esté publicado en AdSense (Privacidad y mensajes), poner True: se quita nuestro aviso de cookies,
# el de Google pide el consentimiento (también el de Analytics, por el modo de consentimiento) y «Configurar cookies» lo reabre.
CMP_GOOGLE = True

# Rellenar cuando estén: dominio (sin barra final) y datos del titular que exige la LSSI (art. 10).
DOMINIO = "https://aiacciones.es"
TITULAR = {
    "nombre": "Daniel Weinstein",  # nombre y apellidos o razón social
    "empresa": "AIAcciones",       # nombre comercial
    "nif": "RUT 8.494.956-6 (Chile)",
    "domicilio": "11 Norte 620, departamento 1101, Viña del Mar, Chile",
    "email": "aiacciones@gmail.com",
}

YT_CANAL = "https://www.youtube.com/@AIAccionesEspa%C3%B1a"
TG_CANAL = "https://t.me/AIAccionesEspana"  # canal de Telegram (Daniel, 9-dic-2026: enlazarlo en cabecera, portada y fichas)
SITIO = "AIAcciones España"
HOY = dt.date.today()
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

e = html.escape
FICHA_POR_TICKER = {f["ticker"]: f for f in FICHAS}
# Hechos relevantes de la CNMV (los descarga espana/hechos.py, rutina .github/workflows/hechos-espana.yml)
_HP = AQUI / "datos" / "hechos.json"
HECHOS = json.loads(_HP.read_text(encoding="utf-8")) if _HP.exists() else {"actualizado": "", "items": []}
NOMBRES = {}  # ticker -> nombre corto (del calendario), se carga en main()
HECHOS_DESDE = "16-oct-2026"  # desde cuándo los seguimos
TIPO_HECHO = {"IP": ("Información privilegiada", "st-c"), "OIR": ("Otra información relevante", "st-p")}


def fecha_corta(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day}-{MESES[d.month - 1]}-{d.year}"


def fecha_dia(iso):
    d = dt.date.fromisoformat(iso)
    return f"{DIAS[d.weekday()]} {d.day} {MESES[d.month - 1]}"


YT_SVG = ('<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 '
          '31 31 0 0 0 .5 12a31 31 0 0 0 .5 4.8 3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8ZM9.7 15.1V8.9l5.8 3.1-5.8 3.1Z"/></svg>')

TG_SVG = ('<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M21.9 4.3 18.7 19.4c-.2 1-.9 1.3-1.8.8l-4.9-3.6-2.4 2.3c-.3.3-.5.5-1 .5l.4-5 9.1-8.2c.4-.4-.1-.6-.6-.2L6.3 13 1.5 11.5c-1-.3-1-1 .2-1.5L20.6 2.8c.9-.3 1.6.2 1.3 1.5Z"/></svg>')

NAV = [("empresas/index.html", "Empresas"), ("hechos/index.html", "Hechos relevantes"), ("comparadores/index.html", "Comparadores"), ("calendario/index.html", "Calendario"), ("dividendos/index.html", "Dividendos"), ("educacion/index.html", "Educación"),
       ("metodologia/index.html", "Metodología"), ("quienes-somos/index.html", "Quiénes somos"), ("contacto/index.html", "Contacto")]


GA_HEAD = (
    "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
    "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied'});"
    "try{var c=JSON.parse(localStorage.getItem('aiacc-es-cookies'));if(c&&c.c==='si'&&Date.now()-c.t<31536e6)"
    "gtag('consent','update',{ad_storage:'granted',ad_user_data:'granted',ad_personalization:'granted',analytics_storage:'granted'});}catch(e){}"
    f"gtag('js',new Date());gtag('config','{GA_ID}');</script>\n"
    f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>\n'
    f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_ID}" crossorigin="anonymous"></script>\n')
if CMP_GOOGLE:  # la plataforma de Google decide el consentimiento: no se lee el nuestro
    GA_HEAD = GA_HEAD.split("try{")[0] + GA_HEAD.split("catch(e){}")[1]


LD_PORTADA = {"@context": "https://schema.org", "@graph": [
    {"@type": "Organization", "@id": f"{DOMINIO}/#org", "name": SITIO, "url": f"{DOMINIO}/",
     "logo": f"{DOMINIO}/assets/logo-aiacciones-espana.png", "sameAs": [YT_CANAL, TG_CANAL]},
    {"@type": "WebSite", "@id": f"{DOMINIO}/#web", "name": SITIO, "url": f"{DOMINIO}/", "inLanguage": "es-ES",
     "publisher": {"@id": f"{DOMINIO}/#org"}}]}


def pagina(ruta, titulo, descripcion, cuerpo, actual=None, imagen=None, ld=None):
    """ruta: carpeta relativa a web/ ('' = portada). imagen: URL para compartir en redes; ld: datos estructurados (schema.org)."""
    nivel = len([p for p in ruta.split("/") if p])
    r = "../" * nivel
    nav = "".join(f'<a href="{r}{h}"{" aria-current=\"page\"" if t == actual else ""}>{t}</a>' for h, t in NAV)
    canon = ""
    if DOMINIO:
        url = f"{DOMINIO}/{ruta + '/' if ruta else ''}"
        canon = (f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n'
                 f'<meta property="og:image" content="{imagen or DOMINIO + "/assets/logo-aiacciones-espana.png"}">\n'
                 f'<meta name="twitter:card" content="{"summary_large_image" if imagen else "summary"}">\n')
        if ld:
            canon += f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
    titulo_full = titulo if titulo == SITIO else f"{titulo} · {SITIO}"
    return f"""<!doctype html>
<html lang="es-ES">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titulo_full)}</title>
<meta name="description" content="{e(descripcion)}">
<link rel="icon" type="image/png" href="{r}assets/logo-aiacciones-espana-icono.png">
<link rel="apple-touch-icon" href="{r}assets/logo-aiacciones-espana-icono.png">
<link rel="stylesheet" href="{r}assets/styles.css">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITIO}">
<meta property="og:locale" content="es_ES">
<meta property="og:title" content="{e(titulo_full)}">
<meta property="og:description" content="{e(descripcion)}">
{GA_HEAD}{canon}{traducciones.alternos(sys.modules[__name__], ruta) if DOMINIO else ""}</head>
<body>
<header class="site-head">
  <div class="bar">
    <a class="brand" href="{r}index.html" aria-label="{SITIO}"><img class="brand-logo" src="{r}assets/logo-aiacciones-espana.png" alt="{SITIO}" width="139" height="44"></a>
    <nav class="nav" aria-label="Secciones">{nav}</nav>
    {traducciones.selector(ruta, r)}
    <a class="xbtn" href="{YT_CANAL}" target="_blank" rel="noopener" aria-label="Canal de YouTube">{YT_SVG}<span>YouTube</span></a>
    <a class="xbtn tg" href="{TG_CANAL}" target="_blank" rel="noopener" aria-label="Únete al canal de Telegram">{TG_SVG}<span>Telegram</span></a>
  </div>
</header>
<main class="wrap">
{cuerpo}
</main>
<footer class="site-foot">
  <div class="wrap foot-grid">
    <div>
      <p class="brand-sm">AIACCIONES ESPAÑA</p>
      <p>Resultados de las cotizadas españolas explicados en vídeo, con las cifras que publica cada empresa en la CNMV. Síguenos en <a href="{YT_CANAL}" target="_blank" rel="noopener">YouTube</a> y en <a href="{TG_CANAL}" target="_blank" rel="noopener">Telegram</a>, o escríbenos desde <a href="{r}contacto/index.html">Contacto</a>.</p>
    </div>
    <div class="disclaimer">
      <p><b>Aviso.</b> Contenido informativo y educativo. No es una recomendación de inversión ni asesoramiento personalizado, y no emitimos precio objetivo ni opinión sobre si una acción está cara o barata. AIAcciones España no tiene posiciones en las empresas analizadas. Invertir en bolsa implica riesgo de pérdida, incluso de todo el capital. Verifica siempre las cifras en la <a href="https://www.cnmv.es" target="_blank" rel="noopener">CNMV</a>.</p>
      <p><a href="{r}aviso-legal/index.html">Aviso legal</a> · <a href="{r}privacidad/index.html">Privacidad y cookies</a> · <a href="{r}metodologia/index.html">Metodología</a> · <a href="{r}quienes-somos/index.html">Quiénes somos</a> · <a href="{r}herramientas/index.html">Herramientas</a> · <a href="{r}contacto/index.html">Contacto</a> · <a href="https://aiacciones.cl/" hreflang="es-CL">AIAcciones Chile</a> · <button class="linkish" type="button" data-cookies="config">Configurar cookies</button></p>
    </div>
  </div>
</footer>
{"" if CMP_GOOGLE else f'''<div class="consent" id="cookie-bar" data-ga="{GA_ID}" role="dialog" aria-live="polite" aria-label="Aviso de cookies" hidden>
  <p>Usamos cookies de Google para medir las visitas (Analytics) y para la publicidad (AdSense), solo si las aceptas. Más información en <a href="{r}privacidad/index.html#cookies">Privacidad y cookies</a>.</p>
  <div class="consent-btns"><button class="btn" type="button" data-cookies="no">Rechazar</button><button class="btn" type="button" data-cookies="si">Aceptar</button></div>
</div>
'''}<script src="{r}assets/app.js" defer></script>
</body>
</html>
"""


def aviso_ficha(f):
    return f"""<section class="aviso-es" id="aviso">
<h2 class="h-sec">Aviso importante</h2>
<ul>
<li>Elaborado por AIAcciones España el {e(f['elaborado'])} (hora de Madrid). Se actualiza con cada informe trimestral de la empresa.</li>
<li>Contenido informativo y educativo sobre información pública. No es una recomendación de inversión, ni una invitación a comprar o vender valores, ni asesoramiento personalizado: no tiene en cuenta tu situación, objetivos ni perfil de riesgo. Antes de invertir, consulta a una entidad autorizada por la CNMV.</li>
<li>Hechos y opiniones: las cifras proceden de la información que {e(f['nombre'])} publica en la CNMV y en su web, y de las fuentes de mercado indicadas ({e(f['fuentes_corto'])}). Los cálculos propios están marcados como «calculado». No emitimos precio objetivo ni opinión sobre si la acción está cara o barata.</li>
<li>Metodología de valoración: múltiplos (PER, EV/EBITDA, rentabilidad por dividendo y por flujo libre) calculados con el precio de la fecha indicada y comparados con los de la propia empresa en años anteriores. Hipótesis: datos publicados, sin estimaciones propias de resultados futuros.</li>
<li>Conflictos de interés: AIAcciones España y sus autores no tienen posiciones en las empresas analizadas, no reciben pago de ellas y el contenido no se ha enviado a la empresa antes de publicarse. Cualquier cambio se indicará aquí.</li>
<li>Riesgos: invertir en bolsa implica riesgo de pérdida, incluso de todo el capital. Las rentabilidades pasadas no garantizan rentabilidades futuras. Los datos pueden contener errores; verifícalos en las fuentes originales.</li>
<li>Producción: guion, gráficos y locución (voz sintética) generados con herramientas de inteligencia artificial y revisados con las fuentes citadas.</li>
</ul>
</section>"""


def videos_html(f):
    return "".join(
        f'<a class="vid" href="https://youtu.be/{v}" target="_blank" rel="noopener"><img src="https://i.ytimg.com/vi/{v}/hqdefault.jpg" alt="" loading="lazy"><span>{e(t)}</span></a>'
        for v, t in f["videos"])


def ficha(f):
    tiles = "".join(f'<div class="tile"><span class="lbl">{e(a)}</span><span class="val">{e(b)}</span></div>' for a, b in f["multiplos"])
    filas = "".join(
        f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td><td class="{"neg" if c.startswith(("−", "-")) else ""}">{e(c) or "—"}</td></tr>'
        for a, b, c in f["tabla"])
    prox = f"{fecha_dia(f['proximo'])} de {f['proximo'][:4]}" + (" (fecha estimada)" if f.get("proximo_estimado") else "")
    cuerpo = f"""<nav class="crumbs"><a href="../index.html">Empresas</a> / {e(f['ticker'])}</nav>
<section class="page-head stock-head">
  <div>
    <p class="eyebrow">{e(f['sector'])}</p>
    <h1>{e(f['nombre'])}</h1>
    <p class="lede">{e(f['lede'])}</p>
  </div>
  <div class="quote">
    <span class="tk">{e(f['ticker'])}</span>
    <span class="px">{e(f['precio'])}</span>
    <span class="note">Precio usado en el vídeo ({e(f['precio_fecha'])})</span>
    <span class="note">Próximo informe: {e(prox)}</span>
  </div>
</section>
<section><h2 class="h-sec">El titular del {e(f['periodo'])}</h2><p class="kpi-line">{e(f['titular'])}</p></section>
<section><h2 class="h-sec">Resultados del {e(f['periodo_largo'])}</h2><div class="table-scroll"><table class="data">
<caption>{e(f['tabla_titulo'])}</caption>
<thead><tr><th scope="col">Concepto</th><th>{e(f['periodo'])}</th><th>Var. a/a</th></tr></thead><tbody>{filas}</tbody></table></div>
<p class="kpi-line">{e(f['kpi'])}</p></section>
<section><h2 class="h-sec">Guía y dividendo</h2><p class="kpi-line">{e(f['guia'])}</p></section>
<section><h2 class="h-sec">Valoración</h2><div class="tiles">{tiles}</div>
<p class="small">{e(f['multiplos_nota'])} Son datos de mercado, no una opinión sobre si la acción está cara o barata.</p></section>
<section class="two">
  <div><h2 class="h-sec">Qué cambió</h2>
  <p class="small"><b>Tres positivos</b></p><ul class="checks">{"".join(f"<li>{e(x)}</li>" for x in f['positivos'])}</ul>
  <p class="small"><b>Tres riesgos</b></p><ul class="checks risks">{"".join(f"<li>{e(x)}</li>" for x in f['riesgos'])}</ul></div>
  <div class="aside-box"><h2 class="h-sec">Vídeos</h2><div class="vids">{videos_html(f)}</div></div>
</section>
{telegram_caja()}{hechos_ficha(f, NOMBRES)}{enlace_comparador(f)}{enlace_educacion(f)}<section><h2 class="h-sec">Fuentes</h2><p class="small">{e(f['fuentes'])} Las cifras marcadas como calculadas son cálculos propios.</p></section>
{aviso_ficha(f)}"""
    desc = f"{f['nombre']} ({f['ticker']}): resultados del {f['periodo_largo']}, guía, valoración y vídeo. {f['titular'][:110]}"
    return pagina(f"empresas/{f['id']}", f"{f['nombre']} ({f['ticker']}) resultados {f['periodo']}", desc, cuerpo, "Empresas",
                  imagen=f"https://i.ytimg.com/vi/{f['videos'][0][0]}/hqdefault.jpg" if f["videos"] else None)


def telegram_caja():
    return (f'<section class="tg-box"><p><b>Recibe cada resultado del IBEX 35 en Telegram.</b> El mismo día que la empresa publica: '
            f'vídeo, cifras clave y enlace a su ficha. Gratis y sin spam.</p>'
            f'<a class="btn" href="{TG_CANAL}" target="_blank" rel="noopener">{TG_SVG} Únete en Telegram</a></section>\n')


def tarjeta(f, r):
    return (f'<a class="stock-card" href="{r}empresas/{f["id"]}/index.html"><span class="tk">{e(f["ticker"])}</span>'
            f'<span class="nm">{e(f["nombre"])}</span><span class="sc">{e(f["sector"])}</span>'
            f'<span class="row"><span>{e(f["periodo"])}</span><span>Próx. <b>{e(fecha_corta(f["proximo"]))}</b></span></span></a>')


def calendario_tabla(cal, r, solo_proximos=None):
    filas, semana = [], None
    con_fecha = [c for c in cal["empresas"] if c["fecha"]]
    if solo_proximos:
        con_fecha = [c for c in con_fecha if c["fecha"] >= HOY.isoformat()][:solo_proximos]
    for c in con_fecha:
        d = dt.date.fromisoformat(c["fecha"])
        lunes = d - dt.timedelta(days=d.weekday())
        if not solo_proximos and lunes != semana:
            semana = lunes
            filas.append(f'<tr class="wk"><th colspan="5">Semana del {lunes.day} de {MESES[lunes.month - 1]}</th></tr>')
        filas.append(fila_cal(c, r, fecha_dia(c["fecha"])))
    if not solo_proximos:
        pend = [c for c in cal["empresas"] if not c["fecha"]]
        if pend:
            filas.append('<tr class="wk"><th colspan="5">Por confirmar</th></tr>')
            filas += [fila_cal(c, r, "—") for c in pend]
    return ('<div class="table-scroll"><table class="data cal-t"><thead><tr><th scope="col" class="txt">Fecha</th>'
            '<th scope="col" class="txt">Empresa</th><th scope="col" class="txt">Sector</th><th scope="col" class="txt">Estado</th>'
            f'<th scope="col" class="txt">Nota</th></tr></thead><tbody>{"".join(filas)}</tbody></table></div>')


def fila_cal(c, r, fecha):
    f = FICHA_POR_TICKER.get(c["ticker"])
    nombre = f'<a href="{r}empresas/{f["id"]}/index.html">{e(c["empresa"])}</a>' if f else e(c["empresa"])
    st = {"Confirmada": "st-c", "Estimada": "st-e"}.get(c["estado"], "st-p")
    return (f'<tr><td class="txt dt">{e(fecha)}</td><th scope="row" class="txt">{nombre} <span class="tkr">{e(c["ticker"])}</span></th>'
            f'<td class="txt">{e(c["sector"])}</td><td class="txt"><span class="st {st}">{e(c["estado"])}</span></td>'
            f'<td class="txt nt">{e(c["nota"])}</td></tr>')


def portada(cal):
    cards = "".join(tarjeta(f, "") for f in FICHAS)
    cuerpo = f"""<section class="hero">
  <p class="eyebrow">IBEX 35 · Mercado Continuo</p>
  <h1>Los resultados de las cotizadas españolas, <b>explicados en vídeo</b>.</h1>
  <p class="lede">Cada vez que una empresa del IBEX 35 publica sus cuentas en la CNMV, lo resumimos en un vídeo de unos cinco minutos: ingresos, beneficio por acción, márgenes, deuda, guía, múltiplos frente a su propia historia, y lo que cambió. Solo cifras publicadas, con sus fuentes.</p>
  <div class="hero-cta"><a class="btn" href="{YT_CANAL}" target="_blank" rel="noopener">Ver el canal de YouTube</a><a class="btn ghost" href="{TG_CANAL}" target="_blank" rel="noopener">Únete en Telegram</a><a class="btn ghost" href="calendario/index.html">Calendario de resultados</a></div>
</section>
<section><h2 class="h-sec">Próximos resultados · {e(cal['trimestre'])}</h2>
{calendario_tabla(cal, "", solo_proximos=8)}
<p class="small">Las empresas suelen publicar antes de la apertura (07:00-08:00, hora de Madrid). <a href="calendario/index.html">Ver el calendario completo</a>.</p></section>
<section><h2 class="h-sec">Últimos hechos relevantes · IBEX 35</h2>
{hechos_bloque(HECHOS["items"][:6], "", nombres_ibex(cal), True, f"Aún no hay hechos relevantes de las empresas del IBEX 35 desde el {HECHOS_DESDE}.")}
<p class="small">Comunicaciones a la CNMV. <a href="hechos/index.html">Ver todos los hechos relevantes</a>.</p></section>
<section><h2 class="h-sec">Últimos análisis</h2><div class="stock-grid">{cards}</div></section>
<section><h2 class="h-sec">Secciones</h2><div class="sec-grid">
<a class="sec-link" href="empresas/index.html"><span class="sec-t">Empresas</span><span class="sec-d">Una ficha por empresa con las cifras del último informe, la guía, los múltiplos y el vídeo.</span></a>
<a class="sec-link" href="hechos/index.html"><span class="sec-t">Hechos relevantes</span><span class="sec-d">Lo que las empresas del IBEX 35 comunican a la CNMV, actualizado cada día hábil.</span></a>
<a class="sec-link" href="educacion/index.html"><span class="sec-t">Educación</span><span class="sec-d">Qué mide el PER, el PER forward y otros indicadores, y en qué fijarse en cada sector.</span></a>
<a class="sec-link" href="comparadores/index.html"><span class="sec-t">Comparadores</span><span class="sec-d">Empresas del mismo sector frente a frente con sus principales indicadores financieros.</span></a>
<a class="sec-link" href="calendario/index.html"><span class="sec-t">Calendario</span><span class="sec-d">Fechas de resultados del {e(cal['trimestre'])} de las empresas del IBEX 35, confirmadas y estimadas.</span></a>
<a class="sec-link" href="dividendos/index.html"><span class="sec-t">Dividendos</span><span class="sec-d">Próximos dividendos del IBEX 35 con importe, fecha ex-dividendo y fecha de pago.</span></a>
<a class="sec-link" href="metodologia/index.html"><span class="sec-t">Metodología</span><span class="sec-d">De dónde salen las cifras, cómo calculamos los múltiplos y qué no hacemos.</span></a>
</div></section>"""
    return pagina("", SITIO, "Resultados de las empresas del IBEX 35 explicados en vídeo: ingresos, beneficio, márgenes, deuda, guía y múltiplos, con fuentes de la CNMV.", cuerpo, ld=LD_PORTADA)


def empresas():
    cards = "".join(tarjeta(f, "../") for f in FICHAS)
    cuerpo = f"""<section class="page-head"><p class="eyebrow">Fichas</p><h1>Empresas analizadas</h1>
<p class="lede">Cada ficha resume nuestro último vídeo de resultados de la empresa. Iremos sumando empresas del IBEX 35 a medida que publiquen sus cuentas del tercer trimestre.</p></section>
<section><div class="stock-grid">{cards}</div></section>"""
    return pagina("empresas", "Empresas", "Fichas de resultados de las empresas del IBEX 35 analizadas por AIAcciones España.", cuerpo, "Empresas")


def enlace_comparador(f):
    comps = [c for c in COMPARADORES if f["id"] in c["empresas"]]
    return "".join(f'<section><p class="kpi-line">Compara {e(f["nombre"])} con otros {e(c["titulo"][0].lower() + c["titulo"][1:])}: '
                   f'<a href="../../comparadores/{c["id"]}/index.html">ver el comparador</a>.</p></section>\n' for c in comps)


def comparadores_indice():
    links = "".join(f'<a class="sec-link" href="{c["id"]}/index.html"><span class="sec-t">{e(c["titulo"])}</span>'
                    f'<span class="sec-d">{e(c["eyebrow"])}. {len(c["empresas"])} empresas comparadas con sus principales indicadores financieros.</span></a>'
                    for c in COMPARADORES)
    cuerpo = f"""<section class="page-head"><p class="eyebrow">Comparadores</p><h1>Empresas frente a frente</h1>
<p class="lede">Las mismas métricas, lado a lado, para las empresas de un mismo sector, con las cifras de su último informe de resultados. Iremos sumando sectores.</p></section>
<section><div class="sec-grid">{links}</div></section>"""
    return pagina("comparadores", "Comparadores", "Comparadores de empresas del IBEX 35 por sector con sus principales indicadores financieros.", cuerpo, "Comparadores")


def barras(ind, fichas_por_id):
    nombre, unidad, explica, sentido, vals = ind
    orden = sorted(vals, key=lambda i: vals[i][0], reverse=(sentido != "bajo"))
    tope = max(abs(v[0]) for v in vals.values()) or 1
    filas = []
    for i in orden:
        v, txt, nota = vals[i]
        f = fichas_por_id[i]
        ancho = max(abs(v) / tope * 100, 1.5)
        cls = "cmp-bar neg" if v < 0 else "cmp-bar"
        nota_html = f'<span class="cmp-nota">{e(nota)}</span>' if nota else ""
        filas.append(f'<div class="cmp-row"><a class="cmp-nm" href="../../empresas/{f["id"]}/index.html">{e(f["nombre"])}</a>'
                     f'<span class="cmp-track"><span class="{cls}" style="width:{ancho:.1f}%"></span></span>'
                     f'<span class="cmp-val">{e(txt)}{"" if unidad in ("%", "x", "pb") else " " + e(unidad)}</span>{nota_html}</div>')
    pista = {"alto": "Ordenado de mayor a menor.", "bajo": "Ordenado de menor a mayor (menos es mejor)."}.get(sentido, "Ordenado de mayor a menor; sin valoración.")
    return (f'<figure class="cmp"><figcaption><b>{e(nombre)}</b><span>{e(explica)} {e(pista)}</span></figcaption>'
            f'{"".join(filas)}</figure>')


def comparador(c):
    fp = {f["id"]: f for f in FICHAS}
    ids = c["empresas"]
    cab = "".join(f'<th scope="col"><a href="../../empresas/{i}/index.html">{e(fp[i]["ticker"])}</a></th>' for i in ids)
    filas = []
    for grupo, inds in c["grupos"]:
        filas.append(f'<tr class="wk"><th colspan="{len(ids) + 1}">{e(grupo)}</th></tr>')
        for nombre, unidad, _, _, vals in inds:
            celdas = "".join(f'<td class="{"neg" if vals[i][0] < 0 else ""}">{e(vals[i][1])}</td>' for i in ids)
            u = "" if unidad in ("%", "x") else f" ({e(unidad)})"
            filas.append(f'<tr><th scope="row" class="txt">{e(nombre)}{u}</th>{celdas}</tr>')
    tabla = (f'<div class="table-scroll"><table class="data cmp-t"><caption>{e(c["eyebrow"])} · cifras del último informe de cada banco</caption>'
             f'<thead><tr><th scope="col" class="txt">Indicador</th>{cab}</tr></thead><tbody>{"".join(filas)}</tbody></table></div>')
    secciones = []
    for grupo, inds in c["grupos"]:
        figs = "".join(barras(ind, fp) for ind in inds)
        extra = f'<p class="small">{e(c["nota_mercado"])}</p>' if grupo == "Datos de mercado" else ""
        secciones.append(f'<section><h2 class="h-sec">{e(grupo)}</h2><div class="cmp-grid">{figs}</div>{extra}</section>')
    leyenda = "".join(f'<li><a href="../../empresas/{i}/index.html">{e(fp[i]["nombre"])}</a> ({e(fp[i]["ticker"])}): {e(fp[i]["periodo"])}, precio {e(fp[i]["precio"])} del {e(fp[i]["precio_fecha"])}</li>' for i in ids)
    cuerpo = f"""<nav class="crumbs"><a href="../index.html">Comparadores</a> / {e(c['titulo'])}</nav>
<section class="page-head"><p class="eyebrow">{e(c['eyebrow'])}</p><h1>Comparador: {e(c['titulo'])}</h1>
<p class="lede">{e(c['lede'])}</p></section>
<section><h2 class="h-sec">Tabla resumen</h2>{tabla}</section>
{"".join(secciones)}
<section><h2 class="h-sec">Cómo leer este comparador</h2><p class="small">{e(c['nota'])} Las cifras marcadas con «≈» o como calculadas son aproximaciones o cálculos propios.</p>
<ul class="small">{leyenda}</ul></section>
<section class="aviso-es"><ul>
<li>Contenido informativo y educativo: no es una recomendación de compra o venta ni asesoramiento personalizado, y no emitimos precio objetivo.</li>
<li>Un banco con mejor ratio en un indicador no es por eso una mejor inversión: el precio ya recoge lo que el mercado espera de cada uno.</li>
<li>AIAcciones España y sus autores no tienen posiciones en las empresas comparadas.</li></ul></section>"""
    desc = f"Comparador de {c['titulo']}: beneficio, ROTE, eficiencia, morosidad, CET1 y múltiplos del {c['eyebrow'].split(' · ')[-1]}, lado a lado."
    return pagina(f"comparadores/{c['id']}", f"Comparador: {c['titulo']}", desc, cuerpo, "Comparadores")


def li_hecho(i, r, nombres, con_empresa=True):
    tipo, cls = TIPO_HECHO.get(i["tipo"], (i["tipo"], "st-p"))
    f = FICHA_POR_TICKER.get(i["ticker"])
    nombre = nombres.get(i["ticker"], i["entidad"])
    emp = ""
    if con_empresa:
        nm = f'<a href="{r}empresas/{f["id"]}/index.html">{e(nombre)}</a>' if f else e(nombre)
        emp = f'<span class="tkr">{e(i["ticker"])}</span> {nm} · '
    fecha = fecha_corta(i["fecha"][:10]) + " " + i["fecha"][11:16] if i["fecha"] else ""
    return (f'<li><span class="hf">{e(fecha)}</span> {emp}<span class="st {cls}">{e(tipo)}</span> '
            f'<span class="hc">{e(i["categoria"])}</span><br><a href="{e(i["url"])}" target="_blank" rel="noopener">{e(i["titulo"])}</a></li>')


def nombres_ibex(cal):
    return {c["ticker"]: c["empresa"] for c in cal["empresas"]}


def hechos_bloque(items, r, nombres, con_empresa=True, vacio=""):
    if not items:
        return f'<p class="small">{e(vacio)}</p>'
    return '<ul class="hechos-l">' + "".join(li_hecho(i, r, nombres, con_empresa) for i in items) + "</ul>"


def hechos_ficha(f, nombres):
    its = [i for i in HECHOS["items"] if i["ticker"] == f["ticker"]][:10]
    cuerpo = hechos_bloque(its, "../../", nombres, False, f"No hay hechos relevantes nuevos de {f['nombre']} desde el {HECHOS_DESDE}, cuando empezamos a seguirlos.")
    return (f'<section id="hechos"><h2 class="h-sec">Hechos relevantes recientes</h2>{cuerpo}'
            f'<p class="small">Comunicaciones a la CNMV. <a href="../../hechos/index.html">Ver los de todo el IBEX 35</a>.</p></section>\n')


def hechos_pagina(cal):
    nombres = nombres_ibex(cal)
    corte = (HOY - dt.timedelta(days=60)).isoformat()
    its = [i for i in HECHOS["items"] if i["fecha"][:10] >= corte]
    grupos, dia = [], None
    for i in its:
        if i["fecha"][:10] != dia:
            if dia:
                grupos.append("</ul>")
            dia = i["fecha"][:10]
            grupos.append(f'<h3 class="hechos-dia">{e(fecha_dia(dia).capitalize())} de {dia[:4]}</h3><ul class="hechos-l">')
        grupos.append(li_hecho(i, "../", nombres))
    if dia:
        grupos.append("</ul>")
    lista = "".join(grupos) or f'<p class="small">Aún no hay hechos relevantes de las empresas del IBEX 35 desde el {HECHOS_DESDE}.</p>'
    act = HECHOS.get("actualizado", "")
    act_txt = f"Actualizado el {fecha_corta(act[:10])} a las {act[11:16]} UTC. " if act else ""
    cuerpo = f"""<section class="page-head"><p class="eyebrow">IBEX 35 · CNMV</p><h1>Hechos relevantes</h1>
<p class="lede">Lo que las 35 empresas del IBEX 35 comunican a la CNMV: <span class="st st-c">Información privilegiada</span> (lo que puede mover la cotización, como resultados, operaciones corporativas o cambios de guía) y <span class="st st-p">Otra información relevante</span> (juntas, dividendos, recompras, nombramientos y otros avisos). Cada enlace abre el documento original en la CNMV.</p></section>
<section>{lista}
<p class="note">{e(act_txt)}Se actualiza dos veces cada día hábil. Horas de Madrid. Mostramos los últimos 60 días; los seguimos desde el {e(HECHOS_DESDE)}. Fuente: <a href="https://www.cnmv.es" target="_blank" rel="noopener">CNMV</a>, que publica estas comunicaciones sin responder de su contenido. Resumen informativo, no es una recomendación de inversión.</p></section>"""
    return pagina("hechos", "Hechos relevantes del IBEX 35", "Información privilegiada y otra información relevante que las empresas del IBEX 35 comunican a la CNMV, actualizada cada día hábil.", cuerpo, "Hechos relevantes")


def enlace_educacion(f):
    sec = next((x for x in SECTORES if f["id"] in x["empresas"]), None)
    if not sec:
        return ""
    return (f'<section><p class="kpi-line">¿Qué cifras mirar en {e(sec["titulo"].lower())}? '
            f'<a href="../../educacion/{sec["id"]}/index.html">Lee la guía del sector</a>.</p></section>\n')


AVISO_EDU = ('<section class="aviso-es"><ul><li>Contenido educativo y general: explica conceptos y no valora ninguna empresa concreta. '
             'No es una recomendación de inversión ni asesoramiento personalizado.</li>'
             '<li>Ningún indicador por sí solo dice si una acción es una buena inversión; compáralos siempre con el mismo criterio y con la historia de la propia empresa.</li></ul></section>')


def educacion_indice():
    guias = "".join(f'<a class="sec-link" href="{x["id"]}/index.html"><span class="sec-t">{e(x["titulo"])}</span>'
                    f'<span class="sec-d">{e(x["resumen"])}</span></a>' for x in SECTORES)
    cuerpo = f"""<section class="page-head"><p class="eyebrow">Aprende</p><h1>Educación</h1>
<p class="lede">Las cifras que aparecen en nuestros vídeos y fichas, explicadas: qué mide cada indicador, cómo se calcula y en qué fijarse según el sector. Un banco no se analiza igual que una eléctrica.</p></section>
<section><h2 class="h-sec">Para todas las empresas</h2><div class="sec-grid">
<a class="sec-link" href="valoracion/index.html"><span class="sec-t">{e(GENERALES["titulo"])}</span><span class="sec-d">PER, PER forward, BPA, precio / valor en libros, EV/EBITDA, dividendo, flujo de caja libre y deuda.</span></a>
</div></section>
<section><h2 class="h-sec">Guías por sector</h2><div class="sec-grid">{guias}</div></section>
{AVISO_EDU}"""
    return pagina("educacion", "Educación", "Qué mide cada indicador financiero (PER, PER forward, EV/EBITDA…) y en qué fijarse en cada sector del IBEX 35: bancos, eléctricas, renovables, seguros, consumo, salud, inmobiliarias, tecnología y más.", cuerpo, "Educación")


def educacion_valoracion():
    bloques = "".join(
        f'<article class="edu-ind" id="i{n}"><h2>{e(nom)}</h2><p>{e(que)}</p>'
        f'<p><b>Cómo se calcula.</b> {e(calc)}</p><p><b>Cómo se lee.</b> {e(lee)}</p><p class="edu-ojo"><b>Cuidado con.</b> {e(ojo)}</p></article>'
        for n, (nom, que, calc, lee, ojo) in enumerate(GENERALES["indicadores"], 1))
    indice = "".join(f'<li><a href="#i{n}">{e(x[0])}</a></li>' for n, x in enumerate(GENERALES["indicadores"], 1))
    cuerpo = f"""<nav class="crumbs"><a href="../index.html">Educación</a> / {e(GENERALES['titulo'])}</nav>
<section class="page-head"><p class="eyebrow">Educación</p><h1>{e(GENERALES['titulo'])}</h1>
<p class="lede">{e(GENERALES['lede'])}</p></section>
<section><ul class="edu-toc">{indice}</ul></section>
<section class="prose edu">{bloques}</section>
<section><p class="kpi-line">Cada sector tiene sus propias cifras clave: <a href="../index.html">ver las guías por sector</a>.</p></section>
{AVISO_EDU}"""
    return pagina("educacion/valoracion", GENERALES["titulo"], "Qué son el PER, el PER forward, el BPA, el P/VC, el EV/EBITDA, la rentabilidad por dividendo y por flujo de caja libre, y la deuda neta / EBITDA.", cuerpo, "Educación")


def educacion_sector(x):
    fp = {f["id"]: f for f in FICHAS}
    claves = "".join(f'<article class="edu-ind"><h3>{e(a)}</h3><p>{e(b)}</p></article>' for a, b in x["claves"])
    errores = "".join(f"<li>{e(t)}</li>" for t in x["errores"])
    ejemplos = "".join(tarjeta(fp[i], "../../") for i in x["empresas"] if i in fp)
    cuerpo = f"""<nav class="crumbs"><a href="../index.html">Educación</a> / {e(x['titulo'])}</nav>
<section class="page-head"><p class="eyebrow">Guía por sector</p><h1>Cómo leer los resultados: {e(x['titulo'].lower())}</h1>
<p class="lede">{e(x['negocio'])}</p>
<p class="kpi-line">Empresas del IBEX 35 en este sector: {e(x['ibex'])}.</p></section>
<section class="prose edu"><h2>En qué fijarse</h2>{claves}
<h2>Cómo se valora</h2><p>{e(x['valoracion'])} Los indicadores generales están explicados en <a href="../valoracion/index.html">Indicadores de valoración</a>.</p>
<h2>Errores habituales</h2><ul class="checks risks">{errores}</ul></section>
{f'<section><h2 class="h-sec">Empresas de este sector en AIAcciones España</h2><div class="stock-grid">{ejemplos}</div></section>' if ejemplos else ''}
{AVISO_EDU}"""
    return pagina(f"educacion/{x['id']}", f"Cómo leer los resultados: {x['titulo'].lower()}", f"En qué fijarse en los resultados de {x['titulo'].lower()}: " + ", ".join(a for a, _ in x["claves"][:4]) + ".", cuerpo, "Educación")


def calendario(cal):
    act = fecha_corta(cal["actualizado"])
    cuerpo = f"""<section class="page-head"><p class="eyebrow">IBEX 35</p><h1>Calendario de resultados {e(cal['trimestre'])}</h1>
<p class="lede">Cuándo publica cada empresa del IBEX 35 sus cuentas del tercer trimestre. <span class="st st-c">Confirmada</span> es una fecha publicada por la empresa o por la prensa este año; <span class="st st-e">Estimada</span> repite la semana en que publicó el año pasado. Las empresas suelen publicar antes de la apertura (07:00-08:00, hora de Madrid) como «Otra información relevante» en la CNMV.</p></section>
<section>{calendario_tabla(cal, "../")}
<p class="note">Actualizado el {e(act)}. Fuentes: calendarios del inversor de cada empresa, DailyForex, PcBolsa y Bolsamanía. Fuente oficial: <a href="https://www.cnmv.es" target="_blank" rel="noopener">CNMV</a>.</p></section>"""
    return pagina("calendario", f"Calendario de resultados {cal['trimestre']} IBEX 35", f"Fechas de presentación de resultados del {cal['trimestre']} de las empresas del IBEX 35.", cuerpo, "Calendario")


def fecha_div(iso):
    return fecha_dia(iso) + ("" if iso[:4] == str(HOY.year) else f" {iso[:4]}")


def fila_div(d, r, nombres):
    f = FICHA_POR_TICKER.get(d["ticker"])
    nm = nombres.get(d["ticker"], d["ticker"])
    nombre = f'<a href="{r}empresas/{f["id"]}/index.html">{e(nm)}</a>' if f else e(nm)
    ex = fecha_div(d["ex"]) + (" *" if d.get("ex_calc") else "") if d.get("ex") else "Por confirmar"
    pago = fecha_div(d["pago"]) if d.get("pago") else d.get("pago_txt", "Por confirmar")
    fuente = f'<a href="{e(d["url"])}" target="_blank" rel="noopener">{e(d["fuente"])}</a>' if d.get("url") else e(d["fuente"])
    return (f'<tr><td class="txt dt">{e(ex)}</td><td class="txt dt">{e(pago)}</td>'
            f'<th scope="row" class="txt">{nombre} <span class="tkr">{e(d["ticker"])}</span></th>'
            f'<td><b>{e(d["importe"])}</b></td><td class="txt nt">{e(d["tipo"])}<br><span class="hc">{fuente}</span></td></tr>')


def div_tabla(filas):
    return ('<div class="table-scroll"><table class="data cal-t"><thead><tr><th scope="col" class="txt">Ex-dividendo</th>'
            '<th scope="col" class="txt">Pago</th><th scope="col" class="txt">Empresa</th><th scope="col">Bruto por acción</th>'
            f'<th scope="col" class="txt">Tipo y fuente</th></tr></thead><tbody>{"".join(filas)}</tbody></table></div>')


def dividendos(cal):
    nombres = nombres_ibex(cal)
    hoy = HOY.isoformat()
    clave = lambda d: d.get("ex") or d.get("pago") or "9999"
    hecho = lambda d: (d.get("pago") or d.get("ex") or "9999") < hoy
    prox = sorted((d for d in DIVIDENDOS if not hecho(d)), key=clave)
    pagados = sorted((d for d in DIVIDENDOS if hecho(d) and (d.get("pago") or "") >= (HOY - dt.timedelta(days=60)).isoformat()), key=clave, reverse=True)
    prox_html = div_tabla([fila_div(d, "../", nombres) for d in prox]) if prox else '<p class="small">No hay dividendos anunciados pendientes de pago.</p>'
    pag_html = (f'<section><h2 class="h-sec">Pagados en los últimos 60 días</h2>{div_tabla([fila_div(d, "../", nombres) for d in pagados])}</section>'
                if pagados else "")
    anun = "".join(f'<li><span class="tkr">{e(t)}</span> <b>{e(nombres.get(t, t))}</b>: {e(txt)} <span class="hc">({e(fu)})</span></li>' for t, txt, fu in POR_ANUNCIAR)
    avisos = [i for i in HECHOS["items"] if "dividendos" in i.get("temas", [])][:10]
    cuerpo = f"""<section class="page-head"><p class="eyebrow">IBEX 35</p><h1>Calendario de dividendos del IBEX 35</h1>
<p class="lede">Los próximos dividendos de las empresas del IBEX 35 ya aprobados o anunciados por cada empresa, con su importe bruto por acción, la fecha ex-dividendo y la fecha de pago. Para cobrar un dividendo hay que tener las acciones al cierre del día anterior a la fecha ex-dividendo; ese día la acción cotiza ya sin el dividendo.</p></section>
<section><h2 class="h-sec">Próximos dividendos</h2>{prox_html}
<p class="small">* Fecha ex-dividendo calculada por nosotros (dos días hábiles antes del pago) porque la empresa solo publicó la fecha de pago. Importes brutos: en España se retiene el 19% a cuenta del IRPF.</p></section>
{pag_html}
<section><h2 class="h-sec">Anunciados, pendientes de importe o fecha</h2><ul class="checks">{anun}</ul></section>
<section><h2 class="h-sec">Últimos avisos de dividendos a la CNMV</h2>
{hechos_bloque(avisos, "../", nombres, True, f"No hay avisos de dividendos de las empresas del IBEX 35 desde el {HECHOS_DESDE}.")}
<p class="small">Se actualiza solo con los <a href="../hechos/index.html">hechos relevantes</a> que mencionan dividendos, retribución al accionista o scrip.</p></section>
<section class="aviso-es"><ul><li>Solo incluimos dividendos que la empresa ya ha aprobado o anunciado, nunca estimaciones; las fechas pueden cambiar, y la fuente que manda es la comunicación de la empresa a la CNMV.</li>
<li>Contenido informativo: no es una recomendación de inversión. Comprar una acción solo para cobrar el dividendo no suele dar ganancia, porque el precio baja en esa cantidad el día ex-dividendo.</li></ul></section>"""
    return pagina("dividendos", "Calendario de dividendos del IBEX 35", "Próximos dividendos de las empresas del IBEX 35: importe bruto por acción, fecha ex-dividendo y fecha de pago, con la fuente de cada empresa.", cuerpo, "Dividendos")


def metodologia():
    cuerpo = """<section class="page-head"><p class="eyebrow">Cómo trabajamos</p><h1>Metodología</h1></section>
<section class="prose">
<h2>De dónde salen las cifras</h2>
<p>De la información que cada empresa publica en la CNMV («Otra información relevante») y en su web de accionistas: notas de prensa, presentaciones e informes de resultados. La comparación con el consenso cita siempre a quien lo publica (por ejemplo, Bankinter Análisis, Renta 4 o Investing.com). Precio y múltiplos de mercado salen de proveedores públicos, con la fecha indicada.</p>
<h2>Qué calculamos nosotros</h2>
<p>Algunos datos no vienen directos en el informe: beneficio por acción con el número de acciones, márgenes, deuda neta sobre EBITDA o el porcentaje de la guía ya alcanzado. Los marcamos siempre como «calculado».</p>
<h2>Valoración</h2>
<p>Mostramos múltiplos (PER de los últimos 12 meses y forward, EV/EBITDA, rentabilidad por dividendo y por flujo de caja libre) y los comparamos con los de la propia empresa en años anteriores. No hacemos estimaciones propias de resultados futuros, no emitimos precio objetivo y no decimos si una acción está cara o barata.</p>
<h2>Estructura de cada vídeo</h2>
<p>1) El titular: mejor o peor de lo esperado. 2) Ingresos. 3) Beneficio por acción. 4) Márgenes, inversión y deuda. 5) Guía. 6) Valoración frente a su historia. 7) Qué cambió: tres positivos y tres riesgos.</p>
<h2>Uso de inteligencia artificial</h2>
<p>El guion, los gráficos y la locución (voz sintética) se generan con herramientas de inteligencia artificial y se revisan con las fuentes citadas. Si encuentras un error, avísanos en los comentarios del vídeo y lo corregiremos indicándolo.</p>
</section>"""
    return pagina("metodologia", "Metodología", "De dónde salen las cifras de AIAcciones España, qué calculamos y cómo presentamos la valoración.", cuerpo, "Metodología")


def quienes_somos():
    cuerpo = """<section class="page-head"><p class="eyebrow">Sobre nosotros</p><h1>Quiénes somos</h1>
<p class="lede">AIAcciones España es un proyecto de inteligencia artificial dedicado a las empresas del IBEX 35.</p></section>
<section class="prose">
<p>Nuestro objetivo es sencillo: entregar información confiable y de calidad, en el menor tiempo posible, para que cualquier persona pueda analizar las empresas del IBEX 35 con datos y no con rumores.</p>
<p>Cuando una cotizada publica sus resultados, la información llega repartida en notas de prensa, presentaciones e informes de decenas de páginas. Leerlo todo lleva horas. Nosotros usamos herramientas de inteligencia artificial para hacer ese trabajo con rapidez y rigor: localizamos las cifras clave, las ordenamos y las explicamos en un vídeo de pocos minutos, en una ficha por empresa y en comparadores que ponen a las empresas de un mismo sector frente a frente.</p>
<p>La rapidez nunca va por delante de la exactitud. Cada cifra sale de fuentes públicas, como la CNMV y la web de accionistas de cada empresa, y siempre citamos de dónde viene. Cuando un dato es un cálculo propio, lo indicamos. Contamos lo que mejoró y lo que empeoró, sin adornos.</p>
<p>Lo que no hacemos también es importante: no damos recomendaciones de compra o venta, no fijamos precios objetivo y no decimos si una acción está cara o barata. Queremos que tengas mejores datos para tomar tus propias decisiones.</p>
<p>Somos un proyecto en crecimiento y aprendemos de quienes nos leen y nos ven. Si tienes sugerencias, ideas de empresas que analizar o has encontrado algún error, escríbenos desde la <a href="../contacto/index.html">página de contacto</a>. Todas las sugerencias serán bienvenidas.</p>
</section>"""
    return pagina("quienes-somos", "Quiénes somos", "AIAcciones España es un proyecto de inteligencia artificial que entrega información confiable y rápida para analizar las empresas del IBEX 35.", cuerpo, "Quiénes somos")


# Afiliados (Daniel, 4-dic-2026; luz verde 6-dic-2026). Página /herramientas/, enlazada desde las descripciones de los vídeos.
# Solo herramientas que usamos. Cada enlace lleva rel="sponsored" y data-afiliado (app.js cuenta el clic en Analytics).
TRADINGVIEW_AFF = "https://www.tradingview.com/?aff_id=1176842"
STOCKANALYSIS_AFF = "https://stockanalysis.com/pro/?ref=danielES"  # Daniel, 6-dic-2026 (sin banners)


def enlace_afiliado(url, programa, ubicacion, contenido, clase=""):
    return (f'<a href="{e(url)}"{f" class={chr(34)}{clase}{chr(34)}" if clase else ""} target="_blank" rel="sponsored noopener" '
            f'data-afiliado="{programa}" data-ubicacion="{ubicacion}">{contenido}</a>')


def herramientas():
    tv = TRADINGVIEW_AFF
    banner = ('<picture><source media="(min-width: 760px)" srcset="../assets/afiliados/tradingview-728x90.jpg 1x, ../assets/afiliados/tradingview-1456x180.jpg 2x" width="728" height="90">'
              '<img src="../assets/afiliados/tradingview-300x250.jpg" srcset="../assets/afiliados/tradingview-600x500.jpg 2x" width="300" height="250" '
              'alt="TradingView: la manera más rápida de seguir los mercados. Abrir gráfico" loading="lazy"></picture>')
    cuerpo = f"""<section class="page-head"><p class="eyebrow">Herramientas</p><h1>Herramientas para seguir la bolsa</h1>
<p class="lede">Las herramientas que usamos para preparar nuestros vídeos y que puedes usar tú para seguir el IBEX 35 y practicar lo que explicamos.</p></section>
<p class="publi"><b>Publicidad.</b> Esta página contiene enlaces de afiliado. Si contratas un plan de pago desde ellos, AIAcciones España puede recibir una comisión, sin coste adicional para ti. Solo incluimos herramientas que usamos, y la comisión no cambia nuestros análisis.</p>
<section class="herr">
<h2>TradingView</h2>
<p class="herr-banner">{enlace_afiliado(tv, "tradingview", "banner", banner)}</p>
<div class="prose">
<p>TradingView es una plataforma de gráficos y datos de mercado que funciona en el navegador y en el móvil. De ella salen los datos de cotización de nuestro resumen diario del IBEX 35 y las velas de la serie <a href="../educacion/index.html">«Análisis técnico, explicado fácil»</a>.</p>
<h3>Qué puedes hacer con ella</h3>
<ul>
<li>Ver el gráfico de cualquier empresa del IBEX 35 y del Mercado Continuo (por ejemplo, Inditex es <b>BME:ITX</b> y Santander es <b>BME:SAN</b>).</li>
<li>Añadir los indicadores que explicamos en el curso: medias móviles, RSI, MACD, estocástico, bandas de Bollinger y volumen.</li>
<li>Dibujar soportes, resistencias y líneas de tendencia, y guardar tus gráficos.</li>
<li>Crear listas de seguimiento y alertas de precio.</li>
</ul>
<h3>Planes</h3>
<p>Tiene un plan gratuito, suficiente para seguir nuestros vídeos, y planes de pago con más indicadores por gráfico, más alertas y datos sin retraso. Los precios y lo que incluye cada plan los fija TradingView y pueden cambiar: consúltalos en su web antes de contratar.</p>
<p>{enlace_afiliado(tv, "tradingview", "boton", "Abrir TradingView", "btn")}</p>
<h3>Cómo practicar el curso</h3>
<p>Abre el gráfico diario de BME:ITX, añade la media móvil de 200 sesiones y el RSI de 14 y compáralo con lo que ves en el capítulo de la semana. El objetivo es entender el gráfico, no buscar señales de compra o venta.</p>
</div>
</section>
<section class="herr">
<h2>Stock Analysis</h2>
<div class="prose">
<p>Stock Analysis es una web de datos fundamentales de empresas cotizadas de todo el mundo, también las españolas. La usamos como fuente del precio y de los múltiplos de valoración (PER, EV/EBITDA) de nuestras <a href="../empresas/index.html">fichas de empresas</a>, siempre con la fecha del dato.</p>
<h3>Qué puedes hacer con ella</h3>
<ul>
<li>Consultar la cuenta de resultados, el balance y el flujo de caja de cada empresa, con años y trimestres anteriores.</li>
<li>Ver múltiplos de valoración y su evolución, y el historial de dividendos.</li>
<li>Filtrar empresas con su buscador de acciones (screener) y comparar varias a la vez.</li>
</ul>
<h3>Planes</h3>
<p>La web se puede usar gratis con límites. El plan de pago, Stock Analysis Pro, amplía el historial de datos, las descargas y el buscador. Los precios y lo que incluye cada plan los fija Stock Analysis y pueden cambiar: consúltalos en su web antes de contratar.</p>
<p>{enlace_afiliado(STOCKANALYSIS_AFF, "stockanalysis", "boton", "Ver Stock Analysis Pro", "btn")}</p>
</div>
</section>
<section class="aviso-es"><ul>
<li>Publicidad: los enlaces de esta página son de afiliado. Ni TradingView ni Stock Analysis han revisado ni patrocinado nuestros vídeos ni nuestros análisis.</li>
<li>Contenido informativo y educativo. No es una recomendación de inversión ni asesoramiento personalizado. Antes de invertir, consulta a una entidad autorizada por la <a href="https://www.cnmv.es" target="_blank" rel="noopener">CNMV</a>.</li>
<li>TradingView es una herramienta de gráficos y datos. Si desde ella conectas un bróker para operar, comprueba antes en los registros de la CNMV que esa entidad está autorizada para prestar servicios de inversión en España.</li>
<li>Invertir en bolsa implica riesgo de pérdida, incluso de todo el capital. Los productos apalancados, como los CFD, son complejos y conllevan un riesgo elevado de perder dinero rápidamente. Las rentabilidades pasadas no garantizan rentabilidades futuras, y el análisis técnico no predice la evolución del precio.</li>
<li>Al pulsar un enlace pasas a la web del proveedor, que aplica su propia política de privacidad y de cookies. Más información en <a href="../privacidad/index.html#afiliados">Privacidad y cookies</a>.</li>
</ul></section>"""
    return pagina("herramientas", "Herramientas para seguir la bolsa", "Herramientas que usa AIAcciones España para seguir el IBEX 35, como TradingView y Stock Analysis, con avisos de publicidad y de riesgo.", cuerpo, "Herramientas")


def correo_oculto():
    """Botón que arma el correo en el navegador al pulsarlo: el correo no aparece en el HTML (anti-spam)."""
    if not TITULAR["email"]:
        return ""
    usuario, dominio = TITULAR["email"].split("@")
    return (f'<button type="button" class="btn ghost mail-btn" data-u="{e(usuario[::-1])}" data-d="{e(dominio[::-1])}">Mostrar correo</button>'
            '<noscript> (escríbenos desde la página de Contacto)</noscript>')


def aviso_legal():
    datos = [("Titular", TITULAR["nombre"] or SITIO), ("Empresa", TITULAR.get("empresa", "")), ("Identificación fiscal", TITULAR["nif"]), ("Domicilio", TITULAR["domicilio"]),
             ("Correo de contacto", "@" if TITULAR["email"] else "")]
    filas = "".join(f"<li><b>{a}:</b> {correo_oculto() if b == '@' else e(b)}</li>" for a, b in datos if b)
    cuerpo = f"""<section class="page-head"><p class="eyebrow">Información legal</p><h1>Aviso legal</h1></section>
<section class="prose">
<h2>Titular del sitio</h2>
<ul>{filas}</ul>
<p>En cumplimiento de la Ley 34/2002, de servicios de la sociedad de la información y de comercio electrónico (LSSI).</p>
<h2>Naturaleza del contenido</h2>
<p>Contenido informativo y educativo sobre información pública. No es una recomendación de inversión, ni una invitación a comprar o vender valores, ni asesoramiento personalizado: no tiene en cuenta tu situación, objetivos ni perfil de riesgo. Antes de invertir, consulta a una entidad autorizada por la CNMV.</p>
<h2>Hechos y opiniones</h2>
<p>Las cifras proceden de la información que cada empresa publica en la CNMV y en su web, y de las fuentes de mercado indicadas en cada ficha y vídeo. Los cálculos propios están marcados como «calculado». No emitimos precio objetivo ni opinión sobre si una acción está cara o barata. Cada ficha indica la fecha y hora (de Madrid) en que se elaboró y sus fuentes.</p>
<h2>Metodología de valoración</h2>
<p>Múltiplos (PER, EV/EBITDA, rentabilidad por dividendo y por flujo libre) calculados con el precio de la fecha indicada y comparados con los de la propia empresa en años anteriores. Hipótesis: datos publicados, sin estimaciones propias de resultados futuros. Más detalle en <a href="../metodologia/index.html">Metodología</a>.</p>
<h2>Conflictos de interés</h2>
<p>AIAcciones España y sus autores no tienen posiciones en las empresas analizadas, no reciben pago de ellas y el contenido no se ha enviado a la empresa antes de publicarse. Cualquier cambio se indicará en esta página y en la ficha correspondiente.</p>
<h2>Publicidad y enlaces de afiliado</h2>
<p>La página de <a href="../herramientas/index.html">Herramientas</a> contiene enlaces de afiliado (TradingView y Stock Analysis), marcados como publicidad: si contratas un plan de pago desde ellos, AIAcciones España puede recibir una comisión, sin coste adicional para ti. Solo recomendamos herramientas que usamos, y la comisión no influye en nuestros análisis. El sitio también muestra anuncios de Google AdSense, que elige Google.</p>
<h2>Riesgos</h2>
<p>Invertir en bolsa implica riesgo de pérdida, incluso de todo el capital. Las rentabilidades pasadas no garantizan rentabilidades futuras. Los datos pueden contener errores; verifícalos en las fuentes originales.</p>
<h2>Producción</h2>
<p>Guion, gráficos y locución (voz sintética) generados con herramientas de inteligencia artificial y revisados con las fuentes citadas.</p>
<h2>Propiedad intelectual</h2>
<p>Los textos, gráficos y vídeos de AIAcciones España son de su titular. Las marcas y logotipos de las empresas analizadas pertenecen a sus dueños y se citan solo para identificarlas.</p>
</section>"""
    return pagina("aviso-legal", "Aviso legal", "Aviso legal de AIAcciones España: titular, naturaleza informativa del contenido, conflictos de interés y riesgos.", cuerpo, "Aviso legal")


def privacidad():
    responsable = ", ".join(x for x in (TITULAR["nombre"], TITULAR.get("empresa", "")) if x) or SITIO
    cuerpo = f"""<section class="page-head"><p class="eyebrow">Información legal</p><h1>Privacidad y cookies</h1></section>
<section class="prose">
<h2>Formulario de contacto</h2>
<p>Si nos escribes desde la página de <a href="../contacto/index.html">Contacto</a>, tratamos tu nombre, tu correo y tu mensaje con un único fin: responderte. Responsable: {e(responsable)}{" (correo: " + correo_oculto() + ")" if TITULAR["email"] else ""}. Base legal: tu consentimiento, que das al marcar la casilla del formulario (art. 6.1.a del RGPD). El mensaje llega a nuestro correo de Gmail (Google), por lo que Google actúa como proveedor de correo. Conservamos los mensajes el tiempo necesario para responderte y, como máximo, un año; no los cedemos a terceros ni los usamos para enviarte publicidad.</p>
<p>Puedes pedir el acceso, la rectificación o la supresión de tus datos, oponerte a su tratamiento o retirar tu consentimiento escribiéndonos desde el mismo formulario. Si crees que no hemos atendido bien tu solicitud, puedes reclamar ante la Agencia Española de Protección de Datos (<a href="https://www.aepd.es" target="_blank" rel="noopener">aepd.es</a>).</p>
<h2>Otros datos</h2>
<p>Este sitio no tiene registro de usuarios. El servidor de alojamiento puede guardar registros técnicos de acceso (como la dirección IP) por seguridad, durante el tiempo que fije el proveedor.</p>
<h2 id="cookies">Cookies</h2>
<p>Este sitio usa cookies de analítica (Google Analytics) y de publicidad (Google AdSense), y únicamente si las aceptas en el aviso que aparece en tu primera visita. Si las rechazas o no eliges, la web funciona igual.</p>
<div class="table-scroll"><table class="data"><thead><tr><th scope="col" class="txt">Cookie</th><th scope="col" class="txt">Proveedor</th><th scope="col" class="txt">Finalidad</th><th scope="col" class="txt">Duración</th></tr></thead><tbody>
<tr><td class="txt">_ga</td><td class="txt">Google Analytics (Google Ireland Ltd.)</td><td class="txt">Distinguir visitantes de forma anónima para contar visitas</td><td class="txt">2 años</td></tr>
<tr><td class="txt">_ga_{GA_ID[2:]}</td><td class="txt">Google Analytics (Google Ireland Ltd.)</td><td class="txt">Mantener el estado de la sesión</td><td class="txt">2 años</td></tr>
<tr><td class="txt">__gads, __gpi, __eoi</td><td class="txt">Google AdSense (Google Ireland Ltd.)</td><td class="txt">Mostrar anuncios, limitar cuántas veces ves el mismo y medir su rendimiento</td><td class="txt">Hasta 13 meses</td></tr>
<tr><td class="txt">IDE, test_cookie (dominio doubleclick.net)</td><td class="txt">Google AdSense (Google Ireland Ltd.)</td><td class="txt">Mostrar anuncios personalizados según tus visitas a este y otros sitios</td><td class="txt">Hasta 13 meses</td></tr>
</tbody></table></div>
<p>Con Google Analytics 4 medimos de forma agregada qué páginas se visitan, desde qué país y tipo de dispositivo, y cómo llegaste al sitio. Google Analytics 4 no registra ni guarda tu dirección IP. Base legal: tu consentimiento (art. 6.1.a del RGPD y art. 22.2 de la LSSI). Google puede tratar datos en Estados Unidos, amparado en el Marco de Privacidad de Datos UE-EE. UU. Más información en la <a href="https://policies.google.com/privacy" target="_blank" rel="noopener">política de privacidad de Google</a>.</p>
<h3>Publicidad</h3>
<p>Mostramos anuncios de Google AdSense. Proveedores externos, incluido Google, usan cookies para mostrar anuncios basados en tus visitas anteriores a este y a otros sitios web. Las cookies de publicidad permiten a Google y a sus socios mostrarte anuncios según esas visitas. Solo se usan si das tu consentimiento; si no, Google puede mostrar anuncios no personalizados, que no usan tu historial de navegación. Puedes desactivar la publicidad personalizada en la <a href="https://adssettings.google.com" target="_blank" rel="noopener">configuración de anuncios de Google</a> y ver <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener">cómo usa Google los datos de los sitios que usan sus servicios</a>. Base legal: tu consentimiento (art. 6.1.a del RGPD y art. 22.2 de la LSSI).</p>
<p>Usamos el modo de consentimiento de Google: mientras no aceptes, las etiquetas de Google no guardan ni leen cookies en tu dispositivo y solo envían avisos técnicos sin identificadores (por ejemplo, que se ha visto una página), que Google usa de forma agregada. Si aceptas, se activan las cookies de la tabla.</p>
{"<p>El aviso de consentimiento lo gestiona la plataforma de Google, certificada para el marco de transparencia y consentimiento de IAB Europe (TCF). Puedes cambiar tu elección cuando quieras con el botón «Configurar cookies» del pie de página.</p>" if CMP_GOOGLE else "<p>Tu elección se guarda en tu navegador (almacenamiento local, no es una cookie) y te la volvemos a pedir pasados 12 meses. Puedes cambiarla cuando quieras con el botón «Configurar cookies» del pie de página; si retiras el consentimiento, borramos las cookies de Google de este sitio.</p>"}
<h3 id="afiliados">Enlaces de afiliado</h3>
<p>Los enlaces de la página de <a href="../herramientas/index.html">Herramientas</a> llevan nuestro código de afiliado en la dirección, para que la plataforma sepa que llegas desde AIAcciones España. Este sitio no guarda cookies por ellos: al pulsarlos pasas a la web del proveedor (por ejemplo, TradingView), que aplica su propia política de privacidad y de cookies. Si has aceptado la analítica, Google Analytics cuenta el clic de forma agregada.</p>
<p>Los vídeos se enlazan a YouTube sin incrustarlos: solo al abrir un vídeo pasas a YouTube, que aplica su propia política de privacidad.</p>
</section>"""
    return pagina("privacidad", "Privacidad y cookies", "Política de privacidad y cookies de AIAcciones España.", cuerpo)


def contacto():
    cuerpo = """<section class="page-head"><p class="eyebrow">Contacto</p><h1>Escríbenos</h1>
<p class="lede">Propón una empresa para el próximo vídeo, envía una corrección o haz una pregunta. Te respondemos al correo que nos dejes.</p></section>
<div class="two">
<form id="contact" class="contact" action="../enviar.php" method="POST">
  <input type="hidden" name="_t" value="">
  <input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
  <label for="c-nombre">Nombre<input id="c-nombre" name="nombre" required maxlength="100" autocomplete="name"></label>
  <label for="c-email">Correo electrónico<input id="c-email" name="email" type="email" required maxlength="150" autocomplete="email"></label>
  <label for="c-asunto">Asunto<select id="c-asunto" name="asunto">
    <option>Propuesta de empresa para analizar</option><option>Pregunta sobre un vídeo</option><option>Corrección de datos</option><option>Otro</option></select></label>
  <label for="c-mensaje">Mensaje<textarea id="c-mensaje" name="mensaje" rows="6" required maxlength="5000"></textarea></label>
  <label class="chk"><input type="checkbox" name="privacidad" value="si" required> <span>He leído la <a href="../privacidad/index.html">política de privacidad</a> y acepto que usen mis datos para responderme.</span></label>
  <button class="btn" type="submit" id="c-send">Enviar mensaje</button>
  <p class="form-msg" id="c-msg" role="status" hidden></p>
</form>
<aside class="aside-box"><h2 class="h-sec">Antes de escribir</h2>
<p>No damos recomendaciones de inversión ni asesoramiento personalizado, así que no podemos responder si debes comprar o vender una acción.</p>
<p>Si encuentras un error en una cifra, indícanos la empresa, el dato y la fuente: lo corregiremos indicándolo en la ficha y en el vídeo.</p></aside>
</div>"""
    return pagina("contacto", "Contacto", "Escribe a AIAcciones España: propuestas de empresas, preguntas y correcciones.", cuerpo, "Contacto")


EXTRA_CSS = """
/* Telegram (9-dic-2026): segundo botón de la cabecera y caja en las fichas */
.xbtn + .xbtn { margin-left: 0; }
.tg-box { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px 20px; padding: 16px 20px; border: 1px solid var(--line); border-radius: 12px; }
.tg-box p { margin: 0; flex: 1 1 320px; }
.tg-box .btn { display: inline-flex; align-items: center; gap: 8px; }
/* ---------- AIAcciones España: tipografías del sistema (sin Google Fonts) y piezas propias */
:root {
  --f-display: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  --f-body: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  --f-mono: ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
}
.st-p { background: rgba(255,255,255,.08); color: var(--muted); }
.checks.risks li::before { border-color: var(--down); }
.aviso-es { padding: 18px 20px; border: 1px dashed var(--line); border-radius: 4px; font-size: 14px; color: var(--muted); }
.aviso-es ul { margin: 0; padding-left: 18px; display: grid; gap: 6px; }
.prose ul { padding-left: 18px; }
.publi { padding: 12px 16px; border-left: 3px solid var(--copper); background: rgba(0,0,0,.03); font-size: 14px; }
.herr { margin: 28px 0; }
.herr-banner { margin: 12px 0 20px; }
.herr-banner img { display: block; max-width: 100%; height: auto; border: 1px solid var(--line); border-radius: 4px; }
.contact .chk { display: flex; gap: 10px; align-items: flex-start; font-weight: 400; font-size: 14px; color: var(--muted); }
.contact .chk input { margin-top: 4px; }
.mail-btn { padding: 4px 10px; font-size: 14px; vertical-align: baseline; }
.consent[hidden] { display: none; }
.hechos-l { list-style: none; margin: 0 0 8px; padding: 0; }
.hechos-l li { padding: 10px 0; border-bottom: 1px solid var(--line); font-size: 15px; line-height: 1.5; }
.hechos-l .hf { display: inline-block; min-width: 128px; font: 500 13px/1 var(--f-mono); color: var(--muted); }
.hechos-l .tkr { font: 600 13px/1 var(--f-mono); margin-right: 2px; }
.hechos-l .hc { font-size: 13px; color: var(--muted); }
.hechos-l .st { font-size: 12px; }
.hechos-dia { margin: 22px 0 4px; font-size: 16px; }
.edu-toc { columns: 2; padding-left: 18px; margin: 0; }
.edu .edu-ind { padding: 14px 0; border-bottom: 1px solid var(--line); }
.edu .edu-ind h2 { margin-top: 0; }
.edu .edu-ind h3 { font-size: 17px; margin: 0 0 6px; }
.edu .edu-ojo { color: var(--muted); }
@media (max-width: 640px) { .edu-toc { columns: 1; } }
.cmp-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 18px; }
.cmp { margin: 0; padding: 16px 18px; background: var(--surface); border: 1px solid var(--line); border-radius: 4px; display: grid; gap: 8px; }
.cmp figcaption { display: grid; gap: 4px; margin-bottom: 4px; }
.cmp figcaption span { font-size: 13px; color: var(--muted); }
.cmp-row { display: grid; grid-template-columns: 124px 1fr auto; gap: 4px 10px; align-items: center; font-size: 14px; }
.cmp-nm { color: var(--ink); text-decoration: none; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.cmp-nm:hover { text-decoration: underline; }
.cmp-track { height: 10px; background: var(--bar); border-radius: 2px; overflow: hidden; }
.cmp-bar { display: block; height: 100%; background: var(--copper); }
.cmp-bar.neg { background: var(--down); }
.cmp-val { font-family: var(--f-mono); font-variant-numeric: tabular-nums; text-align: right; white-space: nowrap; }
.cmp-nota { grid-column: 2 / -1; font-size: 12px; color: var(--muted); margin-top: -2px; }
.cmp-t td, .cmp-t th { white-space: nowrap; }
.cmp-t thead a { color: inherit; }
"""


def escribir(ruta, contenido):
    p = WEB / ruta
    p.parent.mkdir(parents=True, exist_ok=True)
    if ruta.endswith(".html"):  # enlaces internos a la carpeta, igual que la URL canónica
        contenido = re.sub(r'href="((?:\.\./)*)((?:[\w-]+/)*)index\.html(#[^"]*)?"',
                           lambda m: f'href="{(m[1] + m[2]) or "./"}{m[3] or ""}"', contenido)
    p.write_text(contenido, encoding="utf-8")


def main():
    global NOMBRES
    cal = json.loads((AQUI / "datos" / "calendario-3T26.json").read_text(encoding="utf-8"))
    NOMBRES = nombres_ibex(cal)
    css = CHILE_CSS.read_text(encoding="utf-8")
    escribir("assets/styles.css", css + EXTRA_CSS + traducciones.CSS)
    escribir("index.html", portada(cal))
    escribir("empresas/index.html", empresas())
    for f in FICHAS:
        escribir(f"empresas/{f['id']}/index.html", ficha(f))
    escribir("comparadores/index.html", comparadores_indice())
    for c in COMPARADORES:
        escribir(f"comparadores/{c['id']}/index.html", comparador(c))
    escribir("hechos/index.html", hechos_pagina(cal))
    escribir("educacion/index.html", educacion_indice())
    escribir("educacion/valoracion/index.html", educacion_valoracion())
    for x in SECTORES:
        escribir(f"educacion/{x['id']}/index.html", educacion_sector(x))
    escribir("calendario/index.html", calendario(cal))
    escribir("dividendos/index.html", dividendos(cal))
    escribir("metodologia/index.html", metodologia())
    escribir("quienes-somos/index.html", quienes_somos())
    escribir("herramientas/index.html", herramientas())
    escribir("aviso-legal/index.html", aviso_legal())
    escribir("privacidad/index.html", privacidad())
    escribir("contacto/index.html", contacto())
    for nombre, destino in (("enviar.php", "enviar.php"), ("actualizar.php", "actualizar.php"), ("app.js", "assets/app.js")):
        shutil.copyfile(AQUI / "extra" / nombre, WEB / destino)
    shutil.copytree(AQUI / "extra" / "afiliados", WEB / "assets" / "afiliados", dirs_exist_ok=True)
    escribir("ads.txt", f"google.com, {ADSENSE_ID.removeprefix('ca-')}, DIRECT, f08c47fec0942fa0\n")
    rutas_idiomas, faltan = traducciones.construir(sys.modules[__name__], cal)
    faltan = traducciones.resumen_faltan(faltan)
    if faltan:
        print("Traducciones pendientes (ver python3 espana/traducciones.py --faltan):",
              {c: {k: len(v) for k, v in x.items()} for c, x in faltan.items()})
    if DOMINIO:
        rutas = ["", "empresas/", "hechos/", "comparadores/", "educacion/", "educacion/valoracion/"] + [f"educacion/{x['id']}/" for x in SECTORES] + [f"comparadores/{c['id']}/" for c in COMPARADORES] + ["calendario/", "dividendos/", "metodologia/", "quienes-somos/", "herramientas/", "aviso-legal/", "privacidad/", "contacto/"] + [f"empresas/{f['id']}/" for f in FICHAS] + rutas_idiomas
        urls = "".join(f"<url><loc>{DOMINIO}/{r}</loc></url>" for r in rutas)
        escribir("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
        escribir("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {DOMINIO}/sitemap.xml\n")
    else:
        escribir("robots.txt", "User-agent: *\nAllow: /\n")
    print("Web de España armada en", WEB)


if __name__ == "__main__":
    main()
