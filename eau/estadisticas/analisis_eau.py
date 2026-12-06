"""Volcado de YouTube Analytics de @AIStocksUAE para un análisis puntual (solo lectura). Escribe JSON en argv[1]."""
import json, os, sys, urllib.parse, urllib.request
from datetime import date, timedelta

def pedir(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}: {e.read().decode('utf-8','replace')[:300]}"}

tok = pedir("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
    "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]
cab = {"Authorization": f"Bearer {tok}"}
ini, fin = "2026-10-27", (date.today() - timedelta(days=1)).isoformat()

def rep(metrics, **kw):
    q = {"ids": "channel==MINE", "startDate": kw.pop("start", ini), "endDate": fin, "metrics": metrics, **kw}
    return pedir("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(q), headers=cab)

M = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost"
out = {"desde": ini, "hasta": fin,
  "total": rep(M + ",likes,comments,shares"),
  "dia": rep("views,estimatedMinutesWatched,subscribersGained,subscribersLost", dimensions="day", sort="day"),
  "tipo": rep("views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained", dimensions="creatorContentType"),
  "tipo_dia": rep("views", dimensions="day,creatorContentType", sort="day"),
  "trafico": rep("views,estimatedMinutesWatched", dimensions="insightTrafficSourceType", sort="-views"),
  "busquedas": rep("views", dimensions="insightTrafficSourceDetail", filters="insightTrafficSourceType==YT_SEARCH", sort="-views", maxResults=30),
  "externo": rep("views", dimensions="insightTrafficSourceDetail", filters="insightTrafficSourceType==EXT_URL", sort="-views", maxResults=15),
  "paises": rep("views,estimatedMinutesWatched", dimensions="country", sort="-views", maxResults=15),
  "dispositivo": rep("views", dimensions="deviceType", sort="-views"),
  "edad_sexo": rep("viewerPercentage", dimensions="ageGroup,gender"),
  "suscrito": rep("views,estimatedMinutesWatched", dimensions="subscribedStatus"),
  "videos": rep(M, dimensions="video", sort="-views", maxResults=50),
}
ids = [r[0] for r in out["videos"].get("rows", [])]
info = {}
for i in range(0, len(ids), 50):
    r = pedir("https://www.googleapis.com/youtube/v3/videos?part=snippet,contentDetails&id=" + ",".join(ids[i:i+50]), headers=cab)
    for v in r.get("items", []):
        info[v["id"]] = {"t": v["snippet"]["title"], "f": v["snippet"]["publishedAt"][:10], "d": v["contentDetails"]["duration"]}
out["info"] = info
os.makedirs(os.path.dirname(sys.argv[1]), exist_ok=True)
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=0)
print("ok")
