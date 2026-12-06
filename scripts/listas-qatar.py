"""Listas de reproducción de Qatar AI Stocks (@QatarAIStocks), plan de crecimiento de Daniel (5-dic-2026). Lo usa .github/workflows/listas-qatar.yml.
  python3 scripts/listas-qatar.py <raíz del clon de youtube-cola> [máximo de operaciones]
Crea las listas que falten y añade cada vídeo subido de cola-qa/ (resultado.json) a sus listas, el más nuevo arriba.
Qué va a cada lista sale del nombre de la carpeta:
    bolsa-<fecha>                         -> diario (resumen semanal de los jueves; antes, el vídeo diario)
    bolsa-<fecha>-short, accion-<fecha>-short -> shorts-diario
    <empresa>-<periodo>[-short]           -> resultados-<periodo> y empresa-<empresa>
    fundamental-NN-<empresa>[-short]      -> fundamental y empresa-<empresa>
    ta-NN-<empresa>[-short]               -> tecnico y empresa-<empresa>
    calendario-*                          -> calendario
El estado queda en cola-qa/listas.json; antes de añadir nada se sincroniza con YouTube (listas por título y sus vídeos),
así un estado perdido o una ejecución cortada no duplica listas ni vídeos. Un vídeo que Daniel quite a mano de una lista no se vuelve a añadir.
Cada operación gasta 50 unidades de la cuota diaria de la API (10.000, compartida con las subidas del mismo proyecto de Google Cloud),
por eso va por tandas (30 por defecto) y crea como mucho 8 listas por ejecución.
Credenciales: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (las de youtube-qatar.yml; el token tiene permiso «youtube»)."""
import importlib.util, json, os, re, sys, time, urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("youtube_qa", os.path.join(AQUI, "youtube.py"))
yt = importlib.util.module_from_spec(spec); spec.loader.exec_module(yt)
API = "https://www.googleapis.com/youtube/v3"
PERMISOS = {"https://www.googleapis.com/auth/youtube", "https://www.googleapis.com/auth/youtube.force-ssl"}
CANAL = "https://www.youtube.com/@QatarAIStocks"
AVISO = ("محتوى تعليمي وإعلامي فقط من قناة Qatar AI Stocks (أسهم قطر بالذكاء الاصطناعي)، ولا يُعد نصيحة استثمارية. "
         f"الاستثمار في الأسهم ينطوي على مخاطر.\nاشترك في القناة: {CANAL}")
PER = r"[1-4]T\d\d|FY\d\d|[12]S\d\d"
FIJAS = {
    "diario": ("بورصة قطر هذا الأسبوع: الملخص الأسبوعي والتحليل الفني",
               "كل خميس: ملخص أسبوع بورصة قطر (مؤشر QE)، الأخبار، الأسهم الأكثر ارتفاعًا وانخفاضًا، والتحليل الفني الموسع. وقبلها ملخصات الجلسات اليومية."),
    "shorts-diario": ("بورصة قطر في دقيقة: ملخص كل جلسة وسهم اليوم",
                      "فيديوهات قصيرة بعد كل جلسة في بورصة قطر (من الأحد إلى الخميس): إغلاق المؤشر العام، أهم الأرقام، وسهم اليوم."),
    "fundamental": ("التحليل الأساسي ببساطة: أسهم بورصة قطر",
                    "سلسلة أسبوعية تشرح التحليل الأساسي خطوة بخطوة بأرقام شركات قطرية حقيقية: الأرباح، هوامش الربح، مكرر الأرباح والمزيد."),
    "tecnico": ("التحليل الفني ببساطة: أسهم بورصة قطر",
                "سلسلة أسبوعية تشرح التحليل الفني على رسوم أسهم قطرية حقيقية: الاتجاه، الدعوم والمقاومات، المتوسطات والمؤشرات."),
    "calendario": ("تقويم النتائج الأسبوعي: بورصة قطر",
                   "كل أسبوع: الشركات التي تعلن نتائجها وتوزيعاتها في بورصة قطر والأسواق العالمية خلال الأيام القادمة."),
}


def leer(p, defecto=None):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else defecto


def guardar(p, x):
    json.dump(x, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def claves(slug):
    base = re.sub(r"-short$", "", slug); corto = base != slug
    if re.fullmatch(r"bolsa-\d{4}-\d\d-\d\d", base):
        return ["shorts-diario"] if corto else ["diario"]
    if re.fullmatch(r"accion-\d{4}-\d\d-\d\d", base):
        return ["shorts-diario"]
    if base.startswith("calendario-"):
        return ["calendario"]
    m = re.fullmatch(r"(fundamental|ta)-\d+-(.+)", base)
    if m:
        return [{"ta": "tecnico"}.get(m.group(1), m.group(1)), f"empresa-{m.group(2)}"]
    m = re.fullmatch(rf"(.+)-({PER})", base)
    if m:
        return [f"resultados-{m.group(2)}", f"empresa-{m.group(1)}"]
    return []  # bienvenida-*, etc.


def nombres_empresas(cola):
    """Nombre árabe de cada empresa: lo que va antes de «:» en el título del Short de resultados (p. ej. «وقود: صافي ربح ...»)."""
    out = {}
    for slug in os.listdir(cola):
        m = re.fullmatch(rf"(.+)-({PER})-short", slug)
        meta = leer(os.path.join(cola, slug, "meta.json"))
        if m and meta and ":" in meta.get("title", ""):
            out.setdefault(m.group(1), meta["title"].split(":")[0].strip())
    return out


def periodo_txt(p):
    if p[1] == "T": return f"الربع {'الأول الثاني الثالث الرابع'.split()[int(p[0]) - 1]} 20{p[-2:]}"
    if p[1] == "S": return f"النصف {'الأول الثاني'.split()[int(p[0]) - 1]} 20{p[-2:]}"
    return "العام 20" + p[-2:]


def titulo_lista(k, nombres):
    if k in FIJAS:
        return FIJAS[k]
    if k.startswith("resultados-"):
        p = periodo_txt(k.split("-", 1)[1])
        return (f"نتائج {p}: شركات بورصة قطر", f"نتائج {p} لشركات بورصة قطر في فيديوهات قصيرة وطويلة: الأرباح والإيرادات والتوزيعات من إفصاحات الشركات.")
    eid = k.split("-", 1)[1]; n = nombres.get(eid, eid.upper())
    return (f"سهم {n}: النتائج والتحليل", f"كل فيديوهات Qatar AI Stocks عن {n} في بورصة قطر: النتائج، التحليل الأساسي والفني، والفيديوهات القصيرة.")


def api(t, ruta, cuerpo):
    _, _, r = yt.pedir(f"{API}/{ruta}", json.dumps(cuerpo).encode(),
                       {"Authorization": f"Bearer {t}", "Content-Type": "application/json; charset=UTF-8"}, "POST")
    return json.loads(r)


def token_con_permisos():
    datos = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                    "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    _, _, r = yt.pedir("https://oauth2.googleapis.com/token", datos, {"Content-Type": "application/x-www-form-urlencoded"})
    r = json.loads(r)
    return r["access_token"], set(r.get("scope", "").split())


def leer_api(t, ruta):
    items, tok = [], ""
    while True:
        _, _, r = yt.pedir(f"{API}/{ruta}&maxResults=50" + (f"&pageToken={tok}" if tok else ""), headers={"Authorization": f"Bearer {t}"})
        r = json.loads(r); items += r.get("items", []); tok = r.get("nextPageToken")
        if not tok:
            return items


def sincronizar(t, est, subidos, nombres):
    por_titulo = {}
    for p in leer_api(t, "playlists?part=snippet&mine=true"):
        por_titulo.setdefault(p["snippet"]["title"], p["id"])
    for k in {k for slug in subidos for k in claves(slug)}:
        tit = titulo_lista(k, nombres)[0]
        if tit in por_titulo:
            est["listas"][k] = {"id": por_titulo[tit], "titulo": tit}
    por_video = {}
    for slug, (_, vid) in subidos.items():
        por_video.setdefault(vid, []).append(slug)
    for k, l in est["listas"].items():
        for it in leer_api(t, f"playlistItems?part=contentDetails&playlistId={l['id']}"):
            for slug in por_video.get(it["contentDetails"]["videoId"], []):
                if k not in est["añadidos"].setdefault(slug, []):
                    est["añadidos"][slug].append(k)


def listas(raiz, maximo=30, max_nuevas=8):
    cola = os.path.join(raiz, "cola-qa"); est_p = os.path.join(cola, "listas.json")
    est = leer(est_p, {"listas": {}, "añadidos": {}}); est.setdefault("listas", {}); est.setdefault("añadidos", {})
    subidos = {}
    for slug in sorted(os.listdir(cola)):
        r = leer(os.path.join(cola, slug, "resultado.json"))
        if r and r.get("videoId") and r.get("privacy", "public") == "public" and claves(slug):
            subidos[slug] = (r.get("subido", ""), r["videoId"])
    t, permisos = token_con_permisos()
    if not permisos & PERMISOS:
        print(f"AVISO: el token YT_QA_REFRESH_TOKEN no tiene el permiso «youtube» ({' '.join(sorted(permisos))}); no se pueden crear listas.")
        return
    nombres = nombres_empresas(cola)
    sincronizar(t, est, subidos, nombres); guardar(est_p, est)
    pend = sorted((sub, slug, vid, k) for slug, (sub, vid) in subidos.items() for k in claves(slug) if k not in est["añadidos"].get(slug, []))
    pend = [x[1:] for x in pend]  # por fecha de subida: con "position": 0 el más nuevo queda arriba
    print(f"{len(est['listas'])} listas, {len(pend)} añadidos pendientes.")
    ops = nuevas = 0
    for slug, vid, k in pend:
        if ops >= maximo:
            print(f"Tope de {maximo} operaciones por ejecución (cuota de la API): el resto, en la próxima."); break
        if k not in est["listas"] and nuevas >= max_nuevas:
            continue
        try:
            if k not in est["listas"]:
                titulo, desc = titulo_lista(k, nombres)
                r = api(t, "playlists?part=snippet,status", {"snippet": {"title": titulo[:150], "description": f"{desc}\n\n{AVISO}"[:5000],
                        "defaultLanguage": "ar"}, "status": {"privacyStatus": "public"}})
                est["listas"][k] = {"id": r["id"], "titulo": titulo}; ops += 1; nuevas += 1
                print(f"Lista creada: {titulo} ({r['id']})"); time.sleep(2)
            api(t, "playlistItems?part=snippet", {"snippet": {"playlistId": est["listas"][k]["id"], "position": 0,
                    "resourceId": {"kind": "youtube#video", "videoId": vid}}})
            ops += 1; est["añadidos"].setdefault(slug, []).append(k)
            print(f"{slug} -> {k}"); time.sleep(1)
        except SystemExit as e:  # yt.pedir sale con el error HTTP
            print(f"{slug} -> {k}: {str(e)[:300]}")
            if "quota" in str(e).lower() or "HTTP 429" in str(e):
                print("Límite de YouTube: se sigue en la próxima ejecución."); break
            if "videoNotFound" in str(e) or "HTTP 404" in str(e):
                est["añadidos"].setdefault(slug, []).append(k)
        finally:
            guardar(est_p, est)
    guardar(est_p, est)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    listas(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 30)
