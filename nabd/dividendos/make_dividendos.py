# Short vertical (1080x1920, 45-60 s) «توزيعات الأسبوع» de Nabd Wall Street (pedido de Daniel del 13-dic-2026): los dividendos de las acciones
# de EE. UU. que sigue el canal (las 22 de nabd/serie20) y de los ETF de los grandes índices (SPY, QQQ, DIA, IWM; Daniel, 13-dic-2026):
# lo que se paga de lunes a viernes, los anuncios nuevos y lo que se pagó la semana anterior. Una empresa por escena (`pago`), con el monto por
# acción, el tipo, la fecha límite (último día para comprar) y la de pago, y una foto libre de la empresa (nabd/fotos/) con su crédito.
# Uso: AUD=<scratch> [VOZ_DIR=<voz Azure>] python3 make_dividendos.py <carpeta>/video.json [preview]
# Escribe en la carpeta: <base>-Nabd.mp4 y miniatura-<base>-Nabd.png (portada, para Telegram).
# Fechas: en EE. UU. (liquidación T+1 desde mayo de 2024) la fecha ex = fecha de registro; el último día para comprar es el día hábil anterior.
import os, sys, json, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "diario")); sys.path.insert(0, os.path.join(HERE, "..", "fotos"))
from comun import *  # noqa: F401,F403
import fotos
W, H, FPS = 1080, 1920, 30
AUD = os.environ.get("AUD", "aud"); MINDUR, MAXDUR = 44.0, 59.5
XR = 0.86
DIAS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
MESES = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
TITULO = "توزيعات الأسبوع"
# Festivos de la bolsa de EE. UU. (NYSE) para calcular el último día para comprar
FESTIVOS = {"2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06",
            "2027-11-25", "2027-12-24", "2028-01-17"}
LG = load_logo(150); LGB = load_logo(260)
SEC = {"semana": ("تُصرف هذا الأسبوع", TEAL), "nuevo": ("إعلان جديد", BLUE), "limite": ("آخر يوم للشراء هذا الأسبوع", GOLD)}
S = {}


def D(s): return dt.date.fromisoformat(s)
def fecha_ar(d, con_dia=True, con_ano=False):
    d = D(d) if isinstance(d, str) else d
    s = f"{d.day} {MESES[d.month - 1]}" + (f" {d.year}" if con_ano else "")
    return f"{DIAS[d.weekday()]} {s}" if con_dia else s


def habil_antes(d):
    d = D(d) if isinstance(d, str) else d
    d -= dt.timedelta(days=1)
    while d.weekday() >= 5 or d.isoformat() in FESTIVOS: d -= dt.timedelta(days=1)
    return d


def ultimo_dia(e):
    """Último día para comprar y cobrar el dividendo: día hábil anterior a la fecha ex (= registro, T+1)."""
    ex = e.get("ex") or e.get("registro")
    return habil_antes(ex) if ex else None


def T(f, x, y, s, c=FG, fs=30, w="normal", ha="right", ancho=None, **k):
    return f.text(x, y, ar(s, ancho), color=col(c), fontsize=fs, weight=w, ha=ha, **k)


def semana_txt():
    a, b = (D(x) for x in S["semana"])
    return f"{a.day} - {b.day} {MESES[b.month - 1]} {b.year}" if a.month == b.month else f"{fecha_ar(a, False)} - {fecha_ar(b, False, True)}"


def escenas_num(): return [x for x in S["escenas"] if x["tipo"] in ("pago", "lista")]


def top(f, e):
    T(f, XR, 0.835, f"{TITULO} · {MARCA}", GOLD, 30, "bold")
    L = escenas_num(); n = L.index(e) + 1 if e in L else 0
    for i in range(len(L)):
        f.patches.append(plt.Rectangle((XR - (i + 1) * 0.075 + 0.015, 0.82), 0.06, 0.006, transform=f.transFigure, color=GOLD if i < n else DIM, figure=f))


def monto_txt(m): return f"${m:.2f}" if round(m, 2) == round(m, 4) else f"${m:.4f}".rstrip("0")


def s_gancho(e, t):
    f = fig(W, H); a = ease(t / 0.5); b = ease((t - 0.15) / 0.5)
    T(f, XR, 0.80, TITULO, GOLD, 60, "bold", alpha=a)
    T(f, XR, 0.763, "أرباح الأسهم الأمريكية وصناديق المؤشرات", MUTED, 34, "bold", alpha=a)
    f.patches.append(plt.Rectangle((0, 0.665), 1.0, 0.075, transform=f.transFigure, color=GOLD, alpha=a, figure=f))
    T(f, XR, 0.703, "هذا الأسبوع · " + semana_txt(), BG, 44, "bold", va="center", alpha=a)
    T(f, XR, 0.615, e.get("linea1", "تصرف توزيعاتها هذا الأسبوع"), FG, 40, "bold", alpha=b)
    T(f, XR, 0.545, e["destacada"], GOLD, 92, "bold", alpha=b)
    for i, l in enumerate(e.get("lineas", [])):
        T(f, XR, 0.49 - i * 0.04, l, FG, 36, "bold", alpha=ease((t - 0.3 - i * 0.1) / 0.5))
    arr = to_arr(f)
    if e.get("foto"): fotos.poner_foto(arr, e["foto"], 108, int(H * (1 - 0.40)), 864, int(H * 0.15), alpha=ease((t - 0.3) / 0.5))
    return with_logo(arr, LG, x=90, y=150)


def s_pago(e, t):
    f = fig(W, H); top(f, e); a = ease(t / 0.4); b = ease((t - 0.15) / 0.4); c = ease((t - 0.3) / 0.4)
    lab, cc = SEC[e["seccion"]]
    T(f, XR, 0.775, lab, cc, 36, "bold", alpha=a)
    T(f, XR, 0.71, e["nombre"], FG, 84 if len(e["nombre"]) < 12 else 66, "bold", alpha=a)
    f.text(0.10, 0.715, e["ticker"], color=GOLD, fontsize=62, weight="bold", ha="left", alpha=a)
    hay = fotos.tiene(e.get("foto", ""))
    y0 = 0.458 if hay else 0.62  # sin foto, el bloque de cifras sube
    T(f, XR, y0 - 0.005, "التوزيع للسهم", MUTED, 30, "bold", alpha=b)
    f.text(0.10, y0 - 0.045, monto_txt(e["monto"]), color=GOLD, fontsize=104, weight="bold", ha="left", va="center", alpha=b)
    T(f, XR, y0 - 0.05, e["tipo_div"], FG, 34, "bold", alpha=b)
    if e.get("nota"): T(f, XR, y0 - 0.088, e["nota"], TEAL, 30, "bold", alpha=b)
    filas = []
    u = ultimo_dia(e)
    if u:
        fin = D(S["semana"][0])
        filas.append(("آخر يوم للشراء", fecha_ar(u) + (" (مضى)" if u < fin else ""), MUTED if u < fin else GOLD))
    if e.get("registro"): filas.append(("تاريخ الاستحقاق", fecha_ar(e["registro"], True, D(e["registro"]).year != D(S["semana"][0]).year), FG))
    if e.get("pago"): filas.append(("تاريخ الصرف", fecha_ar(e["pago"], True, D(e["pago"]).year != D(S["semana"][0]).year), TEAL))
    for i, (k, v, cv) in enumerate(filas):
        y = y0 - 0.145 - i * 0.045; ci = ease((t - 0.3 - i * 0.08) / 0.4)
        T(f, XR, y, k, MUTED, 30, "bold", alpha=ci)
        T(f, 0.50, y, v, cv, 34, "bold", alpha=ci)
    arr = to_arr(f)
    if hay: fotos.poner_foto(arr, e["foto"], 108, int(H * (1 - 0.665)), 864, int(H * 0.155), alpha=a)
    return with_logo(arr, LG, x=90, y=150)


def detalle(r):
    """Segunda línea de una fila: fecha de pago y/o último día para comprar (calculado desde la fecha ex), salvo que venga escrita."""
    if r.get("detalle"): return r["detalle"]
    a, b = (D(x) for x in S["semana"]); p = []
    if r.get("pago"):
        dp = D(r["pago"]); p.append(("صُرف " if dp < a else "يُصرف " if dp <= b else "الصرف ") + fecha_ar(dp, dp <= b + dt.timedelta(days=7)))
    u = ultimo_dia(r)
    if u and u >= a: p.insert(0, "آخر يوم للشراء: " + fecha_ar(u))
    return " · ".join(p)


def s_lista(e, t):
    f = fig(W, H); top(f, e); a = ease(t / 0.4)
    T(f, XR, 0.775, e["titulo"], e.get("color", BLUE), 44, "bold", alpha=a)
    if e.get("subtitulo"): T(f, XR, 0.738, e["subtitulo"], MUTED, 28, "bold", alpha=a)
    F = e["filas"]; paso = 0.105 if len(F) <= 4 else 0.085; thumbs = []
    for i, r in enumerate(F):
        c = ease((t - 0.15 - i * 0.1) / 0.4); y = 0.68 - i * paso
        hay = fotos.tiene(r.get("foto", "")); xr = XR - (0.17 if hay else 0)
        T(f, xr, y, r["nombre"], FG, 40 if len(r["nombre"]) <= 12 else 32, "bold", alpha=c)
        f.text(0.10, y, r.get("derecha", r["ticker"]), color=GOLD, fontsize=38, weight="bold", ha="left", alpha=c)
        T(f, xr, y - 0.034, detalle(r), MUTED, 26 if len(detalle(r)) > 34 else 28, "bold", alpha=c)
        if hay: thumbs.append((r["foto"], y, c))
    arr = to_arr(f)
    for tk, y, c in thumbs:  # miniatura cuadrada a la derecha de la fila (sin crédito en pantalla: va en el cierre y en la descripción)
        fotos.poner_foto(arr, tk, int(W * (XR - 0.14)), int(H * (1 - y - 0.012)) - 50, 140, 100, alpha=c, credito_en_pantalla=False, r=14)
    return with_logo(arr, LG, x=90, y=150)


def creditos_lista():
    vistos = []
    for x in S["escenas"]:
        for tk in [x.get("foto")] + [r.get("foto") for r in x.get("filas", [])]:
            if tk and fotos.tiene(tk) and tk not in vistos: vistos.append(tk)
    return vistos


def s_cierre(e, t):
    f = fig(W, H); a = ease(t / 0.5)
    T(f, 0.5, 0.70, "تابع القناة لتوزيعات كل أسبوع", GOLD, 52, "bold", ha="center", alpha=a)
    T(f, 0.5, 0.645, MARCA_EN + " · " + MARCA, BLUE, 34, "bold", ha="center", alpha=a)
    f.patches.append(plt.Rectangle((0.04, 0.545), 0.92, 0.065, transform=f.transFigure, color=DIM, alpha=a, figure=f))
    T(f, 0.5, 0.578, "محتوى إعلامي، وليس توصية استثمارية.", FG, 34, "bold", ha="center", va="center", alpha=a)
    T(f, XR, 0.50, S["fuentes"] + f"\nأُعدّ يوم {fecha_ar(dt.date.today(), True, True)}. البيانات من مصدرين على الأقل.",
      MUTED, 24, linespacing=1.6, va="top", alpha=ease((t - 0.2) / 0.5), ancho=50)
    cr = [fotos.credito(x) for x in creditos_lista()]
    if cr: f.text(0.06, 0.33, "\n".join(cr[:7]), color=MUTED, fontsize=15, ha="left", va="top", linespacing=1.5, alpha=ease((t - 0.3) / 0.5))
    return with_logo(to_arr(f), LGB, x=(W - 260) // 2, y=150)


RX = {"gancho": s_gancho, "pago": s_pago, "lista": s_lista, "cierre": s_cierre}
def frame(e, t): return RX[e["tipo"]](e, t)


def validar(S):
    E = S["escenas"]
    assert E[0]["tipo"] == "gancho" and E[-1]["tipo"] == "cierre", "estructura: gancho, escenas, cierre"
    a, b = (D(x) for x in S["semana"])
    pagos = [x for x in E if x["tipo"] == "pago"]
    en_semana = [x for x in pagos if x.get("pago") and a <= D(x["pago"]) <= b]
    en_semana += [r for x in E if x["tipo"] == "lista" for r in x["filas"] if r.get("pago") and a <= D(r["pago"]) <= b]
    assert en_semana, "Sin dividendos que se paguen de lunes a viernes: esta semana NO se publica (regla de Daniel)."
    for x in pagos:
        assert x.get("fuentes_dato") and len(x["fuentes_dato"]) >= 2, f"{x['ticker']}: cada dato necesita al menos dos fuentes"


if __name__ == "__main__":
    P = os.path.abspath(sys.argv[1]); B = os.path.dirname(P); S.update(json.load(open(P))); E = S["escenas"]; os.makedirs(AUD, exist_ok=True)
    validar(S)
    Image.fromarray(frame(E[0], 1.0)).save(os.path.join(B, f"miniatura-{S['base']}-Nabd.png"))
    if len(sys.argv) > 2 and sys.argv[2] == "preview":
        for i, e in enumerate(E): Image.fromarray(frame(e, 1.0)).save(os.path.join(AUD, f"div_prev_{i}.png"))
        sys.exit()
    clips = [voz_frases(e["voz"], AUD) for e in E]; sr = clips[0][1]; motores = {c[3] for c in clips}
    LEAD, TAIL = 0.15, 0.45
    durs = [LEAD + len(c[0]) / sr + TAIL for c in clips]; durs[-1] += 1.0
    print("voz", motores, "duración prevista", round(sum(durs), 1), [round(d, 1) for d in durs])
    if not MINDUR <= sum(durs) <= MAXDUR: sys.exit(f"Short de {sum(durs):.1f} s: tiene que durar entre {MINDUR:.0f} y {MAXDUR:.0f} s. Ajusta la voz.")
    out = os.path.join(B, f"{S['base']}-Nabd.mp4")
    times, t0 = render([lambda t, e=e: frame(e, t) for e in E], durs, ([c[0] for c in clips], [LEAD] * len(E)), sr, W, H, FPS, out,
                       os.path.join(AUD, "div-silent.mp4"), os.path.join(AUD, "div-full.wav"), loud=-14, ANIM=24, XF=6)
    print("listo", out, round(t0, 1), "s", "voz", "/".join(sorted(motores)))
