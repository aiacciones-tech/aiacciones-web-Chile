"""Sube a YouTube los videos en cola/ de la rama youtube-cola (los usa .github/workflows/youtube.yml).

Cada video es una carpeta cola/<slug>/ con video.mp4, miniatura.png (opcional) y meta.json:
  {"title": "...", "description": "...", "tags": [...], "privacy": "private"}
En la descripción, {video:<otro-slug>} se reemplaza por el enlace del video ya subido de cola/<otro-slug>/
(sirve para que el Short de cola/<slug>-short/ enlace al video largo de cola/<slug>/, que se sube antes).
Todo video de cola/ lleva enlace a la web: si la descripción no menciona aiacciones.cl, se agrega al final.
Y la línea de /herramientas/ (afiliados) tras el primer enlace a aiacciones.cl, si falta y cabe.
Y el enlace al canal de Telegram de Chile (t.me/aiaccioneschile) en la primera línea, si falta y cabe.
Al subir escribe cola/<slug>/resultado.json con el ID y el enlace, y no vuelve a subir esa carpeta.

  python3 scripts/youtube.py verificar   # solo prueba las credenciales y muestra el canal
  python3 scripts/youtube.py subir cola  # sube lo pendiente

Credenciales (secretos del repo): YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
Solo usa la biblioteca estándar de Python.
"""
import json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timezone

API = "https://www.googleapis.com"


def pedir(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode("utf-8", "replace")
        sys.exit(f"Error HTTP {e.code} en {url.split('?')[0]}: {cuerpo[:800]}")


def token():
    datos = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"],
        "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    _, _, cuerpo = pedir("https://oauth2.googleapis.com/token", datos,
                         {"Content-Type": "application/x-www-form-urlencoded"})
    return json.loads(cuerpo)["access_token"]


def verificar():
    t = token()
    _, _, cuerpo = pedir(f"{API}/youtube/v3/channels?part=snippet,statistics&mine=true",
                         headers={"Authorization": f"Bearer {t}"})
    items = json.loads(cuerpo).get("items", [])
    if not items:
        sys.exit("Las credenciales funcionan, pero esa cuenta no tiene canal de YouTube.")
    c = items[0]
    print(f"OK: canal \"{c['snippet']['title']}\" ({c['id']}), "
          f"{c['statistics'].get('videoCount', '?')} videos.")


def enlazar(texto, base):
    """Reemplaza {video:<slug>} por la URL guardada en cola/<slug>/resultado.json (o la borra si no existe)."""
    def url(m):
        res = os.path.join(base, m.group(1), "resultado.json")
        return json.load(open(res, encoding="utf-8"))["url"] if os.path.exists(res) else ""
    return re.sub(r"\{video:([\w.-]+)\}", url, texto)


WEB = "https://aiacciones.cl/"


HERR = "🛠️ Herramientas que usamos (con enlaces de afiliado): https://aiacciones.cl/herramientas/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas"


def con_herramientas(texto):
    """Línea de la página de afiliados (Daniel, 6-dic-2026) en todos los videos de Chile: va justo después de la
    primera línea que enlaza a aiacciones.cl, sin pasar el límite de 5.000 bytes de YouTube."""
    if "aiacciones.cl/herramientas" in texto or len(texto.encode()) + len(HERR.encode()) + 1 > 5000:
        return texto
    lineas = texto.split("\n")
    i = next((k for k, l in enumerate(lineas) if "aiacciones.cl" in l), None)
    if i is None:
        return texto.rstrip() + "\n" + HERR
    lineas.insert(i + 1, HERR)
    return "\n".join(lineas)


TELEGRAM = "📲 Únete a nuestro canal de Telegram: https://t.me/aiaccioneschile"


def con_telegram(texto):
    """Enlace al canal de Telegram de Chile en la PRIMERA línea de la descripción (Daniel, 9-dic-2026), si falta y cabe."""
    if "t.me/aiaccioneschile" in texto:
        return texto
    nuevo = TELEGRAM + "\n" + texto.lstrip()
    if len(nuevo.encode()) > 5000:
        print("Aviso: la descripción no tiene espacio para el enlace de Telegram (límite de 5.000 bytes)")
        return texto
    return nuevo


def con_web(texto, base):
    """Asegura el enlace a la web, a /herramientas/ y a Telegram en los videos de Chile (cola/); cola-es/ tiene su propio sitio."""
    if os.path.basename(os.path.normpath(base)) != "cola":
        return texto
    if "aiacciones.cl" not in texto:
        texto = texto.rstrip() + f"\n\nFichas y análisis de acciones chilenas: {WEB}"
    return con_telegram(con_herramientas(texto))


def subir_uno(t, carpeta):
    meta = json.load(open(os.path.join(carpeta, "meta.json"), encoding="utf-8"))
    meta["description"] = con_web(enlazar(meta.get("description", ""), os.path.dirname(carpeta)),
                                  os.path.dirname(carpeta))
    video = os.path.join(carpeta, "video.mp4")
    # Solo el canal alemán (cola-ge/) usa el idioma de su meta y declara contenido sintético;
    # los demás canales quedan como estaban.
    ge = os.path.basename(os.path.normpath(os.path.dirname(carpeta))) == "cola-ge"
    idioma = meta.get("language", "de") if ge else "es"
    estado = {"privacyStatus": meta.get("privacy", "private"), "selfDeclaredMadeForKids": False}
    if ge:
        estado["containsSyntheticMedia"] = True
    cuerpo = json.dumps({
        "snippet": {
            "title": meta["title"][:100],
            "description": meta.get("description", "")[:5000],
            "tags": meta.get("tags", []),
            "categoryId": str(meta.get("categoryId", "27")),
            "defaultLanguage": idioma, "defaultAudioLanguage": idioma,
        },
        "status": estado,
    }).encode()
    _, cab, _ = pedir(f"{API}/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                      cuerpo, {"Authorization": f"Bearer {t}",
                               "Content-Type": "application/json; charset=UTF-8",
                               "X-Upload-Content-Type": "video/mp4",
                               "X-Upload-Content-Length": str(os.path.getsize(video))})
    destino = cab.get("Location") or cab.get("location")
    with open(video, "rb") as f:
        _, _, r = pedir(destino, f.read(), {"Content-Type": "video/mp4"}, "PUT")
    subido = json.loads(r)
    vid = subido["id"]
    # La privacidad real: YouTube deja privados los videos de proyectos de API sin auditar.
    res = {"videoId": vid, "url": f"https://www.youtube.com/watch?v={vid}",
           "privacy": subido.get("status", {}).get("privacyStatus", meta.get("privacy", "private")),
           "subido": datetime.now(timezone.utc).isoformat(timespec="seconds"), "miniatura": "no"}
    mini = os.path.join(carpeta, "miniatura.png")
    if os.path.exists(mini):
        req = urllib.request.Request(f"{API}/upload/youtube/v3/thumbnails/set?videoId={vid}",
                                     open(mini, "rb").read(),
                                     {"Authorization": f"Bearer {t}", "Content-Type": "image/png"})
        try:
            urllib.request.urlopen(req, timeout=120)
            res["miniatura"] = "si"
        except urllib.error.HTTPError as e:
            # Miniaturas propias requieren canal verificado; el video queda subido igual.
            res["miniatura"] = f"error {e.code}: {e.read().decode('utf-8', 'replace')[:300]}"
    json.dump(res, open(os.path.join(carpeta, "resultado.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"{os.path.basename(carpeta)}: {res['url']} ({res['privacy']}, miniatura {res['miniatura']})")


def poner_miniatura(t, vid, mini):
    req = urllib.request.Request(f"{API}/upload/youtube/v3/thumbnails/set?videoId={vid}",
                                 open(mini, "rb").read(),
                                 {"Authorization": f"Bearer {t}", "Content-Type": "image/png"})
    try:
        urllib.request.urlopen(req, timeout=120)
        return "si"
    except urllib.error.HTTPError as e:
        return f"error {e.code}: {e.read().decode('utf-8', 'replace')[:300]}"


def miniaturas(base, filtro=""):
    """Reintenta la miniatura de los videos ya subidos cuyo resultado.json dice "error" (p. ej. antes de verificar el canal)."""
    t = None
    for d in sorted(os.listdir(base)):
        c = os.path.join(base, d); rp = os.path.join(c, "resultado.json"); mini = os.path.join(c, "miniatura.png")
        if filtro not in d or not (os.path.exists(rp) and os.path.exists(mini)):
            continue
        res = json.load(open(rp, encoding="utf-8"))
        if not str(res.get("miniatura", "")).startswith("error"):
            continue
        t = t or token()
        res["miniatura"] = poner_miniatura(t, res["videoId"], mini)
        json.dump(res, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{d}: miniatura {res['miniatura']}")
        if res["miniatura"].startswith("error 429"):
            print("Límite de miniaturas de YouTube alcanzado; reintenta más tarde.")
            break


def subir(base):
    pendientes = sorted(os.path.join(base, d) for d in os.listdir(base)
                        if os.path.exists(os.path.join(base, d, "meta.json"))
                        and not os.path.exists(os.path.join(base, d, "resultado.json")))
    if not pendientes:
        print("No hay videos pendientes.")
        return
    t = token()
    for c in pendientes:
        subir_uno(t, c)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "verificar"
    if modo == "verificar":
        verificar()
    elif modo == "miniaturas":
        miniaturas(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")
    else:
        subir(sys.argv[2] if len(sys.argv) > 2 else "cola")
