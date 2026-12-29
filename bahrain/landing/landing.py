#!/usr/bin/env python3
"""Landing de herramientas (afiliados) de este canal (Baréin: diseño azul marino y rojo del 29-dic-2026, a partir del de Qatar), en su propio subdominio de aiacciones.es. Daniel, 11-dic-2026.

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

CSS = """:root{--bg:#f4f6f9;--surface:#fff;--ink:#14202f;--muted:#5c6878;--line:#e1e6ed;--navy:#0f2240;--navy2:#0a1830;--red:#ce1126;--red2:#a50d1e;--link:#b40f22;--warn:#b7791f;color-scheme:light}
*{box-sizing:border-box;min-width:0}html{-webkit-text-size-adjust:100%;scroll-padding-top:80px;scroll-behavior:smooth}
body{margin:0;color:var(--ink);background:var(--bg);font:400 17px/1.85 "Segoe UI",Tahoma,"Noto Sans Arabic","Geeza Pro",system-ui,sans-serif;overflow-x:clip}
a{color:var(--link);text-underline-offset:3px}a:hover{color:var(--red2)}
img{max-width:100%;height:auto}
.wrap{max-width:1000px;margin:0 auto;padding-inline:20px}
header{background:rgba(10,24,48,.92);backdrop-filter:saturate(1.4) blur(8px);-webkit-backdrop-filter:saturate(1.4) blur(8px);color:#fff;position:sticky;top:0;z-index:5;border-bottom:1px solid rgba(255,255,255,.08)}
.bar{max-width:1000px;margin:0 auto;padding:12px 20px;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.brand{font:700 19px/1.2 system-ui,sans-serif;color:#fff;text-decoration:none;flex:1;display:flex;align-items:center;gap:10px}
.brand::before{content:"";width:22px;height:22px;border-radius:6px;flex:none;background:linear-gradient(90deg,#fff 0 34%,transparent 34%),var(--red);box-shadow:inset 0 0 0 1px rgba(255,255,255,.25)}
.brand:hover{color:#fff}
.yt{display:inline-flex;align-items:center;gap:8px;padding:8px 16px;border-radius:999px;background:#fff;color:var(--navy);text-decoration:none;font-weight:700;font-size:14px;transition:transform .15s}
.yt svg{color:#e00}.yt:hover{color:var(--navy);transform:translateY(-1px)}
.hero{position:relative;color:#fff;padding:60px 0 110px;overflow:hidden;
background:radial-gradient(900px 420px at 10% 0,rgba(206,17,38,.45) 0,transparent 60%),radial-gradient(700px 380px at 95% 110%,rgba(59,130,246,.22) 0,transparent 60%),linear-gradient(165deg,var(--navy) 0,var(--navy2) 100%)}
.hero::after{content:"";position:absolute;inset-inline:0;bottom:-1px;height:34px;background:var(--bg);
-webkit-mask:conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) 50%/68px 100%;mask:conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) 50%/68px 100%}
.hero-grid{display:grid;grid-template-columns:1fr auto;gap:32px;align-items:center}
.hero .eyebrow{color:#ff8a96;display:inline-flex;align-items:center;gap:8px;padding:4px 12px;border:1px solid rgba(255,255,255,.18);border-radius:999px;background:rgba(255,255,255,.06);font-size:13px}
.hero .eyebrow::before{content:"";width:7px;height:7px;border-radius:50%;background:#22c55e;box-shadow:0 0 0 3px rgba(34,197,94,.25)}
.hero h1{font-size:clamp(34px,5.8vw,56px);line-height:1.15;margin:14px 0 14px;max-width:700px;letter-spacing:-.01em}
.hero h1 em{font-style:normal;color:#ff5a6b}
.hero .lede{font-size:19px;color:#c9d4e4;max-width:640px;margin:0}
.chart{width:280px;filter:drop-shadow(0 20px 40px rgba(0,0,0,.35))}
.chart svg{display:block;width:100%;height:auto}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:28px;padding:0;list-style:none}
.chips a{display:inline-flex;align-items:center;gap:8px;padding:9px 18px;border:1px solid rgba(255,255,255,.28);border-radius:999px;color:#fff;text-decoration:none;font-weight:600;font-size:15px;background:rgba(255,255,255,.04);transition:background .15s}
.chips a::after{content:"↓";opacity:.7}
.chips a:hover{background:rgba(255,255,255,.14);color:#fff}
.hero-legal{padding:44px 0 90px}
main{padding-block:0 64px;display:grid;gap:28px;margin-top:-64px;position:relative;z-index:1}
.eyebrow{margin:0 0 8px;color:var(--red);font-weight:700;font-size:14px}
h2{font-size:clamp(24px,3.5vw,30px);line-height:1.25;margin:0}h3{font-size:19px;margin:26px 0 8px}
.publi{margin:0;padding:16px 20px;background:var(--surface);border:1px solid var(--line);border-inline-start:5px solid var(--red);border-radius:14px;font-size:15px;box-shadow:0 12px 34px rgba(15,34,64,.10)}
.tool{padding:32px;background:var(--surface);border:1px solid var(--line);border-radius:20px;box-shadow:0 12px 34px rgba(15,34,64,.07);position:relative;overflow:hidden}
.tool::before{content:"";position:absolute;inset-inline:0;top:0;height:4px;background:linear-gradient(90deg,var(--red),#ff6b7a 60%,var(--navy))}
.tool-head{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:6px}
.tool-head h2{display:flex;align-items:center;gap:12px}
.logo{display:inline-grid;place-items:center;width:44px;height:44px;border-radius:12px;background:var(--navy);color:#fff;font:800 17px/1 system-ui,sans-serif;direction:ltr}
.tag{display:inline-block;padding:4px 12px;border-radius:999px;font-size:13px;font-weight:700;background:#fde8ea;color:var(--red2)}
.tag.ad{background:#fbf1dc;color:#8a5a0b}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px;margin-top:8px}
.card{padding:20px 22px;border:1px solid var(--line);border-radius:14px;background:#fafbfd}
.card h3{margin-top:0}
.tool ul{list-style:none;padding:0;margin:10px 0;display:grid;gap:10px}
.tool li{position:relative;padding-inline-start:32px}
.tool li::before{content:"";position:absolute;inset-inline-start:0;top:.5em;width:20px;height:20px;border-radius:50%;background:#fde8ea url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M4 8.5l2.5 2.5L12 5.5' fill='none' stroke='%23ce1126' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E") center/14px no-repeat}
.tool.ava li::before{background:#fbf1dc url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M8 4v5M8 11.5v.5' fill='none' stroke='%23b7791f' stroke-width='2' stroke-linecap='round'/%3E%3C/svg%3E") center/14px no-repeat}
.tool.ava::before{background:linear-gradient(90deg,#b7791f,#e0b04f 60%,var(--navy))}
.banner{margin:22px 0}.banner img{display:block;border-radius:12px;margin-inline:auto;box-shadow:0 8px 24px rgba(15,34,64,.12)}
.nota{margin:18px 0 0;padding:14px 18px;border-radius:12px;background:#eef3fa;color:#24364f;font-size:15px}
.practica{margin-top:24px;padding:20px 22px;background:linear-gradient(135deg,#0f2240,#1b3560);color:#e6edf7;border-radius:14px}
.practica h3{margin-top:0;color:#fff}.practica .ltr{background:rgba(255,255,255,.12);padding:1px 8px;border-radius:6px;font-family:ui-monospace,Consolas,monospace;font-size:.9em}
.cta{display:flex;flex-wrap:wrap;align-items:center;gap:14px;margin-top:22px}
.cta small{color:var(--muted);font-size:13px}
.btn{display:inline-flex;align-items:center;gap:10px;padding:14px 28px;background:var(--red);color:#fff;border-radius:12px;text-decoration:none;font-weight:700;box-shadow:0 8px 20px rgba(206,17,38,.28);transition:transform .15s,background .15s}
.btn::after{content:"←";font-size:1.1em}[dir=ltr] .btn::after{content:"→"}
.btn:hover{color:#fff;background:var(--red2);transform:translateY(-2px)}
.ava .btn{background:var(--navy);box-shadow:0 8px 20px rgba(15,34,64,.25)}.ava .btn:hover{background:var(--navy2)}
.ava-banners{display:flex;flex-wrap:wrap;gap:16px;justify-content:center;align-items:center;margin:18px 0}.ava-banners img{display:block;border-radius:12px;max-width:min(100%,360px);box-shadow:0 6px 18px rgba(0,0,0,.12)}
.ava-video{width:min(100%,560px);aspect-ratio:16/9;border-radius:12px;overflow:hidden;background:#0a1830;box-shadow:0 8px 24px rgba(15,34,64,.18)}.ava-video iframe{display:block;width:100%;height:100%;border:0}
.ava-play{all:unset;box-sizing:border-box;cursor:pointer;width:100%;height:100%;display:grid;place-content:center;justify-items:center;gap:8px;color:#fff;text-align:center;padding:16px;font-weight:700;background:radial-gradient(400px 200px at 50% 0,rgba(206,17,38,.35),transparent 70%),linear-gradient(160deg,#0f2240,#0a1830)}
.ava-play small{font-weight:400;font-size:13px;color:#9fb0c8;max-width:380px}
.ava-play .play{width:64px;height:64px;border-radius:50%;background:var(--red);box-shadow:0 8px 20px rgba(206,17,38,.4);position:relative;transition:transform .15s}
.ava-play .play::after{content:"";position:absolute;inset:0;margin:auto;width:0;height:0;border-top:12px solid transparent;border-bottom:12px solid transparent;border-left:20px solid #fff;transform:translateX(3px)}
.ava-play:hover .play{transform:scale(1.08)}.ava-play:focus-visible{outline:3px solid #ff8a96;outline-offset:-3px}
.riesgo{margin:16px 0;padding:14px 18px;border:2px solid var(--warn);border-radius:12px;background:#fdf6e7;color:#5a3d0a;font-weight:700;font-size:16px}
.pdf{display:inline-flex;align-items:center;gap:8px;font-weight:600}
.avisos{padding:24px 28px;background:#e9edf3;border-radius:20px;font-size:14px;color:var(--muted)}
.avisos h2{font-size:17px;color:var(--ink);margin-bottom:10px;display:flex;align-items:center;gap:8px}
.avisos ul{display:grid;gap:8px;margin:0;padding-inline-start:18px}
.prose{padding:32px;background:var(--surface);border:1px solid var(--line);border-radius:20px;box-shadow:0 12px 34px rgba(15,34,64,.07)}
.prose h2{font-size:22px;margin-top:26px}.prose h2:first-child{margin-top:0}
.ltr{direction:ltr;unicode-bidi:isolate}
footer{background:var(--navy2);color:#9fb0c8;padding:34px 0 46px;font-size:14px;border-top:4px solid var(--red)}
footer a{color:#fff}footer a:hover{color:#ff8a96}
footer p{margin:6px 0}
@media(max-width:760px){.hero-grid{grid-template-columns:1fr}.chart{display:none}}
@media(max-width:600px){.tool,.prose{padding:22px}.hero{padding:40px 0 96px}body{font-size:16px}.btn{width:100%;justify-content:center}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}
"""

YT_SVG = ('<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 '
          '31 31 0 0 0 .5 12a31 31 0 0 0 .5 4.8 3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8ZM9.7 15.1V8.9l5.8 3.1-5.8 3.1Z"/></svg>')


def grafico():
    """Gráfico de velas decorativo del encabezado (SVG propio, sin datos reales, aria-hidden)."""
    velas = [(40, 70, 55, 62), (55, 85, 60, 78), (70, 92, 72, 88), (66, 90, 86, 70), (60, 80, 70, 64), (62, 96, 66, 92),
             (84, 112, 90, 106), (98, 118, 104, 100), (96, 126, 100, 122), (114, 140, 120, 136)]
    alto, ancho = 170, 280
    y = lambda v: alto - 10 - v
    cuerpo = []
    for i, (lo, hi, o, cl) in enumerate(velas):
        x = 18 + i * 26
        col = "#22c55e" if cl >= o else "#ff5a6b"
        cuerpo.append(f'<line x1="{x}" x2="{x}" y1="{y(hi)}" y2="{y(lo)}" stroke="{col}" stroke-width="2"/>'
                      f'<rect x="{x - 7}" y="{y(max(o, cl))}" width="14" height="{max(abs(cl - o), 3)}" rx="2" fill="{col}"/>')
    media = " ".join(f"{18 + i * 26},{y(v)}" for i, v in enumerate([58, 66, 74, 78, 76, 80, 90, 98, 106, 116]))
    return (f'<div class="chart" aria-hidden="true"><svg viewBox="0 0 {ancho} {alto}">'
            f'<rect width="{ancho}" height="{alto}" rx="18" fill="rgba(255,255,255,.06)" stroke="rgba(255,255,255,.14)"/>'
            + "".join(f'<line x1="12" x2="{ancho - 12}" y1="{g}" y2="{g}" stroke="rgba(255,255,255,.07)"/>' for g in (40, 80, 120))
            + "".join(cuerpo)
            + f'<polyline points="{media}" fill="none" stroke="#7fb2ff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>'
            + '</svg></div>')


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
<link rel="stylesheet" href="{r}assets/styles.css">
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
<div class="tool-head"><h2><span class="logo">TV</span>TradingView</h2><span class="tag">{e(t.get('tag_tool', ''))}</span></div>
<p class="banner">{afiliado(c['tradingview'], 'tradingview', 'banner', banner)}</p>
<p>{t['tv_intro']}</p>
{f"<p class='nota'>{t['tv_nota']}</p>" if t.get('tv_nota') else ''}
<div class="cols">
<div class="card"><h3>{e(t['que_puedes_h'])}</h3><ul>{li(t['tv_lista'])}</ul></div>
<div class="card"><h3>{e(t['planes_h'])}</h3><p>{t['tv_planes']}</p></div>
</div>
{f"<div class='practica'><h3>{e(t['tv_practica_h'])}</h3><p>{t['tv_practica']}</p></div>" if t.get('tv_practica') else ''}
<div class="cta">{afiliado(c['tradingview'], 'tradingview', 'boton', e(t['tv_boton']), 'btn')}{f"<small>{e(t['cta_nota'])}</small>" if t.get('cta_nota') else ''}</div>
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
                       for b in a.get("banners", []) if b.get("archivo"))
        # Vídeo oficial de AvaPartner (código que pasó Daniel): mismo iframe que crea su script, pero adaptable (16:9).
        # Se carga solo al pulsar (privacidad: hasta entonces la página no conecta con AvaPartner ni recibe sus cookies).
        if a.get("video"):
            imgs += (f'<div class="ava-video"><button type="button" class="ava-play" data-src="{e(a["video"])}" data-title="{e(t["ava_alt"])}">'
                     f'<span class="play" aria-hidden="true"></span><span>{e(t["ava_video"])}</span><small>{e(t["ava_video_nota"])}</small></button></div>'
                     '<script>document.addEventListener("click",function(v){var b=v.target.closest(".ava-play");if(!b)return;'
                     'var f=document.createElement("iframe");f.src=b.dataset.src+"&sid="+Math.random();f.title=b.dataset.title;'
                     'f.setAttribute("frameborder","0");f.setAttribute("scrolling","no");f.allow="autoplay; fullscreen";b.replaceWith(f);});</script>')
        imgs = f'<div class="ava-banners">{imgs}</div>' if imgs else ""
        enlace = a.get("enlace") or next((b["click"] for b in a.get("banners", [])), "")
        boton = afiliado(enlace, "avatrade", "boton", e(t["ava_boton"]), "btn") if enlace else ""
        # Guía de AvaPartner (3.2, 3.6, 3.7): aviso de riesgo siempre junto a los banners, visible y en negrita.
        ava = f"""<section class="tool ava" id="avatrade">
<div class="tool-head"><h2><span class="logo">AVA</span>AvaTrade</h2><span class="tag ad">{e(t['ava_tag'])}</span></div>
<p class="riesgo">{t['ava_riesgo']}</p>
{imgs}
{f"<p>{boton}</p>" if boton else ""}
{f'<p class="riesgo">{t["ava_riesgo"]}</p>' if imgs else ''}
<p>{t['ava_intro']}</p>
<ul>{li(t['ava_lista'])}</ul>
<p><a class="pdf" href="{e(a['riesgo_pdf'])}" target="_blank" rel="noopener">{e(t['ava_pdf'])}</a></p>
</section>"""
    chips = [("#tradingview", "TradingView")] + ([("#avatrade", "AvaTrade")] if c.get("avatrade") else [])
    hero = f"""<section class="hero"><div class="wrap hero-grid"><div>
<p class="eyebrow">{e(t['eyebrow'])}</p>
<h1>{t['h1']}</h1>
<p class="lede">{t['lede']}</p>
<ul class="chips">{''.join(f'<li><a href="{h}">{e(n)}</a></li>' for h, n in chips)}</ul>
</div>{grafico()}</div></section>
"""
    cuerpo = f"""<p class="publi">{t['publi']}</p>
{tv}
{sa}
{ava}
<section class="avisos">{f"<h2>{e(t['avisos_h'])}</h2>" if t.get('avisos_h') else ''}<ul>{li(t['avisos'])}</ul></section>"""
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
    for b in (c.get("avatrade") or {}).get("banners") or []:
        if b.get("archivo"):
            shutil.copyfile(AQUI / "assets" / b["archivo"], WEB / "assets" / b["archivo"])
    urls = "".join(f"<url><loc>{c['dominio']}/{r}</loc></url>" for r in ("", "legal/", "privacy/"))
    escribir("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    escribir("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {c['dominio']}/sitemap.xml\n")
    print("Landing armada en", WEB)


if __name__ == "__main__":
    main()
