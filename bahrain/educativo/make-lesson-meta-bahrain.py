# YouTube metadata (video and Short), posts (X, Threads, Facebook, LinkedIn, TikTok, Instagram, Telegram) and thumbnail of a lesson of
# «التحليل الفني ببساطة» (Bahrain AI Stocks; adapted from the Tadawul series). Every file ends in -bahrain (Daniel's rule).
# Usage: python3 make-lesson-meta-bahrain.py <lesson folder>   (reads video-bahrain.json and times-bahrain.json; VELAS=<velas-bahrain.json>)
import json, os, re, sys, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib.util as _u
_s = _u.spec_from_file_location("lesson_common_bahrain", os.path.join(HERE, "lesson-common-bahrain.py")); _m = _u.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith("__")})

D = os.path.abspath(sys.argv[1]); VJ = json.load(open(f"{D}/video-bahrain.json")); T_ = dict(json.load(open(f"{D}/times-bahrain.json")))
BASE = VJ["base"]; I = VJ["info"]; slug = f"lesson-{BASE}"
cta_desc = cta_post = cta_x = ""  # the comment/subscribe campaign ended on 22-nov-2026, before the series starts
mmss = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
fin = next(e for e in VJ["escenas"] if e["tipo"] == "fin")
cap = "\n".join(f"{mmss(T_[e['id']]) if i else '0:00'} {e['capitulo']}" for i, e in enumerate(VJ["escenas"]) if e.get("capitulo") and e["id"] in T_)
canal_linea = f"قناتنا على يوتيوب: {CANAL}"
# Daniel, 11-dic-2026: every new video description links the channel's tools page (affiliate links), with the notice
HERRAMIENTAS = "https://aiacciones.es/bahrain/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas"
AFILIADO = f"🛠️ الأدوات التي نستخدمها في القناة: {HERRAMIENTAS}\n(رابط تسويق بالعمولة: قد نحصل على عمولة إذا اشتركت عبره، دون أي تكلفة إضافية عليك. ليس توصية.)"
AVISO = f"""إخلاء مسؤولية مهم
• هذا المحتوى تعليمي وإعلامي فقط، ولا يُعد توصية استثمارية ولا دعوة لشراء أو بيع أي ورقة مالية ولا استشارة مالية شخصية. سهم {VJ['nombre']} مجرد مثال للشرح. استشر جهة مرخصة من مصرف البحرين المركزي قبل أي قرار استثماري.
• التحليل الفني يصف حركة السعر في الماضي ولا يتنبأ بالمستقبل. المناطق المرسومة ليست أسعارًا مستهدفة، والوضع الحالي معروض كشروط لا كتوقعات.
• بيانات الأسعار من {I['fuentes']}. المناطق والعلامات من حساب القناة ورسمها.
• لا تملك القناة ولا معدّوها مراكز في السهم المذكور، ولا يتلقون أي مقابل من الشركات.
• الاستثمار في الأسهم ينطوي على مخاطر قد تصل إلى خسارة رأس المال كاملًا، والأداء السابق لا يضمن النتائج المستقبلية.
• النص والرسوم والصوت (صوت اصطناعي) من إعداد أدوات الذكاء الاصطناعي."""
serie_txt = f"سلسلة «{SERIE}»: كل {DIA} حلقة جديدة تشرح مفهومًا واحدًا من التحليل الفني على الرسم البياني الحقيقي لسهم مدرج في بورصة البحرين." + \
            (f" الحلقة القادمة: {fin['siguiente']}." if fin.get("siguiente") else "")
desc = (f"{I['resumen']}\n\n{cta_desc}" + "\n".join("• " + c for c in fin["claves"]) + f"\n\nالفصول\n{cap}\n\n{serie_txt}\n\nالمصادر: {I['fuentes']}.\n\n{AFILIADO}\n\n{AVISO}\n\n"
        f"#التحليل_الفني_ببساطة {I['hashtags']}\n\nاشترك في القناة: {CANAL}")
assert HERRAMIENTAS in desc and len(I["titulo"]) <= 100 and "<" not in desc and ">" not in desc and len(desc) < 5000, (len(I["titulo"]), len(desc))
tags = [SERIE, MARCA, VJ["nombre"], VJ["ticker"], VJ["tema"], "التحليل الفني", "أسهم البحرين", "بورصة البحرين"] + I.get("tags", [])
json.dump({"title": I["titulo"], "description": desc, "tags": list(dict.fromkeys(tags)), "privacy": "public", "language": "ar", "categoryId": "27"},
          open(f"{D}/meta-youtube-{BASE}-bahrain.json", "w"), ensure_ascii=False, indent=1)
sd = (f"{I['tiktok']}\nالحلقة الكاملة ({VJ['tema']}): {{video:{slug}}}\n{cta_post}"
      f"محتوى تعليمي وليس توصية استثمارية. التحليل الفني يصف الماضي ولا يتنبأ بالمستقبل. لا نملك مراكز في السهم المذكور. صُنع بأدوات الذكاء الاصطناعي.\n"
      f"{AFILIADO}\nاشترك في القناة: {CANAL}\n{I['hashtags_short']}")
assert HERRAMIENTAS in sd and len(I["titulo_short"]) <= 100 and len(sd) < 5000
json.dump({"title": I["titulo_short"], "description": sd, "tags": list(dict.fromkeys(tags))[:8] + ["Shorts"], "privacy": "public", "language": "ar", "categoryId": "27"},
          open(f"{D}/meta-short-{BASE}-bahrain.json", "w"), ensure_ascii=False, indent=1)
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
try:
    from buffer import largo_x
except Exception:
    largo_x = lambda s: len(re.sub(r"https?://\S+", "x" * 23, s))
URL = "https://youtu.be/XXXXXXXXXXX"
x = f"{I['x']}\n\n▶️ {{youtube}}\n{cta_x}{canal_linea}\n\nمحتوى تعليمي وليس توصية استثمارية."
if cta_x and largo_x(x.replace("{youtube}", URL)) > 280: x = x.replace(cta_x, "")
assert largo_x(x.replace("{youtube}", URL)) <= 280, largo_x(x.replace("{youtube}", URL))
assert len(x.replace("{youtube}", URL)) <= 500
open(f"{D}/post-x-{BASE}-bahrain.txt", "w").write(x); open(f"{D}/post-threads-{BASE}-bahrain.txt", "w").write(x)
MIN = max(1, round(T_["_total"] / 60))
fb = (f"📚 {SERIE} | الحلقة {VJ['folge']}: {VJ['tema']} (مثال: {VJ['nombre']})\n\n{I['resumen']}\n\n" + "\n".join("• " + c for c in fin["claves"]) +
      f"\n\n▶️ الحلقة الكاملة ({MIN} دقائق): {{youtube}}\n{cta_post}{canal_linea}\n\n"
      f"محتوى تعليمي وإعلامي فقط ولا يُعد توصية استثمارية. التحليل الفني يصف الماضي ولا يتنبأ بالمستقبل. لا نملك مراكز في السهم المذكور. الاستثمار ينطوي على مخاطر.\n\n{I['hashtags']}")
assert len(fb.replace("{youtube}", URL)) <= 2950
open(f"{D}/post-facebook-{BASE}-bahrain.txt", "w").write(fb)
# LinkedIn (regla permanente de Daniel, 8-nov-2026): el Short como vídeo nativo, 3-4 datos + conclusión, autoría transparente y el enlace al canal al final
L = I["linkedin"]; assert 3 <= len(L["datos"]) <= 4
lk = (f"{SERIE} | الحلقة {VJ['folge']}: {VJ['tema']}\n\n" + "\n".join("• " + c for c in L["datos"]) + f"\n\nالخلاصة: {L['conclusion']}\n\n"
      "🎥 فيديو من إعداد قناة أسهم البحرين بالذكاء الاصطناعي (Bahrain AI Stocks)\n"
      "محتوى تعليمي وليس نصيحة استثمارية. التحليل الفني يصف الماضي ولا يتنبأ بالمستقبل.\n"
      f"{CANAL}")
assert len(lk) <= 2950 and lk.rstrip().endswith(CANAL)
open(f"{D}/post-linkedin-{BASE}-bahrain.txt", "w").write(lk)
tk = (f"{I['tiktok']}\n{cta_post}{canal_linea}\nمحتوى تعليمي وليس توصية استثمارية. سهم {VJ['nombre']} مجرد مثال. لا نملك مراكز في السهم المذكور. صُنع بأدوات الذكاء الاصطناعي.\n"
      f"{I['hashtags_short']}")
assert len(tk) <= 2200
open(f"{D}/post-tiktok-{BASE}-bahrain.txt", "w").write(tk); open(f"{D}/post-instagram-{BASE}-bahrain.txt", "w").write(tk)
tg = (f"📚 {SERIE} | الحلقة {VJ['folge']}: {VJ['tema']} (مثال: {VJ['nombre']})\n\n{I['resumen']}\n\n" + "\n".join("• " + c for c in fin["claves"]) +
      f"\n\n▶️ الحلقة الكاملة: {{youtube}}\n{cta_post}{canal_linea}\n\nمحتوى تعليمي وليس توصية استثمارية. لا نملك مراكز في السهم المذكور.")
assert len(tg) <= 1000, len(tg)
open(f"{D}/post-telegram-{BASE}-bahrain.txt", "w").write(tg)

# Miniatura 1280x720 (de derecha a izquierda): serie y número, tema en grande, acción, y el gráfico real con las zonas
th = VJ["miniatura"]; VEL = json.load(open(os.environ.get("VELAS", f"{D}/velas-bahrain.json")))["series"][VJ["simbolo"]]["velas"]
import numpy as np
fv = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).date().isoformat()
g = next((e for e in VJ["escenas"] if e["id"] == th.get("grafico")), next(e for e in VJ["escenas"] if e["tipo"] == "grafico"))
VEL = [v for v in VEL if fv(v["t"]) <= VJ.get("ultima_vela", "9")]
V = [v for v in VEL if g.get("desde", "0") <= fv(v["t"]) <= g.get("hasta", VJ.get("ultima_vela", "9"))]
MED = medias_rango(VEL, V, g.get("medias", []))
MED += [m for m in lineas_rango(VEL, V, g.get("lineas", [])) if not np.all(np.isnan(m["y"]))]  # trend lines: drawn like the averages
Z = g.get("zonas", []); ylo = min([v["l"] for v in V] + [z["de"] for z in Z] + [np.nanmin(m["y"]) for m in MED]) * 0.985
yhi = max([v["h"] for v in V] + [z["a"] for z in Z] + [np.nanmax(m["y"]) for m in MED]) * 1.02
f = fig(1280, 720)
f.patches.append(plt.Rectangle((0, 0.82), 1.0, 0.18, transform=f.transFigure, color=BAND, figure=f))
f.text(0.96, 0.91, ar(th["etiqueta"]), color=FG, fontsize=32, weight="bold", va="center", ha="right")
f.text(0.96, 0.69, ar(th["titulo"]), color=FG, fontsize=66 if len(th["titulo"]) <= 18 else 50, weight="bold", va="center", ha="right")
f.text(0.96, 0.565, ar(th["sub"]), color=GOLD, fontsize=30, weight="bold", va="center", ha="right")
ax = f.add_axes([0.04, 0.22, 0.92, 0.27] if (g.get("vol") or g.get("rsi") or g.get("macd")) else [0.04, 0.04, 0.92, 0.45]); clean(ax); ax.set_xticks([]); ax.set_yticks([])
o = np.array([v["o"] for v in V]); c = np.array([v["c"] for v in V]); h = np.array([v["h"] for v in V]); l = np.array([v["l"] for v in V]); xs = np.arange(len(V))
cc = [TEAL if a >= b else NEG for a, b in zip(c, o)]
ax.vlines(xs, l, h, color=cc, lw=1.6); ax.bar(xs, np.maximum(abs(c - o), (h.max() - l.min()) * 0.004), bottom=np.minimum(o, c), color=cc, width=0.7)
for z in g.get("zonas", []):
    ax.axhspan(z["de"], z["a"], color=col(z.get("color", "gold")), alpha=0.35, lw=0)
    abajo = (z["de"] + z["a"]) / 2 < np.median(c)  # etiqueta debajo de las zonas inferiores, encima de las superiores
    ax.text(len(V) * 0.995, z["de"] if abajo else z["a"], ar(z["texto"]), color=col(z.get("color", "gold")), fontsize=26, weight="bold", ha="right", va="top" if abajo else "bottom")
for m in MED: ax.plot(xs, m["y"], color=m["color"], lw=3.5, ls=m.get("ls", "-"))
ax.set_xlim(-1, len(V)); ax.set_ylim(ylo, yhi)
if g.get("macd"):  # MACD lesson: histogram, MACD and signal lines under the candles
    av = f.add_axes([0.04, 0.03, 0.92, 0.17]); clean(av); av.set_xticks([])
    panel_macd(av, VEL, V, dict(g["macd"], marcas=[]), len(V), lambda z: "", GOLD, FG, BG, TEAL, NEG, BLUE, MUTED, fs=20)
    av.set_xlim(-1, len(V))
if g.get("rsi"):  # RSI lesson: RSI line with its 70/30 bands under the candles
    av = f.add_axes([0.04, 0.03, 0.92, 0.17]); clean(av); av.set_xticks([])
    panel_rsi(av, VEL, V, {"n": g["rsi"].get("n", 14), "marcas": [dict(m, texto=m.get("texto_short", m.get("texto"))) for m in g["rsi"].get("marcas", []) if m.get("miniatura")]},
              len(V), ar, GOLD, FG, BG, TEAL, NEG, MUTED, fs=20)
    av.set_xlim(-1, len(V)); av.set_yticks([])
if g.get("vol"):  # volume lesson: volume bars under the candles (cut at "tope", like in the video)
    av = f.add_axes([0.04, 0.03, 0.92, 0.17]); clean(av); av.set_xticks([])
    panel_volumen(av, V, {"tope": g["vol"].get("tope"), "marcas": [dict(m, texto=m.get("texto_short", m.get("texto"))) for m in g["vol"].get("marcas", []) if m.get("miniatura")]}, len(V), cc, ar, GOLD, FG, BG, fs=20)
    av.set_xlim(-1, len(V))
p = f"{D}/thumbnail-{BASE}-bahrain.png"; f.savefig(p, dpi=100, facecolor=BG); plt.close(f)
im = Image.open(p).convert("RGBA"); lg = logo_img(170); im.alpha_composite(lg, (20, 150)); im.convert("RGB").save(p)
print("ok", BASE, "desc", len(desc), "fb", len(fb), "tg", len(tg), "x", largo_x(x.replace("{youtube}", URL)), "titulo", len(I["titulo"]))
