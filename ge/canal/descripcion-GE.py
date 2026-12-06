"""Pone la descripción del canal Wall Street auf Deutsch (ge/canal/descripcion.txt) y su idioma (de) con la YouTube Data API.
Lo usa .github/workflows/canal-GE.yml (plan de crecimiento aprobado por Daniel el 5-dic-2026: la anterior decía «gegen 23 Uhr»).
Conserva las palabras clave y el resto de brandingSettings; si la descripción anterior tenía una línea con «Impressum», la mantiene al final.
Imprime la descripción anterior para poder volver atrás.   python3 ge/canal/descripcion-GE.py [--simular]
Variables: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN. Solo biblioteca estándar."""
import json, os, sys, urllib.error, urllib.parse, urllib.request

API = "https://www.googleapis.com/youtube/v3"
AQUI = os.path.dirname(os.path.abspath(__file__))


def pedir(url, cab, cuerpo=None, metodo=None):
    req = urllib.request.Request(url, json.dumps(cuerpo).encode() if cuerpo is not None else None, cab, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:500]}")


def main():
    d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", d), timeout=60) as r:
        t = json.loads(r.read())["access_token"]
    cab = {"Authorization": f"Bearer {t}", "Content-Type": "application/json"}
    c = pedir(f"{API}/channels?part=brandingSettings&mine=true", cab)["items"][0]
    b = c["brandingSettings"]; ch = b.setdefault("channel", {})
    antes = ch.get("description", "")
    print("=== Descripción anterior ===\n" + antes + "\n=== fin ===")
    nueva = open(os.path.join(AQUI, "descripcion.txt"), encoding="utf-8").read().strip()
    imp = [l for l in antes.splitlines() if "impressum" in l.lower()]
    if imp and "impressum" not in nueva.lower():
        nueva += "\n\n" + "\n".join(imp)
    assert len(nueva) <= 1000 and "<" not in nueva and ">" not in nueva, len(nueva)
    ch["description"] = nueva
    ch["defaultLanguage"] = "de"
    ch.setdefault("country", "DE")
    if "--simular" in sys.argv:
        print(json.dumps(b, ensure_ascii=False, indent=1)); return
    r = pedir(f"{API}/channels?part=brandingSettings", cab, {"id": c["id"], "brandingSettings": b}, "PUT")
    print("=== Descripción nueva ===\n" + r["brandingSettings"]["channel"].get("description", "") + "\n=== fin ===")
    print("idioma:", r["brandingSettings"]["channel"].get("defaultLanguage"), "· keywords:", r["brandingSettings"]["channel"].get("keywords"))


if __name__ == "__main__":
    main()
