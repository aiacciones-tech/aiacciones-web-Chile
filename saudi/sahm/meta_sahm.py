# Metadatos del Short de YouTube, posts (X, Threads, Facebook, LinkedIn, TikTok, Instagram, Telegram) y portada de un Short «سهم X»
# de Saudi Arabia AI Stocks. Todo en árabe; archivos terminados en -saudi (regla de Daniel, 3-nov-2026). Cada post enlaza el canal.
# Título y etiquetas empiezan por la búsqueda («سهم جرير», «تحليل سهم جرير»): es lo que trae público saudí (Analytics, 5-dic-2026).
# Uso: python3 meta_sahm.py <carpeta de la acción>   (después de make_sahm.py: usa el fotograma del gancho como portada)
import json, os, re, sys, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "educativo"), os.path.join(HERE, "..", "diario"), os.path.join(HERE, "..", "fotos")]
from comun_leccion import *
import campana, fotos

D = os.path.abspath(sys.argv[1]); SJ = json.load(open(f"{D}/short.json")); BASE = SJ["base"]; I = SJ["info"]
CTA = campana.activa(dt.date.fromisoformat(SJ["publicar"]))
cta_post = f"{campana.POST}\n" if CTA else ""; cta_x = f"{campana.POST_X}\n" if CTA else ""
canal_linea = f"قناتنا على يوتيوب: {CANAL}"
AVISO_C = "محتوى تعليمي وليس توصية استثمارية."
AVISO = ("محتوى تعليمي وإعلامي فقط ولا يُعد توصية استثمارية ولا دعوة لشراء أو بيع أي ورقة مالية. المستويات الفنية قراءة للرسم البياني "
         "وليست توقعا، والأداء السابق لا يضمن النتائج المستقبلية. لا نملك مراكز في الأسهم المذكورة. صُنع بأدوات الذكاء الاصطناعي.")
assert I["titulo"].startswith(SJ["busqueda"]) or I["titulo"].startswith("تحليل " + SJ["busqueda"]), "el título empieza por la búsqueda"
lineas = "\n".join("• " + l for l in I["lineas"])
fuente = next((e.get("fuente", "") for e in SJ["escenas"] if e["tipo"] == "cifras"), "")
_cf = fotos.creditos([SJ["simbolo"].split(":")[1]])  # crédito de la foto libre de la empresa (regla de Daniel 13-dic-2026)
fotos_linea = ("الصورة (Wikimedia Commons، رخصة حرة): " + _cf[0] + "\n\n") if _cf else ""
desc = (f"{I['resumen']}\n\n{lineas}\n\n{cta_post}{fuente}\nالأسعار حتى إغلاق {SJ['ultima_vela']} (TradingView).\n\n{AVISO}\n\n"
        f"{fotos_linea}{AFILIADO}\n\nاشترك في القناة: {CANAL}\n{I['hashtags']}")
assert len(I["titulo"]) <= 100 and "<" not in desc and ">" not in desc and len(desc) < 5000, (len(I["titulo"]), len(desc))
assert HERRAMIENTAS in desc, "falta el enlace de afiliado (regla de Daniel 11-dic-2026)"
tags = I.get("tags", []) + ["Saudi Arabia AI Stocks", "تداول", "أسهم السعودية", "Shorts"]
tags = list(dict.fromkeys(tags))
while len(",".join(tags)) > 480: tags.pop()
json.dump({"title": I["titulo"], "description": desc, "tags": tags, "privacy": "public", "language": "ar", "categoryId": "27"},
          open(f"{D}/meta-short-{BASE}-saudi.json", "w"), ensure_ascii=False, indent=1)
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
try:
    from buffer import largo_x
except Exception:
    largo_x = lambda s: len(re.sub(r"https?://\S+", "x" * 23, s))
URL = "https://youtu.be/XXXXXXXXXXX"
x = f"{I['x']}\n\n▶️ {{youtube}}\n{cta_x}{AVISO_C}"
if cta_x and largo_x(x.replace("{youtube}", URL)) > 280: x = x.replace(cta_x, "")
assert largo_x(x.replace("{youtube}", URL)) <= 280, largo_x(x.replace("{youtube}", URL))
xc = x.replace(AVISO_C, f"{canal_linea}\n{AVISO_C}")
if largo_x(xc.replace("{youtube}", URL)) <= 280: x = xc
th = xc if len(xc.replace("{youtube}", URL)) <= 500 else x
open(f"{D}/post-x-{BASE}-saudi.txt", "w").write(x); open(f"{D}/post-threads-{BASE}-saudi.txt", "w").write(th)
cab = f"📊 {SJ['busqueda']} ({SJ['simbolo'].split(':')[1]})"
fb = f"{cab}\n\n{I['resumen']}\n\n{lineas}\n\n▶️ الفيديو: {{youtube}}\n{cta_post}{canal_linea}\n\n{AVISO}\n\n{I['hashtags']}"
assert len(fb.replace("{youtube}", URL)) <= 2950
open(f"{D}/post-facebook-{BASE}-saudi.txt", "w").write(fb)
# LinkedIn (regla permanente de Daniel, 8-nov-2026): Short como vídeo nativo, 3-4 datos + conclusión, autoría y enlace del canal al final
L = I["linkedin"]; assert 3 <= len(L["datos"]) <= 4
lk = (f"{L['titulo']}\n\n" + "\n".join("• " + c for c in L["datos"]) + f"\n\nالخلاصة: {L['conclusion']}\n\n"
      f"{AVISO_C}\nفيديو من إعداد قناة Saudi Arabia AI Stocks.\n{CANAL}")
assert len(lk) <= 2950 and lk.rstrip().endswith(CANAL)
open(f"{D}/post-linkedin-{BASE}-saudi.txt", "w").write(lk)
tk = f"{cab}\n{lineas}\n{cta_post}{canal_linea}\n{AVISO_C}\n{I['hashtags']}"
assert len(tk) <= 2200
open(f"{D}/post-tiktok-{BASE}-saudi.txt", "w").write(tk); open(f"{D}/post-instagram-{BASE}-saudi.txt", "w").write(tk)
tg = f"{cab}\n\n{lineas}\n\n▶️ الفيديو: {{youtube}}\n{cta_post}{canal_linea}\n\n{AVISO_C}"
assert len(tg) <= 1000, len(tg)
open(f"{D}/post-telegram-{BASE}-saudi.txt", "w").write(tg)
# Portada 1080x1920 (miniatura del Short y foto del post de Telegram): el fotograma final de la escena del gancho, sin subtítulos
import make_sahm  # noqa: E402  (lee sys.argv[1], igual que aquí)
Image.fromarray(make_sahm.s_gancho(next(e for e in make_sahm.ESC if e["tipo"] == "gancho"), 1.0)).save(f"{D}/thumbnail-{BASE}-saudi.png")
print("ok", BASE, "desc", len(desc), "fb", len(fb), "tg", len(tg), "x", largo_x(x.replace("{youtube}", URL)), "titulo", len(I["titulo"]))
