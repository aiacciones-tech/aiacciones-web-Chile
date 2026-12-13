"""Playlists del canal Wall Street auf Deutsch: las crea y les añade los videos públicos de cola-ge/ (lo usa youtube-GE.yml).
Adaptado de scripts/playlists-Nabd.py (plan de crecimiento aprobado por Daniel el 5-dic-2026).

  python3 ge/playlists-GE.py <cola-ge> <estado.json> [--presupuesto 500] [--simular]

<estado.json> (playlists-ge.json en la raíz de la rama youtube-cola) guarda el ID de cada playlist y los videos ya añadidos:
un video que se quite a mano de una playlist no se vuelve a añadir. Qué va a cada playlist sale del nombre de la carpeta
(ver LISTAS). Se añaden en orden de subida en la posición 0, así lo más nuevo queda arriba. Crear o añadir cuesta 50 unidades
de cuota (el proyecto de Google Cloud se comparte con las subidas): con --presupuesto se para antes y lo que falte entra en la
siguiente pasada. Solo biblioteca estándar.
"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

API = "https://www.googleapis.com/youtube/v3"
CANAL = "https://www.youtube.com/@wallstreetaufdeutsch"
AVISO = "Keine Anlageberatung. Nur Information und Bildung. Text, Stimme und Grafiken mit KI erstellt."
D = r"\d{4}-\d\d-\d\d"
# clave, regla sobre el nombre de la carpeta, título, descripción
LISTAS = [
    ("diario", rf"^bolsa-{D}$", "Wall Street über Nacht – der Tagesbericht zur US-Börse auf Deutsch",
     "Jeden Morgen vor dem Börsenstart: Was ist in der Nacht an der Wall Street passiert? S&P 500, Nasdaq 100, Dow Jones und Russell 2000, "
     "die wichtigsten Aktien und Nachrichten, Zinsen, Dollar und Öl, Charttechnik – mit Kursen auch in Euro."),
    ("aktie", rf"^bolsa-{D}-short2$", "Aktie des Tages | US-Aktien in 60 Sekunden",
     "Jeden Tag die auffälligste US-Aktie: was passiert ist, die Zahlen und die Quelle – in unter einer Minute."),
    ("shorts", rf"^bolsa-{D}-short$", "Wall Street in 60 Sekunden | Shorts",
     "Die Nacht an der Wall Street in unter einer Minute: die wichtigste Zahl und die wichtigste Aktie."),
    ("marken", rf"^bolsa-{D}-short3$", "Die Marken für heute | S&P 500 Charttechnik in 60 Sekunden",
     "Vor der Eröffnung in New York: Widerstand, Unterstützung und 200-Tage-Linie des S&P 500 – Daten, keine Kauf- oder Verkaufssignale."),
    ("dax", rf"^dax-{D}$", "DAX am Abend | Der DAX nach Xetra-Schluss in 60 Sekunden",
     "Jeden Handelstag nach Xetra-Schluss: DAX, Gewinner und Verlierer und was den Markt bewegt hat."),
    ("charttechnik", r"^charttechnik-", "Charttechnik für Anfänger – einfach erklärt",
     "Jede Woche ein Begriff der technischen Analyse, erklärt am echten Chart einer bekannten US-Aktie: Unterstützung und Widerstand, "
     "gleitende Durchschnitte, Trendlinien, Handelsvolumen, RSI und mehr."),
    ("serie20", r"^serie20-", "Quartalszahlen der Wall-Street-Giganten | Nvidia, Apple, Microsoft & Co.",
     "Die Quartalszahlen der größten US-Unternehmen verständlich erklärt: Umsatz, Gewinn, Marge, Cashflow und Prognose."),
    ("calendario", r"^calendario-", "Quartalszahlen-Kalender der Woche | US-Aktien",
     "Jeden Sonntag: Wann legen die großen US-Unternehmen in dieser Woche ihre Zahlen vor – mit deutscher Uhrzeit."),
    ("dividenden", r"^dividenden-", "Dividenden der Woche | US-Aktien und Index-ETFs",
     "Jeden Sonntag: Welche Dividenden zahlen Apple, Microsoft, Alphabet & Co. und die ETFs auf S&P 500, Nasdaq 100, Dow Jones und Russell 2000 "
     "in dieser Woche – mit Ex-Tag, Zahltag und Betrag auch in Euro. Keine Anlageberatung."),
]


class SinCuota(Exception):
    pass


class Cliente:
    def __init__(self, presupuesto, simular):
        self.presupuesto, self.simular, self.gastado, self.t = presupuesto, simular, 0, None

    def pedir(self, coste, ruta, cuerpo):
        if self.gastado + coste > self.presupuesto:
            raise SinCuota(f"presupuesto de {self.presupuesto} unidades alcanzado")
        self.gastado += coste
        if self.simular:
            return {"id": "SIMULADO"}
        if not self.t:
            d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
            with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", d), timeout=60) as r:
                self.t = json.loads(r.read())["access_token"]
        for intento in range(4):
            req = urllib.request.Request(f"{API}/{ruta}", json.dumps(cuerpo).encode(),
                                         {"Authorization": f"Bearer {self.t}", "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    return json.loads(r.read())
            except urllib.error.HTTPError as e:
                txt = e.read().decode("utf-8", "replace")
                if "quotaExceeded" in txt:
                    raise SinCuota("YouTube: quotaExceeded")
                if e.code in (409, 429, 500, 503) and intento < 3:
                    time.sleep(5 * (intento + 1)); continue
                raise RuntimeError(f"HTTP {e.code} en {ruta}: {txt[:300]}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    cola, ruta_estado = args[0], args[1]
    presupuesto = int(sys.argv[sys.argv.index("--presupuesto") + 1]) if "--presupuesto" in sys.argv else 500
    cli = Cliente(presupuesto, "--simular" in sys.argv)
    estado = json.load(open(ruta_estado, encoding="utf-8")) if os.path.exists(ruta_estado) else {}
    videos = []
    for d in sorted(os.listdir(cola)):
        r = os.path.join(cola, d, "resultado.json")
        if os.path.exists(r):
            res = json.load(open(r, encoding="utf-8"))
            if res.get("privacy") == "public" and res.get("videoId"):
                videos.append((res.get("subido", ""), d, res["videoId"]))
    videos.sort()
    try:
        for clave, regla, titulo, desc in LISTAS:
            e = estado.setdefault(clave, {"id": None, "videos": []})
            pend = [(d, v) for _, d, v in videos if re.search(regla, d) and v not in e["videos"]]
            if not pend:
                continue
            if not e["id"]:
                r = cli.pedir(50, "playlists?part=snippet,status", {
                    "snippet": {"title": titulo[:150], "description": f"{desc}\n\n{AVISO}\n\nKanal abonnieren: {CANAL}",
                                "defaultLanguage": "de"}, "status": {"privacyStatus": "public"}})
                e["id"] = r["id"]; print("creada", clave, e["id"])
            for d, v in pend:
                try:
                    cli.pedir(50, "playlistItems?part=snippet", {"snippet": {"playlistId": e["id"], "position": 0,
                                                                              "resourceId": {"kind": "youtube#video", "videoId": v}}})
                except RuntimeError as err:
                    print("no se pudo añadir", d, err); continue
                e["videos"].append(v); print("añadido", clave, d)
    except SinCuota as err:
        print("parado:", err)
    finally:
        if not cli.simular:
            json.dump(estado, open(ruta_estado, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("cuota gastada:", cli.gastado)


if __name__ == "__main__":
    main()
