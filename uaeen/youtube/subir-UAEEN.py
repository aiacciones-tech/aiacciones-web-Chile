"""Subidor del canal en inglés UAE Stocks & Dividends (@UAEDividends, código uaeen). Lo usa .github/workflows/youtube-UAEEN.yml.

Reutiliza las funciones de scripts/youtube.py (sin cambiarlo) y añade, solo para este canal:
  - Comprobación del canal ANTES de subir: si el token no es del canal UAE Stocks & Dividends, no sube nada
    (para no publicar nunca en @AIStocksUAE ni en otro canal por error). Si existe la variable YT_UAEEN_CHANNEL_ID,
    se compara el ID; si no, el título del canal.
  - Idioma inglés, categoría Education (27), contenido sintético declarado (containsSyntheticMedia) y la línea de
    aviso de IA en la descripción si falta.
  - Privado por defecto si meta.json no dice otra cosa.

Cada vídeo es una carpeta cola-uaeen/<slug>/ de la rama youtube-cola con video.mp4, miniatura.png (opcional) y meta.json:
  {"title": "...", "description": "...", "tags": [...], "privacy": "private"}
En la descripción, {video:<otro-slug>} se reemplaza por el enlace del vídeo ya subido (Short que enlaza al largo).
Al subir escribe resultado.json (videoId, url, privacidad real, miniatura) y no vuelve a subir esa carpeta.

  python3 uaeen/youtube/subir-UAEEN.py verificar            # token de subida + canal, token de estadísticas, Azure
  python3 uaeen/youtube/subir-UAEEN.py subir <cola-uaeen>    # sube lo pendiente
  python3 uaeen/youtube/subir-UAEEN.py miniaturas <cola-uaeen> [filtro]

Variables de entorno (secretos _UAEEN, ver uaeen/README.md): YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (subida),
opcionales YT_STATS_REFRESH_TOKEN, AZURE_SPEECH_KEY, AZURE_SPEECH_REGION, YT_UAEEN_CHANNEL_ID. Solo biblioteca estándar.
"""
import importlib.util, json, os, sys, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_spec = importlib.util.spec_from_file_location("yt_comun", os.path.join(RAIZ, "scripts", "youtube.py"))
yt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(yt)
API = yt.API

TITULOS_OK = ("UAE Stocks & Dividends", "UAE Stocks and Dividends")
AVISO_IA = ("🤖 This video is produced with AI: the voice is synthetic and the analysis is checked against "
            "official sources (DFM, ADX and company filings). Not investment advice.")
VOZ = "en-GB-RyanNeural"


def token_con(refresh):
    """Access token y permisos de un refresh token (mismo cliente OAuth)."""
    datos = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": refresh, "grant_type": "refresh_token"}).encode()
    _, _, cuerpo = yt.pedir("https://oauth2.googleapis.com/token", datos,
                            {"Content-Type": "application/x-www-form-urlencoded"})
    r = json.loads(cuerpo)
    return r["access_token"], set(r.get("scope", "").split())


def canal(t):
    _, _, cuerpo = yt.pedir(f"{API}/youtube/v3/channels?part=snippet,statistics&mine=true",
                            headers={"Authorization": f"Bearer {t}"})
    items = json.loads(cuerpo).get("items", [])
    if not items:
        sys.exit("Las credenciales funcionan, pero esa cuenta no tiene canal de YouTube (¿elegiste la cuenta de marca correcta?).")
    return items[0]


def comprobar_canal(c):
    """Para el programa si el canal no es UAE Stocks & Dividends."""
    esperado = os.environ.get("YT_UAEEN_CHANNEL_ID", "").strip()
    titulo = c["snippet"]["title"].strip()
    if esperado:
        ok = c["id"] == esperado
    else:
        ok = titulo in TITULOS_OK
    if not ok:
        sys.exit(f"ALTO: el token es del canal \"{titulo}\" ({c['id']}), no de UAE Stocks & Dividends. No se sube nada. "
                 "Saca de nuevo YT_UAEEN_REFRESH_TOKEN eligiendo el canal correcto en el OAuth Playground.")
    return c


def verificar():
    errores = 0
    t, permisos = token_con(os.environ["YT_REFRESH_TOKEN"])
    c = comprobar_canal(canal(t))
    print(f"OK subida: canal \"{c['snippet']['title']}\" ({c['id']}), {c['statistics'].get('videoCount', '?')} vídeos, "
          f"{c['statistics'].get('subscriberCount', '?')} suscriptores.")
    print(f"   Permisos del token de subida: {' '.join(sorted(permisos)) or '?'}")
    print(f"   Guarda {c['id']} como variable YT_UAEEN_CHANNEL_ID (Settings > Secrets and variables > Actions > Variables).")

    stats = os.environ.get("YT_STATS_REFRESH_TOKEN", "").strip()
    if not stats:
        print("FALTA YT_UAEEN_STATS_REFRESH_TOKEN: sin estadísticas de YouTube Analytics.")
    else:
        ts, ps = token_con(stats)
        cs = canal(ts)
        if cs["id"] != c["id"]:
            print(f"ERROR estadísticas: el token es del canal \"{cs['snippet']['title']}\", no del mismo que el de subida.")
            errores += 1
        else:
            fin = date.today(); ini = fin - timedelta(days=28)
            q = urllib.parse.urlencode({"ids": "channel==MINE", "startDate": ini.isoformat(), "endDate": fin.isoformat(),
                                        "metrics": "views,estimatedMinutesWatched,subscribersGained"})
            _, _, r = yt.pedir(f"https://youtubeanalytics.googleapis.com/v2/reports?{q}",
                               headers={"Authorization": f"Bearer {ts}"})
            filas = json.loads(r).get("rows") or [[0, 0, 0]]
            print(f"OK estadísticas (Analytics, 28 días): {filas[0][0]} vistas, {filas[0][1]} minutos vistos, "
                  f"{filas[0][2]} suscriptores ganados. Permisos: {' '.join(sorted(ps))}")

    clave = os.environ.get("AZURE_SPEECH_KEY", "").strip()
    region = os.environ.get("AZURE_SPEECH_REGION", "").strip() or "westeurope"
    if not clave:
        print("FALTA AZURE_SPEECH_KEY_UAEEN: sin voz en inglés.")
    else:
        try:
            _, _, r = yt.pedir(f"https://{region}.tts.speech.microsoft.com/cognitiveservices/voices/list",
                               headers={"Ocp-Apim-Subscription-Key": clave})
            voces = {v.get("ShortName") for v in json.loads(r)}
            print(f"OK Azure ({region}): voz {VOZ} {'disponible' if VOZ in voces else 'NO disponible'}.")
        except SystemExit as e:
            print(f"ERROR Azure ({region}): {e}")
            errores += 1
    if errores:
        sys.exit(1)


def con_aviso(texto):
    if "produced with AI" in texto or "synthetic" in texto.lower():
        return texto
    nuevo = texto.rstrip() + "\n\n" + AVISO_IA
    return nuevo if len(nuevo.encode()) <= 5000 else texto


def subir_uno(t, carpeta):
    meta = json.load(open(os.path.join(carpeta, "meta.json"), encoding="utf-8"))
    desc = con_aviso(yt.enlazar(meta.get("description", ""), os.path.dirname(carpeta)))
    video = os.path.join(carpeta, "video.mp4")
    idioma = meta.get("language", "en")
    cuerpo = json.dumps({
        "snippet": {"title": meta["title"][:100], "description": desc[:5000], "tags": meta.get("tags", []),
                    "categoryId": str(meta.get("categoryId", "27")),
                    "defaultLanguage": idioma, "defaultAudioLanguage": meta.get("audioLanguage", "en-GB")},
        "status": {"privacyStatus": meta.get("privacy", "private"), "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": True},
    }).encode()
    _, cab, _ = yt.pedir(f"{API}/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                         cuerpo, {"Authorization": f"Bearer {t}", "Content-Type": "application/json; charset=UTF-8",
                                  "X-Upload-Content-Type": "video/mp4",
                                  "X-Upload-Content-Length": str(os.path.getsize(video))})
    destino = cab.get("Location") or cab.get("location")
    with open(video, "rb") as f:
        _, _, r = yt.pedir(destino, f.read(), {"Content-Type": "video/mp4"}, "PUT")
    subido = json.loads(r)
    vid = subido["id"]
    res = {"videoId": vid, "url": f"https://www.youtube.com/watch?v={vid}",
           "privacy": subido.get("status", {}).get("privacyStatus", meta.get("privacy", "private")),
           "subido": datetime.now(timezone.utc).isoformat(timespec="seconds"), "miniatura": "no"}
    mini = os.path.join(carpeta, "miniatura.png")
    if os.path.exists(mini):
        res["miniatura"] = yt.poner_miniatura(t, vid, mini)
    json.dump(res, open(os.path.join(carpeta, "resultado.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{os.path.basename(carpeta)}: {res['url']} ({res['privacy']}, miniatura {res['miniatura']})")


def subir(base):
    if not os.path.isdir(base):
        print(f"No existe {base}: nada que subir."); return
    pendientes = sorted(os.path.join(base, d) for d in os.listdir(base)
                        if os.path.exists(os.path.join(base, d, "meta.json"))
                        and not os.path.exists(os.path.join(base, d, "resultado.json")))
    if not pendientes:
        print("No hay vídeos pendientes."); return
    t, _ = token_con(os.environ["YT_REFRESH_TOKEN"])
    comprobar_canal(canal(t))
    for c in pendientes:
        subir_uno(t, c)


def miniaturas(base, filtro=""):
    t, _ = token_con(os.environ["YT_REFRESH_TOKEN"])
    comprobar_canal(canal(t))
    yt.miniaturas(base, filtro)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "verificar"
    if modo == "verificar":
        verificar()
    elif modo == "miniaturas":
        miniaturas(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")
    elif modo == "subir":
        subir(sys.argv[2] if len(sys.argv) > 2 else "cola-uaeen")
    else:
        sys.exit(f"Modo desconocido: {modo}")
