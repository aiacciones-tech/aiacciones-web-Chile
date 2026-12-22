"""Sale con código 3 si en el canal (vídeos públicos, ocultos o privados) ya hay uno cuyo título contiene el texto dado, para no subirlo
dos veces. Usa el token de subida (YT_IT_*). uso: python3 italia/youtube/ya_subido.py "<texto del título>" """
import json, os, sys, urllib.error, urllib.parse, urllib.request
t = json.loads(urllib.request.urlopen("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
    "client_id": os.environ["YT_IT_CLIENT_ID"], "client_secret": os.environ["YT_IT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_IT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()).read())["access_token"]
def get(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"Authorization": f"Bearer {t}"})).read())
up = get("https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
try:
    items = get(f"https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,status&maxResults=50&playlistId={up}").get("items", [])
except urllib.error.HTTPError as e:
    items = []  # canal sin vídeos: la lista de subidas aún no existe (404)
print(f"Vídeos en el canal: {len(items)}")
for i in items:
    print("-", i["snippet"]["title"], i.get("status", {}).get("privacyStatus"), i["snippet"]["resourceId"]["videoId"])
if any(sys.argv[1].lower() in i["snippet"]["title"].lower() for i in items):
    print("Ya hay un vídeo con ese título: no se sube otro."); sys.exit(3)
