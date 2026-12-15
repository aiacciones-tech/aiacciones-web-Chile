"""Estadísticas del canal YouTube @aiaccioneschile (lo usa .github/workflows/estadisticas-chile.yml). Solo lectura.

Lee con el token de estadísticas (youtube.readonly + yt-analytics.readonly) o, si no existe, el de subida:
  Data API       canal (suscriptores, vistas), todos los videos con título, fecha, duración, vistas, me gusta, comentarios,
                 etiquetas, idioma por defecto, categoría, si es para niños.
  Analytics API  (si el token lo permite) por video: vistas, minutos vistos, % medio visto, duración media, suscriptores ganados;
                 por canal: fuentes de tráfico, países, edad/sexo, dispositivo, día a día, y por tipo de contenido (Shorts/largo);
                 impresiones y CTR de miniatura si la API los da.
Escribe <salida>/estadisticas-chile.json (todo) y saca un resumen en Markdown por la salida estándar.
Cada consulta que falla se anota en "errores" y el resto sigue.

  python3 scripts/estadisticas-chile.py <carpeta-salida>

Variables: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN; DIAS (por defecto 28).
Solo biblioteca estándar.
"""
import json, os, re, sys, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

AHORA = datetime.now(timezone.utc)
DIAS = int(os.environ.get("DIAS") or 28)
API = "https://www.googleapis.com/youtube/v3"
ANA = "https://youtubeanalytics.googleapis.com/v2/reports?"
errores = {}


def pedir(url, data=None, cab=None):
    req = urllib.request.Request(url, data=data, headers=cab or {})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:400]}")


def token():
    d = urllib.parse.urlencode({k: os.environ[v] for k, v in (("client_id", "YT_CLIENT_ID"), ("client_secret", "YT_CLIENT_SECRET"),
                                                              ("refresh_token", "YT_REFRESH_TOKEN"))} | {"grant_type": "refresh_token"}).encode()
    r = pedir("https://oauth2.googleapis.com/token", d, {"Content-Type": "application/x-www-form-urlencoded"})
    return r["access_token"], r.get("scope", "")


def dur(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return ((d * 24 + h) * 60 + mi) * 60 + s


def data_api(cab):
    c = pedir(f"{API}/channels?part=statistics,contentDetails,snippet,brandingSettings,status&mine=true", cab=cab)["items"][0]
    up = c["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, pag = [], ""
    while True:
        r = pedir(f"{API}/playlistItems?part=contentDetails&maxResults=50&playlistId={up}" + (f"&pageToken={pag}" if pag else ""), cab=cab)
        ids += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
        pag = r.get("nextPageToken")
        if not pag:
            break
    vids = []
    for i in range(0, len(ids), 50):
        r = pedir(f"{API}/videos?part=snippet,statistics,contentDetails,status&id={','.join(ids[i:i+50])}", cab=cab)
        for v in r.get("items", []):
            s, sn = v.get("statistics", {}), v["snippet"]
            vids.append({"id": v["id"], "titulo": sn["title"], "fecha": sn["publishedAt"], "seg": dur(v["contentDetails"]["duration"]),
                         "vistas": int(s.get("viewCount", 0)), "megusta": int(s.get("likeCount", 0)),
                         "comentarios": int(s.get("commentCount", 0)), "privacidad": v["status"].get("privacyStatus"),
                         "ninos": v["status"].get("madeForKids"), "idioma": sn.get("defaultLanguage"),
                         "idioma_audio": sn.get("defaultAudioLanguage"), "categoria": sn.get("categoryId"),
                         "etiquetas": len(sn.get("tags", [])), "desc_len": len(sn.get("description", "")),
                         "desc_inicio": sn.get("description", "")[:200]})
    try:
        pl = pedir(f"{API}/playlists?part=snippet,contentDetails&mine=true&maxResults=50", cab=cab)
        listas = [{"titulo": p["snippet"]["title"], "videos": p["contentDetails"]["itemCount"]} for p in pl.get("items", [])]
    except RuntimeError as e:
        listas, errores["playlists"] = [], str(e)
    st = c["statistics"]
    return {"id": c["id"], "titulo": c["snippet"]["title"], "handle": c["snippet"].get("customUrl"),
            "desc_canal": c["snippet"].get("description", "")[:500], "pais": c["snippet"].get("country"),
            "keywords": c.get("brandingSettings", {}).get("channel", {}).get("keywords"),
            "suscriptores": int(st.get("subscriberCount", 0)), "vistas": int(st.get("viewCount", 0)),
            "num_videos": int(st.get("videoCount", 0)), "creado": c["snippet"].get("publishedAt"),
            "playlists": listas}, vids


def ana(cab, nombre, ini, fin, metrics, **extra):
    q = {"ids": "channel==MINE", "startDate": ini, "endDate": fin, "metrics": metrics} | extra
    try:
        r = pedir(ANA + urllib.parse.urlencode(q), cab=cab)
        return {"cols": [h["name"] for h in r.get("columnHeaders", [])], "filas": r.get("rows") or []}
    except RuntimeError as e:
        errores[nombre] = str(e)
        return None


def buffer(ini_iso, fin_iso):
    """Posts enviados por Buffer (X, TikTok, LinkedIn...) en el período y sus métricas. Claves: BUFFER_API_KEY (Chile) y las de
    España (BUFFER_API_KEY_ES, _ES2), porque el TikTok aiaccioneschile está en la cuenta de Buffer de España. Clave = "servicio · cuenta"."""
    redes = {}
    for var in ("BUFFER_API_KEY_CL2", "BUFFER_API_KEY", "BUFFER_API_KEY_ES", "BUFFER_API_KEY_ES2"):  # CL2: cuenta nueva de Chile (15-dic-2026)
        clave = os.environ.get(var, "").strip()
        if clave:
            buffer_cuenta(clave, ini_iso, fin_iso, redes, var)
    return redes


def buffer_cuenta(clave, ini_iso, fin_iso, redes, var):
    def gql(q):
        r = pedir("https://api.buffer.com", json.dumps({"query": q}).encode(),
                  {"Content-Type": "application/json", "Authorization": f"Bearer {clave}"})
        if r.get("errors"):
            raise RuntimeError(json.dumps(r["errors"], ensure_ascii=False)[:300])
        return r["data"]

    rango = '{start: %s, end: %s}' % (json.dumps(ini_iso), json.dumps(fin_iso))
    try:
        for org in gql("query { account { organizations { id } } }")["account"]["organizations"]:
            oid = json.dumps(org["id"])
            for ch in gql("query { channels(input: {organizationId: %s}) { id name service isDisconnected } }" % oid)["channels"]:
                if f'{ch["service"]} · {ch["name"]}' in redes:
                    continue
                r = redes.setdefault(f'{ch["service"]} · {ch["name"]}', {"clave": var, "cuenta": ch["name"], "desconectado": ch["isDisconnected"], "posts": [], "error": None})
                for campos in ("id text sentAt externalLink metrics { type value }", "id text sentAt externalLink"):
                    try:
                        despues, posts = None, []
                        while True:
                            q = ("query { posts(first: 50%s, input: {organizationId: %s, filter: {channelIds: [%s], status: [sent], dueAt: %s}}) "
                                 "{ edges { node { %s } } pageInfo { hasNextPage endCursor } } }") % (
                                f", after: {json.dumps(despues)}" if despues else "", oid, json.dumps(ch["id"]), rango, campos)
                            pg = gql(q)["posts"]
                            posts += [e["node"] for e in pg["edges"]]
                            if not pg["pageInfo"]["hasNextPage"]:
                                break
                            despues = pg["pageInfo"]["endCursor"]
                        r["posts"] += [{"texto": (n["text"] or "").split("\n")[0][:80], "fecha": n.get("sentAt"), "enlace": n.get("externalLink"),
                                        "metricas": {m["type"]: m["value"] for m in (n.get("metrics") or [])}} for n in posts]
                        break
                    except RuntimeError as e:
                        r["error"] = str(e)
    except RuntimeError as e:
        errores["buffer_" + var] = str(e)


def main():
    salida = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(salida, exist_ok=True)
    t, scope = token()
    cab = {"Authorization": f"Bearer {t}"}
    permisos = set(scope.split())
    if not permisos & {"https://www.googleapis.com/auth/youtube", "https://www.googleapis.com/auth/youtube.readonly"}:
        print(f"# Estadísticas AIAcciones Chile: falta el token de estadísticas\n\nEl token actual solo tiene `{scope}` (subida). "
              "Crea el secreto YT_STATS_REFRESH_TOKEN siguiendo estadisticas-cl/README.md.")
        return
    canal, vids = data_api(cab)
    fin = (AHORA - timedelta(days=1)).date().isoformat()
    ini = (AHORA - timedelta(days=DIAS)).date().isoformat()
    a = {}
    a["total"] = ana(cab, "total", ini, fin, "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost,likes,shares,comments")
    a["dia"] = ana(cab, "dia", ini, fin, "views,estimatedMinutesWatched,subscribersGained,subscribersLost", dimensions="day", sort="day")
    a["video"] = ana(cab, "video", ini, fin, "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,shares,comments",
                     dimensions="video", sort="-views", maxResults="200")
    a["trafico"] = ana(cab, "trafico", ini, fin, "views,estimatedMinutesWatched", dimensions="insightTrafficSourceType", sort="-views")
    a["trafico_tipo"] = ana(cab, "trafico_tipo", ini, fin, "views", dimensions="creatorContentType,insightTrafficSourceType", sort="-views")
    a["tipo"] = ana(cab, "tipo", ini, fin, "views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained",
                    dimensions="creatorContentType")
    a["pais"] = ana(cab, "pais", ini, fin, "views,estimatedMinutesWatched,subscribersGained", dimensions="country", sort="-views", maxResults="25")
    a["demografia"] = ana(cab, "demografia", ini, fin, "viewerPercentage", dimensions="ageGroup,gender")
    a["dispositivo"] = ana(cab, "dispositivo", ini, fin, "views", dimensions="deviceType", sort="-views")
    a["busquedas"] = ana(cab, "busquedas", ini, fin, "views", dimensions="insightTrafficSourceDetail",
                         filters="insightTrafficSourceType==YT_SEARCH", sort="-views", maxResults="25")
    a["sugeridos"] = ana(cab, "sugeridos", ini, fin, "views", dimensions="insightTrafficSourceDetail",
                         filters="insightTrafficSourceType==RELATED_VIDEO", sort="-views", maxResults="25")
    a["externos"] = ana(cab, "externos", ini, fin, "views", dimensions="insightTrafficSourceDetail",
                        filters="insightTrafficSourceType==EXT_URL", sort="-views", maxResults="25")
    if a["externos"] is None:  # a veces da error 500: probar sin orden ni límite
        a["externos"] = ana(cab, "externos2", ini, fin, "views", dimensions="insightTrafficSourceDetail",
                            filters="insightTrafficSourceType==EXT_URL", maxResults="25")
    a["suscrito"] = ana(cab, "suscrito", ini, fin, "views,estimatedMinutesWatched", dimensions="subscribedStatus")
    a["impresiones"] = ana(cab, "impresiones", ini, fin, "videoThumbnailImpressions,videoThumbnailImpressionsClickRate,views",
                           dimensions="video", sort="-videoThumbnailImpressions", maxResults="200")
    # Retención de un par de videos largos recientes (curva de audiencia)
    largos = [v for v in sorted(vids, key=lambda v: v["fecha"], reverse=True) if v["seg"] > 180][:3]
    a["retencion"] = {}
    for v in largos:
        a["retencion"][v["id"]] = ana(cab, "retencion_" + v["id"], ini, fin, "audienceWatchRatio,relativeRetentionPerformance",
                                      dimensions="elapsedVideoTimeRatio", filters=f"video=={v['id']}")
    bf = buffer(ini + "T00:00:00Z", AHORA.isoformat(timespec="seconds").replace("+00:00", "Z"))
    datos = {"generado": AHORA.isoformat(), "dias": DIAS, "scope": scope, "canal": canal, "videos": vids, "analytics": a, "buffer": bf, "errores": errores}
    json.dump(datos, open(os.path.join(salida, "estadisticas-chile.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # Resumen en Markdown
    p = print
    p(f"# Estadísticas AIAcciones Chile ({AHORA:%Y-%m-%d %H:%M} UTC, últimos {DIAS} días)\n")
    p(f"Canal {canal['titulo']} ({canal['handle']}): **{canal['suscriptores']} suscriptores**, {canal['vistas']} vistas, {canal['num_videos']} videos.\n")
    p(f"Permisos del token: `{scope}`" + ("" if "yt-analytics" in scope else " (sin yt-analytics.readonly: solo hay datos públicos)") + "\n")
    cortos = [v for v in vids if v["seg"] <= 180]
    largos_t = [v for v in vids if v["seg"] > 180]
    for nom, g in (("Shorts", cortos), ("Largos", largos_t)):
        if g:
            p(f"- {nom}: {len(g)} videos, {sum(v['vistas'] for v in g)} vistas, media {sum(v['vistas'] for v in g)/len(g):.1f}")
    p("\n## Top 15 por vistas\n")
    for v in sorted(vids, key=lambda v: -v["vistas"])[:15]:
        p(f"- {v['vistas']} · {v['seg']}s · {v['fecha'][:10]} · {v['titulo']}")
    tit = {v["id"]: (v["titulo"], v["seg"]) for v in vids}
    ctr = {}
    if a.get("impresiones"):
        c = a["impresiones"]["cols"]
        for f in a["impresiones"]["filas"]:
            ctr[f[0]] = (f[c.index("videoThumbnailImpressions")], f[c.index("videoThumbnailImpressionsClickRate")])
    if a.get("video"):
        c = a["video"]["cols"]
        p("\n## Por video (Analytics, top 25)\n\n| Vistas | Min. vistos | % medio visto | Subs + | Impresiones | CTR | Tipo | Título |\n|---|---|---|---|---|---|---|---|")
        for f in a["video"]["filas"][:25]:
            t, seg = tit.get(f[0], (f[0], 0))
            im, cr = ctr.get(f[0], (None, None))
            p(f"| {f[c.index('views')]} | {f[c.index('estimatedMinutesWatched')]} | {f[c.index('averageViewPercentage')]:.0f}% | "
              f"{f[c.index('subscribersGained')]} | {'—' if im is None else im} | {'—' if cr is None else f'{cr:.1f}%'} | "
              f"{'Short' if seg <= 180 else 'Largo'} | {t[:70]} |")
    for k in ("total", "tipo", "trafico", "externos", "busquedas", "pais", "suscrito", "dispositivo"):
        if a.get(k):
            p(f"\n## {k}\n\n{a[k]['cols']}\n" + "\n".join(str(f) for f in a[k]["filas"][:25]))
    if isinstance(bf, dict) and bf and "nota" not in bf:
        p("\n## Buffer (posts enviados en el período)\n")
        for red, r in sorted(bf.items()):
            tot = {}
            for x in r["posts"]:
                for k, v in x["metricas"].items():
                    if k != "engagementRate" and isinstance(v, (int, float)):
                        tot[k] = tot.get(k, 0) + v
            con = sum(1 for x in r["posts"] if x["metricas"])
            p(f"- {red} ({r['cuenta']}{', DESCONECTADO' if r['desconectado'] else ''}): {len(r['posts'])} posts, {con} con métricas"
              + (f" · {tot}" if tot else "") + (f" · error: {r['error'][:120]}" if r["error"] and not r["posts"] else ""))
    if errores:
        p("\n## Errores\n")
        for k, e in errores.items():
            p(f"- {k}: {e[:200]}")


if __name__ == "__main__":
    main()
