"""Completa una lección ya publicada: lista de reproducción pública (la crea si no existe) y miniatura del vídeo largo. Se puede repetir.
Busca los vídeos en el canal por el título del JSON. Token de subida YT_IT_*.
uso: python3 italia/youtube/lista.py <video.json o short.json> [...]"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
t = json.loads(urllib.request.urlopen("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
    "client_id": os.environ["YT_IT_CLIENT_ID"], "client_secret": os.environ["YT_IT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_IT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()).read())["access_token"]
API = "https://www.googleapis.com/"
def api(ruta, datos=None, tipo="application/json"):
    for i in range(5):
        try:
            r = urllib.request.Request(API + ruta, datos, {"Authorization": f"Bearer {t}", "Content-Type": tipo})
            return json.loads(urllib.request.urlopen(r, timeout=120).read())
        except urllib.error.HTTPError as e:
            if e.code not in (409, 500, 503) or i == 4: raise  # YouTube responde 409 si se escribe seguido en una lista
            time.sleep(5 * (i + 1))
def envia(ruta, cuerpo): return api("youtube/v3/" + ruta, json.dumps(cuerpo).encode())
up = api("youtube/v3/channels?part=contentDetails&mine=true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
subidos = {i["snippet"]["title"]: i["snippet"]["resourceId"]["videoId"]
           for i in api(f"youtube/v3/playlistItems?part=snippet&maxResults=50&playlistId={up}")["items"]}
fallo = False
for ruta in sys.argv[1:]:
    Y = json.load(open(ruta))["youtube"]; vid = subidos.get(Y["title"][:100]); nombre = Y.get("playlist")
    if not vid: print("no está en el canal:", Y["title"]); fallo = True; continue
    if nombre:
        ls = [x["id"] for x in api("youtube/v3/playlists?part=snippet&mine=true&maxResults=50")["items"] if x["snippet"]["title"] == nombre]
        pid = ls[0] if ls else envia("playlists?part=snippet,status", {"snippet": {"title": nombre, "defaultLanguage": "it"},
                                                                       "status": {"privacyStatus": "public"}})["id"]
        try: ya = [x["snippet"]["resourceId"]["videoId"] for x in api(f"youtube/v3/playlistItems?part=snippet&maxResults=50&playlistId={pid}")["items"]]
        except urllib.error.HTTPError: ya = []  # lista recién creada
        if vid not in ya: envia("playlistItems?part=snippet", {"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}})
        print(f"{vid} en la lista «{nombre}»: https://www.youtube.com/playlist?list={pid}")
    mini = os.path.join(os.path.dirname(ruta), "miniatura.png")
    if os.path.exists(mini):
        try: api(f"upload/youtube/v3/thumbnails/set?videoId={vid}", open(mini, "rb").read(), "image/png"); print(f"{vid}: miniatura puesta")
        except urllib.error.HTTPError as e: print(f"{vid}: sin miniatura, error {e.code} (hace falta verificar el canal en youtube.com/verify)")
sys.exit(1 if fallo else 0)
