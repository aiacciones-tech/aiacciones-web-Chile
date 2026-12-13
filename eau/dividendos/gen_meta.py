# Metadatos del Short (YouTube) y posts (X, LinkedIn, TikTok, Instagram, Telegram, Threads) de «توزيعات الأسبوع».
# Uso: python3 gen_meta.py <carpeta de la semana>   (lee short.json e info.json). Todo lo entregado termina en -UAE (Daniel, 5-nov-2026).
# Reglas del canal: enlace al canal en cada post (29-oct-2026); LinkedIn con el Short como video nativo, 3-4 datos + conclusión,
# «فيديو من إعداد قناة AI Stocks UAE» y al final el enlace al canal (8-nov-2026); cifra clave al inicio del título (6-dic-2026);
# landing de afiliado con su aviso en la descripción (11-dic-2026); créditos de las fotos de Wikimedia (13-dic-2026). Sin Facebook.
import json, sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "fotos")); sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import fotos
try:
    from buffer import largo_x
except Exception:
    largo_x = lambda s: len(re.sub(r"https?://\S+", "x" * 23, s))
D = sys.argv[1]; I = json.load(open(f"{D}/info.json")); S = json.load(open(f"{D}/short.json")); F = I["fecha"]; E = S["escenas"]
CANAL = "https://www.youtube.com/@AIStocksUAE"
LANDING = "https://aiacciones.es/uae/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas"
AVISO = "محتوى إعلامي، وليس توصية استثمارية."
YT = "https://youtu.be/XXXXXXXXXXX"
w = lambda n, s: open(f"{D}/{n}-{F}-UAE.txt", "w").write(s.strip() + "\n")

pagos = [e for e in E if e["tipo"] == "pago"]; listas = [e for e in E if e["tipo"] == "lista"]
lin_pago = lambda e: f"{e['nombre']} ({e['ticker'].split(' ')[0]}): {e['monto']} · {e['clase']} · " + " · ".join(f"{a} {b}" for a, b in e["fechas"])
lin_fila = lambda r: f"{r['nombre']}: {r['monto']} · {r['detalle']} · {r['fecha']}"
bloque_listas = "\n\n".join(x["titular"] + ":\n" + "\n".join("• " + lin_fila(r) for r in x["filas"]) for x in listas)
cortas = [f"• {e['dia'].split(' · ')[0]}: {e['nombre']} {e['monto']}" for e in pagos]
tks = [e.get("foto") for e in E if e.get("foto")] + [r.get("foto") for x in listas for r in x["filas"] if r.get("foto")]
cred = fotos.creditos_desc(tks)
cred = ("الصور من ويكيميديا كومنز (رخصة حرة):\n" + cred) if cred else ""

desc = (f"توزيعات الأسبوع ({I['semana_txt']}): ما تدفعه أسهم سوق أبوظبي وسوق دبي من الاثنين إلى الجمعة، أولًا شركات مؤشري فوتسي سوق أبوظبي العام وسوق دبي العام.\n\n"
        + "\n".join("• " + lin_pago(e) for e in pagos) + (f"\n\n{bloque_listas}" if listas else "")
        + f"\n\nكل مبلغ وتاريخ موثّق من مصدرين على الأقل (البورصة، إفصاح الشركة، الصحافة المالية) حتى {I['elaborado']}؛ وما لم يُوثَّق تُرك. "
        f"آخر يوم شراء للاستحقاق هو آخر يوم تداول يحق فيه لمن يشتري السهم الحصول على التوزيع.\nالمصادر: {I['fuentes']}.\n\n"
        + (cred + "\n\n" if cred else "")
        + f"اشترك ليصلك كل أحد ما ستدفعه الأسهم الإماراتية من توزيعات خلال الأسبوع: {CANAL}\n\n"
        f"أدوات التحليل التي نستخدمها (رابط تسويق بالعمولة، قد نحصل على عمولة دون أي تكلفة إضافية عليك): {LANDING}\n\n"
        f"{AVISO} لا نملك مراكز في الأسهم المذكورة. الاستثمار ينطوي على مخاطر. النص والرسوم والصوت (صوت اصطناعي) من إعداد أدوات الذكاء الاصطناعي ومراجعة مع المصادر.\n"
        f"#Shorts {I['hashtags']}")
t = I["titulo_short"]
assert any(c.isdigit() for c in t.split("|")[0]) and not t.startswith(("توزيعات الأسبوع", "20")), "título sin cifra clave al inicio (Daniel, 6-dic-2026)"
assert len(t) <= 100 and "<" not in desc and ">" not in desc and len(desc.encode()) < 5000, (len(t), len(desc.encode()))
json.dump({"title": t, "description": desc, "tags": I["tags"] + ["Shorts"], "privacy": "public"},
          open(f"{D}/meta-short-{F}-UAE.json", "w"), ensure_ascii=False, indent=1)

x = f"💰 توزيعات الأسبوع في أسهم الإمارات ({I['semana_txt']})\n" + "\n".join(cortas) + f"\n\n▶️ {{youtube}}\n{CANAL}\n{AVISO}"
if largo_x(x.replace("{youtube}", YT)) > 280:
    x = f"💰 توزيعات الأسبوع ({I['semana_txt']}): {I['gancho']}\n\n▶️ {{youtube}}\n{CANAL}\n{AVISO}"
assert largo_x(x.replace("{youtube}", YT)) <= 280, largo_x(x)
w("post-x", x)
L = I["linkedin"]; assert 3 <= len(L["datos"]) <= 4
lk = (f"توزيعات الأسبوع في أسهم الإمارات | {I['semana_txt']}\n\n" + "\n".join("• " + d for d in L["datos"]) + f"\n\nالخلاصة: {L['conclusion']}\n\n"
      f"{AVISO} لا نملك مراكز في الأسهم المذكورة.\nفيديو من إعداد قناة AI Stocks UAE.\n{CANAL}")
assert len(lk) <= 2950 and lk.rstrip().endswith(CANAL)
w("post-linkedin", lk)
tk = (f"💰 توزيعات الأسبوع ({I['semana_txt']}): {I['gancho']}\n" + "\n".join(cortas) + f"\n\nقناتنا على يوتيوب: {CANAL}\n{AVISO}\n{I['hashtags']}")
assert len(tk) <= 2200
w("post-tiktok", tk); w("post-instagram", tk)
tg = (f"💰 توزيعات الأسبوع | {I['semana_txt']}\n\n" + "\n".join("• " + lin_pago(e) for e in pagos) + (f"\n\n{bloque_listas}" if listas else "")
      + f"\n\n▶️ الفيديو: {{youtube}}\nقناتنا على يوتيوب: {CANAL}\n\n{AVISO}")
w("post-telegram", tg)
th = f"💰 توزيعات الأسبوع في أسهم الإمارات ({I['semana_txt']})\n" + "\n".join(cortas) + f"\n\n▶️ {{youtube}}\n{CANAL}\n{AVISO}"
if len(th.replace("{youtube}", YT)) > 500: th = x
assert len(th.replace("{youtube}", YT)) <= 500, len(th)
w("post-threads", th)
print("ok desc", len(desc.encode()), "x", largo_x(x.replace("{youtube}", YT)), "li", len(lk), "threads", len(th))
