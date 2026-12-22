"""Datos de dividendos y mercado de ADX y DFM para el canal en inglés UAE Stocks & Dividends (@UAEDividends, código uaeen).
Corre en GitHub Actions (el contenedor de Claude no llega a TradingView). No toca nada del canal árabe (eau/).
uso: python3 uaeen/datos/dividendos-UAEEN.py  -> uaeen/datos/salida/dividendos-<fecha>.json
Fuente: TradingView (scanner uae): precio, rentabilidad por dividendo, DPS, payout, fechas ex-dividendo, PER y
rendimiento de todas las acciones de ADX y DFM, más los índices FTSE ADX General y DFM General."""
import json, os, datetime, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/126 Safari/537.36"
TVH = {"User-Agent": UA, "Origin": "https://www.tradingview.com", "Referer": "https://www.tradingview.com/",
       "Content-Type": "application/json"}
URL = "https://scanner.tradingview.com/uae/scan"
BASE = ["name", "description", "close", "change", "currency", "market_cap_basic", "time", "Perf.W", "Perf.1M", "Perf.YTD",
        "Perf.Y", "type", "exchange", "sector", "industry"]
EXTRA = ["dividends_yield_current", "dividends_yield", "dividend_yield_recent", "dps_common_stock_prim_issue_fy",
         "dps_common_stock_prim_issue_fy_h", "dps_common_stock_prim_issue_ttm", "dividend_payout_ratio_fy",
         "dividend_payout_ratio_ttm", "dividends_paid_fy", "ex_dividend_date_recent", "ex_dividend_date_upcoming",
         "dividend_amount_recent", "dividend_amount_upcoming", "dividend_payment_date_recent",
         "dividend_payment_date_upcoming", "continuous_dividend_payout", "continuous_dividend_growth",
         "dps_common_stock_prim_issue_yoy_growth_fy", "price_earnings_ttm", "price_book_fq", "earnings_per_share_diluted_ttm",
         "net_income_ttm", "total_revenue_ttm", "earnings_release_next_date", "fiscal_period_end"]
INDICES = ["ADX:FADGI", "DFM:DFMGI", "FX_IDC:USDAED"]


def post(url, body):
    req = urllib.request.Request(url, json.dumps(body).encode(), TVH)
    return json.loads(urllib.request.urlopen(req, timeout=40).read().decode())


def cuerpo(cols, rango=400):
    return {"columns": cols, "range": [0, rango], "filter": [{"left": "type", "operation": "equal", "right": "stock"},
            {"left": "exchange", "operation": "in_range", "right": ["ADX", "DFM"]}],
            "sort": {"sortBy": "market_cap_basic", "sortOrder": "desc"}}


def columnas_validas():
    """Prueba todas las columnas; si TradingView rechaza alguna, la quita (una a una) y sigue."""
    try:
        post(URL, cuerpo(BASE + EXTRA, 1))
        return BASE + EXTRA, []
    except urllib.error.HTTPError:
        pass
    ok, malas = list(BASE), []
    for c in EXTRA:
        try:
            post(URL, cuerpo(BASE + [c], 1)); ok.append(c)
        except urllib.error.HTTPError:
            malas.append(c)
    return ok, malas


def main():
    cols, malas = columnas_validas()
    r = post(URL, cuerpo(cols))
    acciones = {x["s"]: dict(zip(cols, x["d"])) for x in r.get("data", [])}
    ic = ["name", "description", "close", "change", "Perf.W", "Perf.1M", "Perf.YTD", "Perf.Y", "time"]
    ri = post("https://scanner.tradingview.com/global/scan", {"symbols": {"tickers": INDICES}, "columns": ic})
    indices = {x["s"]: dict(zip(ic, x["d"])) for x in ri.get("data", [])}
    hoy = datetime.datetime.now(datetime.timezone.utc)
    out = {"generado": hoy.isoformat(timespec="seconds"), "fuente": "TradingView scanner (uae)",
           "columnas_rechazadas": malas, "indices": indices, "acciones": acciones}
    os.makedirs(os.path.join(ROOT, "salida"), exist_ok=True)
    ruta = os.path.join(ROOT, "salida", f"dividendos-{hoy.date().isoformat()}.json")
    json.dump(out, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(acciones)} acciones, columnas rechazadas: {malas} -> {ruta}")


if __name__ == "__main__":
    main()
