"""Comprueba el token de estadísticas de AI Azioni Italia (YT_IT_STATS_REFRESH_TOKEN): a qué canal apunta y si la YouTube Analytics API
responde. Solo lectura; no imprime secretos. uso: python3 italia/youtube/verificar_stats.py"""
import datetime, json, os, sys, urllib.error, urllib.parse, urllib.request


def pedir(url, data=None, headers=None):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers or {}), timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"Error HTTP {e.code} en {url.split('?')[0]}: {e.read().decode('utf-8', 'replace')[:600]}")


falta = [k for k in ("YT_IT_CLIENT_ID", "YT_IT_CLIENT_SECRET", "YT_IT_STATS_REFRESH_TOKEN") if not os.environ.get(k)]
if falta:
    sys.exit("Faltan los secretos: " + ", ".join(falta))
t = pedir("https://oauth2.googleapis.com/token", urllib.parse.urlencode({
    "client_id": os.environ["YT_IT_CLIENT_ID"], "client_secret": os.environ["YT_IT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_IT_STATS_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode(),
    {"Content-Type": "application/x-www-form-urlencoded"})
print("Permisos del token:", t.get("scope"))
h = {"Authorization": f"Bearer {t['access_token']}"}
items = pedir("https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&mine=true", headers=h).get("items", [])
if not items:
    sys.exit("El token no tiene canal de YouTube.")
c = items[0]; print(f"Canal: {c['snippet']['title']} ({c['id']}), suscriptores {c['statistics'].get('subscriberCount')}")
if "itali" not in c["snippet"]["title"].lower():
    sys.exit("El token no apunta al canal de AI Azioni Italia.")
hoy = datetime.date.today()
r = pedir("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode({
    "ids": "channel==MINE", "startDate": str(hoy - datetime.timedelta(days=28)), "endDate": str(hoy), "metrics": "views,subscribersGained"}), headers=h)
print("YouTube Analytics API responde:", r.get("rows"))
