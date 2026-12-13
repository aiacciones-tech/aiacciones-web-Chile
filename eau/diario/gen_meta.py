# Metadatos de YouTube (video y Short), posts (X, LinkedIn/Facebook, TikTok, Instagram, Telegram) y miniatura del video diario en árabe.
# Uso: python3 gen_meta.py <carpeta del día>   (lee info.json y times.json, que escribe make_video.py)
# Todos los archivos que se entregan terminan en -UAE (regla de Daniel, 5-nov-2026); encolar.sh los copia a cola-eau/ con los nombres de la cola.
import json, sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from comun import *
D = sys.argv[1]; I = json.load(open(f"{D}/info.json")); T = dict(json.load(open(f"{D}/times.json")))
# Crédito de las fotos de empresa que salen en cada pieza (Daniel, 13-dic-2026; biblioteca eau/fotos/).
def _fotos(nombre, clave):
    p = f"{D}/{nombre}"
    if not os.path.exists(p): return ""
    J = json.load(open(p)); tt = [J.get("noticias", {}).get("foto")] if clave == "video" else [e.get("foto") for e in J.get("escenas", [])]
    s = FOTOS.creditos_desc(tt); return "\n" + s if s else ""
FOT_V, FOT_S, FOT_SA = _fotos("video.json", "video"), _fotos("short.json", "short"), _fotos("short-sahm.json", "short")
slug = f"bolsa-{I['fecha']}"; F = I["fecha"]
CTA = (cta(F)[2] + "\n\n") if cta(F) else ""
NUEVO = F >= SUB_DESDE  # reglas de crecimiento (Analytics, Daniel 6-dic-2026)
PCT = re.compile(r"[+\-−]?\d[\d.,]*\s?%")
def etiquetas(base, extra=()):
    """Etiquetas del día + términos de búsqueda fijos, sin repetir y dentro del límite de YouTube (~500 caracteres)."""
    out = []
    for t in list(base) + list(extra) + (TAGS_BUSQUEDA if NUEVO else []):
        if t and t not in out and sum(len(x) + 3 for x in out) + len(t) + 3 <= 480: out.append(t)
    return out
mmss = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
AVISO = f"""إخلاء مسؤولية مهم
• أعدّته قناة AI Stocks UAE في {I['elaborado']} (بتوقيت الإمارات) ببيانات جلسة {I['fecha_txt']}، ويُنشر بعد إغلاق كل يوم تداول.
• هذا المحتوى تعليمي وإعلامي فقط ويعتمد على معلومات عامة. لا يُعد توصية استثمارية ولا دعوة لشراء أو بيع أي ورقة مالية ولا استشارة مالية شخصية، ولا يراعي وضعك أو أهدافك أو مدى تحملك للمخاطر. استشر جهة مرخصة من هيئة الأوراق المالية والسلع قبل أي قرار استثماري.
• الحقائق والآراء: الأرقام من إفصاحات الشركات في سوق أبوظبي للأوراق المالية وسوق دبي المالي ومن مصادر السوق المذكورة ({I['fuentes']}). الحسابات الخاصة موضحة بعبارة «محسوب». لا نصدر أسعارًا مستهدفة ولا نحكم على أن سهمًا ما رخيص أو مرتفع الثمن.
• التحليل الفني: المتوسطات المتحركة ومؤشر القوة النسبية والمؤشر العشوائي ومستويات الدعم والمقاومة محسوبة من بيانات الإغلاق العامة. تصف حركة السعر في الماضي، وليست إشارات شراء أو بيع ولا تتنبأ بالمستقبل.
• تضارب المصالح: لا تملك القناة ولا معدّوها مراكز في الأسهم المذكورة، ولا يتلقون أي مقابل من الشركات، ولم يُرسل المحتوى إلى أي شركة قبل نشره.
• المخاطر: الاستثمار في الأسهم ينطوي على مخاطر قد تصل إلى خسارة رأس المال كاملًا، والأداء السابق لا يضمن النتائج المستقبلية. قد تحتوي البيانات على أخطاء، فتحقق منها في مصادرها الأصلية.
• الإنتاج: النص والرسوم والصوت (صوت اصطناعي) من إعداد أدوات الذكاء الاصطناعي، ومراجعة مع المصادر المذكورة."""
cap = "\n".join(f"{mmss(T[k]) if i else '0:00'} {t}" for i, (k, t) in enumerate(I["capitulos"]))
desc = (f"{I['resumen']}\n\n{CTA}" + "\n\n".join("• " + c for c in I["claves"]) +
        f"\n\nالفصول\n{cap}\n\nالمصادر: {I['fuentes']}. لا نملك مراكز في الأسهم المذكورة.\n\n{HERR_LINEA}{FOT_V}\n\n{AVISO}\n\n{I['hashtags']}\n\nاشترك في القناة: {CANAL}")
assert len(I["titulo"]) <= 100 and "<" not in desc and ">" not in desc and len(desc) < 5000, (len(I["titulo"]), len(desc))
if NUEVO:  # título de búsqueda y cifra clave al principio
    assert I["titulo"].startswith("أسهم الإمارات اليوم"), "info.titulo debe empezar por «أسهم الإمارات اليوم»"
    assert PCT.search(I["titulo_short"][:45]), "info.titulo_short: la cifra clave (con %) va al principio, antes de la fecha"
json.dump({"title": I["titulo"], "description": desc, "tags": etiquetas(I["tags"]), "privacy": "public"}, open(f"{D}/meta-youtube-{F}-UAE.json", "w"), ensure_ascii=False, indent=1)
# El Short enlaza a su video largo en la primera línea de la descripción (lo que se ve sin abrir «más»).
sd = (f"▶️ التحليل الكامل لمؤشري أبوظبي ودبي (أقل من 5 دقائق): {{video:{slug}}}\n{I['resumen']}\n{CTA}"
      f"المصادر: {I['fuentes']}. أعدّته AI Stocks UAE في {I['elaborado']} (بتوقيت الإمارات). محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. "
      f"التحليل الفني بيانات وليس إشارات شراء أو بيع. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n{HERR_LINEA}{FOT_S}\nاشترك في القناة: {CANAL}\n#Shorts #أسهم_الإمارات #سوق_دبي_المالي #سوق_أبوظبي")
assert len(I["titulo_short"]) <= 100 and len(sd) < 5000
json.dump({"title": I["titulo_short"], "description": sd, "tags": etiquetas(I["tags"][:6] + ["Shorts"]), "privacy": "public"}, open(f"{D}/meta-short-{F}-UAE.json", "w"), ensure_ascii=False, indent=1)
canal_linea = f"قناتنا على يوتيوب: {CANAL}"
x = f"{I['x']}\n\n▶️ {{youtube}}\n{canal_linea}\n\nمحتوى تعليمي وليس نصيحة استثمارية."
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
try:
    from buffer import largo_x
except Exception:
    largo_x = lambda s: len(re.sub(r"https?://\S+", "x" * 23, s))
assert largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")) <= 280, largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX"))
open(f"{D}/post-x-{F}-UAE.txt", "w").write(x)
li = (f"أسهم الإمارات | ملخص جلسة {I['fecha_txt']}\n\n{I['resumen']}\n\n" + "\n\n".join("• " + c for c in I["claves"]) +
      f"\n\n▶️ الفيديو الكامل (3 دقائق): {{youtube}}\n{canal_linea}\n\n"
      f"المصادر: {I['fuentes']}.\nمحتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. التحليل الفني يصف بيانات وليس إشارات شراء أو بيع. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n\n" + I["hashtags"])
assert len(li.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")) <= 2950, len(li)
# Facebook: el texto largo con el enlace al video (carpeta del video largo).
open(f"{D}/post-facebook-{F}-UAE.txt", "w").write(li)
# LinkedIn (regla permanente de Daniel, 8-nov-2026): el Short subido como video (no enlace), con un resumen con valor
# (3-4 datos clave con cifras y qué cambió + una conclusión, sin relleno), la autoría transparente y al final el enlace al canal.
L = I.get("linkedin") or {"datos": I["claves_cortas"], "conclusion": I["resumen"]}
assert 3 <= len(L["datos"]) <= 4, "LinkedIn: 3 o 4 datos clave"
lk = (f"أسهم الإمارات | جلسة {I['fecha_txt']}\n\n" + "\n".join("• " + c for c in L["datos"]) + f"\n\nالخلاصة: {L['conclusion']}\n\n"
      "محتوى تعليمي وليس نصيحة استثمارية. التحليل الفني بيانات وليس إشارات شراء أو بيع.\n"
      f"فيديو من إعداد قناة AI Stocks UAE.\n{CANAL}")
assert len(lk) <= 2950 and "{youtube}" not in lk and lk.rstrip().endswith(CANAL)
open(f"{D}/post-linkedin-{F}-UAE.txt", "w").write(lk)
tk = f"{I['tiktok']}\n{canal_linea}\nمحتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n{I['hashtags_short']}"
open(f"{D}/post-tiktok-{F}-UAE.txt", "w").write(tk); open(f"{D}/post-instagram-{F}-UAE.txt", "w").write(tk)
tg = (f"📊 أسهم الإمارات | {I['fecha_txt']}\n\n{I['resumen']}\n\n" + "\n".join("• " + c for c in I["claves_cortas"]) +
      f"\n\n▶️ الفيديو الكامل: {{youtube}}\n{canal_linea}\n\nمحتوى تعليمي وليس نصيحة استثمارية. لا نملك مراكز في الأسهم المذكورة.")
open(f"{D}/post-telegram-{F}-UAE.txt", "w").write(tg)

# Short «سهم اليوم» (opcional, desde el 7-dic-2026): un Short por empresa con la cifra clave en el título, también fuera de la temporada de
# resultados. info.json → "sahm": {"titulo", "resumen", "tiktok", "tags"} y short-sahm.json renderizado a short-sahm-<fecha>-UAE.mp4.
SA = I.get("sahm")
if SA and os.path.exists(f"{D}/short-sahm-{F}-UAE.mp4"):
    assert SA["titulo"].startswith("سهم ") and PCT.search(SA["titulo"][:60]) and len(SA["titulo"]) <= 100, "sahm.titulo: «سهم X» + cifra al principio, ≤100"
    sad = (f"▶️ ملخص جلسة اليوم كاملًا لمؤشري أبوظبي ودبي: {{video:{slug}}}\n{SA['resumen']}\n{CTA}"
           f"المصادر: {I['fuentes']}. أعدّته AI Stocks UAE في {I['elaborado']} (بتوقيت الإمارات). محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. "
           f"لا نحكم على أن السهم رخيص أو مرتفع الثمن ولا نصدر أسعارًا مستهدفة. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n"
           f"{HERR_LINEA}{FOT_SA}\nاشترك في القناة: {CANAL}\n#Shorts #أسهم_الإمارات #سهم_اليوم")
    assert len(sad) < 5000 and "<" not in sad and ">" not in sad
    json.dump({"title": SA["titulo"], "description": sad, "tags": etiquetas(SA.get("tags", []) + ["سهم اليوم", "Shorts"]), "privacy": "public"},
              open(f"{D}/meta-sahm-{F}-UAE.json", "w"), ensure_ascii=False, indent=1)
    st = f"{SA['tiktok']}\n{canal_linea}\nمحتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. لا نملك مراكز في الأسهم المذكورة.\n{I['hashtags_short']} #سهم_اليوم"
    open(f"{D}/post-tiktok-sahm-{F}-UAE.txt", "w").write(st); open(f"{D}/post-instagram-sahm-{F}-UAE.txt", "w").write(st)
    print("sahm", SA["titulo"])

# Miniatura 1280x720: la fecha de la sesión en destacado y el cierre de los dos índices
th = I["miniatura"]; f = fig(1280, 720)
TT = lambda x, y, s, c, fs, w="bold", ha="right", **k: f.text(x, y, ar(s), color=c, fontsize=fs, weight=w, ha=ha, **k)
f.patches.append(plt.Rectangle((0, 0.70), 1.0, 0.30, transform=f.transFigure, color=GOLD, figure=f))
TT(0.955, 0.905, "بورصة الإمارات · جلسة", BG, 26, va="center")
TT(0.955, 0.775, th["fecha"], BG, 50, va="center")
for i, (nom, big, c) in enumerate(th["indices"]):
    xx = 0.955 - i * 0.47
    TT(xx, 0.56, nom, MUTED, 26)
    f.text(xx, 0.35, big, color=col(c), fontsize=78, weight="bold", ha="right")
TT(0.955, 0.17, th["sub"], FG, 28)
TT(0.955, 0.05, th["pie"], BLUE, 22)
p = f"{D}/miniatura-{F}-UAE.png"; f.savefig(p, dpi=100, facecolor=BG); plt.close(f)
im = Image.open(p).convert("RGBA"); lg = Image.open(LOGO).convert("RGBA").resize((190, 190), Image.LANCZOS); im.alpha_composite(lg, (25, 12)); im.convert("RGB").save(p)
print("ok", slug, "desc", len(desc), "li", len(li), "x", largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")))
