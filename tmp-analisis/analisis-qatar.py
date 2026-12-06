"""Análisis puntual de visitas de Qatar AI Stocks con YouTube Analytics (pedido de Daniel, 6-dic-2026). Imprime JSON."""
import json, os, urllib.parse, urllib.request, datetime as dt
def pedir(url, data=None, h=None):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h or {}), timeout=120) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e: return {"error": e.code, "body": e.read().decode()[:500]}
t = pedir("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": os.environ["CID"], "client_secret": os.environ["CS"],
    "refresh_token": os.environ["RT"], "grant_type": "refresh_token"}).encode())["access_token"]
H = {"Authorization": f"Bearer {t}"}
fin = dt.date.today().isoformat(); ini = "2026-10-30"
def rep(**k):
    q = {"ids": "channel==MINE", "startDate": k.pop("ini", ini), "endDate": fin, **k}
    r = pedir("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(q), h=H)
    return {"cols": [c["name"] for c in r.get("columnHeaders", [])], "rows": r.get("rows", []), **({"error": r["error"], "body": r.get("body")} if "error" in r else {})}
out = {}
out["dia"] = rep(dimensions="day", metrics="views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost", sort="day")
out["video"] = rep(dimensions="video", metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,shares", sort="-views", maxResults="200")
out["trafico"] = rep(dimensions="insightTrafficSourceType", metrics="views,estimatedMinutesWatched", sort="-views")
out["trafico_dia"] = rep(dimensions="day,insightTrafficSourceType", metrics="views", sort="day", ini="2026-11-20")
out["busquedas"] = rep(dimensions="insightTrafficSourceDetail", filters="insightTrafficSourceType==YT_SEARCH", metrics="views", sort="-views", maxResults="25")
out["externo"] = rep(dimensions="insightTrafficSourceDetail", filters="insightTrafficSourceType==EXT_URL", metrics="views", sort="-views", maxResults="25")
out["pais"] = rep(dimensions="country", metrics="views,estimatedMinutesWatched", sort="-views", maxResults="15")
out["edad"] = rep(dimensions="ageGroup,gender", metrics="viewerPercentage")
out["dispositivo"] = rep(dimensions="deviceType", metrics="views")
out["tipo"] = rep(dimensions="creatorContentType", metrics="views,estimatedMinutesWatched,averageViewDuration,subscribersGained")
out["suscriptores_fuente"] = rep(dimensions="video", metrics="subscribersGained", sort="-subscribersGained", maxResults="20")
out["ctr"] = rep(dimensions="video", metrics="videoThumbnailImpressions,videoThumbnailImpressionsClickRate,views", sort="-videoThumbnailImpressions", maxResults="50")
# títulos
ids = [r[0] for r in out["video"]["rows"]][:200]; tit = {}
for i in range(0, len(ids), 50):
    r = pedir("https://www.googleapis.com/youtube/v3/videos?part=snippet,contentDetails&id=" + ",".join(ids[i:i+50]), h=H)
    for it in r.get("items", []): tit[it["id"]] = [it["snippet"]["title"], it["snippet"]["publishedAt"][:10], it["contentDetails"]["duration"]]
out["titulos"] = tit
print("JSONSTART" + json.dumps(out, ensure_ascii=False) + "JSONEND")
