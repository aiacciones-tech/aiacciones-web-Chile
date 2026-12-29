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

CSS = """:root{--bg:#1b1b1a;--surface:#232322;--ink:#fff;--muted:#a3a3a0;--line:#353533;--accent:#3b86e6;--link:#6aa8f0;color-scheme:dark}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;color:var(--ink);background:var(--bg);font:400 16px/1.7 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans Arabic",Tahoma,sans-serif}
[dir=rtl] body{font-family:"Segoe UI",Tahoma,"Noto Sans Arabic",system-ui,sans-serif;line-height:1.85}
a{color:var(--link);text-underline-offset:3px}a:hover{color:var(--accent)}
img{max-width:100%;height:auto}
.wrap{max-width:860px;margin:0 auto;padding-inline:20px}
header{border-bottom:1px solid var(--line);background:rgba(27,27,26,.95);position:sticky;top:0;z-index:5}
.bar{max-width:860px;margin:0 auto;padding:12px 20px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.brand{font:700 19px/1.2 system-ui,sans-serif;color:var(--ink);text-decoration:none;flex:1}
.brand span{color:var(--accent)}
.yt{display:inline-flex;align-items:center;gap:7px;padding:7px 14px;border:1px solid var(--line);border-radius:999px;color:var(--ink);text-decoration:none;font-weight:600;font-size:14px}
.yt:hover{border-color:var(--ink);color:var(--ink)}
main{padding-block:32px 56px;display:grid;gap:36px}
.eyebrow{margin:0 0 6px;color:var(--accent);font-weight:600;font-size:13px;letter-spacing:.06em;text-transform:uppercase}
h1{font-size:clamp(28px,5vw,40px);line-height:1.2;margin:0 0 12px}
h2{font-size:24px;margin:0 0 10px}h3{font-size:18px;margin:22px 0 6px}
.lede{font-size:18px;color:#dcdcd8;margin:0}
.publi{margin:0;padding:12px 16px;border-inline-start:3px solid var(--accent);background:rgba(255,255,255,.03);font-size:14px}
.tool{padding:22px;background:var(--surface);border:1px solid var(--line);border-radius:10px}
.tool ul,.avisos ul,.prose ul{padding-inline-start:20px;margin:8px 0}
.banner{margin:14px 0 18px}.banner img{display:block;border:1px solid var(--line);border-radius:6px}
.btn{display:inline-block;padding:11px 20px;background:var(--accent);color:#fff;border-radius:6px;text-decoration:none;font-weight:600}
.btn:hover{color:#fff;filter:brightness(1.1)}
.ava-banners{display:grid;gap:12px;justify-items:center;margin:14px 0}.ava-banners img{display:block;border-radius:6px}
.riesgo{margin:0 0 14px;padding:12px 16px;border:2px solid #e0a43a;border-radius:6px;background:rgba(224,164,58,.08);font-weight:700}
.avisos{padding:18px 20px;border:1px dashed var(--line);border-radius:6px;font-size:14px;color:var(--muted)}
.avisos ul{display:grid;gap:6px}
.prose h2{margin-top:26px}
.ltr{direction:ltr;unicode-bidi:isolate}
footer{border-top:1px solid var(--line);padding:22px 0 40px;font-size:14px;color:var(--muted)}
footer p{margin:6px 0}
"""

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


def pagina(c, ruta, titulo, descripcion, cuerpo):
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
<link rel="stylesheet" href="{r}assets/styles.css">
{ga_head(ga)}</head>
<body>
<header><div class="bar">
<a class="brand" href="{r}index.html">{e(c['canal'])}</a>
<a class="yt" href="{e(c['youtube'])}" target="_blank" rel="noopener">{YT_SVG}<span>{e(t['canal_btn'])}</span></a>
</div></header>
<main class="wrap">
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
    tv = f"""<section class="tool">
<h2>TradingView</h2>
<p class="banner">{afiliado(c['tradingview'], 'tradingview', 'banner', banner)}</p>
<p>{t['tv_intro']}</p>
<h3>{e(t['que_puedes_h'])}</h3><ul>{li(t['tv_lista'])}</ul>
<h3>{e(t['planes_h'])}</h3><p>{t['tv_planes']}</p>
{f"<h3>{e(t['tv_practica_h'])}</h3><p>{t['tv_practica']}</p>" if t.get('tv_practica') else ''}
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
        # Si el banner tiene "archivo" (imagen bajada de AvaPartner a assets/), se sirve desde aquí: la imagen remota de
        # tracking.avapartner.com no carga en muchos navegadores (Cloudflare / bloqueadores). Sin archivo, no se pinta el
        # banner (nunca un icono roto) y queda el botón de texto con el mismo enlace de afiliado.
        imgs = "".join(afiliado(b["click"], "avatrade", f"banner-{b['id']}",
                                f'<img src="assets/{e(b["archivo"])}" alt="{e(t["ava_alt"])}" loading="lazy">')
                       for b in a["banners"] if b.get("archivo"))
        imgs = f'<div class="ava-banners">{imgs}</div>' if imgs else ""
        boton = afiliado(a.get("enlace") or a["banners"][0]["click"], "avatrade", "boton", e(t["ava_boton"]), "btn")
        # Guía de AvaPartner (3.2, 3.6, 3.7): aviso de riesgo siempre junto a los banners, visible y en negrita.
        ava = f"""<section class="tool">
<h2>{e(t['ava_h'])}</h2>
<p class="riesgo">{t['ava_riesgo']}</p>
{imgs}
<p>{boton}</p>
<p class="riesgo">{t['ava_riesgo']}</p>
<p>{t['ava_intro']}</p>
<ul>{li(t['ava_lista'])}</ul>
<p><a href="{e(a['riesgo_pdf'])}" target="_blank" rel="noopener">{e(t['ava_pdf'])}</a></p>
</section>"""
    cuerpo = f"""<section>
<p class="eyebrow">{e(t['eyebrow'])}</p>
<h1>{e(t['h1'])}</h1>
<p class="lede">{t['lede']}</p>
</section>
<p class="publi">{t['publi']}</p>
{tv}
{sa}
{ava}
<section class="avisos"><ul>{li(t['avisos'])}</ul></section>"""
    return pagina(c, "", t["titulo"], t["descripcion"], cuerpo)


def legal(c, ruta, clave):
    L = c["textos"][clave]
    T = c["titular"]
    datos = (f"<ul><li><b>{e(L['l_titular'])}:</b> {e(T['nombre'])} ({e(T['empresa'])})</li>"
             f"<li><b>{e(L['l_nif'])}:</b> <span class=\"ltr\">{e(T['nif'])}</span></li>"
             f"<li><b>{e(L['l_domicilio'])}:</b> {e(T['domicilio'])}</li>"
             f"<li><b>{e(L['l_correo'])}:</b> <span class=\"ltr\">{e(T['email_visible'])}</span></li></ul>")
    cuerpo = f"""<section><p class="eyebrow">{e(L['eyebrow'])}</p><h1>{e(L['h1'])}</h1></section>
<section class="prose">
{L['html'].replace('{titular}', datos).replace('{ga_id}', c.get('ga_id', '')[2:])}
</section>"""
    return pagina(c, ruta, L["h1"], L["descripcion"], cuerpo)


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
    for b in (c.get("avatrade") or {}).get("banners", []):
        if b.get("archivo"):
            shutil.copyfile(AQUI / "assets" / b["archivo"], WEB / "assets" / b["archivo"])
    urls = "".join(f"<url><loc>{c['dominio']}/{r}</loc></url>" for r in ("", "legal/", "privacy/"))
    escribir("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    escribir("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {c['dominio']}/sitemap.xml\n")
    print("Landing armada en", WEB)


if __name__ == "__main__":
    main()
