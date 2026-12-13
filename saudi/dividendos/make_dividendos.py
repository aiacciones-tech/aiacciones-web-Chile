# Short vertical (1080x1920, 45-59 s) «توزيعات الأسبوع» de Saudi Arabia AI Stocks (Daniel, 13-dic-2026): los dividendos que pagan las
# acciones de Tadawul en la semana de negociación (domingo a jueves), los ya anunciados para las próximas semanas y los que se pagaron la
# semana anterior. Primero las grandes del TASI (las 25 del canal), una empresa por escena con importe por acción, tipo y fechas
# (أحقية = fecha límite, صرف = pago) y la foto libre de la empresa si la hay (saudi/fotos/). Sale los domingos 12:00-14:00 de Riad, sin revisión.
# Escenas en semanas/<base>/short.json: gancho, pago (una por empresa), lista (معلنة قادمة / وزّعت الأسبوع الماضي), fin.
# Zonas seguras de Shorts: texto entre y=0.25 y 0.90, alineado a la derecha en x=0.86. Subtítulos en árabe.
# Uso: AUD=<scratch> [VOZ_DIR=<wav de Azure>] python3 make_dividendos.py <carpeta de la semana> [preview]
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "educativo"), os.path.join(HERE, "..", "diario"), os.path.join(HERE, "..", "fotos")]
from comun_leccion import *
import campana, fotos

DIR = os.path.abspath(sys.argv[1]); PREVIEW = len(sys.argv) > 2 and sys.argv[2] == "preview"
AUD = os.environ.get("AUD", "aud"); os.makedirs(AUD, exist_ok=True)
SJ = json.load(open(f"{DIR}/short.json")); BASE = SJ["base"]; OUT = f"{DIR}/short-{BASE}-saudi.mp4"
W, H, FPS, MAXDUR, MINDUR = 1080, 1920, 30, 59.0, 44.0
TITULO = "توزيعات الأسبوع"
import datetime as dt
PUB = dt.date.fromisoformat(SJ["publicar"])
ESC = [dict(e) for e in SJ["escenas"]]; CTA = campana.activa(PUB)
if CTA: ESC[-1]["voz"] = campana.VOZ_CORTA + " " + ESC[-1]["voz"]
PAG = [e for e in ESC if e["tipo"] == "pago"]
assert 1 <= len(PAG) <= 6, "entre 1 y 6 empresas que pagan (sin dividendos en la semana no se publica)"
for f in SJ["fuentes"]:
    if f.get("entra", True): assert f.get("fuente1") and f.get("fuente2"), f"dato sin dos fuentes: {f.get('dato')}"
# Son datos, no recomendaciones: sin rentabilidad por dividendo ni llamadas a comprar antes de la fecha límite
PROHIBIDO = ("اشتر", "رخيص", "سعر مستهدف", "توصية بالشراء", "فرصة", "لا يزال أمامك", "عائد التوزيع")
for e in ESC:
    assert not any(p in e["voz"] for p in PROHIBIDO), f"palabra no permitida en {e['id']}"
XR = 0.86; LG = load_logo(150)


def T(f, x, y, s, c=FG, fs=30, w="normal", ha="right", ancho=None, **k):
    return f.text(x, y, ar(s, ancho), color=col(c), fontsize=fs, weight=w, ha=ha, **k)


def caja(f, x0, y0, w, h, c=PANEL, ec=DIM, alpha=1.0):
    from matplotlib.patches import FancyBboxPatch
    f.patches.append(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.006,rounding_size=0.018", transform=f.transFigure,
                                    fc=c, ec=ec, lw=2, alpha=alpha, figure=f))


def top(f, n):
    T(f, XR, 0.875, TITULO, GOLD, 30, "bold")
    tot = len(PAG); w = min(0.1, 0.72 / tot)
    for i in range(tot):
        f.patches.append(plt.Rectangle((XR - (i + 1) * w + 0.012, 0.858), w - 0.012, 0.006, transform=f.transFigure, color=GOLD if i < n else DIM, figure=f))


def con_foto(arr, t, box, a):
    """box en fracciones de la figura (x0, y0 abajo, ancho, alto); pega la foto si la hay."""
    x0, y0, w, h = box; X, Y, Wp, Hp = int(x0 * W), int((1 - y0 - h) * H), int(w * W), int(h * H)
    return fotos.poner(arr, t, X, Y, Wp, Hp, alpha=a)


def s_gancho(e, t):
    f = fig(W, H); a = ease(t / 0.4); hayf = e.get("foto") and fotos.hay(e["foto"])
    f.patches.append(plt.Rectangle((0, 0.765), 1.0, 0.095, transform=f.transFigure, color=GOLD, alpha=a, figure=f))
    T(f, XR, 0.812, TITULO, BG, 70, "bold", va="center", alpha=a)
    T(f, XR, 0.725, SJ["semana"], FG, 40, "bold", alpha=ease((t - 0.1) / 0.4))
    y = 0.46 if hayf else 0.64
    T(f, XR, y, e["titular"], GOLD, 50, "bold", alpha=ease((t - 0.2) / 0.4))
    if e.get("otras"): T(f, XR, y - 0.048, e["otras"], FG, 40, "bold", alpha=ease((t - 0.25) / 0.4))
    L_ = e.get("lista", []) if not hayf else []
    for k, nm in enumerate(L_[:6]):
        T(f, XR, y - 0.11 - k * 0.032, "• " + nm, MUTED, 30, "bold", alpha=ease((t - 0.3 - k * 0.05) / 0.3))
    arr = to_arr(f)
    if hayf: con_foto(arr, e["foto"], (0.10, 0.50, 0.80, 0.20), ease((t - 0.15) / 0.4))
    return with_logo(arr, LG, x=80, y=150)


def s_pago(e, t):
    n = 1 + [x["id"] for x in PAG].index(e["id"])
    f = fig(W, H); top(f, n); a = ease(t / 0.35); hayf = e.get("foto") and fotos.hay(e["foto"])
    dy = 0.0 if hayf else 0.12  # sin foto, el bloque sube y el nombre queda arriba
    T(f, XR, 0.615 + dy, e["nombre"], FG, 70 if len(e["nombre"]) <= 12 else 56, "bold", va="center", alpha=ease((t - 0.1) / 0.35))
    T(f, XR, 0.572 + dy, f"{e['latino']}  ·  {e['ticker']}", BLUE, 34, "bold", va="center", alpha=ease((t - 0.15) / 0.35))
    # fila 1: importe por acción (grande) y tipo; fila 2: fecha límite (أحقية) y pago (صرف). Todo por encima de los subtítulos (y<0.30)
    filas = [[("التوزيع للسهم", f"{e['importe']} ريال", TEAL, 58), ("النوع", e["tipo_div"], FG, 32)],
             [("الأحقية (آخر يوم للتملك)", e["limite"], GOLD, 34), ("الصرف", e["pago"], GOLD, 34)]]
    for r, fila in enumerate(filas):
        y0 = 0.455 + dy - r * 0.09; bw = 0.385
        for i, (k, v, c, fs) in enumerate(fila):
            b = ease((t - 0.25 - (r * 2 + i) * 0.08) / 0.35); x1 = 0.90 - i * (bw + 0.03)
            caja(f, x1 - bw, y0, bw, 0.08, alpha=b)
            T(f, x1 - bw / 2, y0 + 0.058, k, MUTED, 23, "bold", ha="center", va="center", alpha=b)
            T(f, x1 - bw / 2, y0 + 0.025, v, c, fs if len(v) <= 16 else fs - 8, "bold", ha="center", va="center", alpha=b)
    if e.get("nota"): T(f, XR, 0.335 + dy, e["nota"], MUTED, 23, "bold", alpha=a)
    arr = to_arr(f)
    if hayf: con_foto(arr, e["foto"], (0.10, 0.65, 0.80, 0.195), ease((t - 0.05) / 0.35))
    return with_logo(arr, LG, x=80, y=150)


def s_lista(e, t):
    f = fig(W, H); a = ease(t / 0.4)
    T(f, XR, 0.82, e["titulo"], GOLD, 52, "bold", alpha=a)
    if e.get("sub"): T(f, XR, 0.778, e["sub"], MUTED, 30, "bold", alpha=a)
    filas = e["filas"][:4]; y = 0.70
    for k, r in enumerate(filas):
        b = ease((t - 0.15 - k * 0.1) / 0.35)
        caja(f, 0.10, y - 0.085, 0.80, 0.08, alpha=b)
        T(f, XR - 0.02, y - 0.032, r["nombre"], FG, 40, "bold", va="center", alpha=b)
        T(f, XR - 0.02, y - 0.067, r["fecha"], MUTED, 26, "bold", va="center", alpha=b)
        T(f, 0.13, y - 0.045, f"{r['importe']} ريال", TEAL, 40, "bold", ha="left", va="center", alpha=b)
        y -= 0.10
    if e.get("vacia"): T(f, XR, 0.62, e["vacia"], MUTED, 34, "bold", alpha=a)
    return with_logo(to_arr(f), LG, x=80, y=150)


def s_fin(e, t):
    f = fig(W, H); a = ease(t / 0.4)
    T(f, XR, 0.80, "تابع القناة لتوزيعات كل أسبوع", GOLD, 46, "bold", alpha=a)
    T(f, XR, 0.74, "Saudi Arabia AI Stocks", FG, 54, "bold", alpha=a)
    T(f, XR, 0.69, f"{TITULO} · كل أحد", MUTED, 32, "bold", alpha=a)
    y = 0.62
    if CTA:
        T(f, XR, y, campana.CORTA1, BLUE, 28, "bold", alpha=a); T(f, XR, y - 0.03, campana.CORTA2, BLUE, 28, "bold", alpha=a); y -= 0.07
    T(f, XR, y, "محتوى إعلامي وليس توصية استثمارية. المبالغ والتواريخ من إعلانات الشركات على تداول كما نشرتها أرقام ومباشر، وتأكدنا منها في مصدرين. صُنع بأدوات الذكاء الاصطناعي.",
      MUTED, 22, alpha=a, ancho=48, linespacing=1.4, va="top")
    return with_logo(to_arr(f), LG, x=80, y=150)


TIPOS = {"gancho": s_gancho, "pago": s_pago, "lista": s_lista, "fin": s_fin}
SUB = {}


def overlay(marcas, leads):
    def sub(s):
        if s not in SUB: SUB[s] = [tira_texto(l, FG, 40, 70, "bold") for l in (partir(sub_pantalla(s), 34) or [s])]
        return SUB[s]

    def ov(fr, j, ts, tg):
        for a, b, s in marcas[j]:
            if a + leads[j] <= ts < b + leads[j] + 0.25:
                ls = sub(s); lh = 70; h = lh * len(ls); y0 = int(H * 0.70) + 10; wmax = max(l.shape[1] for l in ls); x0 = max((W - wmax) // 2 - 24, 0)
                fr = fr.copy()
                fr[y0 - 10:y0 + h + 8, x0:x0 + wmax + 48] = (fr[y0 - 10:y0 + h + 8, x0:x0 + wmax + 48].astype(np.float32) * 0.25 + np.array([6, 25, 26], np.float32) * 0.75).astype(np.uint8)
                for k, l in enumerate(ls): pegar(fr, l, (W - l.shape[1]) // 2, y0 + k * lh)
                break
        return fr
    return ov


if __name__ == "__main__":
    if PREVIEW:
        ov = overlay([[(0, 99, frases(e["voz"])[0])] for e in ESC], [0] * len(ESC))
        for j, e in enumerate(ESC): Image.fromarray(ov(TIPOS[e["tipo"]](e, 1.0), j, 1.0, 3.0)).save(os.path.join(AUD, f"div_{j:02d}_{e['id']}.png"))
        print("palabras", sum(len(e["voz"].split()) for e in ESC)); sys.exit()
    VV = [voz_frases(e["voz"], AUD, gap=0.15) for e in ESC]; sr = VV[0][1]
    if len({v[1] for v in VV}) > 1 or len({v[3] for v in VV}) > 1: sys.exit("voces mezcladas")
    durs = [0.1 + len(a) / sr + 0.4 for a, _, _, _ in VV]; durs[-1] += 0.6
    tot = sum(durs)
    if tot < MINDUR: durs[-1] += MINDUR - tot; tot = sum(durs)  # bajo 45 s alarga el cierre (mínimo del encargo)
    print("duración", round(tot, 1), "s", [round(d, 1) for d in durs])
    if tot > MAXDUR: sys.exit(f"Short de {tot:.1f} s: acorta la locución (máx. {MAXDUR} s)")
    leads = [0.1] * len(ESC)
    times, t0 = render([lambda t, e=e: TIPOS[e["tipo"]](e, t) for e in ESC], durs, ([v[0] for v in VV], leads), sr, W, H, FPS, OUT,
                       os.path.join(AUD, "div-silent.mp4"), os.path.join(AUD, "div.wav"), overlay=overlay([v[2] for v in VV], leads))
    json.dump({"_total": round(t0, 2), **{e["id"]: t for e, t in zip(ESC, times)}}, open(f"{DIR}/times.json", "w"))
    print("listo dividendos", round(t0, 1), "s | voz:", VV[0][3], OUT)
