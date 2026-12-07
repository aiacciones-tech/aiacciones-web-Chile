"""Sube un Short de AI Acciones México como PRIVADO y marcado como contenido sintético (presentador virtual Mateo).
uso: python3 mexico/youtube/subir_short.py mexico/shorts/<id>/short.json
Título, descripción y etiquetas salen de la clave "youtube" del JSON. Credenciales: YT_MX_CLIENT_ID, YT_MX_CLIENT_SECRET,
YT_MX_REFRESH_TOKEN. Solo biblioteca estándar; no imprime ningún secreto."""
import json, os, sys, urllib.error, urllib.parse, urllib.request

API = "https://www.googleapis.com"


def pedir(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"Error HTTP {e.code} en {url.split('?')[0]}: {e.read().decode('utf-8', 'replace')[:800]}")


def token():
    datos = urllib.parse.urlencode({"client_id": os.environ["YT_MX_CLIENT_ID"], "client_secret": os.environ["YT_MX_CLIENT_SECRET"],
                                    "refresh_token": os.environ["YT_MX_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    _, cuerpo = pedir("https://oauth2.googleapis.com/token", datos, {"Content-Type": "application/x-www-form-urlencoded"})
    return json.loads(cuerpo)["access_token"]


def canal(t):
    _, cuerpo = pedir(f"{API}/youtube/v3/channels?part=snippet&mine=true", headers={"Authorization": f"Bearer {t}"})
    items = json.loads(cuerpo).get("items", [])
    titulo = items[0]["snippet"]["title"] if items else ""
    print(f"Canal: {titulo or 'ninguno'}")
    return "xico" in titulo.lower()


spec = os.path.abspath(sys.argv[1]); S = json.load(open(spec)); Y = S["youtube"]
video = os.path.join(os.path.dirname(spec), S["out"])
t = token()
if not canal(t):
    sys.exit("El token no apunta al canal de AI Acciones México: no se sube nada.")
cuerpo = json.dumps({
    "snippet": {"title": Y["title"][:100], "description": Y["description"], "tags": Y.get("tags", []),
                "categoryId": "27", "defaultLanguage": "es-419", "defaultAudioLanguage": "es-419"},
    "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True},
}).encode()
cab, _ = pedir(f"{API}/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", cuerpo,
               {"Authorization": f"Bearer {t}", "Content-Type": "application/json; charset=UTF-8",
                "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(os.path.getsize(video))})
destino = cab.get("Location") or cab.get("location")
with open(video, "rb") as f:
    _, r = pedir(destino, f.read(), {"Content-Type": "video/mp4"}, "PUT")
v = json.loads(r); st = v.get("status", {})
print(f"Vídeo subido: https://youtube.com/shorts/{v['id']} (privacidad {st.get('privacyStatus')}, "
      f"contenido sintético {st.get('containsSyntheticMedia')})")
with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a") as f:
    f.write(f"Short subido como privado: https://youtube.com/shorts/{v['id']}\n")
