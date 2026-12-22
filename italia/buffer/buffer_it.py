"""Buffer de AI Azioni Italia (cuenta propia de Buffer, solo biblioteca estándar).

  python3 italia/buffer/buffer_it.py verificar          # prueba la clave y lista los canales (no publica)
  python3 italia/buffer/buffer_it.py publicar <carpeta> # publica en cada red cuyo texto haya en <carpeta>

Redes (cada una con su texto en la carpeta):
  Facebook  post-facebook.txt   con imagen.png (post) o video.mp4 (reel)
  Instagram post-instagram.txt  con video.mp4 (reel, p. ej. un Short) o imagen.png (post en el feed)
  Threads   post-threads.txt    (máximo 500 caracteres) con video.mp4 o imagen.png si hay, o solo texto
  LinkedIn  post-linkedin.txt   (máximo 3000 caracteres, página de empresa) con video.mp4 o imagen.png si hay, o solo texto
La imagen o el vídeo tienen que estar en el repo (Buffer los descarga de raw.githubusercontent.com, del commit
BUFFER_COMMIT o, si no hay, GITHUB_SHA).
La clave llega en BUFFER_IT_TOKEN. La página de LinkedIn está en otra cuenta de Buffer: su clave llega en BUFFER_IT_TOKEN2
(se juntan los canales de las dos cuentas y cada post sale con la clave de la cuenta de su canal). Opcionales
BUFFER_CANAL_FACEBOOK_IT / _INSTAGRAM_IT / _THREADS_IT / _LINKEDIN_IT con el ID del canal si hay más de uno de esa red. Cada envío deja buffer-<red>.json con el ID: no se repite.
"""
import json, os, sys, urllib.error, urllib.request
from datetime import datetime, timezone

API = "https://api.buffer.com"
REDES = {"facebook": ("Facebook", "post-facebook.txt", "BUFFER_CANAL_FACEBOOK_IT"),
         "instagram": ("Instagram", "post-instagram.txt", "BUFFER_CANAL_INSTAGRAM_IT"),
         "threads": ("Threads", "post-threads.txt", "BUFFER_CANAL_THREADS_IT"),
         "linkedin": ("LinkedIn", "post-linkedin.txt", "BUFFER_CANAL_LINKEDIN_IT")}
LIMITE = {"threads": 500, "instagram": 2200, "linkedin": 3000}
CLAVES = ("BUFFER_IT_TOKEN", "BUFFER_IT_TOKEN2")


def gql(consulta, clave="BUFFER_IT_TOKEN"):
    req = urllib.request.Request(API, json.dumps({"query": consulta}).encode(), {
        "Content-Type": "application/json", "Authorization": f"Bearer {os.environ[clave]}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            datos = json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 401:
            sys.exit(f"Buffer rechazó la clave {clave} (401): el secreto existe pero no es una clave válida de la API de Buffer.")
        sys.exit(f"Error HTTP {e.code} de Buffer: {e.read().decode('utf-8', 'replace')[:800]}")
    if datos.get("errors"):
        sys.exit(f"Error de Buffer: {json.dumps(datos['errors'], ensure_ascii=False)[:800]}")
    return datos["data"]


def canales():
    todos, vistos = [], set()
    for clave in CLAVES:
        if not os.environ.get(clave):
            continue
        orgs = gql("query { account { organizations { id name } } }", clave)["account"]["organizations"]
        for org in orgs:
            q = 'query { channels(input: {organizationId: %s}) { id name displayName service isQueuePaused } }'
            for c in gql(q % json.dumps(org["id"]), clave)["channels"]:
                if c["id"] not in vistos:
                    vistos.add(c["id"])
                    todos.append(dict(c, org=org["name"], clave=clave))
    return todos


def canal(lista, red):
    nombre, _, variable = REDES[red]
    elegidos = [c for c in lista if c["service"] == red]
    if os.environ.get(variable):
        elegidos = [c for c in elegidos if c["id"] == os.environ[variable]]
    if len(elegidos) > 1:
        sys.exit(f"Hay más de un canal de {nombre}: define la variable {variable} con el ID.")
    c = elegidos[0] if elegidos else None
    # Seguridad: nunca publicar en una página de otro canal (México, Chile...) aunque la clave sea de otra cuenta por error.
    if c and "itali" not in f"{c.get('name', '')} {c.get('displayName') or ''}".lower():
        sys.exit(f"El canal de {nombre} de Buffer es «{c.get('displayName') or c['name']}», no parece de AI Azioni Italia: no se publica.")
    return c


def verificar():
    lista = canales()
    print(f"Canales en las cuentas de Buffer de Italia ({len(lista)}):")
    for c in lista:
        pausa = " (cola en pausa)" if c.get("isQueuePaused") else ""
        print(f"- {c['service']}: {c.get('displayName') or c['name']} [{c['id']}] en {c['org']} ({c['clave']}){pausa}")
    for red, (nombre, _, _) in REDES.items():
        try:
            c = canal(lista, red)
            print(f"{nombre}: " + (f"{c.get('displayName') or c['name']} [{c['id']}]" if c else "sin canal"))
        except SystemExit as e:
            print(f"{nombre}: {e}")
    if not lista:
        sys.exit(1)


def enlace(carpeta, archivo):
    repo = os.environ.get("GITHUB_REPOSITORY", "aiacciones-tech/aiacciones-web-chile")
    commit = os.environ.get("BUFFER_COMMIT") or os.environ.get("GITHUB_SHA", "main")
    return f"https://raw.githubusercontent.com/{repo}/{commit}/{carpeta.rstrip('/')}/{archivo}"


def publicar(carpeta):
    lista, fallas, hechas = None, [], 0
    for red, (nombre, archivo, _) in REDES.items():
        if not os.path.exists(os.path.join(carpeta, archivo)):
            continue
        registro = os.path.join(carpeta, f"buffer-{red}.json")
        if os.path.exists(registro):
            print(f"{nombre}: ya publicado antes ({registro}), no se repite.")
            continue
        lista = lista if lista is not None else canales()
        c = canal(lista, red)
        if not c:
            # Aún no conectada (Daniel la irá sumando): se salta sin fallar; cuando exista el canal, relanzar la publica.
            print(f"{nombre}: aún no hay canal en la cuenta de Buffer de Italia, se salta.")
            continue
        texto = open(os.path.join(carpeta, archivo), encoding="utf-8").read().strip()
        if red in LIMITE and len(texto) > LIMITE[red]:
            fallas.append(f"{nombre}: el texto tiene {len(texto)} caracteres (máximo {LIMITE[red]})")
            continue
        video = os.path.exists(os.path.join(carpeta, "video.mp4"))
        imagen = os.path.exists(os.path.join(carpeta, "imagen.png"))
        # Buffer exige el tipo en Facebook e Instagram (post, story o reel); Threads y LinkedIn no llevan metadata
        tipo = "reel" if video else "post"
        extra = ""
        if red == "facebook":
            extra = f", metadata: {{facebook: {{type: {tipo}}}}}"
        elif red == "instagram":
            extra = f", metadata: {{instagram: {{type: {tipo}, shouldShareToFeed: true}}}}"
        if video:
            extra += ", assets: [{video: {url: %s, metadata: {thumbnailOffset: 1000}}}]" % json.dumps(enlace(carpeta, "video.mp4"))
        elif imagen:
            extra += ", assets: [{image: {url: %s}}]" % json.dumps(enlace(carpeta, "imagen.png"))
        elif red == "instagram":
            fallas.append("Instagram: hace falta video.mp4 o imagen.png")
            continue
        resp = gql("mutation { createPost(input: {text: %s, channelId: %s, schedulingType: automatic, mode: shareNow%s}) "
                   "{ ... on PostActionSuccess { post { id dueAt } } ... on MutationError { message } } }"
                   % (json.dumps(texto, ensure_ascii=False), json.dumps(c["id"]), extra), c["clave"])["createPost"]
        if "post" not in resp:
            fallas.append(f"{nombre}: Buffer no aceptó el post: {resp.get('message')}")
            continue
        json.dump({"id": resp["post"]["id"], "canal": c["name"], "tipo": tipo, "texto": texto,
                   "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                  open(registro, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        hechas += 1
        print(f"OK {nombre}: post {resp['post']['id']} ({tipo}) en {c.get('displayName') or c['name']}.")
    if fallas:
        sys.exit("No se mandaron:\n" + "\n".join(fallas))
    if not hechas:
        print("Nada nuevo que publicar.")


if __name__ == "__main__":
    if sys.argv[1:] == ["verificar"]:
        verificar()
    elif sys.argv[1:2] == ["publicar"] and len(sys.argv) == 3:
        publicar(sys.argv[2])
    else:
        sys.exit(__doc__)
