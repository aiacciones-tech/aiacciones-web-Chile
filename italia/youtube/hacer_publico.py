"""Pone en la privacidad de "youtube"."privacy" del JSON (p. ej. public) un vídeo ya subido (existente.json junto al JSON, que deja
ya_subido.py) y escribe youtube.json como subir_short.py, para que Buffer y Telegram lo anuncien. Mantiene containsSyntheticMedia.
uso: python3 italia/youtube/hacer_publico.py italia/shorts/<id>/short.json"""
import json, os, sys, urllib.parse, urllib.request
spec = os.path.abspath(sys.argv[1]); D = os.path.dirname(spec); S = json.load(open(spec)); Y = S["youtube"]
ex = json.load(open(os.path.join(D, "existente.json"))); vid = ex["videoId"]; quiere = Y.get("privacy", "private")
t = json.loads(urllib.request.urlopen("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
    "client_id": os.environ["YT_IT_CLIENT_ID"], "client_secret": os.environ["YT_IT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_IT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()).read())["access_token"]
real = ex.get("privacy")
if real != quiere:
    body = json.dumps({"id": vid, "status": {"privacyStatus": quiere, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True,
                                             "embeddable": True, "publicStatsViewable": True}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request("https://www.googleapis.com/youtube/v3/videos?part=status", body,
        {"Authorization": f"Bearer {t}", "Content-Type": "application/json"}, method="PUT")).read())
    real = r["status"]["privacyStatus"]
url = f"https://youtube.com/shorts/{vid}"
json.dump({"videoId": vid, "url": url, "privacy": real, "miniatura": "no"}, open(os.path.join(D, "youtube.json"), "w"), indent=1)
print(f"Vídeo existente {url}: privacidad {real}")
