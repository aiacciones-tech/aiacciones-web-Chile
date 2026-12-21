"""Sube un Short o un vídeo horizontal de AI Azioni Italia, marcado como contenido sintético (presentador virtual Luca).
uso: python3 italia/youtube/subir_short.py italia/shorts/<id>/short.json   (o «verificar»: solo comprueba el token)
Título, descripción y etiquetas salen de la clave "youtube" del JSON; "privacy" (private/unlisted/public) es opcional
y por defecto private. Si hay miniatura.png junto al JSON se pone como miniatura. Deja youtube.json (videoId, URL y
privacidad real) junto al JSON. Credenciales: YT_IT_CLIENT_ID, YT_IT_CLIENT_SECRET,
YT_IT_REFRESH_TOKEN. Solo biblioteca estándar; no imprime ningún secreto."""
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
    datos = urllib.parse.urlencode({"client_id": os.environ["YT_IT_CLIENT_ID"], "client_secret": os.environ["YT_IT_CLIENT_SECRET"],
                                    "refresh_token": os.environ["YT_IT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    _, cuerpo = pedir("https://oauth2.googleapis.com/token", datos, {"Content-Type": "application/x-www-form-urlencoded"})
    return json.loads(cuerpo)["access_token"]


def canal(t):
    _, cuerpo = pedir(f"{API}/youtube/v3/channels?part=snippet&mine=true", headers={"Authorization": f"Bearer {t}"})
    items = json.loads(cuerpo).get("items", [])
    titulo = items[0]["snippet"]["title"] if items else ""
    print(f"Canal: {titulo or 'ninguno'}")
    return "itali" in titulo.lower()


if sys.argv[1:] == ["verificar"]:  # verifica-italia.yml: solo dice a qué canal apunta el token
    sys.exit(0 if canal(token()) else "El token no apunta a un canal con «Itali» en el nombre.")
spec = os.path.abspath(sys.argv[1]); S = json.load(open(spec)); Y = S["youtube"]
video = os.path.join(os.path.dirname(spec), S["out"])
t = token()
if not canal(t):
    sys.exit("El token no apunta al canal de AI Azioni Italia: no se sube nada.")
cuerpo = json.dumps({
    "snippet": {"title": Y["title"][:100], "description": Y["description"], "tags": Y.get("tags", []),
                "categoryId": "27", "defaultLanguage": "it", "defaultAudioLanguage": "it"},
    "status": {"privacyStatus": Y.get("privacy", "private"), "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True},
}).encode()
cab, _ = pedir(f"{API}/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", cuerpo,
               {"Authorization": f"Bearer {t}", "Content-Type": "application/json; charset=UTF-8",
                "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(os.path.getsize(video))})
destino = cab.get("Location") or cab.get("location")
with open(video, "rb") as f:
    _, r = pedir(destino, f.read(), {"Content-Type": "video/mp4"}, "PUT")
v = json.loads(r); st = v.get("status", {}); vid = v["id"]
corto = S.get("formato", "short" if "shorts" in spec else "video") == "short"
url = f"https://youtube.com/shorts/{vid}" if corto else f"https://www.youtube.com/watch?v={vid}"
mini_res = "no"
mini = os.path.join(os.path.dirname(spec), "miniatura.png")
if os.path.exists(mini):
    req = urllib.request.Request(f"{API}/upload/youtube/v3/thumbnails/set?videoId={vid}", open(mini, "rb").read(),
                                 {"Authorization": f"Bearer {t}", "Content-Type": "image/png"})
    try:
        urllib.request.urlopen(req, timeout=120); mini_res = "si"
    except urllib.error.HTTPError as e:
        # Las miniaturas propias requieren canal verificado; el vídeo queda subido igual.
        mini_res = f"error {e.code}: {e.read().decode('utf-8', 'replace')[:300]}"
# YouTube deja en privado los vídeos de proyectos de API sin auditar: se informa la privacidad real.
json.dump({"videoId": vid, "url": url, "privacy": st.get("privacyStatus"), "miniatura": mini_res},
          open(os.path.join(os.path.dirname(spec), "youtube.json"), "w"), indent=1)
print(f"Vídeo subido: {url} (privacidad pedida {Y.get('privacy', 'private')}, real {st.get('privacyStatus')}, "
      f"contenido sintético {st.get('containsSyntheticMedia')}, miniatura {mini_res})")
with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a") as f:
    f.write(f"Subido: {url} (privacidad {st.get('privacyStatus')}, miniatura {mini_res})\n")
