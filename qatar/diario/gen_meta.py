# Metadatos de YouTube (video y Short), posts (X, Threads, LinkedIn, TikTok, Instagram, Telegram) y miniatura del video diario en árabe.
# Uso: python3 gen_meta.py <carpeta del día>   (lee info.json y times.json, que escribe make_video.py)
# Todos los archivos que se entregan terminan en -qatar (regla de Daniel, 2-nov-2026); encolar.sh los copia a cola-qa/ con los nombres de la cola.
import json, sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from comun import *
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fotos")); import fotos  # créditos de las fotos (Daniel, 13-dic-2026)
D = sys.argv[1]; I = json.load(open(f"{D}/info.json")); T = dict(json.load(open(f"{D}/times.json"))) if os.path.exists(f"{D}/times.json") else {}
slug = f"bolsa-{I['fecha']}"; F = I["fecha"]
import datetime as dt
# Plan de crecimiento (Daniel, 5-dic-2026): vídeo largo solo los jueves (resumen semanal); de domingo a miércoles solo Shorts.
VIDEO = os.path.exists(f"{D}/video-bolsa-{F}-qatar.mp4")
SEMANAL = VIDEO and json.load(open(f"{D}/video.json")).get("semanal", False) if os.path.exists(f"{D}/video.json") else False
d0 = dt.date.fromisoformat(F); jueves = d0 - dt.timedelta(days=(d0.weekday() - 3) % 7 or 7)  # jueves anterior (resumen semanal ya subido)
SLUG_VIDEO = slug if VIDEO else f"bolsa-{jueves.isoformat()}"
MESES_RE = "يناير|فبراير|مارس|أبريل|أغسطس|إبريل|مايو|يونيو|يوليو|سبتمبر|أكتوبر|نوفمبر|ديسمبر"
def gancho_ok(t, campo):
    """Títulos con gancho (plan del 5-dic-2026): la fecha no va en los primeros 30 caracteres ni el título empieza con «بورصة قطر اليوم»."""
    ini = t[:30]
    assert not t.startswith("بورصة قطر اليوم") and not re.search(rf"\d{{1,2}} ({MESES_RE})", ini), \
        f"{campo}: el título debe empezar con el gancho (cifra o frase fuerte), no con la fecha: {t}"
gancho_ok(I["titulo_short"], "titulo_short")
if VIDEO: gancho_ok(I["titulo"], "titulo")
# Público de Qatar (Daniel, 6-dic-2026): Analytics muestra que casi todas las vistas llegan de otros países árabes (Argelia, Marruecos, Siria...).
# Cada título lleva «قطر» (si no, se añade «| أسهم قطر» antes de #Shorts), cada descripción empieza con las palabras que se buscan en Qatar
# y las etiquetas incluyen siempre KW_TAGS.
KW_TAGS = ["أسهم قطر", "بورصة قطر", "سوق الدوحة", "الأسهم القطرية", "الاستثمار في قطر", "QSE", "Qatar stocks"]
KW_LINEA = f"📊 أسهم قطر · بورصة قطر (سوق الدوحة) · {I['fecha_txt']}\n"
def con_qatar(t):
    if "قطر" in t: return t
    base, sh = (t[:-len(" #Shorts")], " #Shorts") if t.endswith(" #Shorts") else (t, "")
    nuevo = f"{base} | أسهم قطر{sh}"
    return nuevo if len(nuevo) <= 100 else t
def etiquetas(*listas):
    out = []
    for x in [y for l in listas for y in l]:
        if x and x not in out and sum(len(z) + 3 for z in out + [x]) <= 480: out.append(x)
    return out
for k in ("titulo", "titulo_short"):
    if k in I: I[k] = con_qatar(I[k])
mmss = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
AVISO = f"""إخلاء مسؤولية مهم
• أعدّته قناة Qatar AI Stocks (أسهم قطر بالذكاء الاصطناعي) في {I['elaborado']} (بتوقيت الدوحة) ببيانات جلسة {I['fecha_txt']}، ويُنشر بعد إغلاق كل يوم تداول.
• هذا المحتوى تعليمي وإعلامي فقط ويعتمد على معلومات عامة. لا يُعد توصية استثمارية ولا دعوة لشراء أو بيع أي ورقة مالية ولا استشارة مالية شخصية، ولا يراعي وضعك أو أهدافك أو مدى تحملك للمخاطر. استشر جهة مرخصة من هيئة قطر للأسواق المالية قبل أي قرار استثماري.
• الحقائق والآراء: الأرقام من إفصاحات الشركات في بورصة قطر ومن مصادر السوق المذكورة ({I['fuentes']}). الحسابات الخاصة موضحة بعبارة «محسوب». لا نصدر أسعارًا مستهدفة ولا نحكم على أن سهمًا ما رخيص أو مرتفع الثمن.
• التحليل الفني: المتوسطات المتحركة ومؤشر القوة النسبية والمؤشر العشوائي ومستويات الدعم والمقاومة محسوبة من بيانات الإغلاق العامة. تصف حركة السعر في الماضي، وليست إشارات شراء أو بيع ولا تتنبأ بالمستقبل.
• تضارب المصالح: لا تملك القناة ولا معدّوها مراكز في الأسهم المذكورة، ولا يتلقون أي مقابل من الشركات، ولم يُرسل المحتوى إلى أي شركة قبل نشره.
• المخاطر: الاستثمار في الأسهم ينطوي على مخاطر قد تصل إلى خسارة رأس المال كاملًا، والأداء السابق لا يضمن النتائج المستقبلية. قد تحتوي البيانات على أخطاء، فتحقق منها في مصادرها الأصلية.
• الإنتاج: النص والرسوم والصوت (صوت اصطناعي) من إعداد أدوات الذكاء الاصطناعي، ومراجعة مع المصادر المذكورة."""
cap = "\n".join(f"{mmss(T[k]) if i else '0:00'} {t}" for i, (k, t) in enumerate(I["capitulos"])) if VIDEO else ""
CTA_TXT = CTA_DESC + "\n\n" if cta_activa() else ""  # campaña de comentarios y suscripción, 8 al 22-nov-2026 (ver comun.py)
desc = (f"{CTA_TXT}{KW_LINEA}{I['resumen']}\n\n" + "\n\n".join("• " + c for c in I["claves"]) +
        f"\n\nالفصول\n{cap}\n\nالمصادر: {I['fuentes']}. لا نملك مراكز في الأسهم المذكورة.\n\n{AVISO}\n\n{I['hashtags']}\n\nاشترك في القناة: {CANAL}")
desc = con_herramientas(desc)  # landing de herramientas con aviso de afiliado (Daniel, 11-dic-2026)
assert not VIDEO or len(I["titulo"]) <= 100 and "<" not in desc and ">" not in desc and len(desc) < 5000, (len(I["titulo"]), len(desc))
if VIDEO: json.dump({"title": I["titulo"], "description": desc, "tags": etiquetas(KW_TAGS, I["tags"]), "language": "ar", "privacy": "public"}, open(f"{D}/meta-youtube-{F}-qatar.json", "w"), ensure_ascii=False, indent=1)
sd = (f"{CTA_TXT}{KW_LINEA}{I['resumen']}\n" + (f"الفيديو الكامل (الأخبار والتحليل الأساسي والفني): {{video:{slug}}}\n" if VIDEO else
       f"ملخص الأسبوع الكامل (فيديو كل خميس): {{video:{SLUG_VIDEO}}}\n") +
      f"المصادر: {I['fuentes']}. أعدّته Qatar AI Stocks في {I['elaborado']} (بتوقيت الدوحة). محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. "
      f"التحليل الفني بيانات وليس إشارات شراء أو بيع. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\nاشترك في القناة: {CANAL}\n#Shorts #أسهم_قطر #بورصة_قطر #قطر")
sd = con_herramientas(sd)
assert len(I["titulo_short"]) <= 100 and len(sd) < 5000
json.dump({"title": I["titulo_short"], "description": sd, "tags": etiquetas(KW_TAGS, I["tags"][:6], ["Shorts"]), "language": "ar", "privacy": "public"}, open(f"{D}/meta-short-{F}-qatar.json", "w"), ensure_ascii=False, indent=1)
canal_linea = f"قناتنا على يوتيوب: {CANAL}"
x = f"{I['x']}\n\n▶️ {{youtube}}\n{canal_linea}\n\nمحتوى تعليمي وليس نصيحة استثمارية."
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
try:
    from buffer import largo_x
except Exception:
    largo_x = lambda s: len(re.sub(r"https?://\S+", "x" * 23, s))
assert largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")) <= 280, largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX"))
open(f"{D}/post-x-{F}-qatar.txt", "w").write(x)
# Threads (Buffer 1, desde 12-nov-2026 en lugar de Facebook, que cerró la cuenta): el texto de X con una pregunta para abrir conversación
th_post = f"{I['x']}\n\n💬 ما توقعك للجلسة القادمة؟ شاركنا في الردود.\n\n▶️ {{youtube}}\n{canal_linea}\n\nمحتوى تعليمي وليس نصيحة استثمارية."
assert len(th_post.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")) <= 500, len(th_post)
open(f"{D}/post-threads-{F}-qatar.txt", "w").write(th_post)
CL = list(I["claves"])
while True:  # LinkedIn admite ~3000 caracteres: con el vídeo de 5 min hay más claves técnicas; se quitan desde la penúltima hasta que quepa
    li = (f"أسهم قطر | ملخص جلسة بورصة قطر {I['fecha_txt']}\n\n{I['resumen']}\n\n" + "\n\n".join("• " + c for c in CL) +
          (f"\n\n▶️ ملخص الأسبوع الكامل: {{youtube}}\n{canal_linea}\n\n" if SEMANAL else f"\n\n▶️ الفيديو الكامل (5 دقائق): {{youtube}}\n{canal_linea}\n\n" if VIDEO else f"\n\n▶️ الفيديو: {{youtube}}\n{canal_linea}\n\n") +
          f"المصادر: {I['fuentes']}.\nمحتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. التحليل الفني يصف بيانات وليس إشارات شراء أو بيع. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n\n" + I["hashtags"])
    if len(li.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")) <= 2950 or len(CL) <= 2: break
    CL.pop(-2)
assert len(li.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")) <= 2950, len(li)
open(f"{D}/post-linkedin-{F}-qatar.txt", "w").write(li)
tk = f"{I['tiktok']}\n{canal_linea}\nمحتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n{I['hashtags_short']}"
open(f"{D}/post-tiktok-{F}-qatar.txt", "w").write(tk); open(f"{D}/post-instagram-{F}-qatar.txt", "w").write(tk)
tg = (f"📊 أسهم قطر | بورصة قطر {I['fecha_txt']}\n\n{I['resumen']}\n\n" + "\n".join("• " + c for c in I["claves_cortas"]) +
      f"\n\n▶️ {'الفيديو الكامل' if VIDEO else 'الفيديو'}: {{youtube}}\n{canal_linea}\n\nمحتوى تعليمي وليس نصيحة استثمارية. لا نملك مراكز في الأسهم المذكورة.")
open(f"{D}/post-telegram-{F}-qatar.txt", "w").write(tg)
# Texto para reenviar a mano en grupos de WhatsApp y Telegram de Qatar (Daniel, 6-dic-2026). La rutina cambia {short} y {accion}
# por los enlaces de YouTube y lo pega en su respuesta diaria. Corto, sin hashtags (en WhatsApp no sirven).
wa = (f"📊 بورصة قطر اليوم ({I['fecha_txt']}): {I['resumen'].split('. ')[0][:220]}\n\n▶️ الملخص في أقل من دقيقة: {{short}}\n"
      + ("📈 سهم اليوم: {accion}\n" if I.get("accion") else "") + f"\nقناة أسهم قطر على يوتيوب: {CANAL}\nمحتوى تعليمي وليس نصيحة استثمارية.")
open(f"{D}/post-whatsapp-{F}-qatar.txt", "w").write(wa)

def accion_meta():
    """Short «سهم اليوم» (plan del 5-dic-2026): short-accion-<fecha>-qatar.mp4 + info.json "accion" {titulo, resumen, tiktok, ticker}
    -> meta-accion-<fecha>-qatar.json y post-tiktok/instagram-accion-<fecha>-qatar.txt (encolar.sh: cola-qa/accion-<fecha>-short/)."""
    A_ = I.get("accion")
    if not A_ or not os.path.exists(f"{D}/short-accion-{F}-qatar.mp4"): return
    gancho_ok(A_["titulo"], "accion.titulo"); A_["titulo"] = con_qatar(A_["titulo"]); assert len(A_["titulo"]) <= 100
    ad = (f"{KW_LINEA}{A_['resumen']}\nملخص الجلسة: {{video:{slug}-short}}\n"
          f"المصادر: {A_.get('fuentes', I['fuentes'])}. أعدّته Qatar AI Stocks في {I['elaborado']} (بتوقيت الدوحة). محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. "
          f"التحليل الفني بيانات وليس إشارات شراء أو بيع. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\nاشترك في القناة: {CANAL}\n#Shorts #أسهم_قطر #بورصة_قطر #{A_['nombre'].replace(' ', '_')}")
    ad = fotos.con_creditos(con_herramientas(ad), fotos.tickers_de(json.load(open(f"{D}/short-accion.json")).get("escenas", []) if os.path.exists(f"{D}/short-accion.json") else []))
    assert len(ad) < 5000 and "<" not in ad and ">" not in ad
    json.dump({"title": A_["titulo"], "description": ad, "tags": etiquetas([A_["nombre"], A_.get("ticker", "")], KW_TAGS, A_.get("tags", []), I["tags"][:5], ["Shorts"]), "language": "ar", "privacy": "public"},
              open(f"{D}/meta-accion-{F}-qatar.json", "w"), ensure_ascii=False, indent=1)
    tk_ = f"{A_['tiktok']}\n{canal_linea}\nمحتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n{I['hashtags_short']}"
    open(f"{D}/post-tiktok-accion-{F}-qatar.txt", "w").write(tk_); open(f"{D}/post-instagram-accion-{F}-qatar.txt", "w").write(tk_)
    print("ok accion", A_["titulo"])


# Miniatura 1280x720 (solo si hay vídeo largo). Con "gancho" en info.json → miniatura: la frase gancho en grande en la franja dorada
# y la fecha pequeña (plan del 5-dic-2026); sin él, el formato antiguo con la fecha en destacado.
if not VIDEO:
    print("ok (solo Short)", slug, "x", largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX"))); accion_meta(); sys.exit()
th = I["miniatura"]; f = fig(1280, 720)
TT = lambda x, y, s, c, fs, w="bold", ha="right", **k: f.text(x, y, ar(s), color=c, fontsize=fs, weight=w, ha=ha, **k)
f.patches.append(plt.Rectangle((0, 0.70), 1.0, 0.30, transform=f.transFigure, color=GOLD, figure=f))
if th.get("gancho"):
    TT(0.955, 0.905, "بورصة قطر · " + th["fecha"], BG, 24, va="center")
    TT(0.955, 0.785, th["gancho"], BG, 58 if len(th["gancho"]) <= 22 else 46, va="center")
else:
    TT(0.955, 0.905, "بورصة قطر · جلسة", BG, 26, va="center")
    TT(0.955, 0.775, th["fecha"], BG, 50, va="center")
for i, (nom, big, c) in enumerate(th["indices"]):
    xx = 0.955 - i * 0.47
    TT(xx, 0.56, nom, MUTED, 28)
    f.text(xx, 0.33, big, color=col(c), fontsize=96 if len(th["indices"]) == 1 else 78, weight="bold", ha="right")
if th.get("cierre"): f.text(0.30, 0.36, th["cierre"], color=FG, fontsize=60, weight="bold", ha="center")
TT(0.955, 0.17, th["sub"], FG, 28)
TT(0.955, 0.05, th["pie"], BLUE, 22)
p = f"{D}/miniatura-{F}-qatar.png"; f.savefig(p, dpi=100, facecolor=BG); plt.close(f)
im = Image.open(p).convert("RGBA"); lg = Image.open(LOGO).convert("RGBA").resize((190, 190), Image.LANCZOS); im.alpha_composite(lg, (25, 12)); im.convert("RGB").save(p)
accion_meta()
print("ok", slug, "desc", len(desc), "li", len(li), "x", largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")))
