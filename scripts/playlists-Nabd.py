"""Playlists del canal Nabd Wall Street: las crea y les añade los videos públicos de cola-nabd/ (lo usa youtube-Nabd.yml).

  python3 scripts/playlists-Nabd.py <cola-nabd> <estado.json> [--presupuesto 1500] [--simular]

<estado.json> (playlists-nabd.json en la raíz de la rama youtube-cola) guarda el ID de cada playlist y los videos ya añadidos:
un video que se quite a mano de una playlist no se vuelve a añadir. Qué va a cada playlist sale del nombre de la carpeta
(ver LISTAS). Se añaden en orden de subida en la posición 0, así lo más nuevo queda arriba. Crear o añadir cuesta 50 unidades
de cuota; con --presupuesto se para antes y lo que falte entra en la siguiente pasada. Solo biblioteca estándar.
"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

API = "https://www.googleapis.com/youtube/v3"
CANAL = "https://www.youtube.com/@nabdwallstreet"
AVISO = "محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة استثمارية. من إعداد أدوات الذكاء الاصطناعي."
# clave, regla sobre el nombre de la carpeta, título, descripción
LISTAS = [
    ("diario", r"^bolsa-\d{4}-\d\d-\d\d$", "التقرير اليومي لوول ستريت | ناسداك وإس آند بي 500 وداو جونز",
     "ملخص كل جلسة في وول ستريت بعد الإغلاق: ناسداك وإس آند بي 500 وداو جونز وراسل 2000، أهم الأسهم والأخبار، والتحليل الفني، وماذا ننتظر في الجلسة المقبلة. بالعربية للمستثمر الخليجي."),
    ("shorts", r"^bolsa-\d{4}-\d\d-\d\d-short$", "وول ستريت في دقيقة | Shorts",
     "خلاصة جلسة وول ستريت في أقل من دقيقة: أهم رقم وأهم سهم في اليوم."),
    ("serie20", r"^serie20-", "عمالقة وول ستريت | نتائج أكبر 22 شركة أمريكية بالأرقام",
     "نتائج أكبر الشركات الأمريكية بالأرقام: إنفيديا، مايكروسوفت، أبل، ألفابت، أمازون، ميتا، تسلا وغيرها. الإيرادات والأرباح والهوامش وما الذي تغيّر."),
    ("fundamental", r"^fundamental-\d+-[a-z.]+$", "التحليل الأساسي ببساطة | تعلّم قراءة القوائم المالية",
     "سلسلة تعليمية أسبوعية: كيف تقرأ قائمة الدخل والميزانية والتدفقات النقدية وهوامش الربح، بأرقام حقيقية لشركات أمريكية كبرى. من الصفر وبالعربية."),
    ("guias", r"^guia-\d+-[a-z0-9-]+(?<!-short)$", "دليل المستثمر الخليجي في الأسهم الأمريكية",
     "كل ما يحتاجه المستثمر في السعودية والإمارات والخليج ليبدأ في السوق الأمريكي: كيف تشتري الأسهم، أوقات التداول بتوقيتنا، الضرائب ونموذج W-8BEN، صناديق المؤشرات، توزيعات الأرباح، الفيدرالي والفائدة. بالعربية وبالأرقام."),
    ("semanal", r"^semana-\d{4}-\d\d-\d\d$", "قصة الأسبوع في وول ستريت",
     "كل جمعة قصة واحدة من وول ستريت بالأرقام: لماذا صعد السهم أو هوى، وماذا يعني ذلك للمستثمر في الخليج، وملخص الأسبوع في دقيقة. بالعربية."),
    ("calendario", r"^calendario-", "تقويم النتائج الأسبوعي | مواعيد نتائج الشركات الأمريكية",
     "كل أحد: متى تعلن أكبر الشركات الأمريكية نتائجها هذا الأسبوع، بتوقيت مكة."),
    ("dividendos", r"^dividendos-", "توزيعات الأسبوع | أرباح الأسهم الأمريكية وصناديق المؤشرات",
     "كل أحد: ما تصرفه أكبر الشركات الأمريكية وصناديق المؤشرات (SPY وQQQ وDIA وIWM) من توزيعات هذا الأسبوع، وآخر يوم للشراء، والإعلانات الجديدة."),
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
    presupuesto = int(sys.argv[sys.argv.index("--presupuesto") + 1]) if "--presupuesto" in sys.argv else 1500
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
                    "snippet": {"title": titulo[:150], "description": f"{desc}\n\n{AVISO}\n\nاشترك في القناة: {CANAL}",
                                "defaultLanguage": "ar"}, "status": {"privacyStatus": "public"}})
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
