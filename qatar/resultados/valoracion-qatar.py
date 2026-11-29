"""Valoración de todas las acciones de la Bolsa de Qatar (QSE) frente a su sector, para la parte de interpretación de los vídeos de
resultados por empresa de @QatarAIStocks (pipeline en la carpeta del proyecto qatar-ai-stocks/pipeline/, make_qa.py, escena "valoracion").
Corre en GitHub Actions (valoracion-resultados-qatar.yml): el contenedor de Claude no llega a TradingView.
Pide al escáner de TradingView precio, PER (12 meses), P/VC, rentabilidad por dividendo y, si existen, la sorpresa del BPA frente al
consenso del último trimestre. Calcula la mediana de cada sector de la QSE (sectores-qatar.json) y la del mercado entero.
uso: python3 qatar/resultados/valoracion-qatar.py <carpeta de salida>  -> valoracion-qatar.json y valoracion-<fecha>-qatar.json"""
import json, os, sys, statistics, time, datetime as dt
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "diario"))
from datos_mercado import get, TVH

BASE = ["name", "description", "close", "market_cap_basic", "price_earnings_ttm", "price_book_fq", "dividends_yield_current"]
# Campos que no siempre existen: se piden de uno en uno para que uno desconocido no rompa los demás.
OPCIONALES = ["dividends_yield", "earnings_per_share_fq", "earnings_per_share_forecast_fq", "eps_surprise_fq", "eps_surprise_percent_fq",
              "revenue_fq", "revenue_forecast_fq", "revenue_surprise_fq", "revenue_surprise_percent_fq", "earnings_release_date",
              "return_on_equity", "net_margin"]
METRICAS = {"pe": "price_earnings_ttm", "pb": "price_book_fq", "dy": "dividends_yield_current"}


def scan(cols):
    body = {"columns": cols, "range": [0, 400], "filter": [{"left": "type", "operation": "equal", "right": "stock"},
            {"left": "exchange", "operation": "in_range", "right": ["QSE"]}], "sort": {"sortBy": "market_cap_basic", "sortOrder": "desc"}}
    r = get("https://scanner.tradingview.com/qatar/scan", json.dumps(body).encode(), TVH)
    return {x["s"].split(":")[-1]: dict(zip(cols, x["d"])) for x in r.get("data", [])}


def mediana(vals):
    v = [x for x in vals if isinstance(x, (int, float))]
    return round(statistics.median(v), 2) if v else None


def main():
    outd = sys.argv[1]; os.makedirs(outd, exist_ok=True)
    acc = scan(BASE); sin = []
    for c in OPCIONALES:
        try:
            for t, d in scan(["name", c]).items():
                if t in acc and d.get(c) is not None: acc[t][c] = d[c]
        except Exception:
            sin.append(c)
        time.sleep(0.3)
    sect = json.load(open(os.path.join(AQUI, "sectores-qatar.json"), encoding="utf-8"))["sectores"]
    de = {t: s for s, v in sect.items() for t in v["tickers"]}
    for t, d in acc.items():
        d["sector_qse"] = de.get(t)
    # PER: solo positivos y < 100 (pérdidas o beneficio casi nulo distorsionan la mediana). P/VC > 0. Dividendo: incluye 0.
    filtro = {"pe": lambda x: x is not None and 0 < x < 100, "pb": lambda x: x is not None and x > 0, "dy": lambda x: x is not None and x >= 0}
    def resumen(ts):
        out = {"n": len(ts), "tickers": sorted(ts)}
        for k, c in METRICAS.items():
            out[k] = mediana([acc[t].get(c) for t in ts if filtro[k](acc[t].get(c))])
        return out
    sectores = {s: dict(resumen([t for t in v["tickers"] if t in acc]), ar=v["ar"]) for s, v in sect.items()}
    ahora = dt.datetime.now(dt.timezone.utc)
    D = {"generado": ahora.isoformat(timespec="seconds"), "fecha_doha": (ahora + dt.timedelta(hours=3)).date().isoformat(),
         "fuente": "TradingView (escáner)", "nota": "pe = PER 12 meses; pb = precio / valor contable (último trimestre); dy = rentabilidad por "
         "dividendo actual en %; medianas por sector de la QSE y del mercado", "sin_campo": sin,
         "mercado": resumen(list(acc)), "sectores": sectores, "acciones": acc}
    for n in ("valoracion-qatar.json", f"valoracion-{D['fecha_doha']}-qatar.json"):
        json.dump(D, open(os.path.join(outd, n), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(acc)} acciones; sin campo: {sin}; mercado: {D['mercado']['pe']} PER")


if __name__ == "__main__":
    main()
