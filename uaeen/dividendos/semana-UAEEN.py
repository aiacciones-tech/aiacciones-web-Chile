"""Calendario de dividendos de la semana (DFM + ADX) para el Short «UAE Dividends This Week» de @UAEDividends (código uaeen).
Corre en GitHub Actions (dividendos-semana-UAEEN.yml): el contenedor de Claude no llega a dfm.ae ni a adx.ae.
uso: python3 uaeen/dividendos/semana-UAEEN.py [AAAA-MM-DD del lunes]  -> uaeen/dividendos/salida/semana-<lunes>.json

Fuente 1 (bolsa), que Claude contrasta después con una segunda fuente (prensa, SCA o el anuncio de la empresa) antes de usar nada:
- DFM: calendario de acciones corporativas (api2.dfm.ae, el mismo que usa dfm.ae/the-exchange/news-disclosures/corporate-actions):
  fecha límite (LED), ex-dividendo, cierre de registro y pago, con el texto del anuncio («120% Cash Dividend | 0.12 fils per share»;
  OJO: DFM escribe «fils» cuando son dírhams, 0.12 = 12 fils) y el enlace a la divulgación.
- ADX: tabla pública de dividendos de adx.ae/en/investors/investors-information/dividend-distribution, leída con un navegador
  (Playwright) igual que la ve una persona. El importe sale redondeado a 2 decimales (0.045 se ve como 0.05): el exacto, del anuncio.
Salida: {"lunes", "viernes", "esta_semana": [...pagos L-V], "anunciados": [...pagos posteriores], "semana_pasada": [...], "dfm": [...], "adx": [...],
         "errores": [...]}. Si una bolsa falla, queda en "errores" y Claude no publica nada que dependa de ella sin otra comprobación.
"""
import datetime as dt, json, os, re, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
DFM_API = "https://api2.dfm.ae/web/widgets/v1/data"
ADX_URL = "https://www.adx.ae/en/investors/investors-information/dividend-distribution"


def lunes_objetivo(arg=None):
    if arg: return dt.date.fromisoformat(arg)
    hoy = dt.datetime.now(dt.timezone(dt.timedelta(hours=4))).date()  # hora de EAU
    # sábado o domingo: la semana que empieza; de lunes a viernes: la semana en curso
    return hoy + dt.timedelta(days=7 - hoy.weekday()) if hoy.weekday() >= 5 else hoy - dt.timedelta(days=hoy.weekday())


def dfm_mes(y, m):
    body = urllib.parse.urlencode({"Command": "GetAssemblyGeneralAssembly", "Language": "en", "Year": y, "Month": m}).encode()
    req = urllib.request.Request(DFM_API, body, {"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded",
                                                 "Origin": "https://www.dfm.ae", "Referer": "https://www.dfm.ae/"})
    return json.loads(urllib.request.urlopen(req, timeout=40).read().decode())


def fecha(s):  # "08-12-2026" o "08/12/2026"
    d, m, y = re.split(r"[-/]", s.strip()); return dt.date(int(y), int(m), int(d)).isoformat()


def dfm(lunes):
    """Agrupa por empresa los eventos de dividendos (led, exd, rcd, paymentdate) de los meses alrededor de la semana."""
    meses = sorted({((lunes + dt.timedelta(days=k)).year, (lunes + dt.timedelta(days=k)).month) for k in range(-60, 63)})
    ev = []
    for y, m in meses: ev += dfm_mes(y, m)
    por = {}
    for e in ev:
        if e.get("type") not in ("led", "exd", "rcd", "paymentdate"): continue
        s = e["symbol"]; por.setdefault(s, []).append(e)
    out = []
    for s, es in por.items():
        es.sort(key=lambda e: fecha(e["date"]))
        # Un mismo símbolo puede tener dos repartos en la ventana: se corta cada vez que aparece un pago.
        grupo = {}
        for e in es:
            t = e["type"]; grupo.setdefault(t, fecha(e["date"]))
            if t == "led":
                grupo["texto"] = e["msg"]; grupo["enlace"] = e.get("link")
                if e.get("attachments"): grupo["adjunto"] = "https://feeds.dfm.ae/documents" + e["attachments"]
                mm = re.search(r"\(([^)]*)\)", e["msg"]); grupo["detalle"] = mm.group(1) if mm else ""
                v = re.search(r"([0-9.]+)\s*fils per share", e["msg"])
                if v: grupo["aed_por_accion"] = float(v.group(1))  # DFM dice «fils» pero es AED (0.12 = 12 fils)
                p = re.search(r"([0-9.]+)%\s*Cash", e["msg"])
                if p: grupo["pct_nominal"] = float(p.group(1))
                if "Bonus" in e["msg"] and "Cash" not in e["msg"]: grupo["solo_acciones"] = True
            grupo["confirmado"] = grupo.get("confirmado", True) and bool(e.get("confirmed"))
            if t == "paymentdate":
                out.append({"bolsa": "DFM", "ticker": s, "limite": grupo.get("led"), "ex": grupo.get("exd"), "registro": grupo.get("rcd"),
                            "pago": grupo["paymentdate"], **{k: v for k, v in grupo.items() if k not in ("led", "exd", "rcd", "paymentdate")}})
                grupo = {}
        if grupo and not grupo.get("solo_acciones"):  # anunciado sin fecha de pago todavía
            out.append({"bolsa": "DFM", "ticker": s, "limite": grupo.get("led"), "ex": grupo.get("exd"), "registro": grupo.get("rcd"), "pago": None,
                        **{k: v for k, v in grupo.items() if k not in ("led", "exd", "rcd")}})
    return [o for o in out if not o.get("solo_acciones")]


def adx():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(user_agent=UA, locale="en-US")
        pg.goto(ADX_URL, wait_until="networkidle", timeout=90000)
        pg.wait_for_selector("table", timeout=60000)
        filas = pg.eval_on_selector_all("table tr", "rs => rs.map(r => [...r.querySelectorAll('td,th')].map(c => c.innerText.trim()))")
        b.close()
    cab = [c.lower() for c in filas[0]]; out = []
    for f in filas[1:]:
        if len(f) < 7: continue
        r = dict(zip(cab, f)); v = re.search(r"[0-9.]+", r.get("dividend per share/unit", "").replace(",", ""))
        out.append({"bolsa": "ADX", "ticker": f[0], "junta": fecha(f[1]) if f[1] else None,
                    "aed_por_accion_redondeado": float(v.group(0)) if v else None,
                    "limite": fecha(f[3]) if f[3] else None, "ex": fecha(f[4]) if f[4] else None,
                    "registro": fecha(f[5]) if f[5] else None, "pago": fecha(f[6]) if f[6] else None})
    return out


if __name__ == "__main__":
    L = lunes_objetivo(sys.argv[1] if len(sys.argv) > 1 else None); V = L + dt.timedelta(days=4)
    res = {"generado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "lunes": L.isoformat(), "viernes": V.isoformat(),
           "fuentes": {"DFM": "api2.dfm.ae (calendario de acciones corporativas de dfm.ae)", "ADX": ADX_URL}, "errores": []}
    todos = []
    for nombre, fn in (("dfm", lambda: dfm(L)), ("adx", adx)):
        try: res[nombre] = fn(); todos += res[nombre]
        except Exception as e: res[nombre] = []; res["errores"].append(f"{nombre}: {type(e).__name__}: {e}"[:300])
    li, ls = L.isoformat(), V.isoformat(); pl = (L - dt.timedelta(days=7)).isoformat(); pv = (L - dt.timedelta(days=1)).isoformat()
    res["esta_semana"] = sorted([d for d in todos if d.get("pago") and li <= d["pago"] <= ls], key=lambda d: d["pago"])
    res["anunciados"] = sorted([d for d in todos if (d["pago"] > ls if d.get("pago") else (d.get("limite") or d.get("ex") or "") >= li)],
                               key=lambda d: d.get("pago") or "9999")
    res["semana_pasada"] = sorted([d for d in todos if d.get("pago") and pl <= d["pago"] <= pv], key=lambda d: d["pago"])
    os.makedirs(os.path.join(ROOT, "salida"), exist_ok=True)
    p = os.path.join(ROOT, "salida", f"semana-{L.isoformat()}.json")
    json.dump(res, open(p, "w"), ensure_ascii=False, indent=1)
    print(p, "esta semana:", [(d["bolsa"], d["ticker"], d["pago"]) for d in res["esta_semana"]],
          "| anunciados:", len(res["anunciados"]), "| semana pasada:", len(res["semana_pasada"]), "| errores:", res["errores"])
