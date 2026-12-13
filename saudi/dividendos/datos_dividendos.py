"""Candidatos del Short «توزيعات الأسبوع» de Saudi Arabia AI Stocks: lee la مفكرة de Argaam (curl, sin cuenta) y deja los eventos de
dividendos (أحقية = fecha límite / صرف = pago) con su detalle (mercado, importe por acción, periodo).
Argaam es solo la PRIMERA fuente: cada cifra y fecha se confirma en una segunda (ver CLAUDE.md) antes de entrar en short.json.
uso: python3 datos_dividendos.py <domingo AAAA-MM-DD> <salida.json>
Ventanas: semana anterior (domingo-7 .. jueves-7, pagos), esta semana (domingo .. jueves), próximas (viernes .. +45 días) y las
fechas de أحقية desde 60 días antes, para emparejar cada pago con su fecha límite."""
import datetime as dt, html, json, re, subprocess, sys, time, urllib.parse

URL = "https://www.argaam.com/ar/company/calendar/details/marketid/3/{}/home"
DET = "https://www.argaam.com/ar/calendar/calendardetail/{}"
MESES = {"يناير": 1, "فبراير": 2, "مارس": 3, "أبريل": 4, "ابريل": 4, "مايو": 5, "يونيو": 6, "يوليو": 7, "أغسطس": 8, "اغسطس": 8,
         "سبتمبر": 9, "أكتوبر": 10, "اكتوبر": 10, "نوفمبر": 11, "ديسمبر": 12}


def curl(u):
    for i in range(3):
        r = subprocess.run(["curl", "-s", "-m", "40", "-A", "Mozilla/5.0", u], capture_output=True, text=True).stdout
        if r: return r
        time.sleep(3)
    return ""


def limpio(t):
    t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()


def dia(desde):
    """Eventos de dividendos de la página de la مفكرة que empieza en `desde` (unos 10 días)."""
    h = curl(URL.format(desde.strftime("%d-%m-%Y"))); out = []
    for bloque in re.split(r'<div class="h2hold[^"]*">', h)[1:]:
        m = re.search(r"<h2>\s*(\d+) (\S+) (\d{4})\s*</h2>", bloque)
        if not m or m.group(2) not in MESES: continue
        f = dt.date(int(m.group(3)), MESES[m.group(2)], int(m.group(1)))
        for fila in bloque.split('<div class="row">')[1:]:
            m2 = re.search(r'colum events">(.*?)</div>.*?colum company">(.*?)</div>.*?Detail\(this\)" id="(\d+)"', fila, re.S)
            if not m2: continue
            ev, emp, i = limpio(m2.group(1)), limpio(m2.group(2)), m2.group(3)
            if "أرباح" in ev: out.append({"fecha": f.isoformat(), "evento": "صرف" if "صرف" in ev else "أحقية" if "أحقية" in ev else ev, "empresa": emp, "id": i})
    return out


def detalle(i):
    t = limpio(curl(DET.format(i)))
    mer = re.search(r"السوق (\S+)", t); txt = t.split("التفاصيل", 1)[-1].strip()
    imp = re.search(r"بواقع ([0-9.]+) ريال", txt); hal = re.search(r"بواقع ([0-9]+) (?:هللة|هلة)", txt)
    v = float(imp.group(1)) if imp else round(int(hal.group(1)) / 100, 4) if hal else None
    return {"mercado": mer.group(1) if mer else "", "detalle": txt[:400], "importe": v}


TICKERS = {}
def ticker(nombre):
    """Símbolo de Tadawul desde la lista de empresas que trae cada página de Argaam."""
    if not TICKERS:
        for n, t in re.findall(r'relf-Stocksymbol="(\d+)"[^>]*?relf-companyName="([^"]+)"', curl(URL.format(dt.date.today().strftime("%d-%m-%Y")))):
            TICKERS.setdefault(html.unescape(t).strip(), n)
    return TICKERS.get(nombre.strip())


def rango(a, b):
    ev, d, vistos = [], a, set()
    while d <= b:
        for e in dia(d):
            if e["id"] not in vistos and a.isoformat() <= e["fecha"] <= b.isoformat(): vistos.add(e["id"]); ev.append(e)
        d += dt.timedelta(days=9); time.sleep(1)
    return ev


MUB = "https://www.mubasher.info"
PAL = {"ريال واحد": 1.0, "ريالا واحدا": 1.0, "ريالين": 2.0, "نصف ريال": 0.5, "ربع ريال": 0.25}


def fechas(txt):
    return [dt.date(int(a), MESES[m], int(d)).isoformat() for d, m, a in re.findall(r"(\d{1,2}) (\S+) (\d{4})", txt) if m in MESES]


def mubasher(tk, desde):
    """Segunda fuente: notas de Mubasher (prensa financiera) sobre dividendos del ticker publicadas desde `desde`.
    Devuelve [{url, titulo, fecha_nota, importe, limite, pago}] leyendo el texto de cada nota (sin interpretar más de lo escrito)."""
    h = curl(f"{MUB}/markets/TDWL/stocks/{tk}/news"); out = []
    for u in dict.fromkeys(re.findall(r'href="(/news/\d+/[^"]+)"', h)):
        t = urllib.parse.unquote(u)
        if not re.search(r"توزيع|أرباح نقدية|أرباحاً|أرباحا", t): continue
        a = curl(MUB + u); tit = re.search(r"<title>([^<|]+)", a); txt = limpio(a)
        i = txt.find("عرض المزيد"); i = txt.find("مباشر:", i if i >= 0 else 0); txt = txt[i:i + 4000] if i >= 0 else ""
        if not txt: continue
        fn = fechas(txt[:400]) or []
        # importe por acción: "0.50 ريال" (un número pegado a ريال; los totales llevan مليون/ألف en medio), "50 هللة" o en palabras
        imp = [float(x) for x in re.findall(r"(?<![0-9.,])([0-9]+(?:\.[0-9]+)?) ريال", txt) if float(x) < 100]
        hal = re.search(r"([0-9]+) (?:هللة|هلله)", txt)
        v = imp[0] if imp else round(int(hal.group(1)) / 100, 4) if hal else next((x for k, x in PAL.items() if k in txt), None)
        # fechas por frase: la de أحقية/استحقاق y la de inicio del pago (la frase puede poner la fecha antes o después de la palabra)
        fr = re.split(r"(?<=[^0-9])\.(?=\s)|\. ", txt)
        fl = [fechas(f) for f in fr if re.search(r"أحقية|الأحقية|لأحقية|استحقاق|الاستحقاق", f) and not re.search(r"بدء توزيع|يبدأ توزيع|اعتبار", f)]
        fp = [fechas(f) for f in fr if re.search(r"(?:بدء|يبدأ|موعد|سيتم|سيكون).{0,40}(?:توزيع|صرف)|اعتبار[اً]* من|صرف الأرباح", f)]
        lim = next((x[0] for x in fl if x), None); pag = next((x[-1] for x in fp if x), None)
        out.append({"url": MUB + u, "titulo": (tit.group(1).strip() if tit else ""), "texto": txt[:1500], "importe": v,
                    "limite": lim, "pago": pag})
        time.sleep(0.5)
        if len(out) >= 4: break
    return out


def verificar(p):
    """Compara la fila de Argaam con Mubasher: ok solo si importe, fecha límite y fecha de pago coinciden en las dos."""
    if not p.get("ticker"): p["verificado"] = False; p["motivo"] = "sin ticker"; return p
    M = mubasher(p["ticker"], None); p["mubasher"] = M
    for m in M:
        if m["importe"] is not None and p["importe"] is not None and abs(m["importe"] - p["importe"]) < 1e-6 and m["pago"] == p["fecha"]:
            p["verificado"] = (m["limite"] == p.get("limite")); p["fuente2"] = m["url"]
            p["motivo"] = "" if p["verificado"] else f"fecha límite distinta (Argaam {p.get('limite')}, Mubasher {m['limite']})"
            return p
    p["verificado"] = False; p["motivo"] = "Mubasher no lo confirma (revisar a mano con otra fuente: Tadawul, Asharq, Al Eqtisadiah, Saudi Gazette)"
    return p


if __name__ == "__main__":
    dom = dt.date.fromisoformat(sys.argv[1]); assert dom.weekday() == 6, "el episodio se fecha en domingo"
    ev = rango(dom - dt.timedelta(days=60), dom + dt.timedelta(days=45))
    for e in ev: e.update(detalle(e["id"]), ticker=ticker(e["empresa"])); time.sleep(0.5)
    def ventana(a, b, tipo): return [e for e in ev if e["evento"] == tipo and a <= e["fecha"] <= b]
    iso = lambda d: d.isoformat()
    R = {"domingo": iso(dom), "fuente": "Argaam مفكرة (argaam.com/ar/company/calendar)",
         "esta_semana": ventana(iso(dom), iso(dom + dt.timedelta(days=4)), "صرف"),
         "limite_esta_semana": ventana(iso(dom), iso(dom + dt.timedelta(days=4)), "أحقية"),
         "semana_anterior": ventana(iso(dom - dt.timedelta(days=7)), iso(dom - dt.timedelta(days=3)), "صرف"),
         "proximos": ventana(iso(dom + dt.timedelta(days=5)), iso(dom + dt.timedelta(days=45)), "صرف"),
         "limites": [e for e in ev if e["evento"] == "أحقية"]}
    # empareja cada pago con la fecha límite (أحقية) más reciente anterior de la misma empresa
    for k in ("esta_semana", "semana_anterior", "proximos"):
        for p in R[k]:
            c = [l for l in R["limites"] if l["empresa"] == p["empresa"] and l["fecha"] <= p["fecha"]]
            p["limite"] = max(c, key=lambda l: l["fecha"])["fecha"] if c else None
    for k in ("esta_semana", "semana_anterior", "proximos"):
        for p in R[k]:
            if p["mercado"] == "تاسي": verificar(p)
            else: p["verificado"] = False; p["motivo"] = f"mercado {p['mercado']} (solo TASI)"
    json.dump(R, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
    for k in ("semana_anterior", "esta_semana", "limite_esta_semana", "proximos"):
        print(f"== {k}"); [print(" ", p["fecha"], p["mercado"], p["ticker"], p["empresa"], p["importe"], "límite", p.get("limite"), "| 2ª fuente:", "OK" if p.get("verificado") else "NO " + p.get("motivo", "")) for p in R[k]]
