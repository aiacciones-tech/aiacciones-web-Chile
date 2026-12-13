# Fotos de empresas desde Wikimedia Commons, solo con licencia libre (CC0, dominio público, CC BY, CC BY-SA). Corre en GitHub Actions
# (fotos-espana.yml): el contenedor de Claude no llega a Wikimedia.
#   python3 commons.py buscar <pedido.json> <salida>   pedido {"buscar": {"<ticker>": ["consulta", ...]}} -> candidatos.json + miniaturas
#   python3 commons.py bajar  <pedido.json> <salida>   pedido {"bajar": {"<ticker>": "File:Nombre.jpg"}} -> <ticker>.jpg (1280 px) + creditos.json
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
API = "https://commons.wikimedia.org/w/api.php"
UA = "aiacciones-fotos/1.0 (GitHub Actions)"
OK = re.compile(r"^(CC0( [0-9.]+)?|CC BY(-SA)? [0-9.]+( [a-z]+)?|Public domain|PD.*)$", re.I)

def abrir(url, timeout=60):
    # Wikimedia corta con 429 si se piden muchas miniaturas seguidas: reintenta con espera (Retry-After si lo manda).
    for i in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or i == 5: raise
            espera = int(e.headers.get("Retry-After") or 0) or 5 * 2 ** i; print("HTTP", e.code, "espero", espera, "s", flush=True); time.sleep(min(espera, 120))

def get(params):
    url = API + "?" + urllib.parse.urlencode({**params, "format": "json", "formatversion": 2, "maxlag": 5})
    return json.loads(abrir(url, 40))

def limpio(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html or "")).strip()

def info(p):
    ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {})
    lic = limpio(m.get("LicenseShortName", {}).get("value"))
    return {"titulo": p["title"], "licencia": lic, "libre": bool(OK.match(lic)) and "NC" not in lic and "ND" not in lic,
            "autor": limpio(m.get("Artist", {}).get("value"))[:80], "ancho": ii.get("width"), "alto": ii.get("height"),
            "pagina": ii.get("descriptionurl"), "thumb": ii.get("thumburl"), "desc": limpio(m.get("ImageDescription", {}).get("value"))[:160]}

def bajar_url(url, dest):
    with open(dest, "wb") as f:
        f.write(abrir(url))

def buscar(P, out):
    res = {}
    for t, qs in P["buscar"].items():
        vistos = set(); res[t] = []
        for q in qs:
            d = get({"action": "query", "generator": "search", "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 8,
                     "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 500})  # anchos estándar de miniatura (500, 1280): los otros se limitan más
            for p in sorted(d.get("query", {}).get("pages", []), key=lambda p: p.get("index", 99)):
                if p["title"] in vistos: continue
                vistos.add(p["title"]); c = info(p)
                if not c["libre"] or (c["ancho"] or 0) < 900: continue
                c["n"] = f"{t}-{len(res[t]) + 1}"
                try: bajar_url(c["thumb"], os.path.join(out, c["n"] + ".jpg"))
                except Exception as e: print("miniatura", c["titulo"], e); continue
                res[t].append(c); time.sleep(1.5)
    json.dump(res, open(os.path.join(out, "candidatos.json"), "w"), ensure_ascii=False, indent=1)

def bajar(P, out):
    cred = {}
    for t, titulo in P["bajar"].items():
        d = get({"action": "query", "titles": titulo, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 1280})
        c = info(d["query"]["pages"][0])
        if not c["libre"]: print("licencia no libre, se omite:", titulo, c["licencia"]); continue
        bajar_url(c["thumb"], os.path.join(out, t + ".jpg")); c.pop("thumb"); cred[t] = c; time.sleep(1.5)
    json.dump(cred, open(os.path.join(out, "creditos.json"), "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    modo, pedido, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); P = json.load(open(pedido, encoding="utf-8"))
    {"buscar": buscar, "bajar": bajar}[modo](P, out)
