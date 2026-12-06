"""Agrega a las descripciones de los videos YA PUBLICADOS de @aiaccioneschile la línea de /herramientas/ (Daniel, 6-dic-2026):
  🛠️ Herramientas que usamos (con enlaces de afiliado): https://aiacciones.cl/herramientas/
Va justo después de la primera línea con aiacciones.cl (o al final), igual que scripts/youtube.py en los videos nuevos.
No toca título, etiquetas ni nada más, y no repite: un video que ya la tiene se salta.

Lee y edita con YT_EDIT_REFRESH_TOKEN (alcance youtube.force-ssl). Sin ese token solo cuenta lo pendiente (con el de
estadísticas, solo lectura). Cada edición cuesta 50 unidades de la cuota de la API: MAXIMO por corrida (90 = 4.500).
Variables: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_EDIT_REFRESH_TOKEN | YT_REFRESH_TOKEN (lectura), MAXIMO.
"""
import json, os, sys, urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from youtube import con_herramientas  # noqa: E402

API = "https://www.googleapis.com/youtube/v3"


def pedir(url, data=None, cab=None, metodo=None):
    req = urllib.request.Request(url, data=data, headers=cab or {}, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise SystemExit(f"HTTP {e.code} en {url.split('?')[0]}: {e.read().decode()[:600]}")


def token(refresh):
    d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                "refresh_token": refresh, "grant_type": "refresh_token"}).encode()
    r = pedir("https://oauth2.googleapis.com/token", d, {"Content-Type": "application/x-www-form-urlencoded"})
    return r["access_token"], r.get("scope", "")


def main():
    edit = os.environ.get("YT_EDIT_REFRESH_TOKEN", "")
    t, scope = token(edit or os.environ["YT_REFRESH_TOKEN"])
    puede = bool(edit) and ("youtube.force-ssl" in scope or "auth/youtube " in scope + " ")
    cab = {"Authorization": f"Bearer {t}"}
    if edit and not puede:
        print(f"El token YT_EDIT_REFRESH_TOKEN no tiene youtube.force-ssl (tiene: {scope}). Rehacer el paso del Playground.")
        sys.exit(1)
    canal = pedir(f"{API}/channels?part=contentDetails,snippet&mine=true", cab=cab)["items"][0]
    lista = canal["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, pagina = [], ""
    while True:
        r = pedir(f"{API}/playlistItems?part=contentDetails&maxResults=50&playlistId={lista}" + (f"&pageToken={pagina}" if pagina else ""), cab=cab)
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        pagina = r.get("nextPageToken")
        if not pagina:
            break
    pend, nocabe = [], 0
    for k in range(0, len(ids), 50):
        r = pedir(f"{API}/videos?part=snippet,status&id={','.join(ids[k:k+50])}", cab=cab)
        for v in r.get("items", []):
            d = v["snippet"].get("description", "")
            n = con_herramientas(d)
            if n != d:
                pend.append((v, n))
            elif "aiacciones.cl/herramientas" not in d:
                nocabe += 1
                print(f"- {v['id']} no cabe (descripción de {len(d.encode())} bytes): {v['snippet']['title']}")
    print(f"## Línea de herramientas en videos publicados de {canal['snippet']['title']}\n")
    print(f"Videos del canal: {len(ids)} · ya la tienen: {len(ids) - len(pend) - nocabe} · pendientes: {len(pend)} · no caben: {nocabe}")
    if not puede:
        print("\nSolo lectura (falta el secreto YT_EDIT_REFRESH_TOKEN con youtube.force-ssl): no se editó nada.")
        return
    maximo, hechos = int(os.environ.get("MAXIMO", "90")), 0
    for v, n in pend[:maximo]:
        sn = {k: v["snippet"][k] for k in ("title", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in v["snippet"]}
        sn["description"] = n
        pedir(f"{API}/videos?part=snippet", json.dumps({"id": v["id"], "snippet": sn}).encode(),
              cab | {"Content-Type": "application/json; charset=UTF-8"}, "PUT")
        hechos += 1
        print(f"- editado {v['id']}: {v['snippet']['title']}")
    print(f"\nEditados hoy: {hechos} · quedan: {len(pend) - hechos}")


if __name__ == "__main__":
    main()
