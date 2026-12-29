#!/usr/bin/env python3
"""Landing de herramientas (afiliados) de este canal, en su propio subdominio de aiacciones.es. Daniel, 11-dic-2026.

Cada canal tiene su carpeta <canal>/landing/ con este mismo archivo, su config.json (todos los textos, en el idioma del canal)
y assets/ (banners de TradingView en su idioma). Es independiente de los otros canales y de aiacciones.es:
otra carpeta, otra rama publicada (landing-<slug>-publicada), otro workflow y otro actualizar.php en el hosting.

Uso:  python3 <canal>/landing/landing.py      -> arma <canal>/landing/web/ (se commitea; el workflow lo publica)
Para cambiar textos o enlaces: editar config.json y volver a correrlo. Sin dependencias (solo la biblioteca estándar).
Reglas: solo enlaces de afiliado de TradingView, Stock Analysis y (donde config.json lo traiga) AvaTrade; nunca tono de recomendación de inversión.
"""
import html
import json
import os
import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
WEB = AQUI / "web"
e = html.escape

CSS = """:root{--bg:#f4f7f6;--surface:#fff;--ink:#0b1f2a;--muted:#52656f;--line:#dce5e2;--navy:#12333f;--navy2:#0b1f2a;--teal:#157a4b;--teal2:#0f5e39;--gold:#2bb673;--link:#126b43;--warn:#b7791f;color-scheme:light}
*{box-sizing:border-box;min-width:0}html{-webkit-text-size-adjust:100%;scroll-padding-top:80px}
body{margin:0;color:var(--ink);background:var(--bg);font:400 17px/1.7 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;overflow-x:clip}
a{color:var(--link);text-underline-offset:3px}a:hover{color:var(--navy)}
img{max-width:100%;height:auto}
.wrap{max-width:980px;margin:0 auto;padding-inline:20px}
header{background:var(--navy2);color:#fff;position:sticky;top:0;z-index:5;box-shadow:0 1px 0 rgba(255,255,255,.08)}
.bar{max-width:980px;margin:0 auto;padding:12px 20px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.brand{font:700 19px/1.2 system-ui,sans-serif;color:#fff;text-decoration:none;flex:1;display:flex;align-items:center;gap:10px}
.brand::before{content:"";width:12px;height:12px;border-radius:3px;background:var(--gold);transform:rotate(45deg)}
.brand:hover{color:#fff}
.yt{display:inline-flex;align-items:center;gap:8px;padding:8px 16px;border-radius:999px;background:#fff;color:var(--navy2);text-decoration:none;font-weight:700;font-size:14px}
.yt svg{color:#e00}.yt:hover{color:var(--navy2);filter:brightness(.95)}
.hero{background:radial-gradient(900px 380px at 85% -10%,rgba(43,182,115,.45) 0,transparent 60%),radial-gradient(700px 300px at 0% 120%,rgba(43,182,115,.18) 0,transparent 60%),linear-gradient(160deg,var(--navy) 0,var(--navy2) 100%);color:#fff;padding:56px 0 88px}
.hero .eyebrow{color:var(--gold)}
.hero h1{font-size:clamp(32px,5.5vw,52px);line-height:1.15;margin:0 0 14px;max-width:760px}
.hero .lede{font-size:19px;color:#d5e3df;max-width:700px;margin:0}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px;padding:0;list-style:none}
.chips a{display:inline-block;padding:8px 16px;border:1px solid rgba(255,255,255,.35);border-radius:999px;color:#fff;text-decoration:none;font-weight:600;font-size:15px}
.chips a:hover{background:rgba(255,255,255,.12);color:#fff}
.hero-legal{padding:40px 0 64px}
main{padding-block:0 64px;display:grid;gap:28px;margin-top:-56px;position:relative}
.eyebrow{margin:0 0 8px;color:var(--teal);font-weight:700;font-size:14px}
h2{font-size:clamp(24px,3.5vw,30px);line-height:1.25;margin:0}h3{font-size:19px;margin:26px 0 8px}
.publi{margin:0;padding:16px 20px;background:var(--surface);border:1px solid var(--line);border-inline-start:5px solid var(--gold);border-radius:12px;font-size:15px;box-shadow:0 10px 30px rgba(11,31,42,.08)}
.tool{padding:30px;background:var(--surface);border:1px solid var(--line);border-radius:16px;box-shadow:0 10px 30px rgba(11,31,42,.06)}
.tool-head{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:6px}
.tag{display:inline-block;padding:4px 12px;border-radius:999px;font-size:13px;font-weight:700;background:#e2f5eb;color:var(--teal2)}
.tag.ad{background:#fbf1dc;color:#8a5a0b}
.tool ul{list-style:none;padding:0;margin:10px 0;display:grid;gap:8px}
.tool li{position:relative;padding-inline-start:30px}
.tool li::before{content:"";position:absolute;inset-inline-start:0;top:.55em;width:18px;height:18px;border-radius:50%;background:#e2f5eb url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M4 8.5l2.5 2.5L12 5.5' fill='none' stroke='%23157a4b' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") center/14px no-repeat}
.tool.ava li::before{background:#fbf1dc url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M8 4v5M8 11.5v.5' fill='none' stroke='%23b7791f' stroke-width='2' stroke-linecap='round'/%3E%3C/svg%3E") center/14px no-repeat}
.banner{margin:20px 0}.banner img{display:block;border-radius:10px;margin-inline:auto}
.practica{margin-top:24px;padding:18px 20px;background:#eef8f3;border-radius:12px}
.practica h3{margin-top:0}
.btn{display:inline-block;padding:13px 26px;background:var(--teal);color:#fff;border-radius:10px;text-decoration:none;font-weight:700;margin-top:10px;box-shadow:0 6px 16px rgba(21,122,75,.25)}
.btn:hover{color:#fff;background:var(--teal2)}
.ava-boton{text-align:center}
.ava .btn{background:var(--navy);box-shadow:0 6px 16px rgba(18,51,63,.25)}.ava .btn:hover{background:var(--navy2)}
.ava-banners{display:grid;gap:14px;justify-items:center;margin:18px 0}.ava-banners img{display:block;height:auto;max-width:100%;border-radius:12px;box-shadow:0 8px 24px rgba(0,0,0,.18)}
.ava-texto{text-align:center;max-width:620px;margin:26px auto 0}.ava-texto h3{margin:0 0 6px}.ava-texto p{margin:0;color:var(--muted)}
.ava-video{width:400px;height:225px;margin:16px auto 18px;border-radius:12px;overflow:hidden;background:#000;box-shadow:0 8px 24px rgba(0,0,0,.18)}.ava-video iframe{width:400px;height:225px;border:0;display:block}
@media(max-width:480px){.ava-video{zoom:.75}.ava-banners img{width:260px;height:auto}}
.riesgo{margin:16px 0;padding:14px 18px;border:2px solid var(--warn);border-radius:12px;background:#fdf6e7;color:#5a3d0a;font-weight:700;font-size:16px}
.pendiente{display:flex;align-items:center;justify-content:center;max-width:100%;margin:auto;padding:12px;border:2px dashed var(--warn);border-radius:12px;background:#fdf6e7;color:#5a3d0a;font:700 15px/1.4 system-ui,sans-serif;text-align:center}
.entidad{padding:14px 18px;background:#eef2f8;border-radius:12px;font-size:15px}
.pdf{display:inline-flex;align-items:center;gap:8px;font-weight:600}
.avisos{padding:22px 26px;background:#e8edf4;border-radius:16px;font-size:14px;color:var(--muted)}
.avisos ul{display:grid;gap:8px;margin:0;padding-inline-start:18px}
.prose{padding:30px;background:var(--surface);border:1px solid var(--line);border-radius:16px}
.prose h2{font-size:22px;margin-top:26px}.prose h2:first-child{margin-top:0}
.ltr{direction:ltr;unicode-bidi:isolate}
footer{background:var(--navy2);color:#b8c3d6;padding:30px 0 44px;font-size:14px}
footer a{color:#fff}footer a:hover{color:var(--gold)}
footer p{margin:6px 0}
@media(max-width:600px){.tool,.prose{padding:22px}.hero{padding:40px 0 76px}body{font-size:16px}}
"""

# Versión del CSS en la URL: el hosting cachea styles.css 1 día y los cambios de diseño no se veían.
import hashlib
CSS_V = hashlib.md5(CSS.encode()).hexdigest()[:8]

YT_SVG = ('<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 '
          '31 31 0 0 0 .5 12a31 31 0 0 0 .5 4.8 3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8ZM9.7 15.1V8.9l5.8 3.1-5.8 3.1Z"/></svg>')


def afiliado(url, programa, ubicacion, contenido, clase=""):
    cl = f' class="{clase}"' if clase else ""
    return (f'<a href="{e(url)}"{cl} target="_blank" rel="sponsored noopener" data-afiliado="{programa}" '
            f'data-ubicacion="{ubicacion}">{contenido}</a>')


def ga_head(ga_id):
    """Google Analytics solo si config.json trae ga_id; con consentimiento denegado por defecto (sin cookies hasta «Aceptar»)."""
    if not ga_id:
        return ""
    return ("<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}"
            "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied'});"
            "try{var c=JSON.parse(localStorage.getItem('aiacc-cookies'));if(c&&c.c==='si'&&Date.now()-c.t<31536e6)"
            "gtag('consent','update',{analytics_storage:'granted'});}catch(e){}"
            f"gtag('js',new Date());gtag('config','{ga_id}');</script>\n"
            f'<script async src="https://www.googletagmanager.com/gtag/js?id={ga_id}"></script>\n')


JS_GA = """(function(){var bar=document.getElementById('cookie-bar');if(!bar)return;var K='aiacc-cookies';
var leer=function(){try{var v=JSON.parse(localStorage.getItem(K));return v&&Date.now()-v.t<31536e6?v.c:null}catch(e){return null}};
if(leer()===null)bar.hidden=false;
document.addEventListener('click',function(ev){var b=ev.target.closest('[data-cookies]');if(!b)return;var c=b.dataset.cookies;
if(c==='config'){bar.hidden=false;return}try{localStorage.setItem(K,JSON.stringify({c:c,t:Date.now()}))}catch(e){}bar.hidden=true;
if(window.gtag)gtag('consent','update',{analytics_storage:c==='si'?'granted':'denied'});});
document.addEventListener('click',function(ev){var a=ev.target.closest('a[data-afiliado]');if(!a||typeof gtag!=='function')return;
gtag('event','clic_afiliado',{programa:a.dataset.afiliado,ubicacion:a.dataset.ubicacion||'',transport_type:'beacon'});});})();
"""


def pagina(c, ruta, titulo, descripcion, cuerpo, hero=""):
    t = c["textos"]
    r = "../" * len([p for p in ruta.split("/") if p])
    url = f"{c['dominio']}/{ruta + '/' if ruta else ''}"
    ga = c.get("ga_id", "")
    titulo_full = titulo if titulo == c["canal"] else f"{titulo} · {c['canal']}"
    cookies = (f' · <button type="button" data-cookies="config" style="background:none;border:0;color:var(--link);cursor:pointer;padding:0;font:inherit">{e(t["cookies_config"])}</button>'
               if ga else "")
    barra = (f'<div id="cookie-bar" role="dialog" aria-live="polite" hidden style="position:fixed;inset-inline:12px;bottom:12px;max-width:640px;margin:auto;'
             f'padding:14px 16px;background:var(--surface);border:1px solid var(--line);border-radius:10px;z-index:9">'
             f'<p style="margin:0 0 10px;font-size:14px">{t["cookies_texto"].format(privacidad=r + "privacy/index.html")}</p>'
             f'<button class="btn" type="button" data-cookies="no" style="background:#444">{e(t["cookies_no"])}</button> '
             f'<button class="btn" type="button" data-cookies="si">{e(t["cookies_si"])}</button></div>\n<script src="{r}assets/app.js" defer></script>\n'
             if ga else "")
    return f"""<!doctype html>
<html lang="{c['lang']}" dir="{c['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo_full)}</title>
<meta name="description" content="{e(descripcion)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(c['canal'])}">
<meta property="og:locale" content="{c['og_locale']}">
<meta property="og:title" content="{e(titulo_full)}">
<meta property="og:description" content="{e(descripcion)}">
<meta property="og:url" content="{url}">
<link rel="stylesheet" href="{r}assets/styles.css?v={CSS_V}">
{ga_head(ga)}</head>
<body>
<header><div class="bar">
<a class="brand" href="{r}index.html">{e(c['canal'])}</a>
<a class="yt" href="{e(c['youtube'])}" target="_blank" rel="noopener">{YT_SVG}<span>{e(t['canal_btn'])}</span></a>
</div></header>
{hero}<main class="wrap">
{cuerpo}
</main>
<footer><div class="wrap">
<p>{t['pie']}</p>
<p><a href="{r}index.html">{e(t['nav_inicio'])}</a> · <a href="{r}legal/index.html">{e(t['nav_legal'])}</a> · <a href="{r}privacy/index.html">{e(t['nav_privacidad'])}</a> · <a href="{e(c['youtube'])}" target="_blank" rel="noopener">YouTube</a>{cookies}</p>
</div></footer>
{barra}</body>
</html>
"""


def portada(c):
    t = c["textos"]
    b = c["banners"]
    banner = (f'<picture><source media="(min-width: 760px)" srcset="assets/{b["728"]} 1x, assets/{b["1456"]} 2x" width="728" height="90">'
              f'<img src="assets/{b["300"]}" srcset="assets/{b["600"]} 2x" width="300" height="250" alt="{e(t["banner_alt"])}" loading="lazy"></picture>')
    li = lambda xs: "".join(f"<li>{x}</li>" for x in xs)
    tv = f"""<section class="tool" id="tradingview">
<div class="tool-head"><h2>TradingView</h2><span class="tag">{e(t.get('tag_tool', ''))}</span></div>
<p class="banner">{afiliado(c['tradingview'], 'tradingview', 'banner', banner)}</p>
<p>{t['tv_intro']}</p>
<h3>{e(t['que_puedes_h'])}</h3><ul>{li(t['tv_lista'])}</ul>
<h3>{e(t['planes_h'])}</h3><p>{t['tv_planes']}</p>
{f"<div class='practica'><h3>{e(t['tv_practica_h'])}</h3><p>{t['tv_practica']}</p></div>" if t.get('tv_practica') else ''}
<p>{afiliado(c['tradingview'], 'tradingview', 'boton', e(t['tv_boton']), 'btn')}</p>
</section>"""
    sa = ""
    if c.get("stockanalysis"):
        sa = f"""<section class="tool">
<h2>Stock Analysis</h2>
<p>{t['sa_intro']}</p>
<h3>{e(t['que_puedes_h'])}</h3><ul>{li(t['sa_lista'])}</ul>
<h3>{e(t['planes_h'])}</h3><p>{t['sa_planes']}</p>
<p>{afiliado(c['stockanalysis'], 'stockanalysis', 'boton', e(t['sa_boton']), 'btn')}</p>
</section>"""
    ava = ""
    if c.get("avatrade"):
        a = c["avatrade"]
        # Faltan datos de Daniel (enlace, banner o vídeo): el build falla para que landing-UAEEN.yml no publique nada.
        # Con VISTA_PREVIA=1 se arma igual, con recuadros «pendiente» en su lugar (solo para enseñar la vista previa).
        faltan = [k for k in ("enlace", "imagen", "video") if not a.get(k)]
        if faltan and os.environ.get("VISTA_PREVIA") != "1":
            sys.exit(f"config.json: faltan datos de AvaTrade ({', '.join(faltan)}); no se publica. Vista previa: VISTA_PREVIA=1")
        pend = lambda txt, w, h: f'<div class="pendiente" style="width:{w}px;height:{h}px">{e(txt)}</div>'
        enlace = a.get("enlace") or "#pendiente"
        # Solo el banner cuadrado, alojado en assets/ (las imágenes de tracking.avapartner.com no cargan fuera de su panel).
        if a.get("imagen"):
            pic = f'<img src="assets/{e(a["imagen"])}" width="{a.get("imagen_lado", 300)}" height="{a.get("imagen_alto") or a.get("imagen_lado", 300)}" alt="{e(t["ava_alt"])}" loading="lazy">'
            imgs = f'<div class="ava-banners">{afiliado(enlace, "avatrade", "banner", pic)}</div>'
        else:
            imgs = f'<div class="ava-banners">{pend("Banner cuadrado de AvaTrade (pendiente)", 300, 300)}</div>'
        boton = afiliado(enlace, "avatrade", "boton", e(t["ava_boton"]), "btn")
        if a.get("video"):
            marco = (f'<div class="ava-video" style="width:400px;max-width:100%;height:225px;margin:16px auto 18px"><iframe src="{e(a["video"])}" '
                     f'title="{e(t["ava_video_t"])}" width="400" height="225" loading="lazy" frameborder="0" scrolling="no" allow="autoplay; fullscreen"></iframe></div>')
        else:
            marco = f'<div class="ava-video">{pend("Vídeo de AvaTrade (pendiente)", 400, 225)}</div>'
        pdf = (f'<p><a class="pdf" href="{e(a["riesgo_pdf"])}" target="_blank" rel="noopener">{e(t["ava_pdf"])}</a></p>'
               if a.get("riesgo_pdf") else "")
        # Guía de AvaPartner (3.2, 3.6, 3.7): aviso de riesgo junto a la publicidad, encima y debajo, visible y en negrita.
        ava = f"""<section class="tool ava" id="avatrade">
<div class="tool-head"><h2>AvaTrade</h2><span class="tag ad">{e(t['ava_tag'])}</span></div>
<p class="riesgo">{t['ava_riesgo']}</p>
{imgs}
<p class="ava-boton">{boton}</p>
<div class="ava-texto"><h3>{e(t["ava_video_h"])}</h3><p>{t["ava_video_p"]}</p></div>
{marco}
<p class="riesgo">{t['ava_riesgo']}</p>
<p>{t['ava_intro']}</p>
<ul>{li(t['ava_lista'])}</ul>
<p class="entidad">{t['ava_entidad']}</p>
{pdf}
</section>"""
    chips = ([("#avatrade", "AvaTrade")] if c.get("avatrade") else []) + [("#tradingview", "TradingView")]
    hero = f"""<section class="hero"><div class="wrap">
<p class="eyebrow">{e(t['eyebrow'])}</p>
<h1>{e(t['h1'])}</h1>
<p class="lede">{t['lede']}</p>
<ul class="chips">{''.join(f'<li><a href="{h}">{e(n)}</a></li>' for h, n in chips)}</ul>
</div></section>
"""
    cuerpo = f"""<p class="publi">{t['publi']}</p>
{ava}
{tv}
{sa}
<section class="avisos"><ul>{li(t['avisos'])}</ul></section>"""
    return pagina(c, "", t["titulo"], t["descripcion"], cuerpo, hero)


def legal(c, ruta, clave):
    L = c["textos"][clave]
    T = c["titular"]
    datos = (f"<ul><li><b>{e(L['l_titular'])}:</b> {e(T['nombre'])} ({e(T['empresa'])})</li>"
             f"<li><b>{e(L['l_nif'])}:</b> <span class=\"ltr\">{e(T['nif'])}</span></li>"
             f"<li><b>{e(L['l_domicilio'])}:</b> {e(T['domicilio'])}</li>"
             f"<li><b>{e(L['l_correo'])}:</b> <span class=\"ltr\">{e(T['email_visible'])}</span></li></ul>")
    hero = f"""<section class="hero hero-legal"><div class="wrap"><p class="eyebrow">{e(L['eyebrow'])}</p><h1>{e(L['h1'])}</h1></div></section>
"""
    cuerpo = f"""<section class="prose">
{L['html'].replace('{titular}', datos).replace('{ga_id}', c.get('ga_id', '')[2:])}
</section>"""
    return pagina(c, ruta, L["h1"], L["descripcion"], cuerpo, hero)


def escribir(ruta, contenido):
    p = WEB / ruta
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(contenido, encoding="utf-8")


def main():
    c = json.loads((AQUI / "config.json").read_text(encoding="utf-8"))
    if WEB.exists():
        shutil.rmtree(WEB)
    escribir("index.html", portada(c))
    escribir("legal/index.html", legal(c, "legal", "legal"))
    escribir("privacy/index.html", legal(c, "privacy", "privacidad"))
    escribir("assets/styles.css", CSS)
    if c.get("ga_id"):
        escribir("assets/app.js", JS_GA)
    for nombre in c["banners"].values():
        shutil.copyfile(AQUI / "assets" / nombre, WEB / "assets" / nombre)
    im = (c.get("avatrade") or {}).get("imagen")
    if im:
        shutil.copyfile(AQUI / "assets" / im, WEB / "assets" / im)
    urls = "".join(f"<url><loc>{c['dominio']}/{r}</loc></url>" for r in ("", "legal/", "privacy/"))
    escribir("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    escribir("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {c['dominio']}/sitemap.xml\n")
    # /preview-avatrade/ fue la página de prueba del 29-dic-2026. actualizar.php no borra archivos, así que se sustituye por una redirección.
    for ruta, destino in (("", "../"), ("legal/", "../../legal/"), ("privacy/", "../../privacy/")):
        escribir(f"preview-avatrade/{ruta}index.html", '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
                 f'<title>Moved</title><meta http-equiv="refresh" content="0;url={destino}"></head><body><a href="{destino}">Continue</a></body></html>\n')
    print("Landing armada en", WEB)


if __name__ == "__main__":
    main()
