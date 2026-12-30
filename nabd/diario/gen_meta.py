# Metadatos de YouTube (video y Short), posts (X, Threads, Facebook, LinkedIn, TikTok, Instagram, Telegram) y miniatura del video diario en árabe de Nabd Wall Street (نبض وول ستريت).
# Uso: python3 gen_meta.py <carpeta del día>   (lee info.json y times.json, que escribe make_video.py)
# Todos los archivos que se entregan terminan en -Nabd (regla de Daniel, 8-nov-2026); encolar.sh copia a cola-nabd/ el video, el Short, sus metadatos y la miniatura.
# post-telegram lo publica telegram-Nabd.yml; post-linkedin, post-x, post-tiktok y post-instagram buffer-Nabd.yml (vía encolar.sh); el resto quedan listos por si se conectan más redes.
import json, sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from comun import *
import campana
D = sys.argv[1]; I = json.load(open(f"{D}/info.json"))
# Días sin vídeo largo (Daniel, 30-dic-2026: el largo pasa a ser semanal, los viernes, en nabd/semanal/): info.json lleva "sin_largo": true y
# solo salen los Shorts. No hace falta times.json ni miniatura; X y Telegram van con el Short 1 (encolar.sh los pone en su carpeta).
SOLO = bool(I.get("sin_largo"))
T = {} if SOLO else dict(json.load(open(f"{D}/times.json")))
slug = f"bolsa-{I['fecha']}"; F = I["fecha"]
# Títulos con el gancho primero (plan de crecimiento, 5-dic-2026): YouTube corta el título en el móvil y el canal no crecía con
# "وول ستريت اليوم (fecha): ..." delante. Si el título llega con el formato antiguo, se reordena solo: gancho | وول ستريت <día mes>.
def gancho_primero(t, short=False):
    m = re.match(r"^وول ستريت(?: اليوم)? \(?(\d{1,2} \S+)(?: \d{4})?\)?:\s*(.+?)(?:\s*\|\s*التقرير اليومي)?(\s*#Shorts)?$", t.strip())
    if not m:
        return t
    dia, gancho, tag = m.group(1), m.group(2).strip(), " #Shorts" if (short or m.group(3)) else ""
    for c in (f"{gancho} | وول ستريت {dia}{tag}", f"{gancho} | وول ستريت{tag}", f"{gancho}{tag}"):
        if len(c) <= 100:
            return c
    return t
I["titulo"] = gancho_primero(I.get("titulo", "")); I["titulo_short"] = gancho_primero(I["titulo_short"], True)
# Campaña de comentarios y suscripción (campana.py): se añade sola hasta campana.HASTA y luego desaparece.
CTA = campana.activa()
cta_desc = f"{campana.DESC}\n{CANAL}\n\n" if CTA else ""
cta_post = f"{campana.POST}\n" if CTA else ""
cta_x = f"{campana.POST_X}\n" if CTA else ""
mmss = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
AVISO = f"""إخلاء مسؤولية مهم
• أعدّته قناة نبض وول ستريت (Nabd Wall Street) في {I['elaborado']} (بتوقيت الرياض) ببيانات جلسة {I['fecha_txt']}، ويُنشر بعد إغلاق كل جلسة في وول ستريت.
• هذا المحتوى تعليمي وإعلامي فقط ويعتمد على معلومات عامة. لا يُعد توصية استثمارية ولا دعوة لشراء أو بيع أي ورقة مالية ولا استشارة مالية شخصية، ولا يراعي وضعك أو أهدافك أو مدى تحملك للمخاطر. استشر جهة مرخصة من هيئة السوق المالية في بلدك قبل أي قرار استثماري.
• الحقائق والآراء: الأرقام من إفصاحات الشركات لدى هيئة الأوراق المالية والبورصات الأمريكية (SEC) ومن مصادر السوق المذكورة ({I['fuentes']}). الحسابات الخاصة موضحة بعبارة «محسوب». لا نصدر أسعارًا مستهدفة ولا نحكم على أن سهمًا ما رخيص أو مرتفع الثمن.
• التحليل الفني: المتوسطات المتحركة ومؤشر القوة النسبية والمؤشر العشوائي ومستويات الدعم والمقاومة محسوبة من بيانات الإغلاق العامة. تصف حركة السعر في الماضي، وليست إشارات شراء أو بيع ولا تتنبأ بالمستقبل.
• تضارب المصالح: لا تملك القناة ولا معدّوها مراكز في الأسهم المذكورة، ولا يتلقون أي مقابل من الشركات، ولم يُرسل المحتوى إلى أي شركة قبل نشره.
• المخاطر: الاستثمار في الأسهم ينطوي على مخاطر قد تصل إلى خسارة رأس المال كاملًا، والأداء السابق لا يضمن النتائج المستقبلية. قد تحتوي البيانات على أخطاء، فتحقق منها في مصادرها الأصلية.
• الإنتاج: النص والرسوم والصوت (صوت اصطناعي) من إعداد أدوات الذكاء الاصطناعي، ومراجعة مع المصادر المذكورة."""
if not SOLO:
    # Capítulos: los del info.json si todos existen en times.json; si no, los de las 8 secciones del vídeo largo (manual de Daniel, 10-nov-2026)
    CAPS = [("s_title", "المقدمة"), ("s_indices", "المؤشرات الرئيسية"), ("s_news", "لماذا تحركت السوق"), ("s_sectores", "القطاعات"),
            ("s_accion_1", "أسهم اليوم"), ("s_macro", "الاقتصاد الكلي والنفط"), ("s_tech_spx", "التحليل الفني: إس آند بي 500"),
            ("s_tech_ndx", "التحليل الفني: ناسداك 100"), ("s_agenda", "ماذا ننتظر في الجلسة المقبلة"), ("s_fin", "الخلاصة وقناة تيليغرام")]
    caps = I.get("capitulos") if I.get("capitulos") and all(k in T for k, _ in I["capitulos"]) else [c for c in CAPS if c[0] in T]
    cap = "\n".join(f"{mmss(T[k]) if i else '0:00'} {t}" for i, (k, t) in enumerate(caps))
    MIN = max(1, round(T.get("_total", 180) / 60))
    tg_linea = f"📢 انضموا مجانًا إلى قناتنا على تيليغرام: {TELEGRAM}"
    desc = (f"{I['resumen']}\n\n{tg_linea}\n\n{HERRAMIENTAS_LINEA}\n\n{cta_desc}" + "\n\n".join("• " + c for c in I["claves"]) +
            f"\n\nالفصول\n{cap}\n\nالمصادر: {I['fuentes']}. لا نملك مراكز في الأسهم المذكورة.\n\n{AVISO}\n\n{I['hashtags']}\n\nاشترك في القناة: {CANAL}\n{tg_linea}")
    desc = ajustar_desc(desc, tg_linea)
    # Crédito de las fotos libres de las empresas (Daniel, 13-dic-2026; nabd/fotos/): antes del aviso legal, si cabe en los 5000 caracteres
    sys.path.insert(0, os.path.join(HERE, "..", "fotos")); import fotos  # noqa: E402
    try: _tk = [a.get("foto") or a["ticker"] for a in json.load(open(f"{D}/video.json")).get("acciones", [])]
    except Exception: _tk = []
    _cred = fotos.creditos_desc(_tk)
    if _cred and len(desc) + len(_cred) + 2 < 4990: desc = desc.replace(f"\n\n{AVISO}", f"\n\n{_cred}\n\n{AVISO}", 1)
    assert len(I["titulo"]) <= 100 and "<" not in desc and ">" not in desc and len(desc) < 5000, (len(I["titulo"]), len(desc))
    json.dump({"title": I["titulo"], "description": desc, "tags": I["tags"], "privacy": "public", "language": "ar", "categoryId": "27"}, open(f"{D}/meta-youtube-{F}-Nabd.json", "w"), ensure_ascii=False, indent=1)
sys.path.insert(0, os.path.join(HERE, "..", "fotos")); import fotos  # noqa: E402
LARGO_LINEA = f"قصة الأسبوع في وول ستريت كل جمعة على قناتنا: {CANAL}" if SOLO else f"الفيديو الكامل (الأخبار والتحليل الأساسي والفني): {{video:{slug}}}"
sd = (f"{I['resumen']}\n{LARGO_LINEA}\n"
      f"المصادر: {I['fuentes']}. أعدّته نبض وول ستريت في {I['elaborado']} (بتوقيت الرياض). محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. "
      f"التحليل الفني بيانات وليس إشارات شراء أو بيع. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n{HERRAMIENTAS_CORTA}\n{cta_post}اشترك في القناة: {CANAL}\n#Shorts #وول_ستريت #الأسهم_الأمريكية #ناسداك")
assert len(I["titulo_short"]) <= 100 and len(sd) < 5000
json.dump({"title": I["titulo_short"], "description": sd, "tags": I["tags"][:6] + ["Shorts"], "privacy": "public", "language": "ar", "categoryId": "27"}, open(f"{D}/meta-short-{F}-Nabd.json", "w"), ensure_ascii=False, indent=1)
canal_linea = f"قناتنا على يوتيوب: {CANAL}"
x = f"{I['x']}\n\n▶️ {{youtube}}\n{cta_x}{canal_linea}\n\nمحتوى تعليمي وليس نصيحة استثمارية."
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
try:
    from buffer import largo_x
except Exception:
    largo_x = lambda s: len(re.sub(r"https?://\S+", "x" * 23, s))
if cta_x and largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")) > 280: x = x.replace(cta_x, "")  # sin sitio en X: va sin la línea de la campaña
assert largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")) <= 280, largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX"))
open(f"{D}/post-x-{F}-Nabd.txt", "w").write(x); open(f"{D}/post-threads-{F}-Nabd.txt", "w").write(x) if not SOLO else None
li = ""
if not SOLO:
    li = (f"نبض وول ستريت | ملخص جلسة {I['fecha_txt']}\n\n{I['resumen']}\n\n" + "\n\n".join("• " + c for c in I["claves"]) +
          f"\n\n▶️ الفيديو الكامل ({MIN} دقائق): {{youtube}}\n{cta_post}{canal_linea}\n\n"
          f"المصادر: {I['fuentes']}.\nمحتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. التحليل الفني يصف بيانات وليس إشارات شراء أو بيع. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n\n" + I["hashtags"])
    assert len(li.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")) <= 2950, len(li)
    open(f"{D}/post-facebook-{F}-Nabd.txt", "w").write(li)
# LinkedIn (regla permanente de Daniel, 8-nov-2026): el Short subido como video nativo (no enlace), con un resumen con valor
# (3-4 datos clave con cifras y qué cambió + una conclusión, sin relleno), la autoría transparente y al final el enlace al canal.
L = I["linkedin"]
assert 3 <= len(L["datos"]) <= 4, "LinkedIn: 3 o 4 datos clave"
lk = (f"نبض وول ستريت | جلسة {I['fecha_txt']}\n\n" + "\n".join("• " + c for c in L["datos"]) + f"\n\nالخلاصة: {L['conclusion']}\n\n"
      "محتوى تعليمي وليس نصيحة استثمارية. التحليل الفني بيانات وليس إشارات شراء أو بيع.\n"
      f"فيديو من إعداد قناة نبض وول ستريت (Nabd Wall Street).\n{CANAL}")
assert len(lk) <= 2950 and "{youtube}" not in lk and lk.rstrip().endswith(CANAL)
open(f"{D}/post-linkedin-{F}-Nabd.txt", "w").write(lk)
# TikTok e Instagram (Reels): sin #Shorts (es de YouTube) y con el aviso de IA en el texto, porque el canal es 100% IA (Daniel, 9-nov-2026)
tags_tk = " ".join(t for t in I["hashtags_short"].split() if t.lower() != "#shorts")
tags_tk = ("#نبض_وول_ستريت " + tags_tk).strip() if "#نبض_وول_ستريت" not in tags_tk else tags_tk
tk = (f"{I['tiktok']}\n{cta_post}{canal_linea}\n🤖 فيديو من إعداد الذكاء الاصطناعي (نص وصوت ورسوم).\n"
      f"محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n{tags_tk}")
assert len(tk) <= 2200, len(tk)
open(f"{D}/post-tiktok-{F}-Nabd.txt", "w").write(tk); open(f"{D}/post-instagram-{F}-Nabd.txt", "w").write(tk)
tg = (f"📊 نبض وول ستريت | {I['fecha_txt']}\n\n{I['resumen']}\n\n" + "\n".join("• " + c for c in I["claves_cortas"]) +
      f"\n\n▶️ {'الفيديو' if SOLO else 'الفيديو الكامل'}: {{youtube}}\n{cta_post}{canal_linea}\n\nمحتوى تعليمي وليس نصيحة استثمارية. لا نملك مراكز في الأسهم المذكورة.")
open(f"{D}/post-telegram-{F}-Nabd.txt", "w").write(tg)

# Shorts extra del mismo guion (Daniel, 5-dic-2026: 2-3 Shorts al día): info.json → "shorts_extra":
#   [{"n": 2, "titulo": "... #Shorts", "resumen": "...", "tiktok": "...", "hashtags": "#... #Shorts", "tags": [...]}, {"n": 3, ...}]
# Salen meta-short<n>-<fecha>-Nabd.json y post-tiktok/instagram-short<n>-<fecha>-Nabd.txt; encolar.sh los deja en espera-nabd/ con su hora.
for X in I.get("shorts_extra", []):
    n = X["n"]; X["titulo"] = gancho_primero(X["titulo"], True); assert n in (2, 3) and len(X["titulo"]) <= 100, X.get("titulo")
    sx = (f"{X['resumen']}\n{LARGO_LINEA}\n"
          f"المصادر: {I['fuentes']}. أعدّته نبض وول ستريت في {I['elaborado']} (بتوقيت الرياض). محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. "
          f"التحليل الفني بيانات وليس إشارات شراء أو بيع، والسيناريوهات مشروطة وليست توقعات. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n"
          f"{HERRAMIENTAS_CORTA}\n{cta_post}اشترك في القناة: {CANAL}\n{X.get('hashtags', '#Shorts #وول_ستريت #الأسهم_الأمريكية')}")
    try: _fx = json.load(open(f"{D}/short-{n}.json")).get("foto")  # foto libre de la empresa del Short (nabd/fotos/)
    except Exception: _fx = None
    if _fx and fotos.creditos_desc([_fx]): sx = sx.replace(f"\n{HERRAMIENTAS_CORTA}", "\n" + fotos.creditos_desc([_fx]) + f"\n{HERRAMIENTAS_CORTA}", 1)
    assert len(sx) < 5000 and "<" not in sx and ">" not in sx
    json.dump({"title": X["titulo"], "description": sx, "tags": (X.get("tags") or I["tags"])[:8] + ["Shorts"], "privacy": "public", "language": "ar", "categoryId": "27"},
              open(f"{D}/meta-short{n}-{F}-Nabd.json", "w"), ensure_ascii=False, indent=1)
    tx = " ".join(t for t in X.get("hashtags", I["hashtags_short"]).split() if t.lower() != "#shorts")
    tx = ("#نبض_وول_ستريت " + tx).strip() if "#نبض_وول_ستريت" not in tx else tx
    tkx = (f"{X['tiktok']}\n{cta_post}{canal_linea}\n🤖 فيديو من إعداد الذكاء الاصطناعي (نص وصوت ورسوم).\n"
           f"محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر.\n{tx}")
    assert len(tkx) <= 2200, len(tkx)
    open(f"{D}/post-tiktok-short{n}-{F}-Nabd.txt", "w").write(tkx); open(f"{D}/post-instagram-short{n}-{F}-Nabd.txt", "w").write(tkx)

if SOLO:
    print("ok (solo Shorts)", slug, "x", largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")))
    sys.exit()
# Miniatura 1280x720 (rediseño 5-dic-2026): el gancho de la sesión en grande arriba (antes era la fecha), las dos cifras clave
# y la fecha pequeña. "gancho" en info.json["miniatura"] es opcional (2-4 palabras); si falta, sale de la primera parte de "sub".
th = I["miniatura"]; f = fig(1280, 720)
TT = lambda x, y, s, c, fs, w="bold", ha="right", **k: f.text(x, y, ar(s), color=c, fontsize=fs, weight=w, ha=ha, **k)
partes = [p_.strip() for p_ in th["sub"].split("·")]
gancho = th.get("gancho") or partes[0]
resto = " · ".join(partes[1:]) if not th.get("gancho") else th["sub"]
f.patches.append(plt.Rectangle((0, 0.70), 1.0, 0.30, transform=f.transFigure, color=GOLD, figure=f))
TT(0.955, 0.905, f"وول ستريت · {th['fecha']}", BG, 24, va="center")
TT(0.955, 0.775, gancho, BG, 52 if len(gancho) <= 24 else 42, va="center")
for i, (nom, big, c) in enumerate(th["indices"]):
    xx = 0.955 - i * 0.47
    TT(xx, 0.56, nom, FG, 30)
    f.text(xx, 0.33, big, color=col(c), fontsize=88, weight="bold", ha="right")
TT(0.955, 0.12, resto or th["pie"], FG, 30)
p = f"{D}/miniatura-{F}-Nabd.png"; f.savefig(p, dpi=100, facecolor=BG); plt.close(f)
im = Image.open(p).convert("RGBA"); lg = Image.open(LOGO).convert("RGBA").resize((190, 190), Image.LANCZOS); im.alpha_composite(lg, (25, 12)); im.convert("RGB").save(p)
print("ok", slug, "desc", len(desc) if not SOLO else "-", "li", len(li), "x", largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")))
