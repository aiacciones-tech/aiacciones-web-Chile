"""Prueba de conexión del canal de YouTube de AI Acciones México (workflow prueba-youtube-mexico.yml).

  python3 mexico/youtube/prueba_conexion.py verificar        # canal al que apunta el token
  python3 mexico/youtube/prueba_conexion.py subir video.mp4  # además sube el vídeo como PRIVADO
  python3 mexico/youtube/prueba_conexion.py borrar <ID>      # borra un vídeo SOLO si es el de prueba (por título)
  python3 mexico/youtube/prueba_conexion.py tokens           # prueba YT_MX_STATS_ y YT_MX_COMENTARIOS_REFRESH_TOKEN (solo lectura)

Credenciales (secretos): YT_MX_CLIENT_ID, YT_MX_CLIENT_SECRET, YT_MX_REFRESH_TOKEN.
Solo biblioteca estándar. No imprime ningún secreto.
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request

API = "https://www.googleapis.com"


def pedir(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"Error HTTP {e.code} en {url.split('?')[0]}: {e.read().decode('utf-8', 'replace')[:800]}")


def token(var="YT_MX_REFRESH_TOKEN"):
    datos = urllib.parse.urlencode({
        "client_id": os.environ["YT_MX_CLIENT_ID"],
        "client_secret": os.environ["YT_MX_CLIENT_SECRET"],
        "refresh_token": os.environ[var],
        "grant_type": "refresh_token",
    }).encode()
    _, cuerpo = pedir("https://oauth2.googleapis.com/token", datos,
                      {"Content-Type": "application/x-www-form-urlencoded"})
    return json.loads(cuerpo)["access_token"]


def canal(t):
    _, cuerpo = pedir(f"{API}/youtube/v3/channels?part=snippet,statistics&mine=true",
                      headers={"Authorization": f"Bearer {t}"})
    items = json.loads(cuerpo).get("items", [])
    if not items:
        sys.exit("El token funciona, pero esa cuenta no tiene canal de YouTube.")
    c = items[0]
    print(f"Canal detectado: \"{c['snippet']['title']}\" (ID {c['id']}, "
          f"{c['snippet'].get('customUrl', 'sin handle')}), {c['statistics'].get('videoCount', '?')} vídeos.")
    if "méxico" not in c["snippet"]["title"].lower() and "mexico" not in c["snippet"]["title"].lower():
        print("::warning::El canal detectado no parece ser AI Acciones México. No se sube nada.")
        return None
    return c


def subir(t, video):
    cuerpo = json.dumps({
        "snippet": {
            "title": "Prueba de conexión AI Acciones México",
            "description": "Vídeo de prueba privado para comprobar la conexión de la API. Contenido sintético.",
            "categoryId": "27", "defaultLanguage": "es", "defaultAudioLanguage": "es",
        },
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": True},
    }).encode()
    cab, _ = pedir(f"{API}/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", cuerpo,
                   {"Authorization": f"Bearer {t}", "Content-Type": "application/json; charset=UTF-8",
                    "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(os.path.getsize(video))})
    destino = cab.get("Location") or cab.get("location")
    with open(video, "rb") as f:
        _, r = pedir(destino, f.read(), {"Content-Type": "video/mp4"}, "PUT")
    v = json.loads(r)
    print(f"Vídeo subido: https://www.youtube.com/watch?v={v['id']} "
          f"(ID {v['id']}, privacidad {v.get('status', {}).get('privacyStatus')})")


TITULO_PRUEBA = "Prueba de conexión AI Acciones México"


def borrar(t, vid):
    """Borra el vídeo solo si es del canal autorizado y su título es el de la prueba de conexión."""
    cab = {"Authorization": f"Bearer {t}"}
    _, r = pedir(f"{API}/youtube/v3/videos?part=snippet&id={urllib.parse.quote(vid)}", headers=cab)
    items = json.loads(r).get("items", [])
    if not items:
        print(f"::warning::No existe el vídeo {vid} (¿ya borrado?).")
        return
    if items[0]["snippet"]["title"] != TITULO_PRUEBA:
        sys.exit(f"El vídeo {vid} no es el de prueba («{items[0]['snippet']['title']}»): no se borra.")
    pedir(f"{API}/youtube/v3/videos?id={urllib.parse.quote(vid)}", headers=cab, method="DELETE")
    print(f"Vídeo de prueba {vid} borrado.")


def tokens():
    """Solo lectura: no publica ni cambia nada en el canal."""
    import datetime
    for var in ("YT_MX_STATS_REFRESH_TOKEN", "YT_MX_COMENTARIOS_REFRESH_TOKEN"):
        if not os.environ.get(var):
            print(f"::warning::Falta el secreto {var}.")
            continue
        print(f"--- {var}")
        t = token(var)
        c = canal(t)
        if not c:
            continue
        cab = {"Authorization": f"Bearer {t}"}
        if "STATS" in var:
            hoy = datetime.date.today()
            q = urllib.parse.urlencode({"ids": "channel==MINE", "metrics": "views,subscribersGained",
                                        "startDate": str(hoy - datetime.timedelta(days=28)), "endDate": str(hoy)})
            _, r = pedir(f"https://youtubeanalytics.googleapis.com/v2/reports?{q}", headers=cab)
            print(f"YouTube Analytics OK (últimos 28 días): {json.loads(r).get('rows')}")
        else:
            q = urllib.parse.urlencode({"part": "id", "allThreadsRelatedToChannelId": c["id"], "maxResults": 5})
            _, r = pedir(f"{API}/youtube/v3/commentThreads?{q}", headers=cab)
            print(f"Lectura de comentarios OK: {len(json.loads(r).get('items', []))} hilos.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "tokens":
        tokens()
        sys.exit()
    t = token()
    c = canal(t)
    if c and len(sys.argv) > 2 and sys.argv[1] == "borrar":
        borrar(t, sys.argv[2])
    elif c and len(sys.argv) > 2 and sys.argv[1] == "subir":
        subir(t, sys.argv[2])
