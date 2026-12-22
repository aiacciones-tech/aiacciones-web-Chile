# Metadatos de YouTube (video y Short), posts (X, Threads, Facebook, LinkedIn, TikTok, Instagram, Telegram) y miniatura del video diario en árabe de @SaudiArabiaAIStocks.
# Uso: python3 gen_meta.py <carpeta del día>   (lee info.json y times.json, que escribe make_video.py)
# Todos los archivos que se entregan terminan en -SA (regla de Daniel, 7-nov-2026); encolar.sh los copia a cola-sa/ con los nombres de la cola.
import json, sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(HERE, "..", "fotos"))
from comun import *
import campana, fotos
D = sys.argv[1]; I = json.load(open(f"{D}/info.json")); T = dict(json.load(open(f"{D}/times.json")))
slug = f"bolsa-{I['fecha']}"; F = I["fecha"]
# Campaña de comentarios y suscripción (campana.py): se añade sola hasta campana.HASTA y luego desaparece.
CTA = campana.activa()
cta_desc = f"{campana.DESC}\n{CANAL}\n\n" if CTA else ""
cta_post = f"{campana.POST}\n" if CTA else ""
cta_x = f"{campana.POST_X}\n" if CTA else ""
mmss = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
AVISO = f"""إخلاء مسؤولية مهم
• أعدّته قناة Saudi Arabia AI Stocks في {I['elaborado']} (بتوقيت الرياض) ببيانات جلسة {I['fecha_txt']}، ويُنشر بعد إغلاق كل يوم تداول.
• هذا المحتوى تعليمي وإعلامي فقط ويعتمد على معلومات عامة. لا يُعد توصية استثمارية ولا دعوة لشراء أو بيع أي ورقة مالية ولا استشارة مالية شخصية، ولا يراعي وضعك أو أهدافك أو مدى تحملك للمخاطر. استشر جهة مرخصة من هيئة السوق المالية قبل أي قرار استثماري.
• الحقائق والآراء: الأرقام من إفصاحات الشركات على تداول السعودية ومن مصادر السوق المذكورة ({I['fuentes']}). الحسابات الخاصة موضحة بعبارة «محسوب». لا نصدر أسعارًا مستهدفة ولا نحكم على أن سهمًا ما رخيص أو مرتفع الثمن.
• التحليل الفني: المتوسطات المتحركة ومؤشر القوة النسبية والمؤشر العشوائي وMACD ونطاق بولينجر ومتوسط المدى الحقيقي ونقاط الارتكاز ومستويات الدعم والمقاومة محسوبة من بيانات الإغلاق العامة. تصف حركة السعر في الماضي، وليست إشارات شراء أو بيع ولا تتنبأ بالمستقبل.
• تضارب المصالح: لا تملك القناة ولا معدّوها مراكز في الأسهم المذكورة، ولا يتلقون أي مقابل من الشركات، ولم يُرسل المحتوى إلى أي شركة قبل نشره.
• المخاطر: الاستثمار في الأسهم ينطوي على مخاطر قد تصل إلى خسارة رأس المال كاملًا، والأداء السابق لا يضمن النتائج المستقبلية. قد تحتوي البيانات على أخطاء، فتحقق منها في مصادرها الأصلية.
• الإنتاج: النص والرسوم والصوت (صوت اصطناعي) من إعداد أدوات الذكاء الاصطناعي، ومراجعة مع المصادر المذكورة."""
cap = "\n".join(f"{mmss(T[k]) if i else '0:00'} {t}" for i, (k, t) in enumerate(I["capitulos"]))
claves = list(I["claves"])
armar = lambda cl: (f"{I['resumen']}\n\n{cta_desc}" + "\n\n".join("• " + c for c in cl) +
        f"\n\nالفصول\n{cap}\n\nالمصادر: {I['fuentes']}. لا نملك مراكز في الأسهم المذكورة.\n\n{AVISO}\n\n{I['hashtags']}\n\n{AFILIADO}\n\nاشترك في القناة: {CANAL}")
desc = armar(claves)
# YouTube corta en 5000 caracteres: si no cabe (el enlace de afiliado añade ~280), se quitan las últimas claves (ya están en el vídeo), nunca el aviso ni el enlace.
while len(desc) >= 5000 and len(claves) > 2:
    claves.pop(); desc = armar(claves)
assert len(I["titulo"]) <= 100 and "<" not in desc and ">" not in desc and len(desc) < 5000, (len(I["titulo"]), len(desc))
assert HERRAMIENTAS in desc, "falta el enlace de afiliado (regla de Daniel 11-dic-2026)"
json.dump({"title": I["titulo"], "description": desc, "tags": I["tags"], "privacy": "public", "language": "ar", "categoryId": "27"}, open(f"{D}/meta-youtube-{F}-SA.json", "w"), ensure_ascii=False, indent=1)
# Crédito de las fotos libres de empresas que salen en el Short (escenas "cifra" con "foto", regla de Daniel 13-dic-2026)
_SJ = json.load(open(f"{D}/short.json")) if os.path.exists(f"{D}/short.json") else {"escenas": []}
_cf = fotos.creditos([e.get("foto") for e in _SJ["escenas"] if e.get("foto") and not e.get("barras")])
fotos_sd = ("الصور (Wikimedia Commons، رخص حرة): " + " | ".join(_cf) + "\n") if _cf else ""
sd = (f"{I['resumen']}\nالفيديو الكامل (الأخبار والتحليل الأساسي والفني): {{video:{slug}}}\n"
      f"المصادر: {I['fuentes']}. أعدّته Saudi Arabia AI Stocks في {I['elaborado']} (بتوقيت الرياض). محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. "
      f"التحليل الفني بيانات وليس إشارات شراء أو بيع. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n{cta_post}{fotos_sd}{AFILIADO}\nاشترك في القناة: {CANAL}\n#Shorts #أسهم_السعودية #تاسي #تداول")
assert len(I["titulo_short"]) <= 100 and len(sd) < 5000
assert HERRAMIENTAS in sd, "falta el enlace de afiliado (regla de Daniel 11-dic-2026)"
json.dump({"title": I["titulo_short"], "description": sd, "tags": I["tags"][:6] + ["Shorts"], "privacy": "public", "language": "ar", "categoryId": "27"}, open(f"{D}/meta-short-{F}-SA.json", "w"), ensure_ascii=False, indent=1)
canal_linea = f"قناتنا على يوتيوب: {CANAL}"
x = f"{I['x']}\n\n▶️ {{youtube}}\n{cta_x}{canal_linea}\n\nمحتوى تعليمي وليس نصيحة استثمارية."
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
try:
    from buffer import largo_x
except Exception:
    largo_x = lambda s: len(re.sub(r"https?://\S+", "x" * 23, s))
if cta_x and largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")) > 280: x = x.replace(cta_x, "")  # sin sitio en X: va sin la línea de la campaña
assert largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")) <= 280, largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX"))
open(f"{D}/post-x-{F}-SA.txt", "w").write(x); open(f"{D}/post-threads-{F}-SA.txt", "w").write(x)
MIN = max(1, round((max(T.values()) + 12) / 60))  # duración aproximada del video en minutos (desde times.json)
cl_fb = list(I["claves"])
def fb(cl): return (f"أسهم السعودية | ملخص جلسة {I['fecha_txt']}\n\n{I['resumen']}\n\n" + "\n\n".join("• " + c for c in cl) +
      f"\n\n▶️ الفيديو الكامل ({MIN} دقائق): {{youtube}}\n{cta_post}{canal_linea}\n\n"
      f"المصادر: {I['fuentes']}.\nمحتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. التحليل الفني يصف بيانات وليس إشارات شراء أو بيع. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n\n" + I["hashtags"])
li = fb(cl_fb)
while len(li.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")) > 2950 and len(cl_fb) > 3:  # Facebook: si no cabe, fuera la clave más larga
    cl_fb.remove(max(cl_fb, key=len)); li = fb(cl_fb)
assert len(li.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")) <= 2950, len(li)
open(f"{D}/post-facebook-{F}-SA.txt", "w").write(li)
# LinkedIn (regla permanente de Daniel, 8-nov-2026): el Short subido como video nativo (no enlace), con un resumen con valor
# (3-4 datos clave con cifras y qué cambió + una conclusión, sin relleno), la autoría transparente y al final el enlace al canal.
L = I["linkedin"]
assert 3 <= len(L["datos"]) <= 4, "LinkedIn: 3 o 4 datos clave"
lk = (f"أسهم السعودية | جلسة {I['fecha_txt']}\n\n" + "\n".join("• " + c for c in L["datos"]) + f"\n\nالخلاصة: {L['conclusion']}\n\n"
      "محتوى تعليمي وليس نصيحة استثمارية. التحليل الفني بيانات وليس إشارات شراء أو بيع.\n"
      f"فيديو من إعداد قناة Saudi Arabia AI Stocks.\n{CANAL}")
assert len(lk) <= 2950 and "{youtube}" not in lk and lk.rstrip().endswith(CANAL)
open(f"{D}/post-linkedin-{F}-SA.txt", "w").write(lk)
tk = f"{I['tiktok']}\n{cta_post}{canal_linea}\nمحتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n{I['hashtags_short']}"
open(f"{D}/post-tiktok-{F}-SA.txt", "w").write(tk); open(f"{D}/post-instagram-{F}-SA.txt", "w").write(tk)
tg = (f"📊 أسهم السعودية | {I['fecha_txt']}\n\n{I['resumen']}\n\n" + "\n".join("• " + c for c in I["claves_cortas"]) +
      f"\n\n▶️ الفيديو الكامل: {{youtube}}\n{cta_post}{canal_linea}\n\nمحتوى تعليمي وليس نصيحة استثمارية. لا نملك مراكز في الأسهم المذكورة.")
open(f"{D}/post-telegram-{F}-SA.txt", "w").write(tg)

# Miniatura 1280x720: la fecha de la sesión en destacado, TASI y Nomu
th = I["miniatura"]; f = fig(1280, 720)
TT = lambda x, y, s, c, fs, w="bold", ha="right", **k: f.text(x, y, ar(s), color=c, fontsize=fs, weight=w, ha=ha, **k)
f.patches.append(plt.Rectangle((0, 0.70), 1.0, 0.30, transform=f.transFigure, color=GOLD, figure=f))
TT(0.955, 0.905, "السوق السعودية · جلسة", BG, 26, va="center")
TT(0.955, 0.775, th["fecha"], BG, 50, va="center")
for i, (nom, big, c) in enumerate(th["indices"]):
    xx = 0.955 - i * 0.47
    TT(xx, 0.56, nom, MUTED, 26)
    f.text(xx, 0.35, big, color=col(c), fontsize=78, weight="bold", ha="right")
TT(0.955, 0.17, th["sub"], FG, 28)
TT(0.955, 0.05, th["pie"], BLUE, 22)
p = f"{D}/miniatura-{F}-SA.png"; f.savefig(p, dpi=100, facecolor=BG); plt.close(f)
im = Image.open(p).convert("RGBA"); lg = Image.open(LOGO).convert("RGBA").resize((190, 190), Image.LANCZOS); im.alpha_composite(lg, (25, 12)); im.convert("RGB").save(p)

# Prueba A/B (Daniel, 24-nov-2026): variante B de miniatura y título, estilo «gancho» (el titular del día primero, la fecha después).
# A = miniatura de arriba + I["titulo"] (estilo «fecha»). scripts/ab-saudi.py las alterna por días y deja la que gana.
# I["titulo_b"] y I["miniatura"]["gancho"] los escribe la sesión diaria; si faltan, salen de I["miniatura"]["sub"].
gancho = th.get("gancho") or th["sub"]
fecha_corta = re.search(r"\d+ \S+ \d{4}", I["fecha_txt"]).group(0)  # «23 نوفمبر 2026»
titulo_b = I.get("titulo_b") or f"{gancho} | الأسهم السعودية اليوم {fecha_corta}"
assert len(titulo_b) <= 100 and "<" not in titulo_b and ">" not in titulo_b, len(titulo_b)
nom0, big0, c0 = th["indices"][0]
f = fig(1280, 720)
f.patches.append(plt.Rectangle((0, 0), 0.022, 1.0, transform=f.transFigure, color=col(c0), figure=f))  # franja del color del día
f.text(0.955, 0.81, ar(gancho, 26), color=FG, fontsize=54 if len(gancho) <= 26 else 46, weight="bold", ha="right", va="center", linespacing=1.0)
TT(0.955, 0.58, nom0, GOLD, 34, va="center")
f.text(0.955, 0.33, big0, color=col(c0), fontsize=150, weight="bold", ha="right", va="center")
TT(0.955, 0.07, f"جلسة {th['fecha']}", MUTED, 26, va="center")
pb = f"{D}/miniatura-b-{F}-SA.png"; f.savefig(pb, dpi=100, facecolor=BG); plt.close(f)
im = Image.open(pb).convert("RGBA"); lg = Image.open(LOGO).convert("RGBA").resize((170, 170), Image.LANCZOS); im.alpha_composite(lg, (40, 520)); im.convert("RGB").save(pb)
json.dump({"que": "ambos", "B": {"title": titulo_b, "miniatura": "miniatura-b.png"}, "estilos": {"A": "fecha", "B": "gancho"}},
          open(f"{D}/ab-{F}-SA.json", "w"), ensure_ascii=False, indent=1)
print("ok", slug, "desc", len(desc), "li", len(li), "x", largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")))
