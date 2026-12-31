"""Escribe los datos de web/assets/mercado.json dentro del HTML del sitio.
uso: python3 scripts/hornear.py [carpeta]   (por defecto web/)
- cinta de precios de todas las páginas: precio de cierre y variación 12 meses
- recuadro de precio de cada ficha: precio de cierre, variación del día y 12 meses
- listado acciones/: columna de precio y variación 12 meses
- valoraciones/: tabla con todas las acciones que cotizan, ordenable
- portada: precio de cierre en las tarjetas de acciones y tabla de índices (IPSA, IGPA) con P/E, forward P/E y promedios de 5 y 10 años"""
import json, os, re, sys, glob, datetime, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, "web")
M = json.load(open(os.path.join(ROOT, "web", "assets", "mercado.json"), encoding="utf-8"))
ACC = M["acciones"]
_hp = os.path.join(ROOT, "web", "assets", "hechos.json")
HE = json.load(open(_hp, encoding="utf-8")) if os.path.exists(_hp) else {"items": []}
DESDE = "27-sep-2026"  # desde cuándo seguimos los hechos esenciales
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def num(v, d):
    s = f"{abs(v):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("−" if v < 0 else "") + s


def px(v):
    return "$" + num(v, 2 if v < 1000 else 0)


def pct(v, d=1, sign=True):
    if v is None:
        return "n/d"
    return ("+" if sign and v > 0 else "") + num(v, d) + "%"


def cls(v):
    return "up" if (v or 0) >= 0 else "down"


def fecha(iso):
    if not iso:
        return "n/d"
    d = datetime.date.fromisoformat(iso)
    return f"{d.day}-{MESES[d.month - 1]}-{d.year}"


_u = datetime.datetime.strptime(M["actualizado"], "%Y-%m-%dT%H:%MZ") - datetime.timedelta(hours=3)
ACT = f"{_u.day}-{MESES[_u.month - 1]}-{_u.year} a las {_u:%H:%M} (hora de Chile)"
FECHA = fecha(max((a["fecha"] for a in ACC.values() if a.get("fecha")), default=None))


def tape(s):
    def rep(m):
        a = ACC.get(m.group(2))
        if not a:
            return m.group(0)
        return (f'<a href="{m.group(1)}acciones/{m.group(2)}/index.html"><b>{m.group(3)}</b> {px(a["px"])} '
                f'<span class="{cls(a["y1"])}">{pct(a["y1"], 0)} 12m</span></a>')
    s = re.sub(r'<a href="((?:\.\./)*)acciones/([\w-]+)/index\.html"><b>([^<]+)</b> [^<]*<span class="(?:up|down)">[^<]*12m</span></a>', rep, s)
    return re.sub(r'<div class="tape" aria-label="[^"]*">', f'<div class="tape" aria-label="Precios de cierre al {FECHA}">', s)


def ficha(s, fid):
    a = ACC.get(fid)
    m = re.search(r'<div class="quote"( data-video="[^"]*")?>(.*?)</div>', s, re.S)
    if not a or not m:
        return s
    video = m.group(1)
    if not video:  # primera vez: guarda el precio usado en el video
        vp = re.search(r'<span class="px">([^<]+)</span>', m.group(2))
        vn = re.search(r'<span class="note">Precio de cierre usado en el video \(([^)]+)\)</span>', m.group(2))
        video = f' data-video="{vp.group(1) if vp else ""}|{vn.group(1) if vn else ""}"' if vp else ' data-video="|"'
    vpx, vdate = re.search(r'data-video="([^|]*)\|([^"]*)"', video).groups()
    tk = re.search(r'<span class="tk">([^<]+)</span>', m.group(2))
    vid = f'<span class="note">En el video: {vpx} ({vdate})</span>' if vpx else ""
    box = (f'<div class="quote"{video}>\n    <span class="tk">{tk.group(1) if tk else a["t"]}</span>\n'
           f'    <span class="px">{px(a["px"])}</span>\n'
           f'    <span><span class="{cls(a["d1"])}">{pct(a["d1"], 2)}</span> en el día · <span class="{cls(a["y1"])}">{pct(a["y1"], 0)}</span> en 12 meses</span>\n'
           f'    <span class="note">Precio de cierre al {fecha(a["fecha"])}</span>\n    {vid}\n  </div>')
    return s[:m.start()] + box + s[m.end():]


def listado(s):
    s = s.replace('<th scope="col">Precio CLP</th>', '<th scope="col">Precio de cierre</th>')

    def rep(m):
        a = ACC.get(m.group(2))
        if not a:
            return m.group(0)
        return f'{m.group(1)}<td>{px(a["px"])}</td>{m.group(3)}<td class="{cls(a["y1"])}">{pct(a["y1"], 0)}</td></tr>'
    return re.sub(r'(<tr><th scope="row"><a href="([\w-]+)/index\.html">[^<]+</a></th><td class="txt">[^<]*</td><td class="txt">[^<]*</td>)<td>[^<]*</td>(<td>[^<]*</td><td>[^<]*</td>)<td class="(?:up|down)">[^<]*</td></tr>', rep, s)


def tarjetas(s):
    """Tarjetas de la portada: precio de cierre, variación del día y variación 12 meses."""
    def rep(m):
        a = ACC.get(m.group(3))
        if not a:
            return m.group(0)
        c = re.sub(r'\n  <span class="cpx">.*?</span></span>', "", m.group(4), flags=re.S)
        c = c.replace('</span>\n  <span class="row">',
                      f'</span>\n  <span class="cpx">{px(a["px"])} <span class="{cls(a["d1"])}">{pct(a["d1"], 2)}</span></span>\n  <span class="row">', 1)
        c = re.sub(r'<span class="(?:up|down)">[^<]*</span></span>\s*$',
                   f'<span class="{cls(a["y1"])}">{pct(a["y1"], 0)} 12m</span></span>\n', c)
        return m.group(1) + c + "</a>"
    s = re.sub(r'(<h2 class="h-sec">Acciones analizadas</h2>)(<p class="note cards-n">.*?</p>)?',
               lambda m: m.group(1) + f'<p class="note cards-n">Precio de cierre y variación del día al {FECHA}; variación de 12 meses al mismo cierre. P/E y dividendo: de la ficha de cada empresa.</p>', s)
    return re.sub(r'(<a class="stock-card" href="((?:\.\./)*acciones/([\w-]+))/index\.html">)(.*?)</a>',
                  rep, s, flags=re.S)


def valoraciones(s):
    """Tabla de valoraciones con todas las fichas: múltiplos leídos de cada ficha, precio de cierre del día."""
    lst = open(os.path.join(DIR, "acciones", "index.html"), encoding="utf-8").read()
    meta = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(
        r'<tr><th scope="row"><a href="([\w-]+)/index\.html">([^<]+)</a></th><td class="txt">[^<]*</td><td class="txt">([^<]*)</td>', lst)}
    rows = []
    for fid, (tk, sec) in meta.items():
        if fid not in ACC:  # sin cotización (AES Andes, AFP Capital): múltiplos implícitos, no de mercado
            continue
        f = open(os.path.join(DIR, "acciones", fid, "index.html"), encoding="utf-8").read()
        v = re.search(r'<h2 class="h-sec">Valoración</h2>(.*?)</section>', f, re.S)
        v = v.group(1) if v else ""
        tiles = re.findall(r'<span class="lbl">([^<]+)</span><span class="val">([^<]+)</span>', v)
        small = dict(re.findall(r'(P/BV|ROE) <b>([^<]+)</b>', v))

        def get(*labels, pre=False):
            for l, val in tiles:
                if any(l == x or (pre and l.startswith(x)) for x in labels):
                    return val
            return next((small[x] for x in labels if x in small), "—")
        a = ACC[fid]
        rows.append((tk, f'<tr><th scope="row"><a href="../acciones/{fid}/index.html">{tk}</a></th><td class="txt">{sec}</td>'
                     f'<td>{px(a["px"])}</td><td>{get("P/E")}</td><td>{get("Forward P/E")}</td><td>{get("P/BV")}</td>'
                     f'<td>{get("EV/EBITDA", pre=True)}</td><td>{get("Dividend Yield", pre=True)}</td><td>{get("ROE")}</td>'
                     f'<td class="{cls(a["y1"])}">{pct(a["y1"], 0)}</td></tr>'))
    head = ('<thead><tr><th scope="col">Acción</th><th scope="col" class="txt">Sector</th><th scope="col">Precio de cierre</th>'
            '<th scope="col">P/E</th><th scope="col">Forward P/E</th><th scope="col">P/BV</th><th scope="col">EV/EBITDA</th>'
            '<th scope="col">Dividend Yield</th><th scope="col">ROE</th><th scope="col">Var. 12m</th></tr></thead>')
    body = "<tbody>" + "".join(r for _, r in rows) + "</tbody>"
    s = re.sub(r'<table class="data[^"]*">\s*<thead>.*?</tbody>', lambda _: '<table class="data sortable vals">' + head + body, s, count=1, flags=re.S)
    note = (f'<p class="note vals-n">{len(rows)} acciones. Haz clic en el título de una columna para ordenar la tabla. Precio de cierre y variación 12 meses al {FECHA} (TradingView). '
            'Múltiplos: los de la ficha de cada empresa, de nuestros videos de resultados 2T 2026 (precios de septiembre de 2026). '
            'n/a: el múltiplo no aplica (por ejemplo EV/EBITDA en bancos y AFP o P/E con pérdidas); —: sin dato. AES Andes y AFP Capital no cotizan en bolsa y no aparecen. Fuente oficial: estados financieros en CMF.</p>')
    return re.sub(r'(</table></div>\s*)<p class="note[^"]*">.*?</p>', lambda m: m.group(1) + note, s, count=1, flags=re.S)


def x(v):
    return num(v, 1) + "x" if v else "—"


def indices(s):
    I, F, W = M.get("indices", {}), M.get("fwd") or {}, M.get("wpe") or {}
    if not I:
        return s
    rows = ""
    for k in ("ipsa", "igpa"):
        i = I.get(k)
        if not i:
            continue
        val = k == "ipsa"
        rows += (f'<tr><th scope="row">{i["n"]}<span class="sub">{i["full"]}</span></th><td>{num(i["v"], 2)}</td>'
                 f'<td class="{cls(i["d1"])}">{pct(i["d1"], 2)}</td><td class="{cls(i["ytd"])}">{pct(i["ytd"])}</td>'
                 f'<td class="{cls(i["y1"])}">{pct(i["y1"])}</td>'
                 f'<td>{x(W.get("pe")) if val else "—"}</td><td>{x(F.get("v")) + "*" if val and F.get("v") else "—"}</td>'
                 f'<td>{x(W.get("avg5")) if val else "—"}</td><td>{x(W.get("avg10")) if val else "—"}</td></tr>')
    pe = W.get("pe")
    lect = ""
    if pe and W.get("avg5") and W.get("avg10"):
        lect = (f'<div class="cmp-read"><b>Lectura.</b> El mercado chileno transa a {x(pe)} sus utilidades, '
                f'{"sobre" if pe > W["avg5"] else "bajo"} su promedio de 5 años ({x(W["avg5"])}) y '
                f'{"sobre" if pe > W["avg10"] else "bajo"} su promedio de 10 años ({x(W["avg10"])}).</div>')
    box = f'''<!--indices--><section class="mkt" id="indices"><h2 class="h-sec">Índices de la Bolsa de Santiago</h2>
<p class="small">Cierre al {fecha(I.get("ipsa", {}).get("fecha"))} · actualizado el {ACT}. Se actualiza solo cada día hábil después del cierre de la Bolsa. Prom. 5a y 10a = P/E promedio de 5 y 10 años.</p>
<div class="table-scroll"><table class="data idx-t"><thead><tr><th scope="col">Índice</th><th scope="col">Valor</th><th scope="col">Día</th><th scope="col">En el año</th><th scope="col">12 meses</th><th scope="col">P/E</th><th scope="col">Forward P/E</th><th scope="col" title="P/E promedio de 5 años">Prom. 5a</th><th scope="col" title="P/E promedio de 10 años">Prom. 10a</th></tr></thead><tbody>{rows}</tbody></table></div>
{lect}
<p class="note">Valores: TradingView, índices MSCI IPSA y MSCI IGPA con dividendos reinvertidos. P/E y promedios de 5 y 10 años: mercado chileno (índice MSCI Chile, vía el ETF ECH) según worldperatio.com al {fecha(W.get("fecha"))}; usamos esa base para el IPSA porque reúne a las mismas grandes empresas y no hay una serie pública del P/E del IPSA. *Forward P/E: estimación propia de AI Acciones Chile, ponderada por capitalización, con la utilidad que esperan los analistas para el próximo año fiscal en las {F.get("empresas", 30)} mayores empresas chilenas de la Bolsa (cubre {F.get("cobertura", "n/d")}% de su capitalización). El IGPA no tiene una serie pública de P/E.</p></section><!--/indices-->'''
    if "<!--indices-->" in s:
        return re.sub(r"<!--indices-->.*?<!--/indices-->", lambda _: box, s, flags=re.S)
    i = s.find("</section>", s.find('<section class="hero">'))
    return s[:i + 10] + "\n" + box + s[i + 10:]


def act(iso):
    u = datetime.datetime.strptime(iso, "%Y-%m-%dT%H:%MZ") - datetime.timedelta(hours=3)
    return f"{u.day}-{MESES[u.month - 1]}-{u.year} a las {u:%H:%M}"


def li_hecho(i, prefix, con_tk):
    d = datetime.date.fromisoformat(i["fecha"][:10])
    div = any("dividendo" in m.lower() for m in i["materias"])
    tk = ""
    if con_tk:
        t = ACC.get(i["id"], {}).get("t") or i["id"].upper()
        tk = f'<a class="tkr" href="{prefix}acciones/{i["id"]}/index.html">{t}</a> '
    mats = " · ".join(i["materias"]) or "Hecho esencial"
    badge = '<b class="hdiv">Dividendo</b> ' if div else ""
    return (f'<li><span class="hf">{d.day}-{MESES[d.month - 1]}-{d.year}</span> {tk}'
            f'{badge}<a href="{i["url"]}" target="_blank" rel="noopener">{mats}</a></li>')


def hechos_ficha(s, fid):
    its = [i for i in HE["items"] if i["id"] == fid][:6]
    if its:
        body = '<ul class="hechos-l">' + "".join(li_hecho(i, "../../", False) for i in its) + "</ul>"
    else:
        body = f'<p class="small">No hay hechos esenciales nuevos desde el {DESDE}, cuando empezamos a seguirlos.</p>'
    box = (f'<!--hechos--><section class="hechos" id="hechos"><h2 class="h-sec">Hechos esenciales recientes</h2>{body}'
           f'<p class="note">Fuente: CMF (Comisión para el Mercado Financiero). Actualizado el {act(HE.get("actualizado", M["actualizado"]))}. '
           f'Los dividendos anunciados también aparecen en el <a href="../../calendario/index.html">calendario</a>.</p></section><!--/hechos-->')
    if "<!--hechos-->" in s:
        return re.sub(r"<!--hechos-->.*?<!--/hechos-->", lambda _: box, s, flags=re.S)
    m = re.search(r'<section class="page-head stock-head">.*?</section>', s, re.S)
    return s[:m.end()] + "\n" + box + s[m.end():] if m else s


def con_ficha(i):
    # Las fichas retiradas quedan como redirección con noindex: no cuentan como ficha.
    p = os.path.join(DIR, "acciones", i["id"], "index.html")
    return os.path.isfile(p) and 'content="noindex' not in open(p, encoding="utf-8").read(600)


def hechos_home(s):
    its = [i for i in HE["items"] if con_ficha(i)][:8]
    body = ('<ul class="hechos-l">' + "".join(li_hecho(i, "", True) for i in its) + "</ul>") if its else \
        f'<p class="small">Sin hechos esenciales nuevos de las empresas del sitio desde el {DESDE}.</p>'
    box = (f'<!--hechos--><section class="hechos" id="hechos"><h2 class="h-sec">Últimos hechos esenciales</h2>{body}'
           f'<p class="note">Fuente: CMF. Actualizado el {act(HE.get("actualizado", M["actualizado"]))}. '
           f'Solo empresas con ficha en el sitio.</p></section><!--/hechos-->')
    if "<!--hechos-->" in s:
        return re.sub(r"<!--hechos-->.*?<!--/hechos-->", lambda _: box, s, flags=re.S)
    i = s.find("<!--/indices-->")
    return s[:i + 15] + "\n" + box + s[i + 15:] if i >= 0 else s


ES = '<a href="https://aiacciones.es/" hreflang="es-ES">AIAcciones España</a> · '


def autor(s, pre):
    # Línea de autoría bajo la bajada de fichas y lecciones (señal de confianza para Google y AdSense).
    if 'content="noindex' in s[:600]:
        return s
    m = re.search(r'"dateModified": "(\d{4})-(\d{2})-(\d{2})"', s)
    f = f' · Actualizado el {int(m.group(3))}-{MESES[int(m.group(2)) - 1]}-{m.group(1)}' if m else ""
    box = (f'<!--autor--><p class="byline">Por <a href="{pre}nosotros/index.html#equipo">Equipo AI Acciones Chile</a>{f}</p><!--/autor-->')
    if "<!--autor-->" in s:
        return re.sub(r"<!--autor-->.*?<!--/autor-->", lambda _: box, s, flags=re.S)
    m = re.search(r'<p class="lede">.*?</p>', s, re.S)
    return s[:m.end()] + "\n" + box + s[m.end():] if m else s


def espana(s):
    if "https://aiacciones.es/" in s:
        return s
    return s.replace('<button type="button" class="linkish" data-consent-open>', ES + '<button type="button" class="linkish" data-consent-open>', 1)


def herramientas(s, rel):
    """Enlace a /herramientas/ (afiliados, Daniel 6-dic-2026) en el pie de todas las páginas, antes de AIAcciones España."""
    if '>Herramientas</a> · <a href="https://aiacciones.es/"' in s:
        return s
    pre = "../" * rel.count("/")
    return s.replace(ES, f'<a href="{pre}herramientas/index.html">Herramientas</a> · ' + ES, 1)


TG = "https://t.me/aiaccioneschile"
TG_ICO = ('<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M21.9 4.3 18.7 19.4c-.2 1.1-.9 1.3-1.8.8l-4.9-3.6-2.4 2.3c-.3.3-.5.5-1 .5l.4-5 9.1-8.2c.4-.4-.1-.6-.6-.2L6.3 13 1.5 11.5c-1-.3-1.1-1 .2-1.5L20.6 2.8c.9-.3 1.6.2 1.3 1.5Z"/></svg>')
TG_A = f'href="{TG}" target="_blank" rel="noopener" data-tg'


def telegram(s, rel):
    """Botón «Únete en Telegram» (Daniel, 9-dic-2026): cabecera de todas las páginas, portada (hero + banda) y banda en cada ficha.
    Idempotente: las bandas van entre <!--telegram--> y <!--/telegram--> y se reescriben en cada horneado."""
    if 'content="noindex' in s[:600] and '<header class="site-head">' not in s:
        return s
    btn = (f'<a class="tgbtn" {TG_A} aria-label="Únete al canal de Telegram de AIAcciones Chile">{TG_ICO}'
           '<span>Únete<span class="tg-x"> en Telegram</span></span></a>')
    if 'class="tgbtn"' in s:
        s = re.sub(r'<a class="tgbtn".*?</span></span></a>|<a class="tgbtn".*?</span></a>', lambda _: btn, s, count=1, flags=re.S)
    else:
        s = re.sub(r'(<a class="xbtn"[^>]*>.*?</a>)', lambda m: m.group(1) + btn, s, count=1, flags=re.S)
    banda = None
    if rel == "index.html":
        if 'class="btn tg"' not in s:
            s = s.replace('<a class="btn" href="acciones/index.html">Ver acciones</a>',
                          f'<a class="btn" href="acciones/index.html">Ver acciones</a><a class="btn tg" {TG_A}>{TG_ICO} Únete en Telegram</a>', 1)
        banda = ('<!--telegram--><aside class="tg-band" aria-label="Canal de Telegram"><div><b>Cada resultado y el cierre del IPSA, en tu Telegram.</b> '
                 'Avisamos en el canal de AIAcciones Chile apenas sale cada video: cifras clave, video y ficha. Gratis, sin spam.</div>'
                 f'<a class="btn tg" {TG_A}>{TG_ICO} Únete en Telegram</a></aside><!--/telegram-->')
        ancla = "<!--indices-->"
    elif re.match(r"acciones/[\w-]+/index\.html$", rel) and '<h1>' in s:
        nombre = re.sub(r"<[^>]+>", "", re.search(r"<h1>(.*?)</h1>", s, re.S).group(1)).strip()
        banda = (f'<!--telegram--><aside class="tg-band" aria-label="Canal de Telegram"><div><b>¿Sigues a {nombre}?</b> '
                 f'Recibe en Telegram el análisis de sus próximos resultados y el cierre diario del IPSA, apenas se publican.</div>'
                 f'<a class="btn tg" {TG_A}>{TG_ICO} Únete en Telegram</a></aside><!--/telegram-->')
        ancla = "<!--hechos-->"
    if banda:
        if "<!--telegram-->" in s:
            s = re.sub(r"<!--telegram-->.*?<!--/telegram-->", lambda _: banda, s, count=1, flags=re.S)
        elif ancla in s:
            s = s.replace(ancla, banda + "\n" + ancla, 1)
    return s


# Banner de cabecera de AvaTrade (Daniel, 29-dic-2026) bajo la cabecera de las páginas de aiacciones.cl. AVA_CABECERA = False lo quita de todo el sitio.
# No sale en Herramientas (tiene su propia sección), Aviso legal ni Privacidad. Siempre con «Publicidad» y el aviso de riesgo al lado.
# Imágenes en nuestro servidor (sin scripts ni cookies de terceros): franja 728x90 (html5Id 37337, su cuadro final) y 320x50 en móvil (bannerid 37456).
AVA_CABECERA = True
AVA_Q = "&amp;adTheme=827&amp;affsub1=CHILE&amp;campaign=248923&amp;campaignName=Default%20Campaign&amp;tag=241033"
AVA_ANCHO = "https://tracking.avapartner.com/click/?affid=241033&amp;mtlanguage=es&amp;html5Id=37337" + AVA_Q
AVA_MOVIL = "https://tracking.avapartner.com/imp/click/?affid=241033&amp;bannerid=37456" + AVA_Q
AVA_SIN = ("herramientas/index.html", "aviso-legal/index.html", "privacidad/index.html")


def avatrade(s, rel):
    s = re.sub(r"\n?<!--avatrade-->.*?<!--/avatrade-->", "", s, flags=re.S)
    if not AVA_CABECERA or rel in AVA_SIN or '<header class="site-head">' not in s:
        return s
    pre = "../" * rel.count("/")
    a = lambda url, clase, img: (f'<a class="{clase}" href="{url}" target="_blank" rel="sponsored noopener" data-afiliado="avatrade" data-ubicacion="cabecera">'
                                 f'<img src="{pre}assets/afiliados/{img} alt="Publicidad de AvaTrade, bróker de CFD" loading="lazy"></a>')
    box = ('\n<!--avatrade--><aside class="ava-top" aria-label="Publicidad de AvaTrade"><span class="tag-publi">Publicidad</span>'
           + a(AVA_ANCHO, "ava-ancho", f'avatrade-728x90.jpg" srcset="{pre}assets/afiliados/avatrade-1456x180.jpg 2x" width="728" height="90"')
           + a(AVA_MOVIL, "ava-movil", 'avatrade-320x50.jpg" width="320" height="50"')
           + '<p>Operar con CFD conlleva riesgos y podría resultar en la pérdida de su capital. Con un CFD no compras la acción. Solo mayores de 18 años. '
           f'<a href="{pre}herramientas/index.html#avatrade">Más información</a></p></aside><!--/avatrade-->')
    return s.replace("</header>", "</header>" + box, 1)


def version(s, v):
    """styles.css y app.js con ?v=<huella del archivo>: cuando cambian, el navegador pide los nuevos en vez de usar los guardados."""
    return re.sub(r'(assets/(styles\.css|app\.js))(\?v=\w+)?"', lambda m: f'{m.group(1)}?v={v[m.group(2)]}"', s)


CSS = """/*mercado*/
.hechos-l { list-style: none; margin: 0 0 8px; padding: 0; }
.hechos-l li { padding: 8px 0; border-bottom: 1px solid var(--line); font-size: 15px; }
.hechos-l .hf { display: inline-block; min-width: 92px; font: 500 13px/1 var(--f-mono); color: var(--muted); }
.hechos-l .tkr { font: 600 13px/1 var(--f-mono); margin-right: 4px; }
.hdiv { font: 600 11px/1 var(--f-mono); padding: 3px 6px; border-radius: 3px; background: #4cc38a; color: #10241a; margin-right: 4px; }
.hero { overflow: hidden; }
.mkt .idx-t { min-width: 640px; }
.idx-t th, .idx-t td { padding-left: 8px; padding-right: 8px; }
.idx-t th .sub { display: block; font: 400 12px/1.3 var(--f-body); color: var(--muted); }
.quote .note + .note { margin-top: 2px; }
.stock-card .cpx { margin-top: 6px; font: 600 18px/1.2 var(--f-mono); color: var(--ink); }
.cards-n { margin: -6px 0 14px; }
.stock-card .cpx span { font-size: 13px; font-weight: 500; margin-left: 6px; }
table.sortable th[data-k] { cursor: pointer; user-select: none; white-space: nowrap; }
table.sortable th[data-k]::after { content: " ↕"; color: var(--muted); font-size: 11px; }
table.sortable th[aria-sort="ascending"]::after { content: " ▲"; color: var(--copper); }
table.sortable th[aria-sort="descending"]::after { content: " ▼"; color: var(--copper); }
.vals { min-width: 960px; }
.vals td.txt { min-width: 200px; font-size: 14px; }
.byline { font-size: 14px; color: var(--muted); margin: 10px 0 0; }
.byline a { color: inherit; text-decoration: underline; }
.publi { padding: 12px 16px; border-left: 3px solid var(--copper); background: var(--copper-soft); font-size: 14px; max-width: 72ch; }
.herr { margin: 28px 0; }
.herr h3 { font-size: 16px; font-weight: 600; margin: 18px 0 6px; }
.herr ul { padding-left: 18px; }
.herr-banner { margin: 12px 0 20px; }
.herr-banner img { display: block; max-width: 100%; height: auto; border: 1px solid var(--line); border-radius: 4px; }
.tag-publi { display: inline-block; padding: 4px 8px; border: 1px solid var(--line); border-radius: 3px; font: 600 12px/1 var(--f-body); color: var(--muted); vertical-align: middle; }
.riesgo { margin: 12px 0; padding: 12px 16px; border: 1px solid #d9a441; border-radius: 4px; background: rgba(217,164,65,.1); font-size: 15px; max-width: 72ch; }
.herr-video { width: 362px; height: 362px; margin: 14px auto 20px; border: 1px solid var(--line); border-radius: 4px; overflow: hidden; background: #000; }
.herr-video iframe { display: block; width: 360px; height: 360px; border: 0; }
@media (max-width: 640px) { .herr-video { width: 272px; height: 272px; } .herr-video iframe { transform: scale(.75); transform-origin: 0 0; } }
.ava-top { width: 100%; max-width: 768px; margin: 0 auto; padding: 12px 20px 0; }
.ava-top .tag-publi { margin-bottom: 6px; }
.ava-top a { display: block; } .ava-top p a { display: inline; } .ava-top .ava-movil { display: none; }
.ava-top img { display: block; max-width: 100%; height: auto; border-radius: 3px; }
.ava-top p { margin: 6px 0 0; font-size: 12.5px; line-height: 1.45; color: var(--muted); }
@media (max-width: 767px) { .ava-top { max-width: 360px; } .ava-top .ava-ancho { display: none; } .ava-top .ava-movil { display: block; } }
.aviso-cl { margin: 28px 0 12px; padding: 18px 20px; border: 1px dashed var(--line); border-radius: 4px; font-size: 14px; color: var(--muted); max-width: 80ch; }
.aviso-cl h2 { font-size: 16px; margin: 0 0 8px; color: var(--ink); }
.aviso-cl ul { margin: 0; padding-left: 18px; display: grid; gap: 6px; }
.tgbtn { display: inline-flex; align-items: center; gap: 7px; padding: 7px 13px; border-radius: 999px; text-decoration: none; background: #229ED9; color: #fff; font: 600 14px/1 var(--f-body); white-space: nowrap; }
.tgbtn:hover { background: #1c8cc2; color: #fff; }
.btn.tg { background: #229ED9; border-color: #229ED9; color: #fff; display: inline-flex; align-items: center; gap: 8px; }
.btn.tg:hover { background: #1c8cc2; border-color: #1c8cc2; color: #fff; }
.tg-band { display: flex; align-items: center; justify-content: space-between; gap: 16px 24px; flex-wrap: wrap; margin: 24px 0; padding: 16px 20px; border: 1px solid rgba(34,158,217,.45); border-left: 4px solid #229ED9; border-radius: 4px; background: rgba(34,158,217,.08); font-size: 15px; }
.tg-band > div { flex: 1 1 320px; }
.tg-band .btn { white-space: nowrap; }
@media (max-width: 1359px) { .nav { order: 3; flex-basis: 100%; } .xbtn { margin-left: auto; } }
@media (min-width: 1360px) { .site-head .bar { max-width: 1340px; } }
@media (max-width: 460px) { .tgbtn { padding: 7px 11px; } .tgbtn .tg-x { display: none; } }
/*/mercado*/"""

css = os.path.join(DIR, "assets", "styles.css")
c = open(css, encoding="utf-8").read()
c2 = re.sub(r"\n?/\*mercado\*/.*?/\*/mercado\*/", "", c, flags=re.S)
c2 = re.sub(r"\n\.mkt \.idx-t \{ min-width: 760px; \}\n\.idx-t th \.sub .*?\n\.quote \.note \+ \.note \{ margin-top: 2px; \}\n", "\n", c2, flags=re.S)
if c2 + "\n" + CSS != c:
    open(css, "w", encoding="utf-8").write(c2 + "\n" + CSS)
VER = {n: hashlib.md5(open(os.path.join(DIR, "assets", n), "rb").read()).hexdigest()[:8] for n in ("styles.css", "app.js")}

for p in glob.glob(os.path.join(DIR, "**", "*.html"), recursive=True):
    rel = os.path.relpath(p, DIR).replace(os.sep, "/")
    s0 = s = open(p, encoding="utf-8").read()
    s = tape(s)
    s = espana(s)
    s = herramientas(s, rel)
    s = telegram(s, rel)
    s = avatrade(s, rel)
    s = version(s, VER)
    m = re.match(r"acciones/([\w-]+)/index\.html$", rel)
    if m:
        s = ficha(s, m.group(1))
        s = hechos_ficha(s, m.group(1))
        s = autor(s, "../../")
    if re.match(r"analisis-tecnico/[\w-]+/index\.html$", rel):
        s = autor(s, "../../")
    if rel == "acciones/index.html":
        s = listado(s)
    if rel == "valoraciones/index.html":
        s = valoraciones(s)
    if rel == "index.html":
        s = indices(s)
        s = tarjetas(s)
        s = hechos_home(s)
    if s != s0:
        open(p, "w", encoding="utf-8").write(s)
print("horneado", DIR, "cierre", FECHA, len(ACC), "acciones")
