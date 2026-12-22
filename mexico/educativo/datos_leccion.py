"""Velas diarias de TradingView para un capítulo de «Bolsa explicada fácil» (serie educativa semanal de AI Acciones México, mexico/educativo/),
más la capitalización bursátil actual de las mayores emisoras de la BMV (para confirmar cuál es la más grande).
Corre en GitHub Actions (educativo-mexico.yml): el contenedor de Claude no llega a TradingView. Las velas se congelan: si <salida>/velas.json
ya existe no se vuelven a pedir, salvo con REFRESCAR=1. Si TradingView no entrega la serie, usa Yahoo Finance (<ticker>.MX) y lo deja en "fuente".
uso: python3 datos_leccion.py <video.json> <carpeta de salida>"""
import json, os, sys, urllib.request, datetime as dt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "espana", "educativo"))
from datos_leccion import tv_velas, yahoo, UA   # mismo cliente de TradingView que la serie de España

GRANDES = ["BMV:GMEXICO/B", "BMV:AMX/B", "BMV:WALMEX", "BMV:GFNORTE/O", "BMV:FEMSA/UBD", "BMV:AC", "BMV:GMEXICOB", "BMV:AMXB"]
COLS = ["name", "description", "close", "currency", "market_cap_basic", "total_shares_outstanding", "price_earnings_ttm",
        "enterprise_value_ebitda_ttm", "dividends_yield_current", "Perf.YTD", "Perf.Y"]


def capitalizaciones():
    q = json.dumps({"symbols": {"tickers": GRANDES}, "columns": COLS}).encode()
    r = urllib.request.Request("https://scanner.tradingview.com/global/scan", q,
                               {"User-Agent": UA, "Content-Type": "application/json", "Origin": "https://www.tradingview.com"})
    d = json.load(urllib.request.urlopen(r, timeout=30)).get("data") or []
    out = {x["s"]: dict(zip(COLS, x["d"])) for x in d}
    return {"generado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "fuente": "TradingView (escáner)",
            "emisoras": dict(sorted(out.items(), key=lambda kv: -(kv[1].get("market_cap_basic") or 0)))}


if __name__ == "__main__":
    VJ = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    if VJ.get("sin_velas"): print("lección sin velas: no se piden datos de mercado"); sys.exit()
    try:
        C = capitalizaciones(); json.dump(C, open(os.path.join(out, "capitalizacion.json"), "w"), ensure_ascii=False, indent=1)
        for s, v in C["emisoras"].items(): print(s, v.get("close"), v.get("market_cap_basic"))
    except Exception as e:
        print("escáner de TradingView falló:", e)
    p = os.path.join(out, "velas.json")
    if os.path.exists(p) and not os.environ.get("REFRESCAR"):
        print("velas ya congeladas:", p); sys.exit()
    D = {"generado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "series": {}}
    for s in [VJ["simbolo"]] + VJ.get("simbolos_extra", []):
        try:
            D["series"][s] = tv_velas(s, "1D", VJ.get("velas_n", 760))
        except Exception as e:
            print("TradingView falló:", e, "-> Yahoo"); D["series"][s] = yahoo(s.split(":")[1] + ".MX"); D["series"][s]["simbolo"] = s
        v = D["series"][s]["velas"]
        print(s, D["series"][s]["fuente"], len(v), "velas, última", dt.datetime.fromtimestamp(v[-1]["t"], dt.timezone.utc).date(), v[-1]["c"])
    json.dump(D, open(p, "w"))
