# Fotos de empresas desde Wikimedia Commons para Nabd, solo con licencia libre (CC0, dominio público, CC BY, CC BY-SA). Corre en GitHub Actions
# (fotos-Nabd.yml): el contenedor de Claude no llega a Wikimedia. Reintenta con espera ante 429/5xx (Wikimedia limita a los clientes con
# muchas peticiones) y si una consulta falla sigue con las demás.
#   python3 commons.py buscar <pedido.json> <salida>   pedido {"buscar": {"<ticker>": ["consulta", ...]}} -> candidatos.json + miniaturas
#   python3 commons.py bajar  <pedido.json> <salida>   pedido {"bajar": {"<ticker>": "File:Nombre.jpg"}} -> <ticker>.jpg (1280 px) + creditos.json
import json, os, re, sys, time, urllib.parse, urllib.request, urllib.error
API = "https://commons.wikimedia.org/w/api.php"
UA = "NabdFotosBot/1.0 (https://github.com/aiacciones-tech; GitHub Actions) python-urllib"
OK = re.compile(r"^(CC0( [0-9.]+)?|CC BY(-SA)? [0-9.]+( [a-z]+)?|Public domain|PD.*)$", re.I)


def abrir(url, timeout=40):
    for i in range(6):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or i == 5: raise
            espera = int(e.headers.get("Retry-After") or 0) or 5 * 2 ** i; print("HTTP", e.code, "espero", espera, "s"); time.sleep(min(espera, 90))
        except Exception:
            if i == 5: raise
            time.sleep(5 * 2 ** i)


def get(params):
    return json.loads(abrir(API + "?" + urllib.parse.urlencode({**params, "format": "json", "formatversion": 2, "maxlag": 5})))


def limpio(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html or "")).strip()


def info(p):
    ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {})
    lic = limpio(m.get("LicenseShortName", {}).get("value"))
    return {"titulo": p["title"], "licencia": lic, "libre": bool(OK.match(lic)) and "NC" not in lic and "ND" not in lic,
            "autor": limpio(m.get("Artist", {}).get("value"))[:80], "ancho": ii.get("width"), "alto": ii.get("height"),
            "pagina": ii.get("descriptionurl"), "thumb": ii.get("thumburl"), "desc": limpio(m.get("ImageDescription", {}).get("value"))[:160]}


def buscar(P, out):
    res = {}; maxi = int(P.get("max", 6))
    for t, qs in P["buscar"].items():
        vistos = set(); res[t] = []
        for q in qs:
            try:
                d = get({"action": "query", "generator": "search", "gsrsearch": q + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 10,
                         "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 400})
            except Exception as e:
                print("consulta fallida", t, q, e); continue
            for p in sorted(d.get("query", {}).get("pages", []), key=lambda p: p.get("index", 99)):
                if p["title"] in vistos or len(res[t]) >= maxi: continue
                vistos.add(p["title"]); c = info(p)
                if not c["libre"] or (c["ancho"] or 0) < 900 or not c["thumb"]: continue
                c["n"] = f"{t}-{len(res[t]) + 1}"
                try: open(os.path.join(out, c["n"] + ".jpg"), "wb").write(abrir(c["thumb"]))
                except Exception as e: print("miniatura", c["titulo"], e); continue
                res[t].append(c); time.sleep(0.5)
            time.sleep(1)
        json.dump(res, open(os.path.join(out, "candidatos.json"), "w"), ensure_ascii=False, indent=1)


def bajar(P, out):
    cred = {}
    for t, titulo in P["bajar"].items():
        try:
            d = get({"action": "query", "titles": titulo, "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 1280})
            c = info(d["query"]["pages"][0])
            if not c["libre"]: print("licencia no libre, se omite:", titulo, c["licencia"]); continue
            open(os.path.join(out, t + ".jpg"), "wb").write(abrir(c["thumb"], 60)); c.pop("thumb"); cred[t] = c; time.sleep(1)
        except Exception as e:
            print("no se pudo bajar", t, titulo, e)
    json.dump(cred, open(os.path.join(out, "creditos.json"), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    modo, pedido, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); P = json.load(open(pedido, encoding="utf-8"))
    {"buscar": buscar, "bajar": bajar}[modo](P, out)
