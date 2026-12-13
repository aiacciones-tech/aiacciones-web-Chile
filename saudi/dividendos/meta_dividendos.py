# Metadatos del Short de YouTube, posts (X, Threads, Facebook, LinkedIn, TikTok, Instagram, Telegram) y portada del
# «توزيعات الأسبوع» de Saudi Arabia AI Stocks (Daniel, 13-dic-2026). Todo en árabe; archivos terminados en -saudi (regla de Daniel, 3-nov-2026).
# Cada post enlaza el canal; la descripción lleva el enlace de afiliado (11-dic-2026) y el crédito de las fotos de Wikimedia Commons (13-dic-2026).
# Uso: python3 meta_dividendos.py <carpeta de la semana>
import json, os, re, sys, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "educativo"), os.path.join(HERE, "..", "diario"), os.path.join(HERE, "..", "fotos")]
from comun_leccion import *
import campana, fotos

D = os.path.abspath(sys.argv[1]); SJ = json.load(open(f"{D}/short.json")); BASE = SJ["base"]; I = SJ["info"]
CTA = campana.activa(dt.date.fromisoformat(SJ["publicar"]))
cta_post = f"{campana.POST}\n" if CTA else ""; cta_x = f"{campana.POST_X}\n" if CTA else ""
TITULO = "توزيعات الأسبوع"
nabd = ""
PAG = [e for e in SJ["escenas"] if e["tipo"] == "pago"]
FOTOS = [e.get("foto") for e in SJ["escenas"] if e.get("foto") and fotos.hay(e["foto"])]
fotos_linea = ("الصور (Wikimedia Commons، رخص حرة):\n" + "\n".join(fotos.creditos(FOTOS)) + "\n") if FOTOS else ""
canal_linea = f"قناتنا على يوتيوب: {CANAL}"
AVISO_C = "محتوى إعلامي وليس توصية استثمارية."
AVISO = ("محتوى إعلامي وليس توصية استثمارية. المبالغ والتواريخ من إعلانات الشركات على تداول، وتأكدنا من كل رقم في مصدرين (أرقام ومباشر). "
         "الأحقية للمساهمين المالكين للأسهم بنهاية تداول يوم الأحقية والمقيدين في سجل المساهمين لدى إيداع. لا نملك مراكز في الأسهم المذكورة. صُنع بأدوات الذكاء الاصطناعي.")
lineas = "\n".join("• " + l for l in I["lineas"])
fuentes = "أرقام (مفكرة الشركات) ومباشر (أخبار الشركات)"
desc = (f"{I['resumen']}\n\n{lineas}\n\n{cta_post}{nabd}{AVISO}\nالمصادر: {fuentes}. البيانات حتى {SJ['datos_al']}.\n"
        f"{fotos_linea}{AFILIADO}\n\nاشترك في القناة: {CANAL}\n{I['hashtags']}")
assert len(I["titulo"]) <= 100 and "<" not in desc and ">" not in desc and len(desc) < 5000, (len(I["titulo"]), len(desc))
assert HERRAMIENTAS in desc, "falta el enlace de afiliado (regla de Daniel 11-dic-2026)"
tags = [TITULO, "Saudi Arabia AI Stocks", "توزيعات الأرباح", "توزيعات نقدية", "تداول", "تاسي", "أسهم السعودية", "Shorts"] + \
       [f"سهم {e['nombre']}" for e in PAG] + [e["latino"] for e in PAG]
json.dump({"title": I["titulo"], "description": desc, "tags": list(dict.fromkeys(tags)), "privacy": "public", "language": "ar", "categoryId": "27"},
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
# El enlace del canal: buffer.py lo añade solo en X si falta y cabe; aquí lo ponemos si cabe y, en Threads, siempre (500 caracteres)
xc = x.replace(AVISO_C, f"{canal_linea}\n{AVISO_C}")
if largo_x(xc.replace("{youtube}", URL)) <= 280: x = xc
th = xc if len(xc.replace("{youtube}", URL)) <= 500 else x
open(f"{D}/post-x-{BASE}-saudi.txt", "w").write(x); open(f"{D}/post-threads-{BASE}-saudi.txt", "w").write(th)
fb = (f"💰 {TITULO} | {SJ['semana']}\n\n{I['resumen']}\n\n{lineas}\n\n▶️ الفيديو: {{youtube}}\n{cta_post}{canal_linea}\n{nabd}\n{AVISO}\n\n{I['hashtags']}")
assert len(fb.replace("{youtube}", URL)) <= 2950
open(f"{D}/post-facebook-{BASE}-saudi.txt", "w").write(fb)
L = I["linkedin"]; assert 3 <= len(L["datos"]) <= 4
lk = (f"{L['titulo']}\n\n" + "\n".join("• " + c for c in L["datos"]) + f"\n\nالخلاصة: {L['conclusion']}\n\n"
      "محتوى إعلامي وليس توصية استثمارية. المبالغ والتواريخ من إعلانات الشركات على تداول، مؤكدة في مصدرين.\n"
      f"فيديو من إعداد قناة Saudi Arabia AI Stocks.\n{CANAL}")
assert len(lk) <= 2950 and lk.rstrip().endswith(CANAL)
open(f"{D}/post-linkedin-{BASE}-saudi.txt", "w").write(lk)
tk = f"💰 {TITULO} | {SJ['semana']}\n{lineas}\n{cta_post}{canal_linea}\n{nabd}{AVISO_C}\n{I['hashtags']}"
assert len(tk) <= 2200
open(f"{D}/post-tiktok-{BASE}-saudi.txt", "w").write(tk); open(f"{D}/post-instagram-{BASE}-saudi.txt", "w").write(tk)
tg = f"💰 {TITULO} | {SJ['semana']}\n\n{lineas}\n\n▶️ الفيديو: {{youtube}}\n{cta_post}{canal_linea}\n{nabd}\n{AVISO_C}"
assert len(tg) <= 1000, len(tg)
open(f"{D}/post-telegram-{BASE}-saudi.txt", "w").write(tg)

# Portada 1080x1920 (miniatura del Short en YouTube y foto del post de Telegram): la semana entera de un vistazo
f = fig(1080, 1920); XR = 0.92
f.patches.append(plt.Rectangle((0, 0.86), 1.0, 0.10, transform=f.transFigure, color=GOLD, figure=f))
f.text(XR, 0.91, ar(TITULO), color=BG, fontsize=62, weight="bold", va="center", ha="right")
f.text(XR, 0.82, ar(SJ["semana"]), color=FG, fontsize=40, weight="bold", va="center", ha="right")
y = 0.74; dia = None
for e in PAG:
    d_ = e["pago"].split()[0]
    if d_ != dia:
        dia = d_; f.text(XR, y, ar(f"الصرف: {e['pago']}"), color=GOLD, fontsize=36, weight="bold", ha="right", va="center"); y -= 0.045
    f.text(XR, y, ar(e["nombre"]), color=FG, fontsize=46, weight="bold", ha="right", va="center")
    f.text(0.08, y, ar(f"{e['importe']} ريال"), color=TEAL, fontsize=42, weight="bold", ha="left", va="center"); y -= 0.055
    y -= 0.008
f.text(0.5, 0.06, "Saudi Arabia AI Stocks", color=FG, fontsize=40, weight="bold", ha="center")
p = f"{D}/thumbnail-{BASE}-saudi.png"; f.savefig(p, dpi=100, facecolor=BG); plt.close(f)
im = Image.open(p).convert("RGBA"); lg = Image.open(LOGO).convert("RGBA").resize((150, 150), Image.LANCZOS); im.alpha_composite(lg, (40, 1600)); im.convert("RGB").save(p)
print("ok", BASE, "desc", len(desc), "fb", len(fb), "tg", len(tg), "x", largo_x(x.replace("{youtube}", URL)), "titulo", len(I["titulo"]))
