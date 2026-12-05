# Diagnóstico puntual (solo lectura): ¿da la API de Analytics impresiones y CTR de miniatura por día?
import json, os, urllib.parse, urllib.request
def pedir(url, data=None, h=None):
    req = urllib.request.Request(url, data=data, headers=h or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e: return {"error": e.code, "body": e.read().decode()[:300]}
tok = pedir("https://oauth2.googleapis.com/token", urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"],
    "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode())["access_token"]
H = {"Authorization": "Bearer " + tok}; out = {}
for m in ("views,videoThumbnailImpressions,videoThumbnailImpressionsClickRate",):
    for v in ("EbnnTdZey-4", "VnTkQrNx1mU"):
        out[v] = pedir("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode({"ids": "channel==MINE", "startDate": "2026-11-24", "endDate": "2026-12-04", "metrics": m, "dimensions": "day", "filters": "video==" + v}), h=H)
out["canal"] = pedir("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode({"ids": "channel==MINE", "startDate": "2026-11-01", "endDate": "2026-12-04", "metrics": "videoThumbnailImpressions,videoThumbnailImpressionsClickRate,views", "dimensions": "creatorContentType"}), h=H)
os.makedirs("diag", exist_ok=True); json.dump(out, open("diag/diag.json", "w"), ensure_ascii=False); print(json.dumps(out)[:3000])
