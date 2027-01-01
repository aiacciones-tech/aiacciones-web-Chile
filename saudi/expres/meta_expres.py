# Metadatos de YouTube y miniatura de un vídeo exprés de Saudi Arabia AI Stocks (saudi/expres/). Archivos terminados en -saudi.
# La descripción lleva capítulos, fuentes, aviso, el enlace de afiliado (AFILIADO, regla de Daniel 11-dic-2026) y el enlace al canal.
# Uso: python3 meta_expres.py <carpeta del vídeo>   (lee video.json y times.json de make_expres.py)
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "educativo"))
from comun_leccion import *

D = os.path.abspath(sys.argv[1]); VJ = json.load(open(f"{D}/video.json")); T_ = dict(json.load(open(f"{D}/times.json")))
BASE = VJ["base"]; I = VJ["info"]; SERIE = VJ.get("serie", "تحليل عاجل"); ICO = VJ.get("icono", "⚡")
mmss = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
fin = next(e for e in VJ["escenas"] if e["tipo"] == "fin")
cap = "\n".join(f"{mmss(T_[e['id']]) if i else '0:00'} {e['capitulo']}" for i, e in enumerate(VJ["escenas"]) if e.get("capitulo") and e["id"] in T_)
AVISO = f"""إخلاء مسؤولية مهم
• هذا المحتوى تعليمي وإعلامي فقط، ولا يُعد توصية استثمارية ولا دعوة لشراء أو بيع أي ورقة مالية ولا استشارة مالية شخصية. استشر جهة مرخصة من هيئة السوق المالية قبل أي قرار استثماري.
• الأرقام صحيحة حسب المصادر وقت إعداد الفيديو ({I['fecha']})، وقد تتغير.
• المصادر: {I['fuentes']}.
• الاستثمار في الأسهم ينطوي على مخاطر قد تصل إلى خسارة رأس المال، والأداء السابق لا يضمن النتائج المستقبلية.
• النص والرسوم والصوت (صوت اصطناعي) من إعداد أدوات الذكاء الاصطناعي."""
desc = (f"{I['resumen']}\n\n" + "\n".join("• " + c for c in fin["claves"]) + f"\n\n💬 سؤالنا لك: {fin['pregunta']}\n\nالفصول\n{cap}\n\n{AVISO}\n\n"
        f"{I['hashtags']}\n\n{AFILIADO}\n\nاشترك في القناة: {CANAL}")
assert len(I["titulo"]) <= 100 and "<" not in desc and ">" not in desc and len(desc) < 5000, (len(I["titulo"]), len(desc))
assert HERRAMIENTAS in desc, "falta el enlace de afiliado (regla de Daniel 11-dic-2026)"
tags = list(dict.fromkeys(I.get("tags", []) + ["Saudi Arabia AI Stocks", "أسهم السعودية", "تداول", "تاسي"]))
while len(",".join(tags)) > 480: tags.pop()
json.dump({"title": I["titulo"], "description": desc, "tags": tags, "privacy": "public", "language": "ar", "categoryId": "27"},
          open(f"{D}/meta-youtube-{BASE}-saudi.json", "w"), ensure_ascii=False, indent=1)
open(f"{D}/description-{BASE}-saudi.txt", "w").write(f"{I['titulo']}\n\n{desc}\n")

# Short (YouTube, TikTok, Instagram Reel, LinkedIn nativo) y posts de X, Threads, Facebook, Telegram: mismas reglas que saudi/evergreen/meta_guia.py
slug = f"express-{BASE}"; canal_linea = f"قناتنا على يوتيوب: {CANAL}"
sd = (f"{I['tiktok']}\nالتحليل الكامل: {{video:{slug}}}\n"
      f"محتوى تعليمي وليس توصية استثمارية. صُنع بأدوات الذكاء الاصطناعي.\n{AFILIADO}\nاشترك في القناة: {CANAL}\n{I['hashtags_short']}")
assert len(I["titulo_short"]) <= 100 and len(sd) < 5000 and HERRAMIENTAS in sd
json.dump({"title": I["titulo_short"], "description": sd, "tags": tags[:8] + ["Shorts"], "privacy": "public", "language": "ar", "categoryId": "27"},
          open(f"{D}/meta-short-{BASE}-saudi.json", "w"), ensure_ascii=False, indent=1)
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
try:
    from buffer import largo_x
except Exception:
    import re; largo_x = lambda s: len(re.sub(r"https?://\S+", "x" * 23, s))
URL = "https://youtu.be/XXXXXXXXXXX"
x = f"{I['x']}\n\n▶️ {{youtube}}\n{canal_linea}\n\nمحتوى تعليمي وليس توصية استثمارية."
assert largo_x(x.replace("{youtube}", URL)) <= 280, largo_x(x.replace("{youtube}", URL))
open(f"{D}/post-x-{BASE}-saudi.txt", "w").write(x); open(f"{D}/post-threads-{BASE}-saudi.txt", "w").write(x)
fb = (f"{ICO} {SERIE}: {VJ['tema']}\n\n{I['resumen']}\n\n" + "\n".join("• " + c for c in fin["claves"]) +
      f"\n\n💬 {fin['pregunta']}\n\n▶️ الفيديو الكامل ({VJ.get('duracion_txt', '4 دقائق')}): {{youtube}}\n{canal_linea}\n\n"
      f"محتوى تعليمي وإعلامي فقط ولا يُعد توصية استثمارية. الاستثمار ينطوي على مخاطر.\n\n{I['hashtags']}")
assert len(fb.replace("{youtube}", URL)) <= 2950
open(f"{D}/post-facebook-{BASE}-saudi.txt", "w").write(fb)
L = I["linkedin"]; assert 3 <= len(L["datos"]) <= 4
lk = (f"{SERIE}: {VJ['tema']}\n\n" + "\n".join("• " + c for c in L["datos"]) + f"\n\nالخلاصة: {L['conclusion']}\n\n"
      "محتوى تعليمي وليس توصية استثمارية.\n"
      f"فيديو من إعداد قناة Saudi Arabia AI Stocks.\n{CANAL}")
assert len(lk) <= 2950 and lk.rstrip().endswith(CANAL)
open(f"{D}/post-linkedin-{BASE}-saudi.txt", "w").write(lk)
tk = f"{I['tiktok']}\n{canal_linea}\nمحتوى تعليمي وليس توصية استثمارية. صُنع بأدوات الذكاء الاصطناعي.\n{I['hashtags_short']}"
assert len(tk) <= 2200
open(f"{D}/post-tiktok-{BASE}-saudi.txt", "w").write(tk); open(f"{D}/post-instagram-{BASE}-saudi.txt", "w").write(tk)
tg = (f"{ICO} {SERIE}: {VJ['tema']}\n\n" + "\n".join("• " + c for c in fin["claves"]) +
      f"\n\n💬 {fin['pregunta']}\n\n▶️ الفيديو الكامل: {{youtube}}\n{canal_linea}\n\nمحتوى تعليمي وليس توصية استثمارية.")
assert len(tg) <= 1000, len(tg)
open(f"{D}/post-telegram-{BASE}-saudi.txt", "w").write(tg)

# Miniatura 1280x720: franja dorada «تحليل عاجل», titular grande en rojo, subtítulo y logo
th = VJ["miniatura"]
f = fig(1280, 720)
f.patches.append(plt.Rectangle((0, 0.82), 1.0, 0.18, transform=f.transFigure, color=GOLD, figure=f))
f.text(0.96, 0.91, ar(th["etiqueta"]), color=BG, fontsize=36, weight="bold", va="center", ha="right")
f.text(0.96, 0.64, ar(th["titulo"]), color=COLS.get(th.get("color", "neg"), NEG), fontsize=78, weight="bold", va="center", ha="right")
f.text(0.96, 0.43, ar(th["sub"]), color=FG, fontsize=44, weight="bold", va="center", ha="right")
f.text(0.96, 0.25, ar(th["sub2"]), color=GOLD, fontsize=38, weight="bold", va="center", ha="right")
p = f"{D}/thumbnail-{BASE}-saudi.png"; f.savefig(p, dpi=100, facecolor=BG); plt.close(f)
im = Image.open(p).convert("RGBA"); lg = Image.open(LOGO).convert("RGBA").resize((200, 200), Image.LANCZOS); im.alpha_composite(lg, (40, 380)); im.convert("RGB").save(p)
print("ok", BASE, "desc", len(desc), "titulo", len(I["titulo"]))
