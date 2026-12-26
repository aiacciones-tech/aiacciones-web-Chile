# Metadatos de YouTube (vídeo y Short, con aviso de riesgo y enlace de afiliado), comentario fijado, posts (Facebook, Threads, X,
# LinkedIn, TikTok, Instagram, Telegram) y miniatura de un capítulo de «Bolsa explicada fácil» (AI Acciones México).
# Uso: VELAS=<velas.json> python3 meta_leccion.py <carpeta de la lección>   (lee video.json y times.json de make_leccion.py)
import json, os, re, sys, datetime as dt, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from comun_leccion import *
from voz_leccion import cta

D = os.path.abspath(sys.argv[1]); VJ = json.load(open(f"{D}/video.json")); T_ = dict(json.load(open(f"{D}/times.json")))
BASE = VJ["base"]; I = VJ["info"]; N = VJ["capitulo_n"]; slug = f"curso-{BASE}"
CTA = cta(VJ)
mmss = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
fin = next(e for e in VJ["escenas"] if e["tipo"] == "fin")
cap = "\n".join(f"{mmss(T_[e['id']]) if i else '0:00'} {e['capitulo']}" for i, e in enumerate(VJ["escenas"]) if e.get("capitulo") and e["id"] in T_)
ult = dt.date.fromisoformat(VJ["ultima_vela"])
AF = "https://aiacciones.es/mexico/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas"
TEC = VJ.get("tipo", "tecnico") == "tecnico"
AVISO = (f"""AVISO IMPORTANTE
• Contenido educativo e informativo sobre información pública. No es una recomendación de inversión, ni una invitación a comprar o vender valores, ni asesoría personalizada: no tiene en cuenta tu situación, objetivos ni perfil de riesgo. Antes de invertir, acude a un asesor o intermediario autorizado por la CNBV. {VJ['nombre']} es solo un ejemplo para explicar el concepto.
""" + ("• Análisis técnico: describe el comportamiento pasado del precio; no predice la evolución futura. La situación actual se presenta como condiciones, no como previsión. Las zonas y líneas dibujadas no son precios objetivo.\n" if TEC else
       "• Análisis fundamental: las cifras describen resultados pasados; no son una valoración ni un precio objetivo.\n") +
f"""• Datos: {I['fuentes']}. Los cálculos propios están marcados como calculado. Los datos pueden contener errores; verifícalos en las fuentes originales.
• Conflictos de interés: AI Acciones México y sus autores no tienen posiciones en el valor citado y no reciben pago de las empresas. El enlace de herramientas es un enlace de afiliado: si te registras, el canal puede recibir una comisión sin costo para ti.
• Riesgos: invertir en bolsa implica riesgo de pérdida, incluso de todo el capital. Las rentabilidades pasadas no garantizan rentabilidades futuras.
• Producción: guion, gráficos y locución generados con herramientas de inteligencia artificial. Presenta Mateo, presentador con IA (voz sintética). Contenido marcado como sintético en YouTube.""")
cta_desc = ""
serie = (f"«{SERIE}»: cada domingo, un concepto de bolsa (un domingo análisis técnico, el siguiente análisis fundamental) explicado con {VJ['nombre']}, la mayor empresa de la Bolsa Mexicana por capitalización."
         + (f" Próximo capítulo: {fin['siguiente']}." if fin.get("siguiente") else ""))
_FD = os.environ.get("FOTOS_DIR", os.path.join(HERE, "fotos")); _usadas = [e["foto"] for e in VJ["escenas"] + VJ.get("short", []) + [VJ.get("miniatura", {})] if e.get("foto")]
_fj = {x["archivo"]: x for x in json.load(open(os.path.join(_FD, "fotos.json")))} if _usadas else {}
FOTOS = ("📷 Fotos (Wikimedia Commons): " + "; ".join(dict.fromkeys(f"{_fj[u]['autor'] or 'autor en Commons'}, {_fj[u]['licencia']} ({_fj[u]['pagina']})" for u in _usadas if u in _fj)) + "\n\n") if _usadas else ""
desc = (f"{I['resumen']}\n\n" + "\n".join("• " + c for c in fin["claves"]) + f"\n\nCapítulos\n{cap}\n\n{serie}\n\n" +
        f"🛠️ Herramientas que usamos (enlace de afiliado): {AF}\n\n{FOTOS}{AVISO}\n\n{I['hashtags']}\n\nSuscríbete: {CANAL}")
comentario = (f"📌 Capítulo {N} de «{SERIE}»: {VJ['tema'].lower()}, con {VJ['nombre']}.\n"
              f"🛠️ Las herramientas que usamos para los gráficos y los múltiplos (enlace de afiliado): {AF}\n"
              "Contenido educativo, no es una recomendación de inversión. ¿Qué concepto quieres que expliquemos en otro capítulo?")
open(f"{D}/comentario-fijado-{BASE}.txt", "w").write(comentario)
assert len(I["titulo"]) <= 100 and "<" not in desc and ">" not in desc and len(desc.encode()) + 180 < 5000, (len(I["titulo"]), len(desc.encode()))
tags = list(dict.fromkeys(I.get("tags", []) + [SERIE, "AI Acciones México", "análisis técnico" if TEC else "análisis fundamental", VJ["nombre"], "BMV"]))
json.dump({"title": I["titulo"], "description": desc, "tags": tags, "privacy": "public", "language": "es", "categoryId": "27", "containsSyntheticMedia": True},
          open(f"{D}/meta-youtube-{BASE}.json", "w"), ensure_ascii=False, indent=1)
sd = (f"{I['tiktok']}\n" + ("💬 Déjanos tu comentario y 🔔 suscríbete al canal.\n" if CTA else "") +
      f"Capítulo completo ({VJ['tema'].lower()}): {{video:{slug}}}\n"
      f"Contenido educativo, no es una recomendación de inversión. AI Acciones México no tiene posiciones en {VJ['nombre']}. "
      f"Presenta Mateo, presentador con IA (voz sintética).\n🛠️ Herramientas (enlace de afiliado): {AF}\n{FOTOS.strip()}\nSuscríbete: {CANAL}\n{I['hashtags_short']}")
assert len(I["titulo_short"]) <= 100 and len(sd) < 5000
json.dump({"title": I["titulo_short"], "description": sd, "tags": tags[:8] + ["Shorts"], "privacy": "public", "language": "es", "categoryId": "27", "containsSyntheticMedia": True},
          open(f"{D}/meta-short-{BASE}.json", "w"), ensure_ascii=False, indent=1)
# Prueba A/B (Daniel, 24-nov-2026): título B en info.titulo_b (otra promesa: pregunta o resultado, la cifra clave delante).
# Solo título: la miniatura B de la serie aún no existe. ab-espana.yml alterna los títulos por días y deja el ganador.
if I.get("titulo_b"):
    assert len(I["titulo_b"]) <= 100 and I["titulo_b"] != I["titulo"]
    json.dump({"que": "titulo", "B": {"title": I["titulo_b"]}, "estilos": {"A": "serie", "B": "pregunta"}},
              open(f"{D}/ab-{BASE}.json", "w"), ensure_ascii=False, indent=1)
# X (máx. 280, los enlaces cuentan 23)
largo_x = lambda s: len(re.sub(r"https?://\S+|\{youtube\}", "x" * 23, s))
x = f"{I['x']}\n\n▶️ {{youtube}}\n\nEducativo, no es recomendación."
assert largo_x(x) <= 280, largo_x(x)
open(f"{D}/post-x-{BASE}.txt", "w").write(x)
MIN = max(1, round(T_["_total"] / 60))
tg = (f"📚 {SERIE} | Capítulo {N}: {VJ['tema']} ({'con el gráfico' if VJ.get('tipo', 'tecnico') == 'tecnico' else 'con los números reales'} de {VJ['nombre']})\n\n{I['resumen']}\n\n" + "\n".join("• " + c for c in fin["claves"]) +
      ("\n\n💬 Déjanos tu comentario en el vídeo y 🔔 suscríbete al canal." if CTA else "") +
      f"\n\n▶️ Capítulo completo ({MIN} min): {{youtube}}\n\nContenido educativo, no es una recomendación de inversión. "
      f"AI Acciones México no tiene posiciones en {VJ['nombre']}. Presenta Mateo, presentador con IA.\n\n{I['hashtags']}")
assert len(tg) <= 2000, len(tg)
open(f"{D}/post-telegram-{BASE}.txt", "w").write(tg)
# LinkedIn (regla permanente de Daniel, 8-nov-2026): el Short como vídeo nativo (encolar.sh lo pone en la carpeta -short),
# 3 o 4 datos clave + una conclusión, sin relleno; transparencia sobre quién lo hace; termina con el enlace al canal.
L = I["linkedin"]; assert 3 <= len(L["datos"]) <= 4
li = (f"{SERIE} | Capítulo {N}: {VJ['tema']}\n\n" + "\n".join("• " + d for d in L["datos"]) + f"\n\n{L['conclusion']}\n\n" +
      ("💬 ¿Qué concepto quieres que expliquemos? Déjanos tu comentario y suscríbete.\n\n" if CTA else "") +
      f"Contenido educativo, no es una recomendación de inversión. AI Acciones México no tiene posiciones en {VJ['nombre']}.\n\n"
      "Vídeo elaborado por AI Acciones México.\n" + CANAL)
assert "{youtube}" not in li and len(li) <= 2950 and li.endswith(CANAL), len(li)
open(f"{D}/post-linkedin-{BASE}.txt", "w").write(li)
tk = (f"{I['tiktok']}\n" + ("💬 Cuéntanos qué concepto quieres que expliquemos y síguenos.\n" if CTA else "") +
      f"Educativo, no es recomendación de inversión. Presenta Mateo, presentador con IA.\n{I['hashtags_short']}")
assert len(tk) <= 2200
open(f"{D}/post-tiktok-{BASE}.txt", "w").write(tk); open(f"{D}/post-instagram-{BASE}.txt", "w").write(tk)
open(f"{D}/post-facebook-{BASE}.txt", "w").write(tg)   # Facebook: el vídeo largo con enlace ({youtube}), mismo texto que Telegram
th = f"{SERIE} | Cap. {N}: {VJ['tema']}\n{I['tiktok']}\n▶️ {{youtube}}\nEducativo, no es recomendación."
assert len(th) <= 500, len(th); open(f"{D}/post-threads-{BASE}.txt", "w").write(th)

# Miniatura 1280x720: serie y capítulo en la banda, tema en grande, gráfico real con las líneas de la escena elegida
th = VJ["miniatura"]; VEL = cargar_velas(VJ, D)["series"][VJ["simbolo"]]["velas"]
fv = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).date().isoformat()
VEL = [v for v in VEL if fv(v["t"]) <= VJ["ultima_vela"]]; IND = indicadores(VEL) if VEL else {}; F = [fv(v["t"]) for v in VEL]
g = next((e for e in VJ["escenas"] if e["id"] == th.get("grafico")), next((e for e in VJ["escenas"] if e["tipo"] == "grafico"), None))
f = fig(1280, 720)
if g is None:   # capítulos fundamentales: foto de la empresa oscurecida y la cifra clave en grande
    f.patch.set_alpha(0)
f.patches.append(plt.Rectangle((0, 0.84), 1.0, 0.16, transform=f.transFigure, color=ACC, figure=f))
f.text(0.04, 0.92, th["etiqueta"], color=BG, fontsize=26, weight="bold", va="center")
f.text(0.04, 0.715, th["titulo"], color=FG, fontsize=72 if len(th["titulo"]) <= 16 else 56, weight="bold", va="center")
f.text(0.04, 0.585, th["sub"], color=NEG if g is not None else ACC2, fontsize=28, weight="bold", va="center")
if g is None:
    f.text(0.04, 0.30, th.get("big", ""), color=FG, fontsize=120, weight="bold", va="center")
    f.text(0.04, 0.13, th.get("big_label", ""), color=MUTED, fontsize=30, weight="bold", va="center")
else:
    J = [j for j, d in enumerate(F) if g.get("desde", "0") <= d <= g.get("hasta", "9")]; V = [VEL[j] for j in J]
    ax = f.add_axes([0.03, 0.03, 0.94, 0.48]); clean(ax); ax.set_xticks([]); ax.set_yticks([])
    o = np.array([v["o"] for v in V]); c = np.array([v["c"] for v in V]); h = np.array([v["h"] for v in V]); l = np.array([v["l"] for v in V]); xs = np.arange(len(V))
    cc = [ACC if a >= b else NEG for a, b in zip(c, o)]
    ax.vlines(xs, l, h, color=cc, lw=1.2, alpha=0.7); ax.bar(xs, np.maximum(abs(c - o), (h.max() - l.min()) * 0.004), bottom=np.minimum(o, c), color=cc, width=0.7, alpha=0.7)
    for ln in g.get("lineas", []): ax.plot(xs, IND[ln["ind"]][J], color=col(ln.get("color", "acc2")), lw=5)
    for z in g.get("zonas", []): ax.axhspan(z["de"], z["a"], color=col(z.get("color", "neg")), alpha=0.35, lw=0)
    pos = {d: k for k, d in enumerate(F[J[0]:J[-1] + 1])}
    for m in g.get("marcas", []):
        if m.get("tipo") == "cruce" and m["fecha"] in pos and g.get("lineas"):
            k = pos[m["fecha"]]; ax.plot([k], [IND[g["lineas"][0]["ind"]][J][k]], "o", ms=34, mfc="none", mec=FG, mew=5)
    ax.set_xlim(-1, len(V))
if g is None:
    if th.get("captura"): f.text(0.97, 0.035, "Gráfico: TradingView", color=FG, fontsize=20, weight="bold", ha="right", va="center")
    f.canvas.draw(); _ov = np.asarray(f.canvas.buffer_rgba()).copy(); plt.close(f)
    os.environ.setdefault("FOTOS_DIR", os.path.join(HERE, "fotos"))
    if th.get("captura"):   # capítulos técnicos con capturas de TradingView: la captura, oscurecida, de fondo
        _c = Image.fromarray(captura_img(th)); _r = max(1280 / _c.width, 720 / _c.height)
        _c = _c.resize((int(_c.width * _r) + 1, int(_c.height * _r) + 1), Image.LANCZOS).crop((0, 0, 1280, 720))
        _fondo = (np.asarray(_c).astype(np.float32) * (1 - th.get("oscurecer", 0.62))).astype(np.uint8).copy()
    else:
        _fondo = foto_arr(th["foto"], 1280, 720, 0.72).astype(np.uint8)
    Image.fromarray(pegar(_fondo, _ov, 0, 0)).save(f"{D}/miniatura-{BASE}.png")
    f = None
p = f"{D}/miniatura-{BASE}.png"
if f is not None: f.savefig(p, dpi=100, facecolor=BG); plt.close(f)
im = Image.open(p).convert("RGBA"); lg = Image.open(LOGO).convert("RGBA").crop((110, 110, 690, 690)); w = 190
lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS); im.alpha_composite(lg, (1280 - w - 30, 150)); im.convert("RGB").save(p)
print("ok", BASE, "desc", len(desc.encode()), "li", len(li), "tg", len(tg), "x", largo_x(x), "titulo", len(I["titulo"]))
