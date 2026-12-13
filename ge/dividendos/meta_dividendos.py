"""Metadatos y posts del Short semanal «Dividenden der Woche» (Wall Street auf Deutsch), a partir de dividendos.json.
uso: python3 meta_dividendos.py <carpeta de la semana>
Escribe meta-youtube-dividenden-<fecha>-GE.json y post-{tiktok,instagram,threads,telegram}-dividenden-<fecha>-GE.txt.
Todos llevan «Keine Anlageberatung. Nur zu Informationszwecken.», el aviso de IA (Reglamento de IA de la UE, art. 50) y, en YouTube,
el enlace de herramientas (afiliado, Daniel 11-dic-2026) y el crédito de las fotos de Wikimedia Commons (Daniel 13-dic-2026)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "diario")); sys.path.insert(0, os.path.join(HERE, "..", "fotos"))
from comun import CANAL, HERRAMIENTAS   # enlace de afiliado: mismo texto en todo el canal (ge/landing/README.md)
import fotos

AVISO = "Keine Anlageberatung. Nur zu Informationszwecken."
KI = "Text, Stimme und Grafiken mit KI erstellt."


def main():
    d = os.path.abspath(sys.argv[1]); S = json.load(open(os.path.join(d, "dividendos.json"))); F = S["fecha"]
    E = S["escenas"]; pg = [e for e in E if e["tipo"] == "pago"]; li = [e for e in E if e["tipo"] == "lista"]
    def lp(e):
        b = e["betrag"] + (f" ({e['eur']})" if e.get("eur") else "")
        s = f"{e['dia_corto']} {e['nombre']} ({e['ticker']}): {b} – {e['art'].split(' · ')[-1]}; {e['stichtag']}"
        return s + (f". {e['nota']}" if e.get("nota") else "")
    def ll(r): return f"{r['nombre']} ({r['ticker']}): {r['betrag']}" + (f" {r['extra']}" if r.get("extra") else "") + f" – {r['detalle']}"
    cifra = next((e for e in pg if e.get("fijo", True)), pg[0])
    # títulos «<Empresa> Aktie <cifra>» (Daniel, 5-dic-2026: la búsqueda del canal es «<empresa> aktie»)
    titulo = f"{cifra['nombre']} Aktie: Dividende {cifra['betrag']} – Dividenden der Woche ({S['rango'].replace(' 2026', '')})"
    if len(titulo) > 90: titulo = f"Dividenden der Woche: {', '.join(e['nombre'] for e in pg)}"[:90]
    titulo += " #Shorts"
    bloques = "Zahltage diese Woche:\n" + "\n".join("• " + lp(e) for e in pg)
    for e in li: bloques += f"\n\n{e['titulo']}:\n" + "\n".join("• " + ll(r) for r in e["filas"])
    ticks = [e.get("foto") for e in E if e.get("foto")] + [r.get("foto") for e in li for r in e["filas"] if r.get("foto")]
    cred = fotos.creditos_desc([t for t in ticks if t])
    nombres = list(dict.fromkeys([e["nombre"] for e in pg] + [r["nombre"] for e in li for r in e["filas"]]))
    tags = ["Dividende", "Dividenden", "Dividendenaktien", "US-Aktien", "ETF", "Wall Street", "Börse", "Shorts"] + nombres
    hashtags = "#Dividende #Dividenden #Aktien #ETF #Börse " + " ".join("#" + n.replace(" ", "").replace("&", "") for n in nombres[:6])
    intro = f"Dividenden der Woche ({S['rango']}) – unsere 22 US-Aktien und die großen Index-ETFs (SPY, QQQ, DIA, IWM)."
    desc = (f"{intro}\n\n{bloques}\n\nBeträge brutto je Aktie bzw. ETF-Anteil, vor Quellensteuer. €-Werte umgerechnet ({S['kurs']}). "
            f"Ex-Tag: Wer die Aktie vor dem Ex-Tag besitzt, erhält die Dividende. Termine können sich ändern.\n{S['fuente'].replace(chr(10), ' ')}\n"
            + (f"{cred}\n" if cred else "") +
            f"{AVISO} Keine Kauf- oder Verkaufsempfehlung. {KI}\n{HERRAMIENTAS}\nKanal abonnieren: {CANAL}\n#Shorts {hashtags}")
    json.dump({"title": titulo, "description": desc[:5000], "tags": tags, "privacy": "public", "language": "de", "categoryId": "27"},
              open(os.path.join(d, f"meta-youtube-dividenden-{F}-GE.json"), "w"), ensure_ascii=False, indent=1)
    social = f"💵 {intro}\n\n{bloques}\n\n{CIERRE}\n🤖 {KI}\n{AVISO}\n{hashtags}"
    for red in ("tiktok", "instagram"):
        open(os.path.join(d, f"post-{red}-dividenden-{F}-GE.txt"), "w").write(social[:2200])
    cortas = "\n".join(f"• {e['dia_corto']} {e['nombre']}: {e['betrag']}" for e in pg)
    extra = "\n".join(f"{e['titulo']}: " + ", ".join(f"{r['nombre']} {r['betrag']}" for r in e["filas"]) for e in li)
    thr = f"💵 Dividenden der Woche ({S['rango']})\n{cortas}\n{extra}\n\n{AVISO} Mit KI erstellt."
    if len(thr) > 500: thr = f"💵 Dividenden der Woche ({S['rango']})\n{cortas}\n\n{AVISO} Mit KI erstellt."
    open(os.path.join(d, f"post-threads-dividenden-{F}-GE.txt"), "w").write(thr)
    tg = (f"💵 Wall Street auf Deutsch | Dividenden der Woche\n\n{intro}\n\n{bloques}\n\n▶️ Das Video: {{youtube}}\n"
          f"Unser YouTube-Kanal: {CANAL}\n\n{AVISO} Mit KI erstellt.")
    open(os.path.join(d, f"post-telegram-dividenden-{F}-GE.txt"), "w").write(tg)
    print(titulo, f"({len(titulo)})"); print("threads", len(thr), "telegram", len(tg), "tiktok", len(social), "desc", len(desc))


CIERRE = "Folge dem Kanal für die Dividenden jeder Woche."
if __name__ == "__main__":
    main()
