"""Línea y comentario de /herramientas/ (afiliados) en los videos de @aiaccioneschile (Daniel, 6-dic-2026).

1) Descripción: agrega «🛠️ Herramientas que usamos (con enlaces de afiliado): <enlace con UTM>» justo después de la primera línea
   con aiacciones.cl (o al final), y pasa a la versión con UTM los enlaces sin UTM. No toca título, etiquetas ni nada más.
2) Comentario: en cada video publicado desde el 6-dic-2026 que aún no lo tenga, publica un comentario del canal con el enlace
   (UTM utm_medium=comentario) y el aviso de afiliado. La API de YouTube NO permite fijar comentarios: se fija a mano en Studio.
Es la red de seguridad de los videos nuevos: la subida corre con la copia de scripts/youtube.py de la rama youtube-cola, que no
la agrega. Corre varias veces al día (herramientas-yt-chile.yml).

Token YT_EDIT_REFRESH_TOKEN o YT_CL_COMENTARIOS_REFRESH_TOKEN (youtube.force-ssl; el workflow pasa el que exista). Sin él solo cuenta lo pendiente con el de estadísticas (solo lectura).
Cuota: editar o comentar cuesta 50 unidades. MAXIMO = ediciones de descripción por corrida (los comentarios no cuentan).
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request

API = "https://www.googleapis.com/youtube/v3"
BASE = "https://aiacciones.cl/herramientas/"
UTM_D = BASE + "?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas"
UTM_C = BASE + "?utm_source=youtube&utm_medium=comentario&utm_campaign=herramientas"
HERR = f"🛠️ Herramientas que usamos (con enlaces de afiliado): {UTM_D}"
COMENTARIO = (f"🛠️ Las herramientas que usamos para preparar este video, TradingView y Stock Analysis, están aquí: {UTM_C}\n"
              "Son enlaces de afiliado: si contratas un plan pagado desde ellos, AIAcciones Chile puede recibir una comisión, sin costo "
              "adicional para ti. Contenido informativo: no es una recomendación de inversión.")
DESDE = "2026-12-06"


def pedir(url, data=None, cab=None, metodo=None):
    req = urllib.request.Request(url, data=data, headers=cab or {}, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}: {e.read().decode()[:400]}"}


def token(refresh):
    d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                "refresh_token": refresh, "grant_type": "refresh_token"}).encode()
    r = pedir("https://oauth2.googleapis.com/token", d, {"Content-Type": "application/x-www-form-urlencoded"})
    if "error" in r:
        sys.exit(f"Token: {r['error']}")
    return r["access_token"], r.get("scope", "")


def nueva_descripcion(texto):
    """Devuelve la descripción con la línea de herramientas (con UTM), o la misma si no hace falta o no cabe."""
    n = texto
    if BASE in n and UTM_D not in n:
        n = n.replace(BASE + "?", "\0").replace(BASE, UTM_D).replace("\0", BASE + "?")  # solo los enlaces sin parámetros
    if "aiacciones.cl/herramientas" not in n:
        lineas = n.split("\n")
        i = next((k for k, l in enumerate(lineas) if "aiacciones.cl" in l), None)
        if i is None:
            lineas += ["", HERR] if n.strip() else [HERR]
        else:
            lineas.insert(i + 1, HERR)
        n = "\n".join(lineas)
    return n if len(n.encode()) <= 5000 else texto


def main():
    edit = os.environ.get("YT_EDIT_REFRESH_TOKEN", "")
    t, scope = token(edit or os.environ["YT_REFRESH_TOKEN"])
    puede = bool(edit) and "youtube.force-ssl" in scope
    if edit and not puede:
        sys.exit(f"El token YT_EDIT_REFRESH_TOKEN no tiene youtube.force-ssl (tiene: {scope}). Rehacer el paso del Playground.")
    cab = {"Authorization": f"Bearer {t}"}
    r = pedir(f"{API}/channels?part=contentDetails,snippet&mine=true", cab=cab)
    if "error" in r:
        print(f"YouTube no respondió (¿cuota agotada?): {r['error'][:200]}. Se reintenta en la próxima corrida.")
        return
    canal = r["items"][0]
    lista = canal["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, pagina = [], ""
    while True:
        r = pedir(f"{API}/playlistItems?part=contentDetails&maxResults=50&playlistId={lista}" + (f"&pageToken={pagina}" if pagina else ""), cab=cab)
        if "error" in r:
            print(f"Lista incompleta ({r['error'][:120]}): se reintenta en la próxima corrida."); return
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        pagina = r.get("nextPageToken")
        if not pagina:
            break
    pend, nocabe, recientes = [], 0, []
    for k in range(0, len(ids), 50):
        for v in pedir(f"{API}/videos?part=snippet,status&id={','.join(ids[k:k+50])}", cab=cab).get("items", []):
            d = v["snippet"].get("description", "")
            n = nueva_descripcion(d)
            if n != d:
                pend.append((v, n))
            elif UTM_D not in d:
                nocabe += 1
            if v["snippet"]["publishedAt"][:10] >= DESDE and v["status"].get("privacyStatus") == "public":
                recientes.append(v)
    print(f"## Herramientas en los videos de {canal['snippet']['title']}\n")
    print(f"Videos: {len(ids)} · descripción al día: {len(ids) - len(pend) - nocabe} · por editar: {len(pend)} · no caben: {nocabe}")
    # Comentarios: solo videos públicos desde DESDE que no tengan ya un comentario del canal con el enlace.
    sin_com = []
    for v in recientes:
        r = pedir(f"{API}/commentThreads?part=snippet&videoId={v['id']}&maxResults=100&searchTerms=herramientas", cab=cab)
        if "error" in r:
            print(f"- comentarios de {v['id']} no disponibles: {r['error'][:120]}")
            continue
        if not any("aiacciones.cl/herramientas" in c["snippet"]["topLevelComment"]["snippet"].get("textOriginal", "")
                   and c["snippet"]["topLevelComment"]["snippet"].get("authorChannelId", {}).get("value") == canal["id"]
                   for c in r.get("items", [])):
            sin_com.append(v)
    print(f"Videos públicos desde {DESDE}: {len(recientes)} · sin comentario de herramientas: {len(sin_com)}")
    if not puede:
        print("\nSolo lectura (falta YT_EDIT_REFRESH_TOKEN con youtube.force-ssl): no se cambió nada.")
        return
    for v in sin_com:
        r = pedir(f"{API}/commentThreads?part=snippet", json.dumps({"snippet": {"videoId": v["id"], "channelId": canal["id"],
                  "topLevelComment": {"snippet": {"textOriginal": COMENTARIO}}}}).encode(),
                  cab | {"Content-Type": "application/json; charset=UTF-8"}, "POST")
        print(f"- comentario en {v['id']}: {'error ' + r['error'][:200] if 'error' in r else 'publicado'} · {v['snippet']['title']}")
    maximo, hechos = int(os.environ.get("MAXIMO", "25")), 0
    for v, n in pend[:maximo]:
        sn = {k: v["snippet"][k] for k in ("title", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in v["snippet"]}
        sn["description"] = n
        r = pedir(f"{API}/videos?part=snippet", json.dumps({"id": v["id"], "snippet": sn}).encode(),
                  cab | {"Content-Type": "application/json; charset=UTF-8"}, "PUT")
        if "error" in r:
            print(f"- error al editar {v['id']}: {r['error'][:200]}")
            if "quota" in r["error"].lower() or "403" in r["error"][:9]:
                break
            continue
        hechos += 1
        print(f"- editado {v['id']}: {v['snippet']['title']}")
    print(f"\nDescripciones editadas: {hechos} · quedan: {len(pend) - hechos}")


if __name__ == "__main__":
    main()
