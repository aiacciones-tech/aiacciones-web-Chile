"""Estadísticas (solo lectura) de AI Acciones México: YouTube Data + Analytics, Buffer y Telegram. No imprime secretos."""
import json, os, urllib.parse, urllib.request, urllib.error
from datetime import date, timedelta

def pedir(url, datos=None, cab=None):
    req = urllib.request.Request(url, datos, cab or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"_error": e.code, "_cuerpo": e.read().decode("utf-8", "replace")[:600]}

def seccion(t): print(f"\n===== {t} =====")

# ---------- YouTube ----------
seccion("YOUTUBE")
tok = pedir("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
    "client_id": os.environ["YT_MX_CLIENT_ID"], "client_secret": os.environ["YT_MX_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_MX_STATS_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode(),
    {"Content-Type": "application/x-www-form-urlencoded"})
if "access_token" not in tok:
    print("Token de estadísticas falló:", tok.get("_error"), tok.get("_cuerpo", "")[:200])
else:
    print("Alcances del token:", tok.get("scope"))
    H = {"Authorization": "Bearer " + tok["access_token"]}
    g = lambda ruta, **p: pedir("https://www.googleapis.com/youtube/v3/" + ruta + "?" + urllib.parse.urlencode(p), cab=H)
    ch = g("channels", part="snippet,statistics,contentDetails", mine="true")
    if "items" not in ch or not ch["items"]:
        print("channels:", json.dumps(ch)[:500])
    else:
        c = ch["items"][0]
        print("Canal:", c["snippet"]["title"], c["id"], c["snippet"].get("customUrl"))
        print("Estadísticas:", json.dumps(c["statistics"]))
        up = c["contentDetails"]["relatedPlaylists"]["uploads"]
        ids, tok_p = [], None
        while True:
            p = {"part": "contentDetails", "playlistId": up, "maxResults": 50}
            if tok_p: p["pageToken"] = tok_p
            r = g("playlistItems", **p)
            ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
            tok_p = r.get("nextPageToken")
            if not tok_p: break
        if ids:
            v = g("videos", part="snippet,statistics,contentDetails,status", id=",".join(ids[:50]))
            print("Vídeos (%d):" % len(ids))
            for x in v.get("items", []):
                s = x["statistics"]
                print(f"  {x['id']} | {x['status']['privacyStatus']} | {x['contentDetails']['duration']} | "
                      f"vistas {s.get('viewCount')} | likes {s.get('likeCount')} | coment {s.get('commentCount')} | "
                      f"{x['snippet']['publishedAt'][:16]} | {x['snippet']['title']}")
    hoy = date.today()
    a = lambda **p: pedir("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(
        dict(ids="channel==MINE", startDate="2026-12-01", endDate=str(hoy), **p)), cab=H)
    m = "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost,likes,shares"
    for nombre, p in [("Analytics total", dict(metrics=m)),
                      ("Analytics por día", dict(metrics="views,estimatedMinutesWatched,subscribersGained", dimensions="day", sort="day")),
                      ("Analytics por vídeo", dict(metrics=m, dimensions="video", sort="-views", maxResults=50)),
                      ("Analytics por país", dict(metrics="views,estimatedMinutesWatched", dimensions="country", sort="-views", maxResults=10)),
                      ("Analytics fuentes de tráfico", dict(metrics="views", dimensions="insightTrafficSourceType", sort="-views"))]:
        r = a(**p)
        print(f"{nombre}:", json.dumps({"cols": [h["name"] for h in r.get("columnHeaders", [])], "filas": r.get("rows")} if "_error" not in r else r, ensure_ascii=False)[:6000])
        if nombre == "Analytics por día" and r.get("rows"):
            fin = date.fromisoformat(r["rows"][-1][0]); ini = fin - timedelta(days=6)
            for n2, p2 in [("SEMANA total", dict(metrics=m)), ("SEMANA por vídeo", dict(metrics=m, dimensions="video", sort="-views", maxResults=50)),
                           ("SEMANA fuentes", dict(metrics="views", dimensions="insightTrafficSourceType", sort="-views"))]:
                r2 = pedir("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(
                    dict(ids="channel==MINE", startDate=str(ini), endDate=str(fin), **p2)), cab=H)
                print(f"{n2} {ini}..{fin}:", json.dumps(r2.get("rows", r2), ensure_ascii=False)[:6000])

# ---------- Buffer ----------
seccion("BUFFER")
bt = os.environ.get("BUFFER_MX_TOKEN")
if bt:
    bq = lambda q: pedir("https://api.buffer.com", json.dumps({"query": q}).encode(),
                         {"Content-Type": "application/json", "Authorization": "Bearer " + bt})
    t = bq('query { __type(name: "Channel") { fields { name } } }')
    campos = [f["name"] for f in (((t.get("data") or {}).get("__type") or {}).get("fields") or [])]
    print("Campos de Channel:", campos)
    orgs = bq("query { account { organizations { id } } }")
    for o in (((orgs.get("data") or {}).get("account") or {}).get("organizations") or []):
        extra = [c for c in campos if any(k in c.lower() for k in ("follow", "fan", "stat", "metric", "audience"))]
        q = 'query { channels(input: {organizationId: "%s"}) { id name service %s } }' % (o["id"], " ".join(extra))
        r = bq(q)
        print("Canales:", json.dumps(r, ensure_ascii=False)[:1500])
        if "errors" in r and extra:
            print("Reintento sin campos extra:", json.dumps(bq('query { channels(input: {organizationId: "%s"}) { id name service } }' % o["id"]), ensure_ascii=False)[:800])

# ---------- Telegram ----------
seccion("TELEGRAM")
tt = os.environ.get("TELEGRAM_MX_BOT_TOKEN")
if tt:
    for chat in ("-1005794606422", "@aiaccionesmexico"):
        r = pedir(f"https://api.telegram.org/bot{tt}/getChatMemberCount?chat_id={urllib.parse.quote(chat)}")
        print(chat, "miembros:", r.get("result"), "" if r.get("ok") else r)
