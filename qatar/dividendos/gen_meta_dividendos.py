# Textos del Short semanal «توزيعات الأسبوع» de @QatarAIStocks, generados desde dividendos.json:
# meta-short (YouTube Shorts), post-x, post-threads, post-tiktok, post-instagram y post-telegram, todos con "-<semana>-qatar", y el guion.
# Uso: python3 gen_meta_dividendos.py <carpeta de la semana>
# Reglas de Daniel: todo enlaza al canal de YouTube; enlace de herramientas (afiliado) en la descripción; créditos de las fotos; aviso en árabe.
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "diario")); sys.path.insert(0, os.path.join(HERE, "..", "fotos"))
from herramientas_qatar import con_herramientas  # enlace de afiliado en la descripción (Daniel, 11-dic-2026)
import fotos
D = os.path.abspath(sys.argv[1]); S = json.load(open(os.path.join(D, "dividendos.json"), encoding="utf-8")); F = S["semana"]
CANAL = "https://www.youtube.com/@QatarAIStocks"
AVISO = "محتوى معلوماتي، وليس توصية استثمارية."
E = S["escenas"]; G = E[0]
P = [e for e in E if e["tipo"] == "pago"]; LS = [e for e in E if e["tipo"] == "lista"]


def lp(e):
    fe = "، ".join(f"{l} {v}" for l, v in e.get("fechas", []))
    return f"• {e['nombre']} ({e['ticker'].split(' ')[0]}): {e['monto']} ريال للسهم — {e.get('tipo_div', 'توزيع نقدي')}" + (f" — {fe}" if fe else "")


bloques = []
if P: bloques += ["💰 توزيعات هذا الأسبوع:"] + [lp(e) for e in P]
for l in LS: bloques += ["", f"{l['titulo']}:"] + [f"• {it['nombre']}: {it['monto']} — {it['det']}" for it in l["items"]]
lista = "\n".join(bloques).strip()
n_otras = len(P) - 1 if P else 0
gancho = f"هذا الأسبوع توزّع {G['estrella']} {G['cifra']} {G.get('cifra_sub', 'للسهم')}" + (f"، و{G['linea2'].replace('و', '', 1)}" if G.get("linea2") else "") + "."
tick = [e["ticker"].split(" ")[0] for e in P] + [it.get("foto") for l in LS for it in l["items"] if it.get("foto")]
hashtags = "#توزيعات_الأرباح #أسهم_قطر #بورصة_قطر " + " ".join(f"#{t}" for t in dict.fromkeys(tick) if t)[:80] + " #Shorts"

meta = {
    "title": f"توزيعات أسهم قطر هذا الأسبوع: {G['estrella']} {G['cifra']} ريال للسهم #Shorts",
    "description": "\n".join([
        f"توزيعات الأرباح في بورصة قطر ({G['semana']}): {gancho}", "", lista, "",
        "المبالغ إجمالية للسهم بالريال القطري. يستحق التوزيع المساهمون المسجلون في تاريخ الاستحقاق، وتدفعه شركة إيداع.",
        "تابع القناة لتوزيعات كل أسبوع: " + CANAL, "",
        S["fuente"].replace("\n", " "),
        AVISO + " محتوى تعليمي وإعلامي فقط. لا نملك مراكز في الأسهم المذكورة. مُعدّ بأدوات الذكاء الاصطناعي.", hashtags]),
    "tags": ["توزيعات الأرباح", "توزيعات أسهم قطر", "أسهم قطر", "بورصة قطر", "Qatar dividends", "Qatar AI Stocks"] + [e["nombre"] for e in P] + ["Shorts"],
    "privacy": "public", "language": "ar", "categoryId": "25",
}
meta["description"] = con_herramientas(meta["description"])
meta["description"] = fotos.con_creditos(meta["description"], fotos.tickers_de(E))
if len(meta["title"]) > 100: meta["title"] = f"توزيعات أسهم قطر: {G['estrella']} {G['cifra']} ريال #Shorts"
assert len(meta["title"]) <= 100, len(meta["title"])
assert "<" not in meta["description"] and ">" not in meta["description"] and len(meta["description"].encode()) < 5000

x = f"💰 توزيعات أسهم قطر ({G['semana']})\n{gancho}\n" + "\n".join(f"• {e['ticker'].split(' ')[0]} {e['monto']} ريال" for e in P) + \
    f"\n\n▶️ {{youtube}}\nقناتنا على يوتيوب: {CANAL}\n{AVISO}"
if len(x) > 280:
    x = f"💰 توزيعات أسهم قطر: {gancho}\n▶️ {{youtube}}\nقناتنا على يوتيوب: {CANAL}\n{AVISO}"
threads = f"💰 توزيعات أسهم قطر ({G['semana']})\n{gancho}\n\n💬 أي توزيع تنتظره؟\n\n▶️ {{youtube}}\nقناتنا على يوتيوب: {CANAL}\n\n{AVISO}"
assert len(threads) <= 500, len(threads)
social = "\n".join([f"💰 توزيعات أسهم قطر ({G['semana']})", gancho, lista, "▶️ توزيعات كل أسبوع على يوتيوب: Qatar AI Stocks",
                    f"قناتنا على يوتيوب: {CANAL}", "🤖 " + AVISO + " مُعدّ بأدوات الذكاء الاصطناعي.", hashtags])
telegram = "\n".join([f"💰 توزيعات أسهم قطر | {G['semana']}", "", gancho, "", lista, "", "▶️ الفيديو: {youtube}", f"قناتنا على يوتيوب: {CANAL}", "", AVISO])

out = {f"meta-short-{F}-qatar.json": json.dumps(meta, ensure_ascii=False, indent=1), f"post-x-{F}-qatar.txt": x, f"post-threads-{F}-qatar.txt": threads,
       f"post-tiktok-{F}-qatar.txt": social, f"post-instagram-{F}-qatar.txt": social, f"post-telegram-{F}-qatar.txt": telegram}
for k, v in out.items():
    assert "youtube.com/@QatarAIStocks" in v, k
    open(os.path.join(D, k), "w").write(v.strip() + "\n")
print("textos:", ", ".join(out), "| X", len(x), "| Threads", len(threads))

g = [f"# توزيعات الأسبوع · {G['semana']}", ""]
for i, e in enumerate(E):
    g.append(f"## {i + 1}. {e['tipo']}" + (f" · {e['nombre']} ({e['ticker']}) · {e['dia']} · {e['monto']} ريال" if e["tipo"] == "pago" else ""))
    if e["tipo"] == "lista": g += [f"- {it['nombre']}: {it['monto']} ({it['det']})" for it in e["items"]]
    if e.get("foto"): g.append(f"صورة: {fotos.credito(e['foto']) or 'لا توجد صورة حرة'}")
    g += [f"> {e['voz']}", ""]
g += ["المصادر: " + S["fuente"].replace("\n", " "), "", AVISO]
open(os.path.join(D, f"guion-{F}-qatar.md"), "w").write("\n".join(g) + "\n")
