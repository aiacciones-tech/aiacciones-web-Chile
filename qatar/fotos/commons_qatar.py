# Fotos de empresas de Qatar desde Wikimedia Commons, solo con licencia libre (CC0, dominio público, CC BY, CC BY-SA).
# Corre en GitHub Actions (fotos-qatar.yml): el contenedor de Claude no llega a Wikimedia. Reintenta los 429 (Wikimedia limita a los bots).
#   python3 commons_qatar.py buscar <pedido.json> <salida>  pedido {"buscar": {"<TICKER>": ["consulta", ...]}} -> candidatos.json + miniaturas
#   python3 commons_qatar.py bajar  <pedido.json> <salida>  pedido {"bajar": {"<TICKER>": "File:Nombre.jpg"}} -> <TICKER>.jpg (1280 px) + creditos.json
import json, os, re, sys, time, urllib.parse, urllib.request, urllib.error
API = "https://commons.wikimedia.org/w/api.php"
UA = "QatarAIStocksBot/1.0 (https://github.com/aiacciones-tech; company photos with attribution)"
OK = re.compile(r"^(CC0( [0-9.]+)?|CC BY(-SA)? [0-9.]+( [a-z]+)?|Public domain|PD.*)$", re.I)


def abrir(url, timeout=60):
    for i in range(7):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or i == 6: raise
            espera = int(e.headers.get("Retry-After") or 0) or 5 * 2 ** i
            print(f"HTTP {e.code}, reintento en {espera} s"); time.sleep(min(espera, 120))


def get(params):
    return json.loads(abrir(API + "?" + urllib.parse.urlencode({**params, "format": "json", "formatversion": 2, "maxlag": 5}), 40))


def limpio(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html or "")).strip()


def info(p):
    ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {})
    lic = limpio(m.get("LicenseShortName", {}).get("value"))
    return {"titulo": p["title"], "licencia": lic, "libre": bool(OK.match(lic)) and "NC" not in lic and "ND" not in lic,
            "autor": limpio(m.get("Artist", {}).get("value"))[:80], "ancho": ii.get("width"), "alto": ii.get("height"),
            "pagina": ii.get("descriptionurl"), "thumb": ii.get("thumburl"), "desc": limpio(m.get("ImageDescription", {}).get("value"))[:160]}


def buscar(P, out):
    res = {}
    for t, qs in P["buscar"].items():
        vistos = set(); res[t] = []
        for q in qs:
            d = get({"action": "query", "generator": "search", "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 6,
                     "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 330})
            for p in sorted(d.get("query", {}).get("pages", []), key=lambda p: p.get("index", 99)):
                if p["title"] in vistos: continue
                vistos.add(p["title"]); c = info(p)
                if not c["libre"] or (c["ancho"] or 0) < 900: continue
                c["n"] = f"{t}-{len(res[t]) + 1}"
                try: open(os.path.join(out, c["n"] + ".jpg"), "wb").write(abrir(c["thumb"]))
                except Exception as e: print("miniatura", c["titulo"], e); continue
                res[t].append(c); time.sleep(1.0)
            time.sleep(1.0)
    json.dump(res, open(os.path.join(out, "candidatos.json"), "w"), ensure_ascii=False, indent=1)


def bajar(P, out):
    cred = {}
    for t, titulo in P["bajar"].items():
        d = get({"action": "query", "titles": titulo, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 1280})
        c = info(d["query"]["pages"][0])
        if not c["libre"]: print("licencia no libre, se omite:", titulo, c["licencia"]); continue
        open(os.path.join(out, t + ".jpg"), "wb").write(abrir(c["thumb"])); c.pop("thumb"); cred[t] = c; time.sleep(1.0)
    json.dump(cred, open(os.path.join(out, "creditos.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    modo, pedido, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); P = json.load(open(pedido, encoding="utf-8"))
    {"buscar": buscar, "bajar": bajar}[modo](P, out)
