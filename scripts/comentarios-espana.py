"""Comentario con el enlace a la página de herramientas en cada vídeo nuevo de @AIAccionesEspaña (Daniel, 6-dic-2026).

La API de YouTube no permite fijar comentarios: se publica el comentario y, si Daniel quiere, lo fija a mano en YouTube Studio.
Publicar comentarios exige un token con el permiso youtube.force-ssl (secreto YT_ES_COMENTARIOS_REFRESH_TOKEN); sin él, el script
avisa y sale sin error. No guarda estado: antes de comentar mira si el canal ya comentó el enlace en ese vídeo.

  python3 scripts/comentarios-espana.py [probar]
Cuota: ~2 unidades por vídeo revisado y 50 por comentario publicado.
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

API = "https://www.googleapis.com/youtube/v3/"
DESDE = datetime(2026, 12, 6, tzinfo=timezone.utc)  # solo vídeos nuevos (desde la petición de Daniel)
DIAS = 3  # cuántos días atrás se revisan
URL = "https://aiacciones.es/herramientas/?utm_source=youtube&utm_medium=comentario&utm_campaign=herramientas"
TEXTO = (f"🛠️ Las herramientas que usamos (TradingView y Stock Analysis): {URL}\n"
         "Enlace de afiliado: si contratas un plan de pago desde ahí, recibimos una comisión sin coste extra para ti. "
         "Contenido informativo, no es una recomendación de inversión.")


def token():
    rt = os.environ.get("YT_REFRESH_TOKEN", "")
    if not rt:
        print("Falta el secreto YT_ES_COMENTARIOS_REFRESH_TOKEN (token con youtube.force-ssl): no se comenta."); sys.exit(0)
    datos = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                    "refresh_token": rt, "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", datos), timeout=60) as r:
        return json.loads(r.read())["access_token"]


def api(t, ruta, cuerpo=None):
    req = urllib.request.Request(API + ruta, data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
                                 headers={"Authorization": f"Bearer {t}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return {"error": e.code, "texto": e.read().decode("utf-8", "replace")[:400]}


def main():
    probar = len(sys.argv) > 1 and sys.argv[1] == "probar"
    t = token()
    canal = api(t, "channels?part=contentDetails&mine=true")
    if "error" in canal:
        sys.exit(f"Error al leer el canal: {canal}")
    canal = canal["items"][0]; cid = canal["id"]
    subidas = canal["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in api(t, f"playlistItems?part=contentDetails&maxResults=25&playlistId={subidas}").get("items", [])]
    limite = max(DESDE, datetime.now(timezone.utc) - timedelta(days=DIAS))
    vids = api(t, "videos?part=snippet,status&id=" + ",".join(ids)).get("items", []) if ids else []
    for v in vids:
        pub = datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
        if pub < limite or v["status"].get("privacyStatus") != "public":
            continue
        hilos = api(t, f"commentThreads?part=snippet&maxResults=100&videoId={v['id']}")
        if "error" in hilos:
            print(f"{v['id']}: no se pueden leer los comentarios ({hilos['error']}), se salta"); continue
        ya = any(h["snippet"]["topLevelComment"]["snippet"].get("authorChannelId", {}).get("value") == cid
                 and "aiacciones.es/herramientas" in h["snippet"]["topLevelComment"]["snippet"].get("textOriginal", "")
                 for h in hilos.get("items", []))
        if ya:
            continue
        if probar:
            print(f"comentaría en {v['id']} «{v['snippet']['title'][:60]}»"); continue
        r = api(t, "commentThreads?part=snippet", {"snippet": {"videoId": v["id"], "topLevelComment": {"snippet": {"textOriginal": TEXTO}}}})
        if "error" in r:
            if r["error"] == 403 and "insufficient" in r["texto"].lower():
                sys.exit("El token no tiene el permiso youtube.force-ssl: hay que crearlo de nuevo (ver espana/crecimiento-youtube.md).")
            print(f"{v['id']}: no se pudo comentar ({r['error']}: {r['texto'][:200]})"); continue
        print(f"comentado {v['id']} «{v['snippet']['title'][:60]}»")


if __name__ == "__main__":
    main()
