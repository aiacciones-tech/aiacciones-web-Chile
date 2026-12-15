"""Manda a Buffer los posts para X, LinkedIn, TikTok e Instagram que la rutina nocturna deja en cola/ de la rama youtube-cola
(lo usa .github/workflows/buffer.yml).

Cada post es un archivo cola/<slug>/post-x.txt (X) o cola/<slug>/post-linkedin.txt (LinkedIn).
LinkedIn con video: cola/<slug>-short/post-linkedin.txt va con el video.mp4 del Short adjunto (Daniel, 8-nov-2026).
TikTok: cola/<slug>-short/post-tiktok.txt, junto al video.mp4 del Short; el video se manda a Buffer por su
enlace público en GitHub (raw.githubusercontent.com, fijado al commit), así que el repo debe seguir público.
Si el texto trae {youtube}, se reemplaza por el enlace del video de cola/<slug>/resultado.json; mientras
el video no esté subido, el post espera. Si el video quedó privado, el post va a Borradores en vez de publicarse.
Al mandarlo escribe cola/<slug>/buffer.json (X) o buffer-linkedin.json con el ID del post en Buffer, y no
vuelve a mandarlo (buffer-tiktok.json para TikTok). Si LinkedIn o TikTok todavía no están conectados en
Buffer, sus posts esperan sin dar error.

  python3 scripts/buffer.py verificar      # solo prueba la clave y muestra los canales
  python3 scripts/buffer.py programar cola # manda lo pendiente

Secreto del repo: BUFFER_API_KEY (Buffer > Settings > API).
Secreto BUFFER_API_KEY_CL2 (15-dic-2026): cuenta nueva de Buffer de Chile (X @aiacciones, LinkedIn AIAcciones Chile y
LinkedIn AIAcciones España), porque la de BUFFER_API_KEY agotó su cupo mensual de la API. Si está, va primero; la
antigua queda de respaldo, y una cuenta que responde 401 o 429 se salta sin parar a las demás.
BUFFER_CACHE_DIR (opcional): carpeta donde se guarda la lista de canales de cada cuenta por 6 horas, para no gastar
el cupo de la API en cada corrida (el workflow la conserva entre corridas con actions/cache). `verificar` la renueva.
Variables del repo (opcionales, Settings > Secrets and variables > Actions > Variables):
  BUFFER_MODO   ahora (por defecto: se publica en X al tiro), cola (en el próximo horario
                de la cola de Buffer) o borrador (queda en Borradores y Daniel lo aprueba)
  BUFFER_HORA   no (por defecto: los posts de Chile salen al tiro, también de noche) o una hora de Chile
                HH:MM: un post mandado entre las 21:00 y esa hora se programa para esa hora.
                "no" lo desactiva (todo sale al tiro).
  BUFFER_CANAL           ID del canal de X, si la cuenta tiene más de uno
  BUFFER_CANAL_LINKEDIN  ID del canal de LinkedIn, si hay más de uno (perfil y página)
  BUFFER_CANAL_TIKTOK    ID del canal de TikTok, si hay más de uno
  BUFFER_CANAL_LINKEDIN_ES  ID de la página de LinkedIn de AIAcciones España (para cola-es/)
Secreto opcional BUFFER_API_KEY_ES: clave de una segunda cuenta de Buffer solo para España (el plan gratis
admite 3 canales por cuenta). Si existe, cola-es/ usa esa cuenta; si no, la de Chile. Un canal de esa cuenta
cuyo nombre diga "chile" (p. ej. el TikTok aiaccioneschile) es de Chile y lo usa cola/.
Secreto opcional BUFFER_API_KEY_ES2: tercera cuenta de Buffer, también solo de España (Instagram aiacciones.espana).
Instagram: <cola>/<slug>/post-instagram.txt junto a video.mp4 (se publica como Reel) o a imagen.png (post en
el feed, 1080x1350). Vale para cola/ (Chile) y cola-es/ (España).
X, LinkedIn y Facebook: si en la carpeta hay imagen.png, el post la lleva adjunta (p. ej. un calendario).
España: `programar cola-es` manda los posts de cola-es/ solo a canales cuyo nombre diga "espana"/"españa"
(hoy, la página de LinkedIn); si no hay canal de España para esa red, el post espera. Con dos páginas
de LinkedIn conectadas, Chile usa la que se llama "chile".
EAU (Emiratos, canal @AIStocksUAE, posts en árabe): `programar cola-eau` manda los posts de cola-eau/ con su
propia cuenta de Buffer (secreto BUFFER_ACCESS_TOKEN_EAU, que el workflow pasa como BUFFER_API_KEY_EAU) y, si
existe, una segunda (BUFFER_ACCESS_TOKEN_EAU2, para pasar del límite de 3 canales del plan gratis); todos
los canales de esas cuentas son de EAU. Todo post de EAU lleva el enlace al canal de YouTube (se agrega si falta) y nunca usa los de Chile ni España. Si hay más de un canal de una red,
variable BUFFER_CANAL_EAU, BUFFER_CANAL_LINKEDIN_EAU, BUFFER_CANAL_TIKTOK_EAU o BUFFER_CANAL_INSTAGRAM_EAU.
Qatar (canal @QatarAIStocks, posts en árabe): igual que EAU, `programar cola-qa` con su propia cuenta de Buffer
(secreto BUFFER_ACCESS_TOKEN_QA, que el workflow pasa como BUFFER_API_KEY_QA, y opcional BUFFER_ACCESS_TOKEN_QA2);
variables con sufijo _QA (BUFFER_CANAL_QA, BUFFER_CANAL_LINKEDIN_QA, ...).
Arabia Saudita (canal Saudi Arabia AI Stocks, posts en árabe): igual que Qatar, `programar cola-sa` con su propia
cuenta de Buffer (secreto BUFFER_ACCESS_TOKEN_SAUDI, que el workflow pasa como BUFFER_API_KEY_SA, y opcional
BUFFER_ACCESS_TOKEN_SAUDI2); variables con sufijo _SA (BUFFER_CANAL_SA, BUFFER_CANAL_LINKEDIN_SA, ...).
Baréin (canal Bahrain AI Stocks, posts en árabe): igual que Arabia Saudita, `programar cola-bahrain` con su propia
cuenta de Buffer (secreto BUFFER_ACCESS_TOKEN_BAHRAIN, que el workflow pasa como BUFFER_API_KEY_BAHRAIN, y opcional
BUFFER_ACCESS_TOKEN_BAHRAIN2 / _BAHRAIN3 por el límite de 3 canales del plan gratis); variables con sufijo _BAHRAIN.
Nabd Wall Street (نبض وول ستريت, en árabe): `programar cola-nabd` con su propia cuenta de Buffer (secreto
BUFFER_API_KEY_NABD: LinkedIn, X y TikTok) y una segunda para Instagram (BUFFER_API_KEY_NABD_IG, por el límite de
3 canales del plan gratis); variables con sufijo _NABD. `verificar nabd` prueba solo esas cuentas.
Threads: <cola>/<slug>/post-threads.txt (máximo 500 caracteres), con imagen.png o miniatura.png adjunta si hay.
EAU (Daniel, 23-nov-2026): en cola-eau/, sin post-threads.txt, Threads usa el post-x.txt del video largo (diario,
fundamental, resultados). Lo manda .github/workflows/buffer-threads-EAU.yml con estas variables de entorno:
  BUFFER_REDES=threads        solo esas redes (separadas por comas)
  BUFFER_SOLO_ALTERNO=si      solo carpetas sin el archivo propio de la red (post-threads.txt lo manda buffer.yml)
  BUFFER_DESDE=AAAA-MM-DD     solo videos subidos a YouTube desde ese día (resultado.json "subido"), para no
                              repetir en Threads los videos viejos
Solo usa la biblioteca estándar de Python.
"""
import hashlib, json, os, re, subprocess, sys, unicodedata, urllib.request
import time as reloj
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

API = "https://api.buffer.com"
MODOS = {"ahora": "shareNow", "cola": "addToQueue", "borrador": "addToQueue"}


CLAVE = "BUFFER_API_KEY"  # España usa BUFFER_API_KEY_ES (su propia cuenta de Buffer) si existe


class ClaveCaida(Exception):
    """La clave de Buffer no sirve ahora (401) o su cuenta agotó el cupo de la API (429)."""


def gql(consulta):
    req = urllib.request.Request(API, json.dumps({"query": consulta}).encode(), {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {os.environ[CLAVE]}",
    })
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            datos = json.loads(r.read())
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode("utf-8", "replace")
        if e.code == 401:
            raise ClaveCaida(f"Buffer rechazó la clave (401). Revisa el secreto {CLAVE}.")
        if e.code == 429:
            raise ClaveCaida(f"La cuenta de Buffer de {CLAVE} agotó su cupo de la API (429): {cuerpo[:300]}")
        sys.exit(f"Error HTTP {e.code} de Buffer: {cuerpo[:800]}")
    if datos.get("errors"):
        sys.exit(f"Error de Buffer: {json.dumps(datos['errors'], ensure_ascii=False)[:800]}")
    return datos["data"]


def largo_x(texto):
    """Largo ponderado de X: cada URL cuenta 23, emojis y la mayoría de símbolos cuentan 2."""
    texto = re.sub(r"https?://\S+", "x" * 23, texto)
    n = 0
    for c in texto:
        o = ord(c)
        if o in (0xFE0F, 0x200D):
            continue
        n += 1 if (o <= 0x10FF or 0x2000 <= o <= 0x200D or 0x2010 <= o <= 0x201F
                   or 0x2032 <= o <= 0x2037) else 2
    return n


CACHE_HORAS = 6
REFRESCAR = False  # verificar: siempre pide la lista a Buffer


def canales():
    """Canales de la cuenta de CLAVE (de BUFFER_CACHE_DIR si se pidieron hace menos de 6 horas)."""
    carpeta = os.environ.get("BUFFER_CACHE_DIR")
    ruta = None
    if carpeta:
        huella = hashlib.sha256(os.environ[CLAVE].encode()).hexdigest()[:16]
        ruta = os.path.join(os.path.expanduser(carpeta), f"canales-{huella}.json")
        if not REFRESCAR and os.path.exists(ruta) and reloj.time() - os.path.getmtime(ruta) < CACHE_HORAS * 3600:
            try:
                return [dict(c, clave=CLAVE) for c in json.load(open(ruta, encoding="utf-8"))]
            except (ValueError, OSError):
                pass
    todos = canales_api()
    if ruta:
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        json.dump(todos, open(ruta, "w", encoding="utf-8"), ensure_ascii=False)
    return todos


def canales_api():
    orgs = gql("query { account { organizations { id name } } }")["account"]["organizations"]
    todos = []
    for org in orgs:
        q = 'query { channels(input: {organizationId: %s}) { id name displayName service isQueuePaused } }'
        for c in gql(q % json.dumps(org["id"]))["channels"]:
            todos.append(dict(c, org=org["name"], clave=CLAVE))
    return todos


REDES = {
    "x": {"nombre": "X", "archivo": "post-x.txt", "registro": "buffer.json", "servicios": ("twitter", "x"),
          "variable": "BUFFER_CANAL", "limite": 280, "largo": largo_x, "obligatoria": True, "imagen": True},
    "linkedin": {"nombre": "LinkedIn", "archivo": "post-linkedin.txt", "registro": "buffer-linkedin.json",
                 "servicios": ("linkedin",), "variable": "BUFFER_CANAL_LINKEDIN", "limite": 3000,
                 "largo": len, "obligatoria": False, "imagen": True, "video_short": True},
    "tiktok": {"nombre": "TikTok", "archivo": "post-tiktok.txt", "registro": "buffer-tiktok.json",
               "servicios": ("tiktok",), "variable": "BUFFER_CANAL_TIKTOK", "limite": 2200,
               "largo": len, "obligatoria": False, "video": True},
    "instagram": {"nombre": "Instagram", "archivo": "post-instagram.txt", "registro": "buffer-instagram.json",
                  "servicios": ("instagram",), "variable": "BUFFER_CANAL_INSTAGRAM", "limite": 2200,
                  "largo": len, "obligatoria": False, "video": True, "imagen": True,
                  "metadata": "{instagram: {type: reel, shouldShareToFeed: true}}"},
    # Página de Facebook (hoy solo EAU): post-facebook.txt o, en cola-eau/, el mismo texto de post-linkedin.txt
    "facebook": {"nombre": "Facebook", "archivo": "post-facebook.txt", "registro": "buffer-facebook.json",
                 "servicios": ("facebook",), "variable": "BUFFER_CANAL_FACEBOOK", "limite": 63206,
                 "largo": len, "obligatoria": False, "alterno_eau": "post-linkedin.txt", "imagen": True},
    # Threads (hoy solo Baréin): post-threads.txt, máximo 500 caracteres
    "threads": {"nombre": "Threads", "archivo": "post-threads.txt", "registro": "buffer-threads.json",
                "servicios": ("threads",), "variable": "BUFFER_CANAL_THREADS", "limite": 500,
                "largo": len, "obligatoria": False, "imagen": True, "alterno_pais": {"eau": "post-x.txt"}},
}


def archivo_post(carpeta, r, pais):
    """El archivo de texto del post de esa red en la carpeta, o None si no hay."""
    solo_alterno = (os.environ.get("BUFFER_SOLO_ALTERNO") or "").strip().lower() == "si"
    # alterno_pais solo vale con BUFFER_SOLO_ALTERNO=si: así una corrida normal nunca manda los videos viejos a Threads
    alternos = (r.get("alterno_eau") if pais in ("eau", "qatar", "saudi", "bahrain") else None,
                r.get("alterno_pais", {}).get(pais) if solo_alterno else None)
    for nombre in ((() if solo_alterno else (r["archivo"],)) + alternos):
        if nombre and os.path.isfile(os.path.join(carpeta, nombre)):
            if solo_alterno and os.path.isfile(os.path.join(carpeta, r["archivo"])):
                return None  # esa carpeta tiene su propio archivo: la manda el otro workflow
            return nombre
    return None


def redes_activas():
    """Las redes de BUFFER_REDES (p. ej. threads), o todas."""
    pedidas = [x.strip().lower() for x in (os.environ.get("BUFFER_REDES") or "").split(",") if x.strip()]
    return {red: r for red, r in REDES.items() if not pedidas or red in pedidas}


def subido_antes(carpeta):
    """Con BUFFER_DESDE (AAAA-MM-DD): True si la carpeta no tiene video subido a YouTube desde ese día.
    Sin resultado.json todavía no cuenta (espera la subida; p. ej. calendario-3T26 es solo imagen y nunca sale)."""
    desde = (os.environ.get("BUFFER_DESDE") or "").strip()
    if not desde:
        return False
    res = os.path.join(carpeta, "resultado.json")
    if not os.path.isfile(res):
        return True
    subido = json.load(open(res, encoding="utf-8")).get("subido") or ""
    return not subido or subido[:10] < desde


CANAL_CL = "youtube.com/@aiaccioneschile"  # canal de YouTube de Chile
CLAVES_CL = ("BUFFER_API_KEY_CL2", "BUFFER_API_KEY")  # cuentas de Buffer de Chile: la nueva (15-dic-2026) primero
CLAVES_ES = ("BUFFER_API_KEY_ES", "BUFFER_API_KEY_ES2")  # cuentas de Buffer solo de España
CLAVES_EAU = ("BUFFER_API_KEY_EAU", "BUFFER_API_KEY_EAU2")  # cuentas de Buffer solo de EAU (@AIStocksUAE)
CANAL_EAU = "https://www.youtube.com/@AIStocksUAE"
CLAVES_QA = ("BUFFER_API_KEY_QA", "BUFFER_API_KEY_QA2")  # cuentas de Buffer solo de Qatar (@QatarAIStocks)
CANAL_QA = "https://www.youtube.com/@QatarAIStocks"
CLAVES_SA = ("BUFFER_API_KEY_SA", "BUFFER_API_KEY_SA2")  # cuentas de Buffer solo de Arabia Saudita
CANAL_SA = "https://www.youtube.com/@SaudiArabiaAIStocks"  # handle por confirmar
CLAVES_BH = ("BUFFER_API_KEY_BAHRAIN", "BUFFER_API_KEY_BAHRAIN2", "BUFFER_API_KEY_BAHRAIN3")  # cuentas solo de Baréin
CANAL_BH = "https://www.youtube.com/@BahrainAIStocks"  # handle por confirmar cuando Daniel cree el canal
CLAVES_NABD = ("BUFFER_API_KEY_NABD", "BUFFER_API_KEY_NABD_IG")  # cuentas de Buffer de Nabd Wall Street (LinkedIn, X y TikTok; Instagram)
CANAL_NABD = "https://www.youtube.com/channel/UCRU3n034y5dJBEGnhAKjhfQ"
CLAVES_GE = ("BUFFER_API_KEY_GE", "BUFFER_API_KEY_IG_GE")  # cuentas de Buffer de Wall Street auf Deutsch (alemán)
CANAL_GE = "https://www.youtube.com/channel/UC23KiHTq_lULliZwAM3dEpA"
SUFIJOS = {"chile": "", "espana": "_ES", "eau": "_EAU", "qatar": "_QA", "saudi": "_SA", "bahrain": "_BAHRAIN", "nabd": "_NABD", "ge": "_GE"}
# países con cuentas de Buffer propias (todos sus canales son de ese país) y su canal de YouTube
PROPIOS = {"eau": (CLAVES_EAU, CANAL_EAU, "BUFFER_ACCESS_TOKEN_EAU", "EAU"),
           "qatar": (CLAVES_QA, CANAL_QA, "BUFFER_ACCESS_TOKEN_QA", "Qatar"),
           "saudi": (CLAVES_SA, CANAL_SA, "BUFFER_ACCESS_TOKEN_SAUDI", "Arabia Saudita"),
           "bahrain": (CLAVES_BH, CANAL_BH, "BUFFER_ACCESS_TOKEN_BAHRAIN", "Baréin"),
           "nabd": (CLAVES_NABD, CANAL_NABD, "BUFFER_API_KEY_NABD", "Nabd Wall Street"),
           "ge": (CLAVES_GE, CANAL_GE, "BUFFER_API_KEY_GE", "Wall Street auf Deutsch")}


def sin_tildes(t):
    return unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()


def es_de(c, pais):
    nombre = sin_tildes(f"{c['name']} {c.get('displayName') or ''}")
    # un canal que dice "chile" es de Chile aunque esté en la cuenta de España (p. ej. el TikTok aiaccioneschile)
    if "chile" in nombre:
        return pais == "chile"
    # el resto de la cuenta de Buffer de España es de España, aunque su nombre no lo diga (p. ej. @AIAccionesES)
    if c.get("clave") in CLAVES_ES:
        return pais == "espana"
    return pais in nombre


CHILE_SIN_CUENTA = False  # ninguna clave de Chile responde: X de Chile deja de ser obligatoria y espera


def canales_chile():
    """Canales de las cuentas de Chile (BUFFER_API_KEY_CL2 y BUFFER_API_KEY), más los de las cuentas de España cuyo
    nombre dice "chile". Una cuenta caída (401/429) se salta; si un canal está en dos cuentas, vale la primera."""
    global CLAVE, CHILE_SIN_CUENTA
    lista, vistos, sirven = [], set(), 0
    for clave in CLAVES_CL + CLAVES_ES:
        if not os.environ.get(clave):
            continue
        CLAVE = clave
        try:
            nuevos = canales()
        except ClaveCaida as e:
            print(f"Aviso: {e}. Sigo con las otras cuentas.")
            continue
        if clave in CLAVES_CL:
            sirven += 1
        else:
            nuevos = [c for c in nuevos if es_de(c, "chile")]
        for c in nuevos:
            marca = (c["service"].lower(), sin_tildes(c["name"]))
            if marca not in vistos:
                vistos.add(marca)
                lista.append(c)
    CHILE_SIN_CUENTA = not sirven
    if CHILE_SIN_CUENTA:
        print("Aviso: ninguna cuenta de Buffer de Chile responde (BUFFER_API_KEY_CL2 / BUFFER_API_KEY); "
              "X y LinkedIn de Chile quedan pendientes.")
    usar_clave("chile")
    return lista


def elegir_canal(red, lista, pais="chile"):
    """El canal de Buffer de esa red para ese país, o None si no está conectado y la red es opcional."""
    r = REDES[red]
    variable = r["variable"] + SUFIJOS[pais]
    if os.environ.get(variable):
        elegido = [c for c in lista if c["id"] == os.environ[variable]]
    else:
        elegido = [c for c in lista if c["service"].lower() in r["servicios"]]
        if pais == "espana":
            elegido = [c for c in elegido if es_de(c, "espana")]
        elif pais in PROPIOS:
            elegido = [c for c in elegido if c.get("clave") in PROPIOS[pais][0]]
        elif len(elegido) > 1:
            # Chile: si también está conectado el canal de España, ese no cuenta
            elegido = [c for c in elegido if not es_de(c, "espana")] or elegido
            if len(elegido) > 1:
                elegido = [c for c in elegido if es_de(c, "chile")] or elegido
    if not elegido and (pais != "chile" or not r["obligatoria"] or CHILE_SIN_CUENTA):
        return None
    if len(elegido) != 1:
        sys.exit(f"Encontré {len(elegido)} canales de {r['nombre']} en Buffer; conecta uno o define la variable "
                 f"{variable}. Canales: {[(c['service'], c['name'], c['id']) for c in lista]}")
    return elegido[0]


def canales_espana():
    """Canales de España de sus propias cuentas de Buffer (BUFFER_API_KEY_ES y BUFFER_API_KEY_ES2)."""
    global CLAVE
    propios = []
    for clave in CLAVES_ES:
        if os.environ.get(clave):
            CLAVE = clave
            propios += [c for c in canales() if es_de(c, "espana")]
    return propios


def canales_eau(pais="eau"):
    """Canales de las cuentas propias de ese país (EAU: BUFFER_API_KEY_EAU y _EAU2; Qatar: _QA y _QA2), o [] si no hay clave."""
    global CLAVE
    lista = []
    for clave in PROPIOS[pais][0]:
        if os.environ.get(clave):
            CLAVE = clave
            lista += canales()
    return lista


def usar_clave(pais):
    global CLAVE
    if pais == "espana" and os.environ.get("BUFFER_API_KEY_ES"):
        CLAVE = "BUFFER_API_KEY_ES"
    else:
        CLAVE = next((c for c in CLAVES_CL if os.environ.get(c)), "BUFFER_API_KEY")


def verificar_propio(pais):
    """Solo la cuenta de Buffer de ese país (p. ej. `verificar nabd`), sin tocar las claves de Chile."""
    claves, _, secreto, rotulo = PROPIOS[pais]
    if not os.environ.get(claves[0]):
        sys.exit(f"{rotulo}: falta el secreto {secreto}.")
    lista = canales_eau(pais)
    for c in lista:
        print(f"- {c['service']}: {c.get('displayName') or c['name']} [{c['id']}] en {c['org']} ({c['clave']})")
    for red in REDES:
        ea = elegir_canal(red, lista, pais)
        print(f"{rotulo}, {REDES[red]['nombre']}: " + (f"{ea.get('displayName') or ea['name']} [{ea['id']}]" if ea else "sin canal"))


def verificar():
    global REFRESCAR
    REFRESCAR = True
    lista = canales_chile()
    for c in lista:
        pausa = " (cola en pausa)" if c.get("isQueuePaused") else ""
        print(f"- {c['service']}: {c.get('displayName') or c['name']} [{c['id']}] en {c['org']}{pausa}")
    modo = os.environ.get("BUFFER_MODO") or "ahora"
    x = elegir_canal("x", lista)
    print(f"OK: la clave funciona y los posts irán a X como @{x['name']} ({x['clave']}) en modo {modo}." if x
          else "X de Chile: sin cuenta de Buffer que responda.")
    hora = os.environ.get("BUFFER_HORA") or "no"
    print("Posts de noche: salen al tiro." if hora.strip().lower() == "no"
          else f"Posts mandados entre las 21:00 y las {hora} (hora de Chile) salen a las {hora}.")
    li = elegir_canal("linkedin", lista)
    print(f"OK: LinkedIn como {li.get('displayName') or li['name']} ({li['clave']})." if li
          else "LinkedIn todavía no está conectado en Buffer.")
    tt = elegir_canal("tiktok", lista)
    print(f"OK: TikTok como {tt.get('displayName') or tt['name']}." if tt
          else "TikTok todavía no está conectado en Buffer.")
    fb = elegir_canal("facebook", lista)
    if fb:
        print(f"OK: Facebook como {fb.get('displayName') or fb['name']}.")
    ig = elegir_canal("instagram", lista)
    print(f"OK: Instagram como {ig.get('displayName') or ig['name']}." if ig
          else "Instagram de Chile todavía no está conectado en Buffer.")
    usar_clave("espana")
    if CLAVE not in CLAVES_CL:
        print("España usa su propia cuenta de Buffer (BUFFER_API_KEY_ES):")
        propios = canales_espana()
        for c in propios:
            print(f"- {c['service']}: {c.get('displayName') or c['name']} [{c['id']}] en {c['org']}")
        servicios = {c["service"].lower() for c in propios}
        lista = propios + [c for c in lista if c["service"].lower() not in servicios]
    for red in REDES:
        es = elegir_canal(red, lista, "espana")
        print(f"España, {REDES[red]['nombre']}: " + (es.get("displayName") or es["name"] if es else "sin canal"))
    for pais, (claves, _, secreto, rotulo) in PROPIOS.items():
        if not os.environ.get(claves[0]):
            print(f"{rotulo}: falta el secreto {secreto}.")
            continue
        print(f"{rotulo} usa sus propias cuentas de Buffer ({secreto} y {secreto}2):")
        lista = canales_eau(pais)
        for c in lista:
            print(f"- {c['service']}: {c.get('displayName') or c['name']} [{c['id']}] en {c['org']} ({c['clave']})")
        for red in REDES:
            ea = elegir_canal(red, lista, pais)
            print(f"{rotulo}, {REDES[red]['nombre']}: " + (ea.get("displayName") or ea["name"] if ea else "sin canal"))


CHILE = ZoneInfo("America/Santiago")
NOCHE = 21  # desde las 21:00 de Chile casi nadie ve los posts: esperan a la mañana


def hora_manana(ahora=None):
    """dueAt (ISO UTC) de la próxima BUFFER_HORA de Chile si ahora es de noche, o None si el post sale al tiro."""
    hora = (os.environ.get("BUFFER_HORA") or "no").strip().lower()
    if hora == "no":
        return None
    try:
        h, m = (int(x) for x in hora.split(":"))
        manana = time(h, m)
    except ValueError:
        sys.exit(f"BUFFER_HORA debe ser HH:MM (p. ej. 08:00) o no, no {hora!r}.")
    ahora = (ahora or datetime.now(timezone.utc)).astimezone(CHILE)
    if manana <= ahora.time() < time(NOCHE):
        return None
    dia = ahora.date() + timedelta(days=ahora.time() >= time(NOCHE))
    return datetime.combine(dia, manana, CHILE).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def texto_final(carpeta, archivo="post-x.txt"):
    """Devuelve (texto, privado) o (None, motivo) si el video todavía no está subido."""
    texto = open(os.path.join(carpeta, archivo), encoding="utf-8").read().strip()
    res_path = os.path.join(carpeta, "resultado.json")
    res = json.load(open(res_path, encoding="utf-8")) if os.path.exists(res_path) else None
    if "{youtube}" in texto:
        if not res:
            return None, "esperando que el video se suba a YouTube"
        texto = texto.replace("{youtube}", f"https://youtu.be/{res['videoId']}")
    # solo enlaces a un video (no el del canal, p. ej. youtube.com/@AIStocksUAE)
    con_video = re.search(r"youtu\.be/|youtube\.com/(watch|shorts/)", texto)
    privado = bool(con_video and (not res or res.get("privacy") != "public"))
    return texto, privado


def enlace_video(carpeta, nombre="video.mp4"):
    """Enlace público y directo al archivo de la carpeta, fijado al commit que lo trae (no expira)."""
    ruta = os.path.join(carpeta, nombre)
    if not os.path.isfile(ruta):
        return None
    commit = subprocess.run(["git", "log", "-1", "--format=%H", "--", ruta],
                            capture_output=True, text=True).stdout.strip()
    if not commit:
        return None
    repo = os.environ.get("GITHUB_REPOSITORY", "aiacciones-tech/aiacciones-web-Chile")
    return f"https://raw.githubusercontent.com/{repo}/{commit}/{os.path.relpath(ruta).replace(os.sep, '/')}"


def programar(base):
    global CLAVE
    pais = {"cola-es": "espana", "cola-eau": "eau", "cola-qa": "qatar", "cola-sa": "saudi", "cola-bahrain": "bahrain", "cola-nabd": "nabd", "cola-ge": "ge"}.get(os.path.basename(os.path.normpath(base)), "chile")
    modo = (os.environ.get("BUFFER_MODO") or "ahora").strip().lower()
    if modo not in MODOS:
        sys.exit(f"BUFFER_MODO debe ser ahora, cola o borrador, no {modo!r}.")
    pendientes = sorted((d, red) for d in os.listdir(base) for red, r in redes_activas().items()
                        if archivo_post(os.path.join(base, d), r, pais)
                        and not os.path.exists(os.path.join(base, d, r["registro"]))
                        and not subido_antes(os.path.join(base, d)))
    if not pendientes:
        print("No hay posts pendientes.")
        return
    if pais in PROPIOS and not os.environ.get(PROPIOS[pais][0][0]):
        sys.exit(f"Falta el secreto {PROPIOS[pais][2]} para mandar {base}.")
    # España: canales de su propia cuenta de Buffer (si hay clave) y, como respaldo, los de la cuenta de Chile
    # EAU y Qatar: solo los de su cuenta
    lista = canales_eau(pais) if pais in PROPIOS else canales_chile()
    if pais not in PROPIOS:
        usar_clave(pais)
    if pais == "espana" and CLAVE not in CLAVES_CL:
        propios = canales_espana()
        servicios = {c["service"].lower() for c in propios}
        lista = propios + [c for c in lista if c["service"].lower() not in servicios]
    fallas = []
    for slug, red in pendientes:
        r = REDES[red]
        carpeta = os.path.join(base, slug)
        canal = elegir_canal(red, lista, pais)
        if canal is None:
            print(f"{slug}: {r['nombre']} no está conectado en Buffer; queda pendiente.")
            continue
        fecha = re.search(r"(\d{4}-\d{2}-\d{2})", slug)
        if slug.startswith("serie20-"):
            # serie «عمالقة وول ستريت»: la fecha del nombre es la de los resultados, no la del vídeo; cuenta la del encolado
            enc = os.path.join(carpeta, "encolado.txt")
            fecha = re.search(r"(\d{4}-\d{2}-\d{2})", open(enc).read()) if os.path.exists(enc) else None
        if pais in ("nabd", "ge") and fecha and (datetime.now(timezone.utc).date()
                                         - datetime.strptime(fecha[1], "%Y-%m-%d").date()).days > 3:
            # Nabd: un cierre de hace más de 3 días ya no es noticia (p. ej. al conectar X después); no se manda
            json.dump({"caducado": True, "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                      open(os.path.join(carpeta, r["registro"]), "w", encoding="utf-8"), indent=1)
            print(f"{slug} ({r['nombre']}): de hace más de 3 días; no se manda.")
            continue
        texto, privado = texto_final(carpeta, archivo_post(carpeta, r, pais))
        if texto is None:
            print(f"{slug} ({r['nombre']}): {privado}; queda pendiente.")
            continue
        if pais == "chile" and r.get("video") and "aiacciones.cl" not in texto:
            # todo post de Chile lleva la web (en TikTok/Instagram no es clicable, pero se ve)
            texto += "\n\nFicha completa en aiacciones.cl"
        con_short = bool(r.get("video_short") and slug.endswith("-short"))
        if pais == "chile" and red == "tiktok":
            # TikTok Chile: sin URLs (5-dic-2026). Con "youtube.com/..." y "aiacciones.cl/acciones/..." los 36 videos de
            # nov-dic tuvieron 0 vistas, mientras España (mención simple, sin URL) tenía ~100 por video.
            texto = re.sub(r"\n?▶️ Video completo en YouTube: \S+", "", texto)
            texto = re.sub(r"(?:https?://)?(?:www\.)?youtube\.com/\S*", "", texto)
            texto = re.sub(r"\n?Ficha completa en aiacciones\.cl\S*", "", texto)
            texto = re.sub(r"aiacciones\.cl/\S+", "aiacciones.cl", texto)
            texto = re.sub(r"\n{3,}", "\n\n", texto).strip()
            if "@aiaccioneschile" not in texto:
                linea = "Análisis completo en YouTube (@aiaccioneschile) y en aiacciones.cl."
                i = texto.find("Contenido informativo")
                texto = (texto[:i].rstrip() + "\n\n" + linea + "\n\n" + texto[i:]) if i > 0 else texto + "\n\n" + linea
        elif pais == "chile" and con_short and CANAL_CL.lower() not in texto.lower():
            # todo Short de Chile lleva el enlace al canal de YouTube (Daniel, 6-nov-2026)
            texto += f"\n▶️ Video completo en YouTube: {CANAL_CL}"
        canal_yt = PROPIOS[pais][1] if pais in PROPIOS else None
        if canal_yt and canal_yt.lower() not in texto.lower():
            # todo post de EAU (y Qatar) lleva el enlace al canal de YouTube (Daniel, 29-oct-2026)
            # Wall Street auf Deutsch: el rótulo en alemán, no en árabe (arreglo del 20-nov-2026)
            con_rotulo = texto + (f"\n\nUnser YouTube-Kanal: {canal_yt}" if pais == "ge" else f"\n\nقناتنا على يوتيوب: {canal_yt}")
            texto = con_rotulo if r["largo"](con_rotulo) <= r["limite"] else texto + f"\n{canal_yt}"
        largo = r["largo"](texto)
        if largo > r["limite"]:
            fallas.append(f"{slug}: {largo} caracteres para {r['nombre']} (máximo {r['limite']})")
            continue
        # Un enlace a un video privado no se ve: ese post va a Borradores para publicarlo a mano.
        CLAVE = canal["clave"]
        modo_post = "borrador" if privado else modo
        extra = ", saveToDraft: true" if modo_post == "borrador" else ""
        imagen = r.get("imagen") and (enlace_video(carpeta, "imagen.png")
                                      or (red == "threads" and enlace_video(carpeta, "miniatura.png")))
        if imagen:
            # imagen.png: en X, LinkedIn y Facebook va adjunta; en Instagram es post en el feed en vez de Reel
            extra += ", assets: [{image: {url: %s}}]" % json.dumps(imagen)
            if red == "instagram":
                extra += ", metadata: {instagram: {type: post, shouldShareToFeed: true}}"
        elif r.get("video") or con_short:
            url = enlace_video(carpeta)
            if not url:
                fallas.append(f"{slug} ({r['nombre']}): falta video.mp4 en el commit de la carpeta")
                continue
            extra += ", assets: [{video: {url: %s, metadata: {thumbnailOffset: 1000}}}]" % json.dumps(url)
        if r.get("metadata") and not imagen:
            extra += ", metadata: " + r["metadata"]
        modo_api = MODOS[modo_post]
        manana = pais == "chile" and modo_post == "ahora" and hora_manana()
        if manana:
            # de noche: el post de Chile queda programado para la mañana
            modo_api, extra = "customScheduled", extra + f", dueAt: {json.dumps(manana)}"
        try:
            resp = gql("mutation { createPost(input: {text: %s, channelId: %s, schedulingType: automatic, "
                       "mode: %s%s}) { ... on PostActionSuccess { post { id dueAt } } "
                       "... on MutationError { message } } }"
                       % (json.dumps(texto, ensure_ascii=False), json.dumps(canal["id"]), modo_api,
                          extra))["createPost"]
        except ClaveCaida as e:
            fallas.append(f"{slug} ({r['nombre']}): {e}")
            continue
        if "post" not in resp:
            fallas.append(f"{slug} ({r['nombre']}): {resp.get('message')}")
            continue
        json.dump({"id": resp["post"]["id"], "modo": modo_post, "video_privado": privado,
                   "programado": resp["post"].get("dueAt"), "canal": canal["name"], "texto": texto,
                   "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                  open(os.path.join(carpeta, r["registro"]), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        nota = " (video privado: quedó en Borradores)" if privado and modo != "borrador" else ""
        cuando = f", sale {resp['post'].get('dueAt')}" if manana else ""
        print(f"OK {slug}: post {resp['post']['id']} en {r['nombre']} ({modo_post}{cuando}, {largo} caracteres){nota}.")
    if fallas:
        sys.exit("No se mandaron:\n" + "\n".join(fallas))


def principal():
    if sys.argv[1:] == ["verificar"]:
        verificar()
    elif sys.argv[1:2] == ["verificar"] and len(sys.argv) == 3 and sys.argv[2] in PROPIOS:
        verificar_propio(sys.argv[2])
    elif sys.argv[1:2] == ["programar"] and len(sys.argv) == 3:
        programar(sys.argv[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    try:
        principal()
    except ClaveCaida as e:
        sys.exit(str(e))
