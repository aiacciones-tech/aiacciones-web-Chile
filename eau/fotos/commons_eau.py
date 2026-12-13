"""Envoltorio de fotos-cl/commons.py (el buscador de Wikimedia Commons de Chile) para EAU: mismo filtro de licencias libres,
con un User-Agent que cumple la política de Wikimedia y reintentos ante 429/5xx (desde GitHub Actions Wikimedia limita mucho).
uso: python3 eau/fotos/commons_eau.py <buscar|bajar> <pedido.json> <salida>"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fotos-cl"))
import commons as C

C.UA = "AIAccionesFotosBot/1.1 (https://github.com/aiacciones-tech/aiacciones-web-Chile; uso: fotos con licencia libre para videos) python-urllib"


def _abrir(url, timeout):
    for i in range(7):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": C.UA, "Api-User-Agent": C.UA}), timeout=timeout).read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and i < 6:
                ra = e.headers.get("Retry-After"); s = int(ra) if ra and ra.isdigit() else 5 * 2 ** i
                print(f"  {e.code}, reintento en {min(s, 120)} s"); time.sleep(min(s, 120)); continue
            raise


def get(params):
    time.sleep(1.0)
    url = C.API + "?" + urllib.parse.urlencode({**params, "format": "json", "formatversion": 2, "maxlag": 5})
    return json.loads(_abrir(url, 40))


def bajar_url(url, dest):
    time.sleep(1.0)
    open(dest, "wb").write(_abrir(url, 60))


C.get = get; C.bajar_url = bajar_url

if __name__ == "__main__":
    modo, pedido, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); P = json.load(open(pedido, encoding="utf-8"))
    {"buscar": C.buscar, "bajar": C.bajar}[modo](P, out)
