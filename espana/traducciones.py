#!/usr/bin/env python3
"""Versiones de aiacciones.es en inglés (/en/), alemán (/de/) y árabe (/ar/, de derecha a izquierda). Daniel, 11-dic-2026.

Es una versión esencial que se arma sola con los mismos datos de la web en español (fichas.py, dividendos.py y el calendario):
portada, empresas (cifras clave y titular), calendario de resultados, dividendos, quiénes somos, aviso legal y privacidad.
La ficha completa, los hechos relevantes, educación, comparadores y herramientas siguen solo en español y se enlazan.

Los textos traducidos están en espana/idiomas/<código>.json:
- "ui": textos fijos de las páginas; "legal": HTML de quiénes somos, aviso legal y privacidad.
- "sectores", "etiquetas" (conceptos de las tablas y múltiplos) y "dividendos" (tipo de cada dividendo): clave = texto en español.
- "fichas": {id: {"base": huella, "lede": ..., "titular": ...}}. "base" es la huella del lede + titular en español; si la
  ficha española cambia, la traducción queda vieja y la página en ese idioma muestra solo las cifras y enlaza la ficha española.

Qué falta por traducir:  python3 espana/traducciones.py --faltan   (lista por idioma, con la huella nueva de cada ficha)
Lo llama build.py: no hace falta correrlo aparte para armar la web.
"""
import datetime as dt
import hashlib
import html
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
e = html.escape

# Rutas: sección en español -> sección en cada idioma (las fichas mantienen su id: empresas/iberdrola -> en/companies/iberdrola)
IDIOMAS = {
    "en": {"nombre": "English", "corto": "EN", "html": "en", "og": "en_GB", "dir": "ltr", "decimal": ".",
           "rutas": {"": "", "empresas": "companies", "calendario": "calendar", "dividendos": "dividends",
                     "quienes-somos": "about", "aviso-legal": "legal-notice", "privacidad": "privacy"}},
    "de": {"nombre": "Deutsch", "corto": "DE", "html": "de", "og": "de_DE", "dir": "ltr", "decimal": ",",
           "rutas": {"": "", "empresas": "unternehmen", "calendario": "kalender", "dividendos": "dividenden",
                     "quienes-somos": "ueber-uns", "aviso-legal": "impressum", "privacidad": "datenschutz"}},
    "ar": {"nombre": "العربية", "corto": "عربي", "html": "ar", "og": "ar_AR", "dir": "rtl", "decimal": ".",
           "rutas": {"": "", "empresas": "companies", "calendario": "calendar", "dividendos": "dividends",
                     "quienes-somos": "about", "aviso-legal": "legal-notice", "privacidad": "privacy"}},
}
MESES_ES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

CSS = """
/* ---------- Idiomas (11-dic-2026): selector de idioma y ajustes de derecha a izquierda para el árabe */
.langs { display: flex; gap: 2px; align-items: center; font: 500 13px/1 var(--f-body); }
.langs a { padding: 6px 6px; color: var(--muted); text-decoration: none; border-radius: 4px; }
.langs a:hover { color: var(--ink); }
.langs a[aria-current="true"] { color: var(--ink); background: rgba(255,255,255,.08); }
.lang-note { font-size: 14px; color: var(--muted); }
[dir="rtl"] body { font-family: "Segoe UI", Tahoma, "Noto Sans Arabic", system-ui, sans-serif; }
[dir="rtl"] .txt, [dir="rtl"] th, [dir="rtl"] td { text-align: right; }
[dir="rtl"] .data td:not(.txt) { text-align: left; }
[dir="rtl"] .aviso-es ul, [dir="rtl"] .prose ul, [dir="rtl"] .checks { padding-left: 0; padding-right: 18px; }
[dir="rtl"] .num, [dir="rtl"] .val, [dir="rtl"] .px, [dir="rtl"] .tk, [dir="rtl"] .tkr, [dir="rtl"] .dt { direction: ltr; unicode-bidi: isolate; }
"""


def cargar(codigo):
    p = AQUI / "idiomas" / f"{codigo}.json"
    return json.loads(p.read_text(encoding="utf-8"))


def huella(f):
    return hashlib.sha1(f"{f['lede']}|{f['titular']}".encode()).hexdigest()[:10]


def ruta_idioma(codigo, ruta_es):
    """'empresas/iberdrola' -> 'en/companies/iberdrola'; None si esa página no existe en el idioma."""
    rutas = IDIOMAS[codigo]["rutas"]
    partes = [p for p in ruta_es.split("/") if p]
    if not partes:
        return codigo
    if partes[0] not in rutas or (len(partes) > 1 and partes[0] != "empresas"):
        return None
    return "/".join([codigo, rutas[partes[0]]] + partes[1:])


class Idioma:
    def __init__(self, b, codigo):
        self.b, self.c, self.cfg, self.d = b, codigo, IDIOMAS[codigo], cargar(codigo)
        self.u = self.d["ui"]
        self.faltan = {"ui": [], "sectores": set(), "etiquetas": set(), "dividendos": set(), "fichas": {}}

    # ---------- textos
    def t(self, clave, **kw):
        txt = self.u.get(clave)
        if txt is None:
            self.faltan["ui"].append(clave)
            return clave
        return txt.format(**kw) if kw else txt

    def dic(self, grupo, es):
        tr = self.d.get(grupo, {}).get(es)
        if tr is None:
            self.faltan[grupo].add(es)
            return es
        return tr

    def num(self, s):
        """Formato de número del idioma: en inglés y árabe, 5.816,4 -> 5,816.4 (el alemán usa el mismo que el español)."""
        if self.cfg["decimal"] == ",":
            return s
        return re.sub(r"\d[\d.,]*\d", lambda m: m[0].translate(str.maketrans(".,", ",.")), s)

    def fecha(self, iso, anio=True):
        d = dt.date.fromisoformat(iso)
        return self.u["formato_fecha" if anio else "formato_dia"].format(
            d=d.day, m=self.u["meses"][d.month - 1], a=d.year, dia=self.u["dias"][d.weekday()])

    def fecha_txt(self, s):
        """'20-oct-2026' (como vienen en las fichas) -> fecha del idioma."""
        def f(m):
            return self.fecha(f"{m[3]}-{MESES_ES.index(m[2]) + 1:02d}-{int(m[1]):02d}")
        return re.sub(r"(\d{1,2})-(" + "|".join(MESES_ES) + r")-(\d{4})", f, s)

    def periodo(self, p):
        return self.dic("etiquetas", p)

    # ---------- página
    def pagina(self, ruta_es, titulo, descripcion, cuerpo, actual=None, imagen=None):
        b, c, cfg = self.b, self.c, self.cfg
        ruta = ruta_idioma(c, ruta_es)
        nivel = len(ruta.split("/"))
        r = "../" * nivel          # a la raíz del sitio (assets, páginas en español)
        rl = r + c + "/"           # a la portada del idioma
        nav_items = [("empresas", self.t("nav_empresas")), ("calendario", self.t("nav_calendario")),
                     ("dividendos", self.t("nav_dividendos")), ("quienes-somos", self.t("nav_quienes"))]
        nav = "".join(f'<a href="{rl}{cfg["rutas"][k]}/index.html"{" aria-current=\"page\"" if k == actual else ""}>{e(t)}</a>'
                      for k, t in nav_items)
        url = f"{b.DOMINIO}/{ruta}/"
        titulo_full = titulo if titulo == b.SITIO else f"{titulo} · {b.SITIO}"
        cookies_btn = f'<button class="linkish" type="button" data-cookies="config">{e(self.t("configurar_cookies"))}</button>'
        return f"""<!doctype html>
<html lang="{cfg['html']}" dir="{cfg['dir']}">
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
<meta property="og:site_name" content="{b.SITIO}">
<meta property="og:locale" content="{cfg['og']}">
<meta property="og:title" content="{e(titulo_full)}">
<meta property="og:description" content="{e(descripcion)}">
<link rel="canonical" href="{url}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{imagen or b.DOMINIO + '/assets/logo-aiacciones-espana.png'}">
<meta name="twitter:card" content="{'summary_large_image' if imagen else 'summary'}">
{alternos(b, ruta_es)}{b.GA_HEAD}</head>
<body>
<header class="site-head">
  <div class="bar">
    <a class="brand" href="{rl}index.html" aria-label="{b.SITIO}"><img class="brand-logo" src="{r}assets/logo-aiacciones-espana.png" alt="{b.SITIO}" width="139" height="44"></a>
    <nav class="nav" aria-label="{e(self.t('secciones'))}">{nav}</nav>
    {selector(ruta_es, r, c)}
    <a class="xbtn" href="{b.YT_CANAL}" target="_blank" rel="noopener" aria-label="YouTube">{b.YT_SVG}<span>YouTube</span></a>
    <a class="xbtn tg" href="{b.TG_CANAL}" target="_blank" rel="noopener" aria-label="Telegram">{b.TG_SVG}<span>Telegram</span></a>
  </div>
</header>
<main class="wrap">
{cuerpo}
</main>
<footer class="site-foot">
  <div class="wrap foot-grid">
    <div>
      <p class="brand-sm">AIACCIONES ESPAÑA</p>
      <p>{self.t('pie_texto', yt=b.YT_CANAL, tg=b.TG_CANAL)}</p>
    </div>
    <div class="disclaimer">
      <p>{self.t('pie_aviso')}</p>
      <p><a href="{rl}{cfg['rutas']['aviso-legal']}/index.html">{e(self.t('nav_aviso'))}</a> · <a href="{rl}{cfg['rutas']['privacidad']}/index.html">{e(self.t('nav_privacidad'))}</a> · <a href="{rl}{cfg['rutas']['quienes-somos']}/index.html">{e(self.t('nav_quienes'))}</a> · <a href="{r}contacto/index.html" hreflang="es">{e(self.t('nav_contacto'))}</a> · <a href="{r}index.html" hreflang="es">{e(self.t('version_es'))}</a> · {cookies_btn}</p>
    </div>
  </div>
</footer>
<script src="{r}assets/app.js" defer></script>
</body>
</html>
"""

    # ---------- piezas
    def r_es(self, ruta_es):
        """Prefijo para enlazar páginas del idioma desde una página del idioma situada en ruta_es."""
        return "../" * len([p for p in ruta_es.split("/") if p])

    def href(self, desde_es, a_es):
        destino = ruta_idioma(self.c, a_es)[len(self.c) + 1:]
        return f"{self.r_es(desde_es)}{destino + '/' if destino else ''}index.html"

    def raiz(self, desde_es):
        """Prefijo hasta la raíz del sitio (páginas en español) desde una página del idioma."""
        return "../" * (len(ruta_idioma(self.c, desde_es).split("/")))

    def traduccion_ficha(self, f):
        tr = self.d.get("fichas", {}).get(f["id"])
        if not tr or tr.get("base") != huella(f):
            self.faltan["fichas"][f["id"]] = huella(f)
            return None
        return tr

    def tarjeta(self, f, desde):
        return (f'<a class="stock-card" href="{self.href(desde, "empresas/" + f["id"])}"><span class="tk">{e(f["ticker"])}</span>'
                f'<span class="nm">{e(f["nombre"])}</span><span class="sc">{e(self.dic("sectores", f["sector"]))}</span>'
                f'<span class="row"><span>{e(self.periodo(f["periodo"]))}</span><span>{e(self.t("proximo_corto"))} '
                f'<b class="dt">{e(self.fecha(f["proximo"]))}</b></span></span></a>')

    def nota_idioma(self, desde, ruta_es_equiv):
        return (f'<p class="lang-note">{self.t("nota_espanol", url=self.raiz(desde) + (ruta_es_equiv + "/" if ruta_es_equiv else "") + "index.html")}</p>')

    def proximos_informes(self, desde, n=None):
        hoy = self.b.HOY.isoformat()
        fs = sorted((f for f in self.b.FICHAS if f.get("proximo") and f["proximo"] >= hoy), key=lambda f: (f["proximo"], f["nombre"]))
        if n:
            fs = fs[:n]
        if not fs:
            return f'<p class="small">{e(self.t("sin_proximos"))}</p>'
        filas = "".join(
            f'<tr><td class="txt dt">{e(self.fecha(f["proximo"]))}</td><th scope="row" class="txt"><a href="{self.href(desde, "empresas/" + f["id"])}">'
            f'{e(f["nombre"])}</a> <span class="tkr">{e(f["ticker"])}</span></th><td class="txt">{e(self.dic("sectores", f["sector"]))}</td>'
            f'<td class="txt"><span class="st {"st-e" if f.get("proximo_estimado") else "st-c"}">'
            f'{e(self.t("estimada" if f.get("proximo_estimado") else "confirmada"))}</span></td></tr>' for f in fs)
        return (f'<div class="table-scroll"><table class="data cal-t"><thead><tr><th scope="col" class="txt">{e(self.t("col_fecha"))}</th>'
                f'<th scope="col" class="txt">{e(self.t("col_empresa"))}</th><th scope="col" class="txt">{e(self.t("col_sector"))}</th>'
                f'<th scope="col" class="txt">{e(self.t("col_estado"))}</th></tr></thead><tbody>{filas}</tbody></table></div>')

    def dividendos_proximos(self, desde, nombres, n=None, pagados=False):
        b = self.b
        hoy = b.HOY.isoformat()
        clave = lambda d: d.get("ex") or d.get("pago") or "9999"
        hecho = lambda d: (d.get("pago") or d.get("ex") or "9999") < hoy
        if pagados:
            lista = sorted((d for d in b.DIVIDENDOS if hecho(d) and (d.get("pago") or "") >= (b.HOY - dt.timedelta(days=60)).isoformat()),
                           key=clave, reverse=True)
        else:
            lista = sorted((d for d in b.DIVIDENDOS if not hecho(d)), key=clave)
        if n:
            lista = lista[:n]
        if not lista:
            return f'<p class="small">{e(self.t("sin_dividendos"))}</p>'
        filas = []
        for d in lista:
            f = b.FICHA_POR_TICKER.get(d["ticker"])
            nm = nombres.get(d["ticker"], d["ticker"])
            nombre = f'<a href="{self.href(desde, "empresas/" + f["id"])}">{e(nm)}</a>' if f else e(nm)
            ex = (self.fecha(d["ex"]) + (" *" if d.get("ex_calc") else "")) if d.get("ex") else self.t("por_confirmar")
            pago = self.fecha(d["pago"]) if d.get("pago") else self.dic("etiquetas", d.get("pago_txt") or "Por confirmar")
            fuente = f'<a href="{e(d["url"])}" target="_blank" rel="noopener" hreflang="es">{e(self.t("fuente"))}</a>' if d.get("url") else ""
            filas.append(f'<tr><td class="txt dt">{e(ex)}</td><td class="txt dt">{e(pago)}</td><th scope="row" class="txt">{nombre} '
                         f'<span class="tkr">{e(d["ticker"])}</span></th><td class="num"><b>{e(self.num(d["importe"]))}</b></td>'
                         f'<td class="txt nt">{e(self.dic("dividendos", d["tipo"]))}{"<br><span class=\"hc\">" + fuente + "</span>" if fuente else ""}</td></tr>')
        return (f'<div class="table-scroll"><table class="data cal-t"><thead><tr><th scope="col" class="txt">{e(self.t("col_ex"))}</th>'
                f'<th scope="col" class="txt">{e(self.t("col_pago"))}</th><th scope="col" class="txt">{e(self.t("col_empresa"))}</th>'
                f'<th scope="col">{e(self.t("col_bruto"))}</th><th scope="col" class="txt">{e(self.t("col_tipo"))}</th></tr></thead>'
                f'<tbody>{"".join(filas)}</tbody></table></div>')

    # ---------- páginas
    def portada(self, cal, nombres):
        b = self.b
        cards = "".join(self.tarjeta(f, "") for f in b.FICHAS)
        cuerpo = f"""<section class="hero">
  <p class="eyebrow">{e(self.t('portada_eyebrow'))}</p>
  <h1>{self.t('portada_h1')}</h1>
  <p class="lede">{e(self.t('portada_lede'))}</p>
  <div class="hero-cta"><a class="btn" href="{self.href('', 'empresas')}">{e(self.t('ver_empresas'))}</a><a class="btn ghost" href="{self.href('', 'dividendos')}">{e(self.t('nav_dividendos'))}</a><a class="btn ghost" href="{b.YT_CANAL}" target="_blank" rel="noopener">{e(self.t('ver_youtube'))}</a></div>
  {self.nota_idioma('', '')}
</section>
<section><h2 class="h-sec">{e(self.t('proximos_informes'))}</h2>
{self.proximos_informes('', 8)}
<p class="small">{e(self.t('nota_horario'))} <a href="{self.href('', 'calendario')}">{e(self.t('ver_calendario'))}</a></p></section>
<section><h2 class="h-sec">{e(self.t('proximos_dividendos'))}</h2>
{self.dividendos_proximos('', nombres, 6)}
<p class="small"><a href="{self.href('', 'dividendos')}">{e(self.t('ver_dividendos'))}</a></p></section>
<section><h2 class="h-sec">{e(self.t('ultimos_analisis'))}</h2><div class="stock-grid">{cards}</div></section>"""
        return self.pagina("", b.SITIO, self.t("portada_desc"), cuerpo)

    def empresas(self):
        cards = "".join(self.tarjeta(f, "empresas") for f in self.b.FICHAS)
        cuerpo = f"""<section class="page-head"><p class="eyebrow">{e(self.t('empresas_eyebrow'))}</p><h1>{e(self.t('empresas_h1'))}</h1>
<p class="lede">{e(self.t('empresas_lede'))}</p></section>
<section><div class="stock-grid">{cards}</div></section>"""
        return self.pagina("empresas", self.t("empresas_h1"), self.t("empresas_desc"), cuerpo, "empresas")

    def ficha(self, f):
        b = self.b
        desde = f"empresas/{f['id']}"
        tr = self.traduccion_ficha(f)
        url_es = f"{self.raiz(desde)}empresas/{f['id']}/index.html"
        tiles = "".join(f'<div class="tile"><span class="lbl">{e(self.dic("etiquetas", a))}</span><span class="val">{e(self.num(v))}</span></div>'
                        for a, v in f["multiplos"])
        filas = "".join(
            f'<tr><th scope="row">{e(self.dic("etiquetas", a))}</th><td>{e(self.num(v))}</td>'
            f'<td class="{"neg" if c.startswith(("−", "-")) else ""}">{e(self.num(c)) or "—"}</td></tr>' for a, v, c in f["tabla"])
        prox = self.fecha(f["proximo"]) + (f' ({self.t("fecha_estimada")})' if f.get("proximo_estimado") else "")
        periodo = self.periodo(f["periodo"])
        if tr:
            lede = f'<p class="lede">{e(tr["lede"])}</p>'
            titular = f'<section><h2 class="h-sec">{e(self.t("titular_h", periodo=periodo))}</h2><p class="kpi-line">{e(tr["titular"])}</p></section>'
        else:
            lede, titular = "", f'<p class="lang-note">{self.t("ficha_sin_traducir", url=url_es)}</p>'
        vids = "".join(f'<a class="vid" href="https://youtu.be/{v}" target="_blank" rel="noopener" hreflang="es"><img src="https://i.ytimg.com/vi/{v}/hqdefault.jpg" alt="" loading="lazy"><span>{e(t)}</span></a>'
                       for v, t in f["videos"][:2])
        cuerpo = f"""<nav class="crumbs"><a href="../index.html">{e(self.t('nav_empresas'))}</a> / {e(f['ticker'])}</nav>
<section class="page-head stock-head">
  <div>
    <p class="eyebrow">{e(self.dic('sectores', f['sector']))}</p>
    <h1>{e(f['nombre'])}</h1>
    {lede}
  </div>
  <div class="quote">
    <span class="tk">{e(f['ticker'])}</span>
    <span class="px">{e(self.num(f['precio']))}</span>
    <span class="note">{e(self.t('precio_video', fecha=self.fecha_txt(f['precio_fecha'])))}</span>
    <span class="note">{e(self.t('proximo_informe', fecha=prox))}</span>
  </div>
</section>
{titular}
<section><h2 class="h-sec">{e(self.t('cifras_h', periodo=periodo))}</h2><div class="table-scroll"><table class="data">
<caption>{e(self.dic('etiquetas', f['tabla_titulo']))}</caption>
<thead><tr><th scope="col">{e(self.t('col_concepto'))}</th><th>{e(periodo)}</th><th>{e(self.t('col_var'))}</th></tr></thead><tbody>{filas}</tbody></table></div>
<p class="small">{e(self.t('calculado_nota'))}</p></section>
<section><h2 class="h-sec">{e(self.t('valoracion_h'))}</h2><div class="tiles">{tiles}</div>
<p class="small">{e(self.t('valoracion_nota', fecha=self.fecha_txt(f['precio_fecha'])))}</p></section>
<section class="two">
  <div><h2 class="h-sec">{e(self.t('ficha_completa_h'))}</h2><p>{self.t('ficha_completa', url=url_es)}</p>
  <p class="small"><b>{e(self.t('fuentes_h'))}</b> {e(f['fuentes'])}</p></div>
  <div class="aside-box"><h2 class="h-sec">{e(self.t('videos_h'))}</h2><div class="vids">{vids}</div></div>
</section>
<section class="aviso-es" id="aviso"><h2 class="h-sec">{e(self.t('aviso_h'))}</h2><ul>{''.join(f'<li>{e(x)}</li>' for x in self.u['aviso_ficha'])}</ul></section>"""
        titulo = self.t("ficha_titulo", nombre=f["nombre"], ticker=f["ticker"], periodo=periodo)
        desc = self.t("ficha_desc", nombre=f["nombre"], ticker=f["ticker"], periodo=periodo) + (f" {tr['titular'][:110]}" if tr else "")
        return self.pagina(desde, titulo, desc, cuerpo, "empresas",
                           imagen=f"https://i.ytimg.com/vi/{f['videos'][0][0]}/hqdefault.jpg" if f["videos"] else None)

    def calendario(self, cal):
        desde = "calendario"
        filas = []
        for c in cal["empresas"]:
            f = self.b.FICHA_POR_TICKER.get(c["ticker"])
            nombre = f'<a href="{self.href(desde, "empresas/" + f["id"])}">{e(c["empresa"])}</a>' if f else e(c["empresa"])
            st = {"Confirmada": "st-c", "Estimada": "st-e"}.get(c["estado"], "st-p")
            fecha = self.fecha(c["fecha"]) if c["fecha"] else "—"
            filas.append(f'<tr><td class="txt dt">{e(fecha)}</td><th scope="row" class="txt">{nombre} <span class="tkr">{e(c["ticker"])}</span></th>'
                         f'<td class="txt">{e(self.dic("sectores", c["sector"]))}</td><td class="txt"><span class="st {st}">'
                         f'{e(self.dic("etiquetas", c["estado"]))}</span></td></tr>')
        trimestre = self.periodo(cal["trimestre"])
        cuerpo = f"""<section class="page-head"><p class="eyebrow">IBEX 35</p><h1>{e(self.t('cal_h1'))}</h1>
<p class="lede">{e(self.t('cal_lede'))}</p></section>
<section><h2 class="h-sec">{e(self.t('proximos_informes'))}</h2>{self.proximos_informes(desde)}
<p class="small">{e(self.t('nota_horario'))}</p></section>
<section><h2 class="h-sec">{e(self.t('cal_trimestre_h', trimestre=trimestre))}</h2>
<div class="table-scroll"><table class="data cal-t"><thead><tr><th scope="col" class="txt">{e(self.t('col_fecha'))}</th>
<th scope="col" class="txt">{e(self.t('col_empresa'))}</th><th scope="col" class="txt">{e(self.t('col_sector'))}</th><th scope="col" class="txt">{e(self.t('col_estado'))}</th></tr></thead>
<tbody>{''.join(filas)}</tbody></table></div>
<p class="note">{self.t('cal_fuentes', fecha=self.fecha(cal['actualizado']))}</p></section>"""
        return self.pagina(desde, self.t("cal_h1"), self.t("cal_desc"), cuerpo, "calendario")

    def dividendos(self, nombres):
        desde = "dividendos"
        pagados = self.dividendos_proximos(desde, nombres, pagados=True)
        cuerpo = f"""<section class="page-head"><p class="eyebrow">IBEX 35</p><h1>{e(self.t('div_h1'))}</h1>
<p class="lede">{e(self.t('div_lede'))}</p></section>
<section><h2 class="h-sec">{e(self.t('proximos_dividendos'))}</h2>{self.dividendos_proximos(desde, nombres)}
<p class="small">{e(self.t('div_nota'))}</p></section>
<section><h2 class="h-sec">{e(self.t('div_pagados_h'))}</h2>{pagados}</section>
<section class="aviso-es"><ul>{''.join(f'<li>{e(x)}</li>' for x in self.u['div_avisos'])}</ul></section>"""
        return self.pagina(desde, self.t("div_h1"), self.t("div_desc"), cuerpo, "dividendos")

    def legal(self, ruta_es, clave, actual=None):
        b = self.b
        L = self.d["legal"][clave]
        titular = (f"<ul><li><b>{e(self.t('titular_l'))}:</b> {e(b.TITULAR['nombre'])} ({e(b.TITULAR['empresa'])})</li>"
                   f"<li><b>{e(self.t('nif_l'))}:</b> {e(b.TITULAR['nif'])}</li><li><b>{e(self.t('domicilio_l'))}:</b> {e(b.TITULAR['domicilio'])}</li>"
                   f"<li><b>{e(self.t('correo_l'))}:</b> {b.correo_oculto()}</li></ul>")
        cuerpo_html = (L["html"].replace("{titular}", titular).replace("{ga_id}", b.GA_ID[2:])
                       .replace("{es}", self.raiz(ruta_es)).replace("{responsable}", e(f"{b.TITULAR['nombre']}, {b.TITULAR['empresa']}")))
        cuerpo = f"""<section class="page-head"><p class="eyebrow">{e(L['eyebrow'])}</p><h1>{e(L['h1'])}</h1>{f'<p class="lede">{e(L["lede"])}</p>' if L.get('lede') else ''}</section>
<section class="prose">
{cuerpo_html}
</section>"""
        return self.pagina(ruta_es, L["h1"], L["desc"], cuerpo, actual)


def alternos(b, ruta_es):
    """<link rel="alternate" hreflang> entre la página en español y sus versiones; vacío si la página solo existe en español."""
    if ruta_idioma("en", ruta_es) is None:
        return ""
    partes = [p for p in ruta_es.split("/") if p]
    if len(partes) == 2 and partes[1] not in {f["id"] for f in b.FICHAS}:
        return ""
    es = f"{b.DOMINIO}/{ruta_es + '/' if ruta_es else ''}"
    out = [f'<link rel="alternate" hreflang="es" href="{es}">', f'<link rel="alternate" hreflang="x-default" href="{es}">']
    out += [f'<link rel="alternate" hreflang="{IDIOMAS[c]["html"]}" href="{b.DOMINIO}/{ruta_idioma(c, ruta_es)}/">' for c in IDIOMAS]
    return "\n".join(out) + "\n"


def selector(ruta_es, r, actual="es"):
    """Selector de idioma de la cabecera. r = prefijo hasta la raíz del sitio. Si la página no existe en otro idioma, lleva a su portada."""
    destino_es = ruta_es if ruta_idioma("en", ruta_es) is not None else ruta_es
    items = [("es", "ES", "Español", destino_es)]
    for c, cfg in IDIOMAS.items():
        ri = ruta_idioma(c, ruta_es) or c
        items.append((c, cfg["corto"], cfg["nombre"], ri))
    links = []
    for c, corto, nombre, ruta in items:
        actual_attr = ' aria-current="true"' if c == actual else ""
        links.append(f'<a href="{r}{ruta + "/" if ruta else ""}index.html" hreflang="{c}" lang="{c}" title="{nombre}"{actual_attr}>{corto}</a>')
    return f'<nav class="langs" aria-label="Idioma / Language">{"".join(links)}</nav>'


def construir(b, cal):
    """Escribe las páginas de los tres idiomas con b.escribir y devuelve sus rutas para el sitemap."""
    rutas, faltan = [], {}
    nombres = b.nombres_ibex(cal)
    for c in IDIOMAS:
        L = Idioma(b, c)
        R = L.cfg["rutas"]
        paginas = [("", L.portada(cal, nombres)), ("empresas", L.empresas()), ("calendario", L.calendario(cal)),
                   ("dividendos", L.dividendos(nombres)), ("quienes-somos", L.legal("quienes-somos", "quienes", "quienes-somos")),
                   ("aviso-legal", L.legal("aviso-legal", "aviso")), ("privacidad", L.legal("privacidad", "privacidad"))]
        paginas += [(f"empresas/{f['id']}", L.ficha(f)) for f in b.FICHAS]
        for ruta_es, contenido in paginas:
            ri = ruta_idioma(c, ruta_es)
            b.escribir(f"{ri}/index.html", contenido)
            rutas.append(f"{ri}/")
        faltan[c] = L.faltan
    return rutas, faltan


def resumen_faltan(faltan):
    out = {}
    for c, f in faltan.items():
        x = {k: (sorted(v) if isinstance(v, set) else v) for k, v in f.items() if v}
        if x:
            out[c] = x
    return out


if __name__ == "__main__":
    if "--faltan" in sys.argv:
        sys.path.insert(0, str(AQUI))
        import build as B
        cal = json.loads((AQUI / "datos" / "calendario-3T26.json").read_text(encoding="utf-8"))
        B.NOMBRES = B.nombres_ibex(cal)
        B.escribir = lambda ruta, contenido: None
        _, faltan = construir(B, cal)
        print(json.dumps(resumen_faltan(faltan), ensure_ascii=False, indent=1))
    else:
        print(__doc__)
