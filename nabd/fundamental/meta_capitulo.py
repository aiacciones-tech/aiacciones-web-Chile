# Metadatos de YouTube (vídeo y Short), posts (X, LinkedIn, TikTok, Instagram, Telegram) y miniatura de un capítulo de la serie
# semanal «التحليل الأساسي ببساطة» de Nabd Wall Street. Uso: python3 meta_capitulo.py <carpeta del capítulo>  (lee video.json y times.json)
# Todo lo que se entrega termina en -Nabd (regla de Daniel). buffer.py añade el enlace al canal de YouTube a los posts que no lo llevan.
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from comun_fund import *
sys.path.insert(0, os.path.join(HERE, "..", "fotos")); import fotos  # noqa: E402  (crédito de la foto libre, 13-dic-2026)

D = os.path.abspath(sys.argv[1]); VJ = json.load(open(f"{D}/video.json")); T_ = dict(json.load(open(f"{D}/times.json")))
BASE = VJ["base"]; I = VJ["info"]; N = VJ.get("capitulo_n", "")
# Modo guía (nabd/evergreen/, 5-dic-2026): con "serie" en video.json usa su nombre, "etiqueta", "serie_txt" y "hashtag_serie"; sin empresa obligatoria.
GUIA = bool(VJ.get("serie"))
if GUIA: SERIE = VJ["serie"]
EP = VJ.get("etiqueta") or f"الحلقة {N}"; NOMBRE = VJ.get("nombre", ""); HS = VJ.get("hashtag_serie", "#التحليل_الأساسي_ببساطة")
EJ = f" {NOMBRE} مجرد مثال للشرح، واختيارها لا يعني رأيًا فيها." if NOMBRE else ""
mmss = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
cap = "\n".join(f"{mmss(T_[e['id']]) if i else '0:00'} {e['capitulo']}" for i, e in enumerate(VJ["escenas"]) if e.get("capitulo") and e["id"] in T_)
fin = next(e for e in VJ["escenas"] if e["tipo"] == "fin")
tg_linea = f"📢 انضموا مجانًا إلى قناتنا على تيليغرام: {TELEGRAM}"
dur = round(T_.get("_total", 0) / 60)
AVISO = f"""إخلاء مسؤولية مهم
• محتوى تعليمي وإعلامي فقط ضمن سلسلة «{SERIE}». لا يُعد توصية استثمارية ولا دعوة لشراء أو بيع أي ورقة مالية ولا استشارة مالية شخصية، ولا يراعي وضعك أو أهدافك.{EJ} استشر جهة مرخصة من هيئة السوق المالية في بلدك قبل أي قرار استثماري.
• الأرقام من {"المصادر الرسمية المذكورة، وهي صحيحة في تاريخ نشر الفيديو وقد تتغير" if GUIA else "القوائم المالية الرسمية للشركة ومن TradingView ومن المصادر المذكورة"}. الحسابات الخاصة موضحة بعبارة «محسوب». لا نصدر أسعارًا مستهدفة ولا نحكم على أن سهمًا ما رخيص أو مرتفع الثمن، والنسب المالية ليست حكمًا شرعيًا.
• لا تملك القناة ولا معدّوها مراكز في الأسهم المذكورة، ولا يتلقون أي مقابل من الشركات.
• الاستثمار في الأسهم ينطوي على مخاطر قد تصل إلى خسارة رأس المال، والأداء السابق لا يضمن النتائج المستقبلية. قد تحتوي البيانات على أخطاء، فتحقق منها في مصادرها الأصلية.
• الإنتاج: النص والرسوم والصوت (صوت اصطناعي) من إعداد أدوات الذكاء الاصطناعي، ومراجعة مع المصادر المذكورة."""
serie_txt = VJ.get("serie_txt") or f"سلسلة «{SERIE}»: حلقة كل سبت، نشرح فيها مفهومًا واحدًا من التحليل الأساسي على الأرقام الحقيقية لشركة أمريكية كبرى."
desc = (f"{I['resumen']}\n\n{tg_linea}\n\n{HERRAMIENTAS_LINEA}\n\n" + (fotos.creditos_desc([VJ.get("foto") or VJ.get("ticker") or ""]) + "\n\n" if fotos.creditos_desc([VJ.get("foto") or VJ.get("ticker") or ""]) else "") + "\n".join("• " + c for c in fin["claves"]) + f"\n\nالفصول\n{cap}\n\nالمصادر: {I['fuentes']}.\n\n{serie_txt}"
        + (f" {'الفيديو القادم' if GUIA else 'الحلقة القادمة'}: {fin['siguiente']}." if fin.get("siguiente") else "") + f"\n\n{AVISO}\n\n{HS} #نبض_وول_ستريت {I['hashtags']}"
        f"\n\nاشترك في القناة: {CANAL}\n{tg_linea}")
desc = ajustar_desc(desc, tg_linea)
assert len(I["titulo"]) <= 100 and "<" not in desc and ">" not in desc and len(desc) < 5000, (len(I["titulo"]), len(desc))
tags = list(dict.fromkeys([t for t in [SERIE] + ([] if GUIA else ["التحليل الأساسي"]) + ["نبض وول ستريت", "Nabd Wall Street", "الأسهم الأمريكية"]
                           + ([] if GUIA else ["القوائم المالية"]) + [NOMBRE, VJ.get("ticker", ""), VJ["tema"]] + I.get("tags", []) if t]))
json.dump({"title": I["titulo"], "description": desc, "tags": tags, "privacy": "public", "language": "ar", "categoryId": "27"},
          open(f"{D}/meta-youtube-{BASE}-Nabd.json", "w"), ensure_ascii=False, indent=1)
sd = (f"{I['resumen']}\n{'الفيديو كاملًا' if GUIA else 'الحلقة كاملة'} ({dur} دقائق): {{video:{BASE}}}\nالمصادر: {I['fuentes']}. محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. "
      f"لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر. مُعدّ بأدوات الذكاء الاصطناعي.\n{HERRAMIENTAS_CORTA}\nاشترك في القناة: {CANAL}\n{I['hashtags_short']}")
assert len(I["titulo_short"]) <= 100 and len(sd) < 5000
json.dump({"title": I["titulo_short"], "description": sd, "tags": tags[:8] + ["Shorts"], "privacy": "public", "language": "ar", "categoryId": "27"},
          open(f"{D}/meta-short-{BASE}-Nabd.json", "w"), ensure_ascii=False, indent=1)
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
try:
    from buffer import largo_x
except Exception:
    largo_x = lambda s: len(re.sub(r"https?://\S+", "x" * 23, s))
x = f"{I['x']}\n\n▶️ {{youtube}}\n\n{HS} · محتوى تعليمي وليس نصيحة استثمارية."
# buffer.py añade el enlace al canal (PROPIOS); con él tiene que caber en 280
assert largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX") + f"\n{CANAL}") <= 280, largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX") + f"\n{CANAL}")
open(f"{D}/post-x-{BASE}-Nabd.txt", "w").write(x)
# LinkedIn: el Short como vídeo nativo; 3-4 datos clave + conclusión; enlace al canal al final.
L = I["linkedin"]; assert 3 <= len(L["datos"]) <= 4, "LinkedIn: 3 o 4 datos clave"
lk = (f"{SERIE} | {EP}: {VJ['tema']}\n\n" + "\n".join("• " + c for c in L["datos"]) + f"\n\nالخلاصة: {L['conclusion']}\n\n"
      "محتوى تعليمي وليس نصيحة استثمارية. " + ("الأرقام من المصادر الرسمية المذكورة.\n" if GUIA else "الأرقام من القوائم المالية الرسمية للشركة.\n") +
      f"فيديو من إعداد قناة نبض وول ستريت (Nabd Wall Street).\n{CANAL}")
assert len(lk) <= 2950 and "{youtube}" not in lk and lk.rstrip().endswith(CANAL)
open(f"{D}/post-linkedin-{BASE}-Nabd.txt", "w").write(lk)
tk = (f"{SERIE} · {EP}: {VJ['tema']}\n{I['x']}\n▶️ {'الفيديو كاملًا' if GUIA else 'الحلقة كاملة'} على يوتيوب: نبض وول ستريت\n"
      f"🤖 مُعدّ بأدوات الذكاء الاصطناعي (النص والصوت والرسوم). محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية.{(' ' + NOMBRE + ' مجرد مثال.') if NOMBRE else ''} الاستثمار ينطوي على مخاطر.\n{I['hashtags_short']}")
assert len(tk) <= 2000 and "{youtube}" not in tk
open(f"{D}/post-tiktok-{BASE}-Nabd.txt", "w").write(tk); open(f"{D}/post-instagram-{BASE}-Nabd.txt", "w").write(tk)
tg = (f"📚 {SERIE} | {EP}: {VJ['tema']}" + (f" ({NOMBRE})" if NOMBRE else "") + f"\n\n{I['resumen']}\n\n" + "\n".join("• " + c for c in fin["claves"]) +
      f"\n\n▶️ {'الفيديو كاملًا' if GUIA else 'الحلقة كاملة'}: {{youtube}}\nقناتنا على يوتيوب: {CANAL}\n\nمحتوى تعليمي وليس نصيحة استثمارية. لا نملك مراكز في الأسهم المذكورة.")
assert len(tg) <= 1000, len(tg)
open(f"{D}/post-telegram-{BASE}-Nabd.txt", "w").write(tg)

# Miniatura 1280x720: banda dorada con la serie, pregunta grande y hasta tres cifras clave
th = VJ["miniatura"]; f = fig(1280, 720)
TT = lambda x, y, s, c, fs, w="bold", ha="right", **k: f.text(x, y, ar(s), color=c, fontsize=fs, weight=w, ha=ha, **k)
f.patches.append(plt.Rectangle((0, 0.82), 1.0, 0.18, transform=f.transFigure, color=GOLD, figure=f))
TT(0.955, 0.91, th["etiqueta"], BG, 30, va="center")
TT(0.955, 0.66, th["titulo"], FG, 64 if len(th["titulo"]) <= 16 else 50, va="center")
TT(0.955, 0.52, th["sub"], MUTED, 28, va="center")
C = th.get("cifras", [])[:3]
for i, (big, lab, c) in enumerate(C):
    xx = 0.955 - i * 0.31
    f.text(xx, 0.24, big, color=col(c), fontsize=66, weight="bold", ha="right")
    TT(xx, 0.16, lab, FG, 24)
TT(0.955, 0.05, th["pie"], BLUE, 22)
p = f"{D}/miniatura-{BASE}-Nabd.png"; f.savefig(p, dpi=100, facecolor=BG); plt.close(f)
im = Image.open(p).convert("RGBA"); lg = Image.open(LOGO).convert("RGBA").resize((170, 170), Image.LANCZOS); im.alpha_composite(lg, (25, 150)); im.convert("RGB").save(p)
print("ok", BASE, "desc", len(desc), "tg", len(tg), "x", largo_x(x.replace("{youtube}", "https://youtu.be/XXXXXXXXXXX")))
