"""Busca fotos con licencia libre en Wikimedia Commons para un capítulo de «Bolsa explicada fácil» (AI Acciones México) y las baja
(1600 px) con su ficha de licencia y autor, para elegir y atribuir. Corre en Actions (educativo-mexico.yml): el contenedor no llega a Commons.
uso: python3 fotos_commons.py <video.json> <salida>   (video.json → "fotos_buscar": [consultas]; "fotos_extra": [títulos File:...])
Solo licencias CC0, dominio público, CC BY y CC BY-SA (se descartan las NC/ND y las sin licencia clara)."""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

UA = "AIAccionesMexicoBot/1.0 (educational video credits)"
API = "https://commons.wikimedia.org/w/api.php?"


def leer(url):
    for k in range(6):
        try:
            time.sleep(1.5)
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == 5: raise
            time.sleep(10 * (k + 1))


def q(params):
    return json.loads(leer(API + urllib.parse.urlencode(dict(params, format="json"))))


VJ = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(f"{out}/fotos", exist_ok=True)
titulos = list(VJ.get("fotos_extra", []))
for s in VJ.get("fotos_buscar", []):
    try:
        titulos += [x["title"] for x in q({"action": "query", "list": "search", "srsearch": s, "srnamespace": 6, "srlimit": 15})["query"]["search"]]
    except Exception as e:
        print("búsqueda falló", s, e)
F = []
U = list(dict.fromkeys(titulos))
for i in range(0, len(U), 10):
    lote = U[i:i + 10]
    if not lote: break
    d = q({"action": "query", "titles": "|".join(lote), "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1280})
    for p in d["query"]["pages"].values():
        ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {})
        lic = (m.get("LicenseShortName", {}).get("value") or "").strip()
        if ii.get("mime") not in ("image/jpeg", "image/png") or not re.search(r"CC0|Public domain|CC BY(-SA)? \d", lic, re.I) or re.search(r"NC|ND", lic):
            continue
        autor = re.sub(r"<[^>]+>", "", m.get("Artist", {}).get("value", "")).strip()
        F.append({"titulo": p["title"], "licencia": lic, "autor": autor[:120], "pagina": ii.get("descriptionurl"),
                  "url": ii.get("thumburl") or ii.get("url"), "ancho": ii.get("width"), "alto": ii.get("height"),
                  "desc": re.sub(r"<[^>]+>", "", m.get("ImageDescription", {}).get("value", ""))[:200]})
for k, f in enumerate(F[:40]):
    f["archivo"] = f"fotos/{k:02d}.jpg"
    try:
        open(f"{out}/{f['archivo']}", "wb").write(leer(f["url"]))
    except Exception as e:
        f["error"] = str(e)
json.dump(F[:40], open(f"{out}/fotos.json", "w"), ensure_ascii=False, indent=1)
print(len(F), "fotos con licencia libre")
