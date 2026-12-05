"""Datos de un Short «سهم X» de Saudi Arabia AI Stocks (saudi/sahm/): velas diarias de TradingView (Yahoo de respaldo) y la ficha del
escáner de TradingView (precio, rendimientos, RSI, medias, PER, rentabilidad por dividendo, máximo y mínimo de 52 semanas, capitalización).
Corre en el contenedor de Claude (llega a TradingView). Escribe <salida>/velas.json (formato de saudi/educativo/datos_leccion.py) y
<salida>/ficha.json, con niveles de soporte y resistencia calculados (pivotes de 6 meses) como sugerencia: la sesión decide cuáles usa.
uso: python3 datos_sahm.py <ticker, p. ej. 4190> <carpeta de salida>"""
import json, os, sys, urllib.request, datetime as dt
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "diario"))
from datos_mercado import tv_velas, yahoo

COLS = ["close", "change", "Perf.W", "Perf.1M", "Perf.3M", "Perf.6M", "Perf.YTD", "Perf.Y", "RSI", "SMA50", "SMA200",
        "price_earnings_ttm", "dividend_yield_recent", "price_52_week_high", "price_52_week_low", "market_cap_basic",
        "earnings_per_share_diluted_ttm", "volume", "average_volume_30d_calc", "description", "sector"]


def ficha(simbolo):
    req = urllib.request.Request("https://scanner.tradingview.com/ksa/scan", json.dumps(
        {"symbols": {"tickers": [simbolo]}, "columns": COLS}).encode(), {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    d = json.loads(urllib.request.urlopen(req, timeout=60).read())["data"][0]["d"]
    return dict(zip(COLS, d))


def niveles(velas, n=125, ventana=5):
    """Pivotes de máximos y mínimos de los últimos n días, agrupados (±2 %), los más tocados primero. Solo una ayuda."""
    V = velas[-n:]; h = np.array([v["h"] for v in V]); l = np.array([v["l"] for v in V]); c = V[-1]["c"]; piv = []
    for i in range(ventana, len(V) - ventana):
        if h[i] == h[i - ventana:i + ventana + 1].max(): piv.append(h[i])
        if l[i] == l[i - ventana:i + ventana + 1].min(): piv.append(l[i])
    grupos = []
    for p in sorted(piv):
        if grupos and p <= grupos[-1][-1] * 1.02: grupos[-1].append(p)
        else: grupos.append([p])
    g = sorted(({"precio": round(float(np.mean(x)), 2), "toques": len(x)} for x in grupos), key=lambda x: -x["toques"])
    return {"soportes": [x for x in g if x["precio"] < c][:3], "resistencias": [x for x in g if x["precio"] > c][:3]}


if __name__ == "__main__":
    t, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); s = f"TADAWUL:{t}"
    try:
        serie = tv_velas(s, "1D", 300)
    except Exception as e:
        print("TradingView falló:", e, "-> Yahoo"); serie = yahoo(f"{t}.SR", "2y", "1d"); serie["simbolo"] = s
    json.dump({"generado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "series": {s: serie}}, open(f"{out}/velas.json", "w"))
    F = ficha(s); V = serie["velas"]
    F["ultima_vela"] = dt.datetime.fromtimestamp(V[-1]["t"], dt.timezone.utc).date().isoformat()
    F["cierre_velas"] = V[-1]["c"]; F["niveles"] = niveles(V); F["fuente"] = serie["fuente"]
    json.dump(F, open(f"{out}/ficha.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(F, ensure_ascii=False, indent=1))
