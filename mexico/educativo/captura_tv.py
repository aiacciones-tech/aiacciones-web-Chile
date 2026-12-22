"""Capturas de gráficos de TradingView (widget oficial de gráfico avanzado, con su nombre y logo visibles) para la serie
«Bolsa explicada fácil». Sustituye la descarga de velas: las condiciones de TradingView permiten publicar capturas con
atribución visible, pero no extraer datos con programas (decisión de Daniel, 22-dic-2026).

Uso: python3 captura_tv.py <capturas.json> <carpeta_salida>
capturas.json: {"capturas": [{"nombre": "diario-2a", "simbolo": "BMV:GMEXICO/B", "intervalo": "D"|"W"|"M",
                 "rango": "24M"|"60M"|"12M"|"ALL", "estudios": ["MASimple@tv-basicstudies"], "estilo": "1"}]}
Deja <nombre>.png (1920x1080) y capturas-info.json con fecha y URL de cada una.
"""
import json, os, sys, time, urllib.parse
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright

cfg, out = json.load(open(sys.argv[1])), sys.argv[2]
os.makedirs(out, exist_ok=True)
info = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1, locale="es-MX")
    for c in cfg["capturas"]:
        q = {"symbol": c["simbolo"], "interval": c.get("intervalo", "D"), "theme": c.get("tema", "dark"), "style": c.get("estilo", "1"),
             "locale": "es", "timezone": "America/Mexico_City", "hide_side_toolbar": "1", "hide_top_toolbar": c.get("sin_barra", "0"),
             "allow_symbol_change": "0", "save_image": "0", "withdateranges": "1", "range": c.get("rango", "24M"),
             "studies": json.dumps(c.get("estudios", []))}
        url = "https://s.tradingview.com/widgetembed/?" + urllib.parse.urlencode(q)
        if c.get("pagina") == "chart":  # página de gráfico completa (la BMV no está disponible en el widget)
            url = "https://www.tradingview.com/chart/?" + urllib.parse.urlencode({"symbol": c["simbolo"], "interval": c.get("intervalo", "D")})
        elif c.get("pagina") == "ficha":
            url = c["url"]
        pg.goto(url, wait_until="domcontentloaded", timeout=90000)
        time.sleep(c.get("espera", 8))
        for sel in ("button[aria-label='Close']", "button[class*='close']", "[data-name='close']", "text=Accept all", "text=Aceptar"):
            try:
                for el in pg.locator(sel).all()[:3]: el.click(timeout=1500)
            except Exception: pass
        pg.keyboard.press("Escape"); time.sleep(2)
        if c.get("rango_boton"):   # botones de rango de la barra inferior del gráfico: 1D 5D 1M 3M 6M YTD 1Y 5Y All
            try: pg.get_by_text(c["rango_boton"], exact=True).last.click(timeout=5000); time.sleep(5)
            except Exception as ex: print("sin botón de rango", c["rango_boton"], ex)
        pg.mouse.move(5, 1075); time.sleep(1)   # fuera del gráfico: sin cruz ni tooltip
        f = os.path.join(out, f"{c['nombre']}.png")
        pg.screenshot(path=f)
        info.append({"nombre": c["nombre"], "url": url, "fecha_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")})
        print("captura", f)
    b.close()
json.dump({"fuente": "TradingView (captura del gráfico, con su atribución visible)", "capturas": info},
          open(os.path.join(out, "capturas-info.json"), "w"), ensure_ascii=False, indent=1)
