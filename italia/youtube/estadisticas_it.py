"""Estadísticas de AI Azioni Italia (solo lectura, no imprime secretos): canal, cada vídeo (Data API), YouTube Analytics de los
últimos 28 días (por vídeo, fuentes de tráfico, países, por día) y miembros del canal de Telegram si hay token.
uso: python3 italia/youtube/estadisticas_it.py  (secretos YT_IT_CLIENT_ID, YT_IT_CLIENT_SECRET, YT_IT_STATS_REFRESH_TOKEN; opcional
TELEGRAM_BOT_TOKEN y TELEGRAM_CHANNEL). Escribe estadisticas.json además de imprimir el resumen."""
import datetime, json, os, sys, urllib.error, urllib.parse, urllib.request

def pedir(url, data=None, headers=None, fatal=True):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers or {}), timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        msg = f"Error HTTP {e.code} en {url.split('?')[0]}: {e.read().decode('utf-8', 'replace')[:400]}"
        if fatal: sys.exit(msg)
        print(msg); return {}

out = {"fecha": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")}
t = pedir("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
    "client_id": os.environ["YT_IT_CLIENT_ID"], "client_secret": os.environ["YT_IT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_IT_STATS_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode(),
    {"Content-Type": "application/x-www-form-urlencoded"})
h = {"Authorization": f"Bearer {t['access_token']}"}
YT = "https://www.googleapis.com/youtube/v3/"
c = pedir(YT + "channels?part=snippet,statistics,contentDetails&mine=true", headers=h)["items"][0]
if "itali" not in c["snippet"]["title"].lower(): sys.exit("El token no apunta al canal de AI Azioni Italia.")
out["canal"] = {"titulo": c["snippet"]["title"], **c["statistics"]}
up = c["contentDetails"]["relatedPlaylists"]["uploads"]; ids, tok = [], ""
while True:
    r = pedir(YT + "playlistItems?" + urllib.parse.urlencode({"part": "contentDetails", "playlistId": up, "maxResults": 50, "pageToken": tok}), headers=h)
    ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]; tok = r.get("nextPageToken")
    if not tok: break
vids = []
for k in range(0, len(ids), 50):
    r = pedir(YT + "videos?part=snippet,statistics,contentDetails,status&id=" + ",".join(ids[k:k + 50]), headers=h)
    for v in r.get("items", []):
        s = v["statistics"]
        vids.append({"id": v["id"], "titulo": v["snippet"]["title"], "publicado": v["snippet"]["publishedAt"], "privacidad": v["status"]["privacyStatus"],
                     "duracion": v["contentDetails"]["duration"], "vistas": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)),
                     "comentarios": int(s.get("commentCount", 0))})
vids.sort(key=lambda v: v["publicado"]); out["videos"] = vids
hoy = datetime.date.today(); ini = str(hoy - datetime.timedelta(days=28)); fin = str(hoy)
def an(**q):
    q = {"ids": "channel==MINE", "startDate": ini, "endDate": fin, **q}
    r = pedir("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(q), headers=h, fatal=False)
    return {"columnas": [x["name"] for x in r.get("columnHeaders", [])], "filas": r.get("rows", [])}
M = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost,likes,shares"
out["analytics"] = {"periodo": [ini, fin],
    "total": an(metrics=M),
    "por_dia": an(metrics="views,subscribersGained", dimensions="day", sort="day"),
    "por_video": an(metrics=M, dimensions="video", sort="-views", maxResults=50),
    "fuentes": an(metrics="views,estimatedMinutesWatched", dimensions="insightTrafficSourceType", sort="-views"),
    "paises": an(metrics="views", dimensions="country", sort="-views", maxResults=10),
    "tipo": an(metrics="views", dimensions="creatorContentType")}
if os.environ.get("TELEGRAM_BOT_TOKEN"):
    ch = os.environ.get("TELEGRAM_CHANNEL") or "@aiazioniitalia"
    r = pedir(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/getChatMemberCount?chat_id={urllib.parse.quote(ch)}", fatal=False)
    out["telegram"] = {"canal": ch, "miembros": r.get("result")}
json.dump(out, open("estadisticas.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
