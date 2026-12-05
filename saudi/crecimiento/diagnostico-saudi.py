# Diagnóstico puntual de crecimiento (YouTube Analytics) del canal saudí. Solo lee: imprime JSON.
import json, os, urllib.parse, urllib.request, sys
def pedir(url, data=None, h=None):
    req = urllib.request.Request(url, data=data, headers=h or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e: return {"error": e.code, "body": e.read().decode()[:400]}
tok = pedir("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"],
    "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": os.environ["YT_REFRESH_TOKEN"],
    "grant_type": "refresh_token"}).encode())["access_token"]
H = {"Authorization": "Bearer " + tok}
INI, FIN = "2026-11-01", "2026-12-04"
def an(dims, mets, extra=None, ini=INI):
    p = {"ids": "channel==MINE", "startDate": ini, "endDate": FIN, "metrics": mets}
    if dims: p["dimensions"] = dims
    p.update(extra or {})
    return pedir("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(p), h=H)
out = {}
out["por_dia"] = an("day", "views,estimatedMinutesWatched,subscribersGained,subscribersLost")
out["tipo_contenido"] = an("creatorContentType", "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,comments,shares")
out["tipo_contenido_semana"] = an("creatorContentType", "views,estimatedMinutesWatched,subscribersGained", ini="2026-11-28")
out["fuentes"] = an("insightTrafficSourceType", "views,estimatedMinutesWatched")
out["fuentes_tipo"] = an("insightTrafficSourceType,creatorContentType", "views,estimatedMinutesWatched")
out["busquedas"] = an("insightTrafficSourceDetail", "views,estimatedMinutesWatched", {"filters": "insightTrafficSourceType==YT_SEARCH", "maxResults": "25", "sort": "-views"})
out["busq_short"] = an("insightTrafficSourceDetail", "views", {"filters": "insightTrafficSourceType==YT_SEARCH;creatorContentType==shorts", "maxResults": "25", "sort": "-views"})
out["paises_tipo"] = an("country,creatorContentType", "views,subscribersGained", {"sort": "-views", "maxResults": "20"})
out["sugeridos"] = an("insightTrafficSourceDetail", "views", {"filters": "insightTrafficSourceType==RELATED_VIDEO", "maxResults": "20", "sort": "-views"})
out["externos"] = an("insightTrafficSourceDetail", "views", {"filters": "insightTrafficSourceType==EXT_URL", "maxResults": "20", "sort": "-views"})
out["paises"] = an("country", "views,estimatedMinutesWatched,subscribersGained", {"sort": "-views", "maxResults": "15"})
out["suscrito"] = an("subscribedStatus", "views,estimatedMinutesWatched")
out["dispositivo"] = an("deviceType", "views")
out["edad_genero"] = an("ageGroup,gender", "viewerPercentage")
out["playlists"] = an("playlist", "views,estimatedMinutesWatched", {"sort": "-views", "maxResults": "20"})
out["videos"] = an("video", "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,comments,shares", {"sort": "-views", "maxResults": "200"}, ini="2026-10-01")
# títulos y fechas
ch = pedir("https://www.googleapis.com/youtube/v3/channels?part=contentDetails,statistics&mine=true", h=H)
out["canal"] = ch.get("items", [{}])[0].get("statistics") if "items" in ch else ch
up = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
ids, tk = [], ""
while True:
    r = pedir("https://www.googleapis.com/youtube/v3/playlistItems?" + urllib.parse.urlencode({"part": "contentDetails", "playlistId": up, "maxResults": 50, "pageToken": tk}), h=H)
    ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
    tk = r.get("nextPageToken")
    if not tk: break
vids = {}
for i in range(0, len(ids), 50):
    r = pedir("https://www.googleapis.com/youtube/v3/videos?" + urllib.parse.urlencode({"part": "snippet,contentDetails,statistics,status", "id": ",".join(ids[i:i+50])}), h=H)
    for v in r.get("items", []):
        vids[v["id"]] = {"t": v["snippet"]["title"], "pub": v["snippet"]["publishedAt"][:16], "dur": v["contentDetails"]["duration"],
                         "views": v["statistics"].get("viewCount"), "priv": v["status"]["privacyStatus"]}
out["lista"] = vids
# retención de los 5 largos más vistos
top = [r[0] for r in out["videos"].get("rows", []) if vids.get(r[0], {}).get("dur", "PT0S").find("M") >= 0][:5]
out["retencion"] = {v: an("elapsedVideoTimeRatio", "audienceWatchRatio,relativeRetentionPerformance", {"filters": f"video=={v};audienceType==ORGANIC"}) for v in top}
os.makedirs("diag", exist_ok=True)
json.dump(out, open("diag/diag.json", "w"), ensure_ascii=False)
print("ok", len(vids), "vídeos")
