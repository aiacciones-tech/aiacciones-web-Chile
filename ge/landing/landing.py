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
import shutil
from pathlib import Path

AQUI = Path(__file__).resolve().parent
WEB = AQUI / "web"
e = html.escape

CSS = """:root{--bg:#f3f4f7;--surface:#fff;--ink:#0b1a2e;--muted:#55627a;--line:#dde2ea;--navy:#13294b;--navy2:#0b1a2e;--gold:#d4af37;--gold2:#a8871f;--link:#1f4e8c;--warn:#b7791f;color-scheme:light}
*{box-sizing:border-box;min-width:0}html{-webkit-text-size-adjust:100%;scroll-padding-top:80px}
body{margin:0;color:var(--ink);background:var(--bg);font:400 17px/1.7 system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;overflow-x:clip}
a{color:var(--link);text-underline-offset:3px}a:hover{color:var(--navy2)}
img{max-width:100%;height:auto}
.wrap{max-width:980px;margin:0 auto;padding-inline:20px}
header{background:var(--navy2);color:#fff;position:sticky;top:0;z-index:5;box-shadow:0 1px 0 rgba(255,255,255,.08)}
.bar{max-width:980px;margin:0 auto;padding:12px 20px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.brand{font:700 19px/1.2 system-ui,sans-serif;color:#fff;text-decoration:none;flex:1;display:flex;align-items:center;gap:10px}
.brand::before{content:"";width:12px;height:12px;border-radius:3px;background:var(--gold);transform:rotate(45deg)}
.brand:hover{color:#fff}
.yt{display:inline-flex;align-items:center;gap:8px;padding:8px 16px;border-radius:999px;background:#fff;color:var(--navy2);text-decoration:none;font-weight:700;font-size:14px}
.yt svg{color:#e00}.yt:hover{color:var(--navy2);filter:brightness(.95)}
.hero{background:radial-gradient(1200px 400px at 85% -10%,#2a4f86 0,transparent 60%),linear-gradient(160deg,var(--navy) 0,var(--navy2) 100%);color:#fff;padding:56px 0 88px}
.hero .eyebrow{color:var(--gold)}
.hero h1{font-size:clamp(32px,5.5vw,50px);line-height:1.15;margin:0 0 14px;max-width:760px;letter-spacing:-.01em}
.hero .lede{font-size:19px;color:#d9e1ee;max-width:700px;margin:0}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px;padding:0;list-style:none}
.chips a{display:inline-block;padding:8px 16px;border:1px solid rgba(255,255,255,.35);border-radius:999px;color:#fff;text-decoration:none;font-weight:600;font-size:15px}
.chips a:hover{background:rgba(255,255,255,.12);color:#fff}
.hero-legal{padding:40px 0 64px}
main{padding-block:0 64px;display:grid;gap:28px;margin-top:-56px;position:relative}
.eyebrow{margin:0 0 8px;color:var(--navy);font-weight:700;font-size:14px;letter-spacing:.04em;text-transform:uppercase}
h2{font-size:clamp(24px,3.5vw,30px);line-height:1.25;margin:0}h3{font-size:19px;margin:26px 0 8px}
.publi{margin:0;padding:16px 20px;background:var(--surface);border:1px solid var(--line);border-inline-start:5px solid var(--gold);border-radius:12px;font-size:15px;box-shadow:0 10px 30px rgba(11,26,46,.08)}
.tool{padding:30px;background:var(--surface);border:1px solid var(--line);border-radius:16px;box-shadow:0 10px 30px rgba(11,26,46,.06)}
.tool-head{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:6px}
.tag{display:inline-block;padding:4px 12px;border-radius:999px;font-size:13px;font-weight:700;background:#e7edf6;color:var(--navy)}
.tag.ad{background:#fbf1dc;color:#7a5408;text-transform:uppercase;letter-spacing:.05em}
.tool ul{list-style:none;padding:0;margin:10px 0;display:grid;gap:8px}
.tool li{position:relative;padding-inline-start:30px}
.tool li::before{content:"";position:absolute;inset-inline-start:0;top:.4em;width:18px;height:18px;border-radius:50%;background:#e7edf6 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M4 8.5l2.5 2.5L12 5.5' fill='none' stroke='%2313294b' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") center/14px no-repeat}
.tool.ava li::before{background:#fbf1dc url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M8 4v5M8 11.5v.5' fill='none' stroke='%23b7791f' stroke-width='2' stroke-linecap='round'/%3E%3C/svg%3E") center/14px no-repeat}
.banner{margin:20px 0}.banner img{display:block;border-radius:10px;margin-inline:auto}
.practica{margin-top:24px;padding:18px 20px;background:#eef2f8;border-radius:12px}
.practica h3{margin-top:0}
.btn{display:inline-block;padding:13px 26px;background:var(--navy);color:#fff;border-radius:10px;text-decoration:none;font-weight:700;margin-top:10px;box-shadow:0 6px 16px rgba(19,41,75,.25)}
.btn:hover{color:#fff;background:var(--navy2)}
.ava-boton{text-align:center}
.ava .btn{background:var(--gold);color:var(--navy2);box-shadow:0 6px 16px rgba(168,135,31,.3)}.ava .btn:hover{background:#c39f2c;color:var(--navy2)}
.ava-banners{display:grid;gap:14px;justify-items:center;margin:18px 0}.ava-banners img{display:block;border-radius:12px;box-shadow:0 8px 24px rgba(0,0,0,.18)}
.ava-texto{text-align:center;max-width:620px;margin:26px auto 0}.ava-texto h3{margin:0 0 6px}.ava-texto p{margin:0;color:var(--muted)}
.ava-video{width:400px;max-width:100%;height:225px;margin:16px auto 18px;border-radius:12px;overflow:hidden;background:var(--navy2);box-shadow:0 8px 24px rgba(0,0,0,.18)}
.ava-video iframe{width:400px;height:225px;border:0;display:block}
.ava-video .consent{height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:18px;text-align:center;color:#d9e1ee;font-size:13px;line-height:1.45}
.ava-video .consent button{font:700 15px system-ui,sans-serif;padding:10px 20px;border:0;border-radius:999px;background:var(--gold);color:var(--navy2);cursor:pointer}
.ava-video .consent a{color:#fff}
@media(max-width:480px){.ava-video{width:300px;height:169px}.ava-video iframe{zoom:.75}.ava-video .consent{font-size:12px;padding:10px}}
.riesgo{margin:16px 0;padding:14px 18px;border:2px solid var(--warn);border-radius:12px;background:#fdf6e7;color:#4d3407;font-size:15px;line-height:1.55}
.riesgo b{display:block;font-size:16px;margin-bottom:2px}
.ab18{display:inline-block;margin-inline-end:6px;padding:1px 8px;border-radius:6px;background:#4d3407;color:#fff;font-weight:700;font-size:13px}
.pdf{display:inline-flex;align-items:center;gap:8px;font-weight:600}
.avisos{padding:22px 26px;background:#e6eaf1;border-radius:16px;font-size:14px;color:var(--muted)}
.avisos ul{display:grid;gap:8px;margin:0;padding-inline-start:18px}
.prose{padding:30px;background:var(--surface);border:1px solid var(--line);border-radius:16px}
.prose h2{font-size:22px;margin-top:26px}.prose h2:first-child{margin-top:0}
.ltr{direction:ltr;unicode-bidi:isolate}
footer{background:var(--navy2);color:#b8c4d8;padding:30px 0 44px;font-size:14px}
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


JS_VIDEO = """document.addEventListener('click',function(ev){var b=ev.target.closest('[data-video]');if(!b)return;
var box=b.closest('.ava-video');var f=document.createElement('iframe');f.src=box.dataset.src+'&sid='+Math.random();f.title=box.dataset.title;
f.width=400;f.height=225;f.setAttribute('allow','autoplay; fullscreen');f.setAttribute('scrolling','no');box.innerHTML='';box.appendChild(f);});
"""


JS_V = hashlib.md5(JS_VIDEO.encode()).hexdigest()[:8]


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
    video_js = (f'<script src="{r}assets/video.js?v={JS_V}" defer></script>\n'
                if ruta == "" and (c.get("avatrade") or {}).get("enlace") and (c.get("avatrade") or {}).get("video") else "")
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
{barra}{video_js}</body>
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
    a = c.get("avatrade") or {}
    enlace = a.get("enlace")
    if enlace:  # Sin el enlace de afiliado de Daniel no sale la sección (nunca un enlace a medias).
        # Imagen alojada en assets/ (las de tracking.avapartner.com no cargan fuera de su web). Solo el cuadrado.
        im = a.get("imagen") or {}
        imgs = ""
        if im.get("cuadrado"):
            pic = f'<img src="assets/{e(im["cuadrado"])}" width="{im.get("ancho", 357)}" height="{im.get("alto", 356)}" alt="{e(t["ava_alt"])}" loading="lazy">'
            imgs = f'<div class="ava-banners">{afiliado(enlace, "avatrade", "banner", pic)}</div>'
        boton = afiliado(enlace, "avatrade", "boton", e(t["ava_boton"]), "btn")
        video = ""
        if a.get("video"):
            # Dos clics (§ 25 TDDDG, Art. 6 Abs. 1 lit. a DSGVO): el iframe de AvaPartner solo se carga cuando el visitante pulsa.
            video = (f'<div class="ava-texto"><h3>{e(t["ava_video_h"])}</h3><p>{t["ava_video_p"]}</p></div>'
                     f'<div class="ava-video" data-src="{e(a["video"])}" data-title="{e(t["ava_video_t"])}">'
                     f'<div class="consent"><button type="button" data-video>{e(t["ava_video_boton"])}</button>'
                     f'<span>{t["ava_video_consent"]}</span></div></div>')
        riesgo = f'<div class="riesgo">{t["ava_riesgo"]}</div>'
        ava = f"""<section class="tool ava" id="avatrade">
<div class="tool-head"><h2>AvaTrade</h2><span class="tag ad">{e(t['ava_tag'])}</span></div>
{riesgo}
{imgs}
<p class="ava-boton">{boton}</p>
{video}
{riesgo}
<p>{t['ava_intro']}</p>
<ul>{li(t['ava_lista'])}</ul>
<p><a class="pdf" href="{e(a['riesgo_pdf'])}" target="_blank" rel="noopener">{e(t['ava_pdf'])}</a></p>
</section>"""
    chips = ([("#avatrade", "AvaTrade")] if ava else []) + [("#tradingview", "TradingView")]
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
    a = c.get("avatrade") or {}
    if a.get("enlace"):
        im = a.get("imagen") or {}
        if im.get("cuadrado"):
            shutil.copyfile(AQUI / "assets" / im["cuadrado"], WEB / "assets" / im["cuadrado"])
        if a.get("video"):
            escribir("assets/video.js", JS_VIDEO)
    urls = "".join(f"<url><loc>{c['dominio']}/{r}</loc></url>" for r in ("", "legal/", "privacy/"))
    escribir("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    escribir("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {c['dominio']}/sitemap.xml\n")
    print("Landing armada en", WEB)


if __name__ == "__main__":
    main()
