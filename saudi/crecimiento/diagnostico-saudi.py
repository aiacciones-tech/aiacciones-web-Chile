# Diagnóstico puntual (solo lectura): ¿la bajada de vistas de diciembre es estacional o por el enlace de afiliado (desde 2026-12-11)?
import json, os, re, datetime as dt, urllib.parse, urllib.request
def pedir(url, data=None, h=None):
    req = urllib.request.Request(url, data=data, headers=h or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e: return {"error": e.code, "body": e.read().decode()[:300]}
tok = pedir("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"],
    "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]
H = {"Authorization": "Bearer " + tok}; out = {}
A = "https://youtubeanalytics.googleapis.com/v2/reports?"
def ana(**p):
    p.setdefault("ids", "channel==MINE"); return pedir(A + urllib.parse.urlencode(p), h=H)
FIN = (dt.date.today() - dt.timedelta(days=1)).isoformat()
out["fin"] = FIN
out["diario_tipo"] = ana(startDate="2026-11-01", endDate=FIN, metrics="views,estimatedMinutesWatched,subscribersGained", dimensions="day,creatorContentType")
out["diario_fuente"] = ana(startDate="2026-11-20", endDate=FIN, metrics="views", dimensions="day,insightTrafficSourceType")
for nom, a, b in (("antes", "2026-11-27", "2026-12-10"), ("despues", "2026-12-11", FIN)):
    out["paises_shorts_" + nom] = ana(startDate=a, endDate=b, metrics="views,averageViewPercentage", dimensions="country", filters="creatorContentType==SHORTS", sort="-views", maxResults=10)
    out["shorts_total_" + nom] = ana(startDate=a, endDate=b, metrics="views,averageViewPercentage,averageViewDuration,likes,subscribersGained", filters="creatorContentType==SHORTS")
# Vídeos subidos (Data API)
D = "https://www.googleapis.com/youtube/v3/"
vids, pt = [], ""
while True:
    r = pedir(D + "playlistItems?" + urllib.parse.urlencode({"part": "contentDetails", "playlistId": "UU96vi2MiZS7PND6f7zQb0ow", "maxResults": 50, "pageToken": pt}), h=H)
    vids += [i["contentDetails"]["videoId"] for i in r.get("items", []) if i["contentDetails"].get("videoPublishedAt", "") >= "2026-11-20"]
    pt = r.get("nextPageToken")
    if not pt or not r.get("items") or r["items"][-1]["contentDetails"].get("videoPublishedAt", "") < "2026-11-20": break
info = {}
for i in range(0, len(vids), 50):
    r = pedir(D + "videos?" + urllib.parse.urlencode({"part": "snippet,contentDetails,statistics", "id": ",".join(vids[i:i+50])}), h=H)
    for it in r.get("items", []):
        dur = it["contentDetails"]["duration"]; m = re.match(r"PT(?:(\d+)M)?(?:(\d+)S)?$", dur)
        seg = (int(m.group(1) or 0) * 60 + int(m.group(2) or 0)) if m else 9999
        info[it["id"]] = {"t": it["snippet"]["title"][:70], "pub": it["snippet"]["publishedAt"], "seg": seg,
            "afiliado": "aiacciones.es/saudi" in it["snippet"].get("description", ""), "vistas_tot": int(it["statistics"].get("viewCount", 0))}
for v, d in info.items():
    if d["seg"] > 180: continue
    p = d["pub"][:10]; f = min((dt.date.fromisoformat(p) + dt.timedelta(days=3)).isoformat(), FIN)
    r = ana(startDate=p, endDate=f, metrics="views,averageViewPercentage", filters="video==" + v)
    d["v4d"] = (r["rows"][0] if r["rows"] else [0, 0]) if "rows" in r else r
    r = ana(startDate=p, endDate=f, metrics="views", dimensions="insightTrafficSourceType", filters="video==" + v)
    d["fuentes4d"] = {x[0]: x[1] for x in r.get("rows", [])}
out["videos"] = info
os.makedirs("diag", exist_ok=True); json.dump(out, open("diag/diag.json", "w"), ensure_ascii=False); print(json.dumps(out)[:2000])
