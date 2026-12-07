"""Buffer de AI Acciones México (cuenta propia de Buffer, solo biblioteca estándar).

  python3 mexico/buffer/buffer_mx.py verificar          # prueba la clave y lista los canales (no publica)
  python3 mexico/buffer/buffer_mx.py publicar <carpeta> # publica <carpeta>/post-facebook.txt (+ imagen.png) en Facebook

La clave llega en BUFFER_MX_TOKEN (el workflow la toma del primer secreto que exista entre varios nombres).
Opcional BUFFER_CANAL_FACEBOOK_MX: ID del canal de Facebook si la cuenta tiene más de uno.
Al publicar deja <carpeta>/buffer-facebook.json con el ID del post; si ya existe, no repite.
"""
import json, os, sys, urllib.error, urllib.request
from datetime import datetime, timezone

API = "https://api.buffer.com"


def gql(consulta):
    req = urllib.request.Request(API, json.dumps({"query": consulta}).encode(), {
        "Content-Type": "application/json", "Authorization": f"Bearer {os.environ['BUFFER_MX_TOKEN']}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            datos = json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 401:
            sys.exit("Buffer rechazó la clave (401): el secreto existe pero no es una clave válida de la API de Buffer.")
        sys.exit(f"Error HTTP {e.code} de Buffer: {e.read().decode('utf-8', 'replace')[:800]}")
    if datos.get("errors"):
        sys.exit(f"Error de Buffer: {json.dumps(datos['errors'], ensure_ascii=False)[:800]}")
    return datos["data"]


def canales():
    orgs = gql("query { account { organizations { id name } } }")["account"]["organizations"]
    todos = []
    for org in orgs:
        q = 'query { channels(input: {organizationId: %s}) { id name displayName service isQueuePaused } }'
        todos += [dict(c, org=org["name"]) for c in gql(q % json.dumps(org["id"]))["channels"]]
    return todos


def canal_facebook(lista):
    fb = [c for c in lista if c["service"] == "facebook"]
    elegido = os.environ.get("BUFFER_CANAL_FACEBOOK_MX")
    if elegido:
        fb = [c for c in fb if c["id"] == elegido]
    if len(fb) > 1:
        sys.exit("Hay más de un canal de Facebook: define la variable BUFFER_CANAL_FACEBOOK_MX con el ID.")
    return fb[0] if fb else None


def verificar():
    lista = canales()
    print(f"Canales en la cuenta de Buffer de México ({len(lista)}):")
    for c in lista:
        pausa = " (cola en pausa)" if c.get("isQueuePaused") else ""
        print(f"- {c['service']}: {c.get('displayName') or c['name']} [{c['id']}] en {c['org']}{pausa}")
    fb = canal_facebook(lista)
    print("Facebook: " + (f"{fb.get('displayName') or fb['name']} [{fb['id']}]" if fb else "SIN CANAL DE FACEBOOK"))
    if not fb:
        sys.exit(1)


def publicar(carpeta):
    registro = os.path.join(carpeta, "buffer-facebook.json")
    if os.path.exists(registro):
        print(f"Ya publicado antes ({registro}): no se repite.")
        return
    fb = canal_facebook(canales())
    if not fb:
        sys.exit("No hay canal de Facebook en la cuenta de Buffer de México.")
    texto = open(os.path.join(carpeta, "post-facebook.txt"), encoding="utf-8").read().strip()
    extra = ", metadata: {facebook: {type: post}}"  # Buffer exige el tipo en Facebook (post, story o reel)
    if os.path.exists(os.path.join(carpeta, "imagen.png")):
        repo = os.environ.get("GITHUB_REPOSITORY", "aiacciones-tech/aiacciones-web-chile")
        commit = os.environ.get("GITHUB_SHA", "main")
        url = f"https://raw.githubusercontent.com/{repo}/{commit}/{carpeta.rstrip('/')}/imagen.png"
        extra += ", assets: [{image: {url: %s}}]" % json.dumps(url)
    resp = gql("mutation { createPost(input: {text: %s, channelId: %s, schedulingType: automatic, mode: shareNow%s}) "
               "{ ... on PostActionSuccess { post { id dueAt } } ... on MutationError { message } } }"
               % (json.dumps(texto, ensure_ascii=False), json.dumps(fb["id"]), extra))["createPost"]
    if "post" not in resp:
        sys.exit(f"Buffer no aceptó el post: {resp.get('message')}")
    json.dump({"id": resp["post"]["id"], "canal": fb["name"], "texto": texto,
               "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds")},
              open(registro, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"OK: post {resp['post']['id']} enviado a Facebook ({fb.get('displayName') or fb['name']}).")


if __name__ == "__main__":
    if sys.argv[1:] == ["verificar"]:
        verificar()
    elif sys.argv[1:2] == ["publicar"] and len(sys.argv) == 3:
        publicar(sys.argv[2])
    else:
        sys.exit(__doc__)
