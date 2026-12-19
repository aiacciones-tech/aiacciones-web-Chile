"""Publicación de un capítulo de «Bolsa explicada fácil» (AI Acciones México). Corre en GitHub Actions (publicar-educativo-mexico.yml).

  python3 publicar_mx.py youtube <carpeta del capítulo> <salida>
      Sube el vídeo largo y el Short PROGRAMADOS (privados con publishAt = "publicar_utc" del video.json), marcados como contenido
      sintético; intenta la miniatura; crea (si no existe) la lista «Bolsa explicada fácil» y añade el vídeo largo. Deja <salida>/ids.json.
  python3 publicar_mx.py redes <carpeta del capítulo> <salida>
      Ya publicados: comenta en el vídeo largo con el enlace de afiliado y prepara las carpetas de Buffer y Telegram:
      <salida>/video/ (Facebook con enlace, Threads, Telegram) y <salida>/short/ (Reel de Facebook e Instagram con video.mp4).
Credenciales: YT_MX_CLIENT_ID, YT_MX_CLIENT_SECRET, YT_MX_REFRESH_TOKEN (subida), YT_MX_STATS_REFRESH_TOKEN (listas),
YT_MX_COMENTARIOS_REFRESH_TOKEN (comentario). Solo biblioteca estándar; no imprime secretos."""
import json, os, shutil, sys, urllib.error, urllib.parse, urllib.request

API = "https://www.googleapis.com/youtube/v3"
LISTA = "Bolsa explicada fácil"
LISTA_DESC = ("Serie semanal de AI Acciones México: cada domingo, un concepto de bolsa explicado fácil, alternando análisis técnico y "
              "fundamental, siempre con Grupo México, la mayor empresa de la Bolsa Mexicana. Presenta Mateo, presentador con IA. "
              "Contenido educativo, no es una recomendación de inversión.")


def pedir(url, data=None, headers=None, method=None, salir=True):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        msg = f"Error HTTP {e.code} en {url.split('?')[0]}: {e.read().decode('utf-8', 'replace')[:600]}"
        if salir: sys.exit(msg)
        print(msg); return None, None


def token(var):
    d = urllib.parse.urlencode({"client_id": os.environ["YT_MX_CLIENT_ID"], "client_secret": os.environ["YT_MX_CLIENT_SECRET"],
                                "refresh_token": os.environ[var], "grant_type": "refresh_token"}).encode()
    return json.loads(pedir("https://oauth2.googleapis.com/token", d, {"Content-Type": "application/x-www-form-urlencoded"})[1])["access_token"]


def jget(url, t): return json.loads(pedir(url, headers={"Authorization": f"Bearer {t}"})[1])


def jpost(url, t, body, method="POST", salir=True):
    _, r = pedir(url, json.dumps(body).encode(), {"Authorization": f"Bearer {t}", "Content-Type": "application/json"}, method, salir)
    return json.loads(r) if r else None


def comprobar_canal(t):
    it = jget(f"{API}/channels?part=snippet&mine=true", t).get("items", [])
    if not it or "xico" not in it[0]["snippet"]["title"].lower(): sys.exit("El token no apunta al canal de AI Acciones México.")


def subir(t, mp4, meta, publicar_utc):
    body = json.dumps({"snippet": {"title": meta["title"][:100], "description": meta["description"], "tags": meta.get("tags", []),
                                   "categoryId": "27", "defaultLanguage": "es-419", "defaultAudioLanguage": "es-419"},
                       "status": {"privacyStatus": "private", "publishAt": publicar_utc, "selfDeclaredMadeForKids": False,
                                  "containsSyntheticMedia": True}}).encode()
    cab, _ = pedir("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", body,
                   {"Authorization": f"Bearer {t}", "Content-Type": "application/json; charset=UTF-8",
                    "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(os.path.getsize(mp4))})
    _, r = pedir(cab.get("Location") or cab.get("location"), open(mp4, "rb").read(), {"Content-Type": "video/mp4"}, "PUT")
    v = json.loads(r); print("subido", v["id"], v.get("status")); return v["id"], v.get("status", {})


def youtube(D, out):
    VJ = json.load(open(f"{D}/video.json")); B = VJ["base"]; P = VJ["publicar_utc"]; os.makedirs(out, exist_ok=True)
    reg = f"{out}/ids.json"
    if os.path.exists(reg): sys.exit(f"ya subido: {open(reg).read()}")
    t = token("YT_MX_REFRESH_TOKEN"); comprobar_canal(t)
    mv = json.load(open(f"{D}/meta-youtube-{B}.json")); ms = json.load(open(f"{D}/meta-short-{B}.json"))
    vid, st = subir(t, f"{D}/leccion-{B}.mp4", mv, P)
    R = {"video": vid, "url": f"https://www.youtube.com/watch?v={vid}", "publishAt": P, "estado_video": st}
    json.dump(R, open(reg, "w"), indent=1)
    mini = f"{D}/miniatura-{B}.png"
    _, ok = pedir(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}", open(mini, "rb").read(),
                  {"Authorization": f"Bearer {t}", "Content-Type": "image/png"}, salir=False)
    R["miniatura"] = "si" if ok else "no (403 hasta verificar el canal por teléfono)"
    ms["description"] = ms["description"].replace(f"{{video:curso-{B}}}", R["url"])
    sid, sst = subir(t, f"{D}/short-{B}.mp4", ms, P)
    R.update({"short": sid, "url_short": f"https://youtube.com/shorts/{sid}", "estado_short": sst})
    json.dump(R, open(reg, "w"), indent=1)
    try:
        tl = token("YT_MX_STATS_REFRESH_TOKEN")
        listas = jget(f"{API}/playlists?part=snippet&mine=true&maxResults=50", tl).get("items", [])
        pl = next((p["id"] for p in listas if p["snippet"]["title"] == LISTA), None)
        if not pl:
            pl = jpost(f"{API}/playlists?part=snippet,status", tl, {"snippet": {"title": LISTA, "description": LISTA_DESC, "defaultLanguage": "es-419"},
                                                                   "status": {"privacyStatus": "public"}})["id"]
        jpost(f"{API}/playlistItems?part=snippet", tl, {"snippet": {"playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": vid}}})
        R["lista"] = f"https://www.youtube.com/playlist?list={pl}"
    except SystemExit as e:
        R["lista"] = f"error: {e}"
    try:   # comprobación: ¿está el vídeo en la lista?
        its = jget(f"{API}/playlistItems?part=contentDetails&playlistId={pl}&maxResults=50", tl).get("items", [])
        R["en_lista"] = any(x["contentDetails"]["videoId"] == vid for x in its)
    except Exception as e:
        R["en_lista"] = f"? {e}"
    json.dump(R, open(reg, "w"), indent=1); print(json.dumps(R, indent=1))


def reemplazar(D, out):
    """Borra la versión programada anterior (aún privada) del vídeo y del Short y sube la nueva."""
    reg = f"{out}/ids.json"; R = json.load(open(reg)); tl = token("YT_MX_STATS_REFRESH_TOKEN")
    for k in ("video", "short"):
        st = jget(f"{API}/videos?part=status&id={R[k]}", tl).get("items", [])
        if st and st[0]["status"]["privacyStatus"] != "private": sys.exit(f"{R[k]} ya no es privado: no se borra")
        if st: pedir(f"{API}/videos?id={R[k]}", headers={"Authorization": f"Bearer {tl}"}, method="DELETE"); print("borrado", R[k])
    n = 1
    while os.path.exists(f"{out}/ids-anterior-{n}.json"): n += 1
    os.rename(reg, f"{out}/ids-anterior-{n}.json"); youtube(D, out)


def lista(D, out):
    """Diagnóstico y arreglo de la lista: muestra las listas del canal y añade el vídeo de ids.json si falta."""
    reg = f"{out}/ids.json"; R = json.load(open(reg)); tl = token("YT_MX_STATS_REFRESH_TOKEN")
    L = jget(f"{API}/playlists?part=snippet,status,contentDetails&mine=true&maxResults=50", tl).get("items", [])
    for p in L: print("lista", p["id"], p["snippet"]["title"], p["status"]["privacyStatus"], p["contentDetails"]["itemCount"])
    pl = next((p["id"] for p in L if p["snippet"]["title"] == LISTA), None)
    if not pl:
        pl = jpost(f"{API}/playlists?part=snippet,status", tl, {"snippet": {"title": LISTA, "description": LISTA_DESC}, "status": {"privacyStatus": "public"}})["id"]
    its = jget(f"{API}/playlistItems?part=contentDetails&playlistId={pl}&maxResults=50", tl).get("items", [])
    print("en la lista:", [x["contentDetails"]["videoId"] for x in its])
    if R["video"] not in [x["contentDetails"]["videoId"] for x in its]:
        r = jpost(f"{API}/playlistItems?part=snippet", tl, {"snippet": {"playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": R["video"]}}}, salir=False)
        print("insert:", json.dumps(r)[:300] if r else r)
        its = jget(f"{API}/playlistItems?part=contentDetails&playlistId={pl}&maxResults=50", tl).get("items", [])
    R["lista"] = f"https://www.youtube.com/playlist?list={pl}"; R["en_lista"] = R["video"] in [x["contentDetails"]["videoId"] for x in its]
    json.dump(R, open(reg, "w"), indent=1); print(R["lista"], R["en_lista"])


def redes(D, out):
    VJ = json.load(open(f"{D}/video.json")); B = VJ["base"]; R = json.load(open(f"{out}/ids.json"))
    t = token("YT_MX_REFRESH_TOKEN")
    for k in ("video", "short"):
        it = jget(f"{API}/videos?part=status&id={R[k]}", t).get("items", [])
        priv = it[0]["status"]["privacyStatus"] if it else "no existe"
        print(k, R[k], priv)
        if priv != "public": sys.exit(f"{k} {R[k]} aún no es público ({priv}): no se publica en redes")
    if not R.get("comentario"):
        try:
            tc = token("YT_MX_COMENTARIOS_REFRESH_TOKEN")
            txt = open(f"{D}/comentario-fijado-{B}.txt").read().strip()
            c = jpost(f"{API}/commentThreads?part=snippet", tc, {"snippet": {"videoId": R["video"], "topLevelComment": {"snippet": {"textOriginal": txt}}}}, salir=False)
            R["comentario"] = c["id"] if c else "error"
        except Exception as e:
            R["comentario"] = f"error: {e}"
        json.dump(R, open(f"{out}/ids.json", "w"), indent=1)
    v, s = f"{out}/video", f"{out}/short"; os.makedirs(v, exist_ok=True); os.makedirs(s, exist_ok=True)
    rep = lambda p, url: open(p).read().replace("{youtube}", url).strip() + "\n"
    open(f"{v}/post-facebook.txt", "w").write(rep(f"{D}/post-facebook-{B}.txt", R["url"]))
    open(f"{v}/post-threads.txt", "w").write(rep(f"{D}/post-threads-{B}.txt", R["url"]))
    open(f"{v}/post-telegram.txt", "w").write(rep(f"{D}/post-telegram-{B}.txt", R["url"]))
    open(f"{v}/telegram-enlace.txt", "w").write(R["url"] + "\n")
    ig = open(f"{D}/post-instagram-{B}.txt").read().strip() + "\n\nCapítulo completo en YouTube: @aiaccionesmexico\n"
    open(f"{s}/post-instagram.txt", "w").write(ig); open(f"{s}/post-facebook.txt", "w").write(ig)
    if os.path.exists(f"{D}/post-linkedin-{B}.txt"):  # LinkedIn (página de empresa, otra cuenta de Buffer: BUFFER_MX_TOKEN2): Short nativo
        open(f"{s}/post-linkedin.txt", "w").write(open(f"{D}/post-linkedin-{B}.txt").read().strip() + "\n")
    shutil.copy(f"{D}/short-{B}.mp4", f"{s}/video.mp4")
    print("carpetas de redes listas", R)


if __name__ == "__main__":
    {"youtube": youtube, "redes": redes, "reemplazar": reemplazar, "lista": lista}[sys.argv[1]](os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]))
