"""Añade un vídeo a una lista de reproducción pública del canal (la crea si no existe). Token de subida YT_IT_*.
uso: python3 italia/youtube/lista.py <carpeta con youtube.json> "<nombre de la lista>" """
import json, os, sys, urllib.parse, urllib.request
vid = json.load(open(os.path.join(sys.argv[1], "youtube.json")))["videoId"]; nombre = sys.argv[2]
t = json.loads(urllib.request.urlopen("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
    "client_id": os.environ["YT_IT_CLIENT_ID"], "client_secret": os.environ["YT_IT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_IT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()).read())["access_token"]
def api(ruta, cuerpo=None):
    r = urllib.request.Request("https://www.googleapis.com/youtube/v3/" + ruta, json.dumps(cuerpo).encode() if cuerpo else None,
                               {"Authorization": f"Bearer {t}", "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(r).read())
ls = [x for x in api("playlists?part=snippet&mine=true&maxResults=50")["items"] if x["snippet"]["title"] == nombre]
pid = ls[0]["id"] if ls else api("playlists?part=snippet,status", {"snippet": {"title": nombre, "defaultLanguage": "it"},
                                                                  "status": {"privacyStatus": "public"}})["id"]
api("playlistItems?part=snippet", {"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}})
print(f"En la lista «{nombre}»: https://www.youtube.com/playlist?list={pid}")
