"""Visitas de la web aiacciones.cl (Google Analytics 4, Data API, SOLO LECTURA). Lo usa .github/workflows/analytics-web-chile.yml.
Copia adaptada de scripts/analytics-web-espana.py (la de España no se toca).

Entra con una cuenta de servicio que tiene el rol «Lector» en la propiedad GA4 (etiqueta G-GB5FNL4LXN).
Escribe <salida>/web-chile.json y saca un resumen en Markdown por la salida estándar.
Si faltan los secretos o falla una consulta, lo dice en el resumen.

  python3 scripts/analytics-web-chile.py <carpeta-salida>

Variables: GA4_ES_CREDENTIALS (el JSON de la clave de la cuenta de servicio; la misma de España, con rol «Lector» también en Chile),
GA4_CL_PROPERTY_ID (solo números); DIAS (por defecto 28).
Solo biblioteca estándar + el comando openssl (firma del JWT).
"""
import base64, json, os, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

AHORA = datetime.now(timezone.utc)
DIAS = int(os.environ.get("DIAS") or 28)
errores = {}


def pedir(url, data=None, cab=None):
    req = urllib.request.Request(url, data=data, headers=cab or {})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:400]}")


def b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def token(cred):
    ahora = int(time.time())
    cab = b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    cuerpo = b64(json.dumps({"iss": cred["client_email"], "scope": "https://www.googleapis.com/auth/analytics.readonly",
                             "aud": "https://oauth2.googleapis.com/token", "iat": ahora, "exp": ahora + 3600}).encode())
    with tempfile.NamedTemporaryFile("w", suffix=".pem", delete=False) as f:
        f.write(cred["private_key"])
        clave = f.name
    try:
        os.chmod(clave, 0o600)
        firma = subprocess.run(["openssl", "dgst", "-sha256", "-sign", clave], input=f"{cab}.{cuerpo}".encode(),
                               capture_output=True, check=True).stdout
    finally:
        os.remove(clave)
    d = urllib.parse.urlencode({"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                                "assertion": f"{cab}.{cuerpo}.{b64(firma)}"}).encode()
    return pedir("https://oauth2.googleapis.com/token", d, {"Content-Type": "application/x-www-form-urlencoded"})["access_token"]


def informe(cab, prop, nombre, metricas, dimensiones=(), rangos=None, orden=None, limite=None):
    q = {"dateRanges": rangos, "metrics": [{"name": m} for m in metricas], "dimensions": [{"name": d} for d in dimensiones]}
    if orden:
        q["orderBys"] = [{"metric": {"metricName": orden}, "desc": True}]
    if limite:
        q["limit"] = limite
    try:
        r = pedir(f"https://analyticsdata.googleapis.com/v1beta/properties/{prop}:runReport", json.dumps(q).encode(),
                  cab | {"Content-Type": "application/json"})
    except RuntimeError as e:
        errores[nombre] = str(e)
        return None
    cols = [h["name"] for h in r.get("dimensionHeaders", [])] + [h["name"] for h in r.get("metricHeaders", [])]
    filas = [[v["value"] for v in f.get("dimensionValues", [])] + [num(v["value"]) for v in f.get("metricValues", [])] for f in r.get("rows", [])]
    return {"cols": cols, "filas": filas}


def num(v):
    try:
        f = float(v)
        return int(f) if f.is_integer() else round(f, 4)
    except ValueError:
        return v


def main():
    salida = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(salida, exist_ok=True)
    p = print
    p("\n# Web aiacciones.cl (Google Analytics)\n")
    cred_txt, prop = os.environ.get("GA4_ES_CREDENTIALS", "").strip(), os.environ.get("GA4_CL_PROPERTY_ID", "").strip()
    if not cred_txt or not prop:
        p("Sin datos: faltan los secretos GA4_ES_CREDENTIALS y/o GA4_CL_PROPERTY_ID.")
        return
    prop = prop.removeprefix("properties/")
    try:
        cred = json.loads(cred_txt)
        cab = {"Authorization": f"Bearer {token(cred)}"}
    except Exception as e:  # clave mal pegada, openssl, token...
        p(f"Sin datos: no se pudo entrar con la cuenta de servicio ({type(e).__name__}: {str(e)[:300]}).")
        return
    fin = (AHORA - timedelta(days=1)).date()
    ini = fin - timedelta(days=DIAS - 1)
    actual = {"startDate": ini.isoformat(), "endDate": fin.isoformat(), "name": "actual"}
    previo = {"startDate": (ini - timedelta(days=DIAS)).isoformat(), "endDate": (ini - timedelta(days=1)).isoformat(), "name": "previo"}
    base = ["activeUsers", "newUsers", "sessions", "screenPageViews", "engagementRate", "averageSessionDuration"]
    a = {
        "total": informe(cab, prop, "total", base, rangos=[actual, previo]),
        "dia": informe(cab, prop, "dia", ["activeUsers", "sessions", "screenPageViews"], ["date"], [actual]),
        "paginas": informe(cab, prop, "paginas", ["screenPageViews", "activeUsers"], ["pagePath"], [actual], "screenPageViews", 30),
        "fuentes": informe(cab, prop, "fuentes", ["sessions", "activeUsers", "engagementRate"], ["sessionSourceMedium"], [actual], "sessions", 20),
        "canales": informe(cab, prop, "canales", ["sessions", "activeUsers"], ["sessionDefaultChannelGroup"], [actual], "sessions"),
        "paises": informe(cab, prop, "paises", ["activeUsers", "sessions"], ["country"], [actual], "activeUsers", 10),
        "dispositivos": informe(cab, prop, "dispositivos", ["activeUsers", "sessions"], ["deviceCategory"], [actual], "activeUsers"),
    }
    datos = {"generado": AHORA.isoformat(), "dias": DIAS, "propiedad": prop, "periodo": [actual, previo], "analytics": a, "errores": errores}
    json.dump(datos, open(os.path.join(salida, "web-chile.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    p(f"Del {ini:%d-%m-%Y} al {fin:%d-%m-%Y} ({DIAS} días), comparado con los {DIAS} días anteriores. "
      "Solo cuenta a quien acepta las cookies de analítica, así que la cifra real es algo mayor.\n")
    t = a["total"]
    if t:
        c = t["cols"]
        por = {f[c.index("dateRange")]: f for f in t["filas"]} if "dateRange" in c else {"actual": t["filas"][0]} if t["filas"] else {}
        noms = {"activeUsers": "Usuarios", "newUsers": "Usuarios nuevos", "sessions": "Sesiones", "screenPageViews": "Páginas vistas",
                "engagementRate": "Tasa de interacción", "averageSessionDuration": "Duración media de la sesión"}
        p("| Métrica | Período | Anterior | Cambio |\n|---|---|---|---|")
        for m, n in noms.items():
            v1 = por.get("actual", [None] * len(c))[c.index(m)] if "actual" in por else 0
            v0 = por["previo"][c.index(m)] if "previo" in por else None
            fmt = (lambda x: f"{x * 100:.0f}%") if m == "engagementRate" else (lambda x: f"{x:.0f} s") if m == "averageSessionDuration" else str
            cambio = "—" if not v0 else f"{(v1 - v0) / v0 * 100:+.0f}%"
            p(f"| {n} | {fmt(v1 or 0)} | {'—' if v0 is None else fmt(v0)} | {cambio} |")
    for k, titulo in (("paginas", "Páginas más vistas"), ("canales", "Canales"), ("fuentes", "Fuentes (origen / medio)"),
                      ("paises", "Países"), ("dispositivos", "Dispositivos")):
        if a.get(k) and a[k]["filas"]:
            c = a[k]["cols"]
            p(f"\n## {titulo}\n\n| " + " | ".join(c) + " |\n|" + "---|" * len(c))
            for f in a[k]["filas"][:20]:
                p("| " + " | ".join(f"{x * 100:.0f}%" if c[i] == "engagementRate" else str(x) for i, x in enumerate(f)) + " |")
    if errores:
        p("\n## Errores de la web\n")
        for k, e in errores.items():
            p(f"- {k}: {e[:300]}")


if __name__ == "__main__":
    main()
