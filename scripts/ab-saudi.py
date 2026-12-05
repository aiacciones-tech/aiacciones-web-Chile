"""Pruebas A/B de miniatura y título en los videos largos de Saudi Arabia AI Stocks (lo usa .github/workflows/ab-saudi.yml).

YouTube no ofrece "Test & Compare" en la API, así que la prueba se hace por turnos:
  * Una carpeta de cola-sa/ entra en prueba si tiene ab.json (lo escriben saudi/diario/gen_meta.py y saudi/educativo/meta_leccion.py):
      {"que": "ambos" | "miniatura" | "titulo",
       "B": {"title": "...", "miniatura": "miniatura-b.png"},
       "estilos": {"A": "fecha", "B": "gancho"}}
    La variante A es la de siempre (meta.json + miniatura.png), con la que se sube el video.
  * Los días se cuentan en hora del Pacífico (los días de YouTube Analytics). El día 0 es el de la subida y muestra la A.
    Después se alterna A/B por días (orden "AB" o "BA", alternado entre videos). Los cron de GitHub llegan con horas de retraso,
    así que cada cambio se apunta en "cambios" y solo cuenta un día "limpio": aquel en que una variante estuvo puesta >= 80 % del día.
  * Cuando cada variante tiene 2 días limpios (o se llega al día 10) se deja la A, se esperan 3 días a que lleguen los datos y se decide:
    por CTR de la miniatura (Reporting API, informe channel_reach_basic_a1) si las dos tienen >= 30 impresiones; si no, por vistas
    por día (YouTube Analytics). Necesita YT_STATS_REFRESH_TOKEN con yt-analytics.readonly; sin él solo se alterna.
  * Las pruebas que la versión anterior cerró "sin datos" (5-dic-2026: los contadores de medianoche nunca llegaban) se reevalúan solas.
El estado de cada prueba queda en cola-sa/<slug>/ab-estado.json (el workflow lo sube a la rama youtube-cola).
Para pausar una prueba (p. ej. si se usa Test & Compare de YouTube Studio en ese video): "pausado": true en ab-estado.json.

  python3 scripts/ab-saudi.py rotar cola-sa     # cambia variantes, mide y cierra pruebas
  python3 scripts/ab-saudi.py resumen cola-sa   # tabla en Markdown con todas las pruebas

Credenciales: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (el de subida, permiso youtube) y, opcional, YT_STATS_REFRESH_TOKEN.
Solo usa la biblioteca estándar de Python.
"""
import csv, io, json, os, sys, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

API = "https://www.googleapis.com"
PT = ZoneInfo("America/Los_Angeles")
MIN_LIMPIOS = 2          # días "limpios" que necesita cada variante
DIAS_MAX = 10            # si para entonces no hay días limpios suficientes, se deja de alternar
LIMPIO = 0.8             # un día es de una variante si estuvo puesta al menos el 80 % del día
ESPERA_DATOS = 3         # días que tardan Analytics y la Reporting API en tener el dato
MIN_IMPRESIONES = 30     # con menos impresiones por variante, se decide por vistas por día
PUEDE_TITULO = True       # False si el token solo tiene permiso de subida (youtube.upload): entonces solo se prueba la miniatura


class Falla(Exception):
    pass


def pedir(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        raise Falla(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}")


def token(refresh):
    datos = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                    "refresh_token": refresh, "grant_type": "refresh_token"}).encode()
    r = json.loads(pedir("https://oauth2.googleapis.com/token", datos, {"Content-Type": "application/x-www-form-urlencoded"}))
    return r["access_token"], set(r.get("scope", "").split())


def leer(p, defecto=None):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else defecto


def guardar(p, x):
    json.dump(x, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def ahora_utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def fecha_pt(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(PT).date()


def variante_del_dia(orden, k):
    """Variante que debe verse el día k: el día 0 (subida, no cuenta) siempre la A; días 1-4 según el orden."""
    return "A" if k <= 0 else orden[(k - 1) % 2]


# ---------- YouTube ----------

def vistas(t, ids):
    out = {}
    for i in range(0, len(ids), 50):
        r = json.loads(pedir(f"{API}/youtube/v3/videos?part=statistics&id={','.join(ids[i:i + 50])}",
                             headers={"Authorization": f"Bearer {t}"}))
        out.update({it["id"]: int(it["statistics"].get("viewCount", 0)) for it in r.get("items", [])})
    return out


def poner_miniatura(t, vid, png):
    pedir(f"{API}/upload/youtube/v3/thumbnails/set?videoId={vid}", open(png, "rb").read(),
          {"Authorization": f"Bearer {t}", "Content-Type": "image/png"})


def poner_titulo(t, vid, titulo):
    r = json.loads(pedir(f"{API}/youtube/v3/videos?part=snippet&id={vid}", headers={"Authorization": f"Bearer {t}"}))
    if not r.get("items"):
        raise Falla("video no encontrado")
    s = r["items"][0]["snippet"]
    if s.get("title") == titulo:
        return
    sn = {k: s[k] for k in ("description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage") if k in s}
    sn["title"] = titulo[:100]
    pedir(f"{API}/youtube/v3/videos?part=snippet", json.dumps({"id": vid, "snippet": sn}).encode(),
          {"Authorization": f"Bearer {t}", "Content-Type": "application/json; charset=UTF-8"}, "PUT")


def aplicar(t, carpeta, ab, est, v):
    """Pone la variante v (miniatura y/o título). Devuelve True si quedó puesta."""
    meta = leer(os.path.join(carpeta, "meta.json"), {})
    png = os.path.join(carpeta, "miniatura.png" if v == "A" else ab["B"].get("miniatura", "miniatura-b.png"))
    titulo = meta.get("title") if v == "A" else ab["B"].get("title")
    que = ab.get("que", "ambos")
    if que in ("ambos", "miniatura") and os.path.exists(png):
        poner_miniatura(t, est["videoId"], png)
    if que in ("ambos", "titulo") and titulo and PUEDE_TITULO:
        poner_titulo(t, est["videoId"], titulo)
    est["mostrada"] = v
    est.setdefault("cambios", []).append({"variante": v, "utc": ahora_utc()})
    return True


def analytics(ts, vid, desde, hasta):
    """Vistas, impresiones y CTR de la miniatura por día (fechas del Pacífico). Si la API no da impresiones, solo vistas."""
    for metricas in ("views,videoThumbnailImpressions,videoThumbnailImpressionsClickRate", "views"):
        q = urllib.parse.urlencode({"ids": "channel==MINE", "startDate": desde.isoformat(), "endDate": hasta.isoformat(),
                                    "metrics": metricas, "dimensions": "day", "filters": f"video=={vid}"})
        try:
            r = json.loads(pedir(f"https://youtubeanalytics.googleapis.com/v2/reports?{q}", headers={"Authorization": f"Bearer {ts}"}))
        except Falla as e:
            if metricas != "views" and "HTTP 400" in str(e):
                continue
            raise
        cols = [c["name"] for c in r.get("columnHeaders", [])]
        return {fila[0]: dict(zip(cols[1:], fila[1:])) for fila in r.get("rows", [])}
    return {}


# ---------- Rotación ----------

def fraccion_a(est, d):
    """Parte del día d (fecha del Pacífico) en que estuvo puesta la variante A, según el registro de cambios.
    Hace falta porque los cron de GitHub llegan con horas de retraso: el cambio casi nunca cae a medianoche."""
    ini = datetime.combine(d, datetime.min.time(), PT).astimezone(timezone.utc)
    fin = datetime.combine(d + timedelta(days=1), datetime.min.time(), PT).astimezone(timezone.utc)
    cambios = sorted((datetime.fromisoformat(c["utc"].replace("Z", "+00:00")), c["variante"]) for c in est.get("cambios", []))
    actual, a = "A", 0.0
    t = ini
    for cuando, v in cambios:
        if cuando <= ini:
            actual = v
            continue
        if cuando >= fin:
            break
        if actual == "A":
            a += (cuando - t).total_seconds()
        t, actual = cuando, v
    if actual == "A":
        a += (fin - t).total_seconds()
    return a / (fin - ini).total_seconds()


def dias_limpios(est, hasta):
    """Días de prueba ya terminados (1..) en que una variante estuvo puesta al menos el 80 % del día: [(fecha, variante)]."""
    ini = date.fromisoformat(est["inicio"]); res = []
    for k in range(1, DIAS_MAX + 1):
        d = ini + timedelta(days=k)
        if d >= hasta:
            break
        fa = fraccion_a(est, d)
        if fa >= LIMPIO:
            res.append((d, "A"))
        elif fa <= 1 - LIMPIO:
            res.append((d, "B"))
    return res


_CTR = {}


def ctr_por_dia(ts, desde):
    """{(video, fecha): [impresiones, clics]} de la Reporting API (informe channel_reach_basic_a1, ver scripts/impacto_saudi.py)."""
    if "datos" in _CTR:
        return _CTR["datos"]
    datos = {}
    try:
        cab = {"Authorization": f"Bearer {ts}"}
        jobs = json.loads(pedir("https://youtubereporting.googleapis.com/v1/jobs", headers=cab)).get("jobs", [])
        job = next((j for j in jobs if j.get("reportTypeId") == "channel_reach_basic_a1"), None)
        pagina = ""
        while job:
            r = json.loads(pedir(f"https://youtubereporting.googleapis.com/v1/jobs/{job['id']}/reports?" + urllib.parse.urlencode(
                {"startTimeAtOrAfter": desde.isoformat() + "T00:00:00Z", **({"pageToken": pagina} if pagina else {})}), headers=cab))
            for rep in r.get("reports", []):
                texto = pedir(rep["downloadUrl"], headers=cab).decode("utf-8", "replace")
                for f in csv.DictReader(io.StringIO(texto)):
                    imp = float(f.get("video_thumbnail_impressions") or 0)
                    c = float(f.get("video_thumbnail_impressions_ctr") or 0)
                    c = c / 100 if c > 1 else c
                    d = f.get("date", ""); d = f"{d[:4]}-{d[4:6]}-{d[6:8]}" if len(d) == 8 else d
                    x = datos.setdefault((f.get("video_id"), d), [0.0, 0.0]); x[0] += imp; x[1] += imp * c
            pagina = r.get("nextPageToken")
            if not pagina:
                break
    except Falla as e:
        print(f"CTR (Reporting API): {e}")
    _CTR["datos"] = datos
    return datos


def evaluar(est, ts, limpios):
    """Suma vistas (Analytics) e impresiones/CTR (Reporting API) de los días limpios de cada variante."""
    filas = analytics(ts, est["videoId"], limpios[0][0], limpios[-1][0])
    ctrs = ctr_por_dia(ts, date.fromisoformat(est["inicio"]))
    tot = {v: {"vistas": 0, "dias": 0, "impresiones": 0.0, "clics": 0.0} for v in "AB"}
    dias = []
    for d, v in limpios:
        n = (filas.get(d.isoformat(), {}).get("views") or 0)
        imp, clics = ctrs.get((est["videoId"], d.isoformat()), [0.0, 0.0])
        tot[v]["vistas"] += n; tot[v]["dias"] += 1; tot[v]["impresiones"] += imp; tot[v]["clics"] += clics
        dias.append({"fecha": d.isoformat(), "variante": v, "vistas": n, "impresiones": round(imp)})
    for v in "AB":
        tot[v]["ctr"] = round(tot[v]["clics"] / tot[v]["impresiones"], 5) if tot[v]["impresiones"] else None
    if tot["A"]["impresiones"] >= MIN_IMPRESIONES and tot["B"]["impresiones"] >= MIN_IMPRESIONES:
        g, metrica = ("B" if tot["B"]["ctr"] > tot["A"]["ctr"] else "A"), "ctr"
    elif tot["A"]["dias"] and tot["B"]["dias"]:
        # vistas por día (puede haber distinto número de días limpios de cada variante)
        g = "B" if tot["B"]["vistas"] / tot["B"]["dias"] > tot["A"]["vistas"] / tot["A"]["dias"] else "A"
        metrica = "vistas por día"
    else:
        g, metrica = "A", "sin datos (se deja la A)"
    est["dias"] = dias
    est["resultado"] = {v: {"vistas": tot[v]["vistas"], "dias": tot[v]["dias"]} for v in "AB"}
    est["analytics"] = {v: {"vistas": tot[v]["vistas"], "impresiones": round(tot[v]["impresiones"]), "ctr": tot[v]["ctr"]} for v in "AB"}
    est["analytics_hecho"] = ahora_utc()
    return g, metrica


def rotar(base):
    hoy = datetime.now(PT).date()
    carpetas = []
    for d in sorted(os.listdir(base)):
        c = os.path.join(base, d)
        if os.path.exists(os.path.join(c, "ab.json")) and os.path.exists(os.path.join(c, "resultado.json")):
            carpetas.append(c)
    if not carpetas:
        print("No hay videos con prueba A/B.")
        return
    n_previas = sum(1 for c in carpetas if os.path.exists(os.path.join(c, "ab-estado.json")))
    global PUEDE_TITULO
    t, permisos_t = token(os.environ["YT_REFRESH_TOKEN"])
    if permisos_t and not permisos_t & {"https://www.googleapis.com/auth/youtube", "https://www.googleapis.com/auth/youtube.force-ssl"}:
        PUEDE_TITULO = False
        print("El token de subida no tiene permiso para editar títulos (solo youtube.upload): se prueba solo la miniatura.")
    ts = None
    if os.environ.get("YT_STATS_REFRESH_TOKEN"):
        try:
            ts, permisos = token(os.environ["YT_STATS_REFRESH_TOKEN"])
            if "https://www.googleapis.com/auth/yt-analytics.readonly" not in permisos:
                print("El token de estadísticas no tiene yt-analytics.readonly: no se puede medir.")
                ts = None
        except Falla as e:
            print(f"Token de estadísticas: {e}")
    if not ts:
        print("Sin YT_SAUDI_STATS_REFRESH_TOKEN las pruebas alternan variantes pero no se pueden medir.")
    estados = {}
    for c in carpetas:
        res = leer(os.path.join(c, "resultado.json")); ab = leer(os.path.join(c, "ab.json"))
        est = leer(os.path.join(c, "ab-estado.json"))
        if est is None:
            est = {"slug": os.path.basename(c), "videoId": res["videoId"], "que": ab.get("que", "ambos"),
                   "variantes": {"A": {"estilo": ab.get("estilos", {}).get("A", "A"), "titulo": leer(os.path.join(c, "meta.json"), {}).get("title")},
                                 "B": {"estilo": ab.get("estilos", {}).get("B", "B"), "titulo": ab["B"].get("title")}},
                   "orden": "AB" if n_previas % 2 == 0 else "BA", "inicio": fecha_pt(res["subido"]).isoformat(),
                   "mostrada": "A", "cambios": [{"variante": "A", "utc": res["subido"]}]}
            n_previas += 1
        estados[c] = (est, ab)
    limite = False
    for c, (est, ab) in estados.items():
        if est.get("pausado"):
            continue
        k = (hoy - date.fromisoformat(est["inicio"])).days
        if k < 0:
            continue
        try:
            # Pruebas cerradas sin datos con la versión anterior (contadores de medianoche que nunca llegaban): se reevalúan.
            if est.get("cerrado") and str(est.get("metrica", "")).startswith("sin datos") and not est.get("reevaluado") and ts:
                limpios = dias_limpios(est, min(hoy, fecha_pt(est["cerrado"])))
                if any(v == "A" for _, v in limpios) and any(v == "B" for _, v in limpios) and (hoy - limpios[-1][0]).days >= ESPERA_DATOS:
                    est["ganador"], est["metrica"] = evaluar(est, ts, limpios)
                    est["reevaluado"] = ahora_utc()
                    print(f"{est['slug']}: reevaluada con {len(limpios)} días limpios -> {est['ganador']} ({est['metrica']})")
                elif k > DIAS_MAX + ESPERA_DATOS:
                    est["reevaluado"] = ahora_utc()  # no hay días limpios de las dos: se queda la A
            if not est.get("cerrado"):
                limpios = dias_limpios(est, date.fromisoformat(est["fin_alternancia"]) if est.get("fin_alternancia") else hoy)
                na = sum(1 for _, v in limpios if v == "A"); nb = len(limpios) - na
                if (na >= MIN_LIMPIOS and nb >= MIN_LIMPIOS) or k > DIAS_MAX:
                    # ya no se alterna: se deja la A mientras llegan los datos (2-3 días) y luego se decide
                    objetivo = "A"
                    est.setdefault("fin_alternancia", hoy.isoformat())
                    if not ts or (limpios and (hoy - limpios[-1][0]).days >= ESPERA_DATOS) or not limpios:
                        if ts and limpios:
                            est["ganador"], est["metrica"] = evaluar(est, ts, limpios)
                        else:
                            est["ganador"], est["metrica"] = "A", "sin datos (se deja la A)"
                        est["cerrado"] = ahora_utc(); objetivo = est["ganador"]
                        r = est.get("resultado") or {}
                        print(f"{est['slug']}: prueba cerrada -> {objetivo} ({est['metrica']}) {json.dumps(est.get('analytics', {}))}")
                else:
                    # alterna por días; si una variante ya tiene sus días limpios, se pone la otra
                    objetivo = variante_del_dia(est["orden"], k)
                    if na >= MIN_LIMPIOS:
                        objetivo = "B"
                    elif nb >= MIN_LIMPIOS:
                        objetivo = "A"
                    est["dias"] = [{"fecha": d.isoformat(), "variante": v, "vistas": None} for d, v in limpios]
                if objetivo != est["mostrada"] and not limite:
                    aplicar(t, c, ab, est, objetivo)
                    print(f"{est['slug']}: día {k}, variante {objetivo}")
            elif est.get("mostrada") != est.get("ganador") and not limite:  # reintento tras un 429 o reevaluación
                aplicar(t, c, ab, est, est["ganador"])
        except Falla as e:
            print(f"{est['slug']}: {e}")
            if "HTTP 429" in str(e):
                limite = True; print("Límite de YouTube alcanzado; se reintenta en la próxima ejecución.")
        guardar(os.path.join(c, "ab-estado.json"), est)


# ---------- Resumen ----------

def resumen(base):
    filas = []; ganadas = {}; tot = {}
    for d in sorted(os.listdir(base)):
        est = leer(os.path.join(base, d, "ab-estado.json"))
        if not est:
            continue
        r = est.get("resultado") or {"A": {"vistas": 0}, "B": {"vistas": 0}}
        an = est.get("analytics") or {}
        ctr = lambda v: f"{an[v]['ctr'] * 100:.1f}%" if an.get(v, {}).get("ctr") is not None else "—"
        estado = "pausada" if est.get("pausado") else (f"gana {est['ganador']} ({est.get('metrica')})" if est.get("cerrado") else f"en curso ({est['mostrada']})")
        filas.append(f"| {est['slug']} | {est['que']} | {est['variantes']['A']['estilo']} / {est['variantes']['B']['estilo']} | {est['orden']} | "
                     f"{r['A']['vistas']} / {r['B']['vistas']} | {ctr('A')} / {ctr('B')} | {estado} |")
        if est.get("cerrado") and not est.get("pausado") and not str(est.get("metrica", "")).startswith("sin datos"):
            par = f"{est['variantes']['A']['estilo']} vs {est['variantes']['B']['estilo']}"
            g = ganadas.setdefault(par, {"A": 0, "B": 0, "n": 0}); g["n"] += 1; g[est["ganador"]] += 1
            t2 = tot.setdefault(par, {"A": 0, "B": 0}); t2["A"] += r["A"]["vistas"]; t2["B"] += r["B"]["vistas"]
    print("## Pruebas A/B de miniatura y título\n")
    if not filas:
        print("Todavía no hay pruebas."); return
    print("| Video | Qué se prueba | Estilos A / B | Orden | Vistas A / B | CTR A / B | Estado |\n|---|---|---|---|---|---|---|")
    print("\n".join(filas))
    for par, g in ganadas.items():
        print(f"\n**{par}**: {g['n']} pruebas cerradas, gana A {g['A']} y B {g['B']} · vistas totales A {tot[par]['A']} / B {tot[par]['B']}.")
    print("\nCon pocas vistas por video, una prueba sola no dice mucho: lo útil es el acumulado de muchas pruebas.")


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "resumen"
    base = sys.argv[2] if len(sys.argv) > 2 else "cola-sa"
    rotar(base) if modo == "rotar" else resumen(base)
