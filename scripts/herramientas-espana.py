"""Añade la línea de la página de herramientas (aiacciones.es/herramientas/) a los vídeos YA publicados de @AIAccionesEspaña.

Regla permanente de Daniel (6-dic-2026): todos los vídeos de España llevan esa línea («con enlaces de afiliado»). Los nuevos la
reciben al encolar (espana/enlaces_cola.py); este script arregla los antiguos y, como corre cada día, cualquiera que se haya escapado.

Cuota de la API: cada cambio de vídeo cuesta 50 unidades (de 10.000 al día, compartidas con las subidas, que cuestan 1.600).
Por eso corre a las 07:45 UTC, después del segundo Short (07:30 UTC) y antes de que la cuota se reinicie (08:00 UTC), y gasta como
máximo LIMITE cambios. Si YouTube dice que se acabó la cuota, para sin error y sigue al día siguiente.

  python3 scripts/herramientas-espana.py probar          # cuenta cuántos faltan y muestra un ejemplo, sin cambiar nada
  python3 scripts/herramientas-espana.py aplicar [LIMITE] # cambia hasta LIMITE vídeos (por defecto 80)
Credenciales: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (los de España, como youtube-espana.yml).
"""
import importlib.util, json, os, sys, urllib.error, urllib.parse, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


yt = cargar("youtube", os.path.join(RAIZ, "scripts", "youtube.py"))
enl = cargar("enlaces_cola", os.path.join(RAIZ, "espana", "enlaces_cola.py"))
API = "https://www.googleapis.com/youtube/v3/"


class SinCuota(Exception):
    pass


def api(t, ruta, cuerpo=None, metodo=None):
    req = urllib.request.Request(API + ruta, data=json.dumps(cuerpo).encode() if cuerpo is not None else None, method=metodo,
                                 headers={"Authorization": f"Bearer {t}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        txt = e.read().decode("utf-8", "replace")
        if e.code == 403 and "quotaExceeded" in txt:
            raise SinCuota()
        sys.exit(f"Error HTTP {e.code} en {ruta.split('?')[0]}: {txt[:600]}")


def videos(t):
    canal = api(t, "channels?part=contentDetails&mine=true")["items"][0]
    lista = canal["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, pag = [], ""
    while True:
        r = api(t, f"playlistItems?part=contentDetails&maxResults=50&playlistId={lista}" + (f"&pageToken={pag}" if pag else ""))
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        pag = r.get("nextPageToken")
        if not pag:
            break
    for k in range(0, len(ids), 50):
        yield from api(t, "videos?part=snippet,status&id=" + ",".join(ids[k:k + 50])).get("items", [])


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "probar"
    limite = int(sys.argv[2]) if len(sys.argv) > 2 else 80
    t = yt.token()
    todos = list(videos(t))
    faltan = []
    for v in todos:
        d = v["snippet"].get("description", "")
        nueva = enl.con_herramientas(d, 0)  # ya publicado: los enlaces están resueltos
        if nueva != d:
            faltan.append((v, nueva))
    sin_sitio = sum(1 for v in todos if "aiacciones.es/herramientas" not in v["snippet"].get("description", "")) - len(faltan)
    print(f"{len(todos)} vídeos en el canal; {len(faltan)} sin la línea de herramientas; {sin_sitio} no tienen sitio (5.000 bytes).")
    if modo != "aplicar":
        if faltan:
            v, nueva = faltan[0]
            print(f"Ejemplo: {v['id']} «{v['snippet']['title']}»\n---\n{nueva[:700]}\n---")
        return
    hechos = 0
    for v, nueva in faltan[:limite]:
        s = v["snippet"]
        snip = {"title": s["title"], "description": nueva, "categoryId": s["categoryId"]}
        for k in ("tags", "defaultLanguage", "defaultAudioLanguage"):
            if s.get(k):
                snip[k] = s[k]
        try:
            api(t, "videos?part=snippet", {"id": v["id"], "snippet": snip}, "PUT")
        except SinCuota:
            print("Cuota de YouTube agotada: sigue mañana."); break
        hechos += 1
        print(f"ok {v['id']} {s['title'][:70]}")
    print(f"Hechos {hechos}; quedan {len(faltan) - hechos}.")


if __name__ == "__main__":
    main()
