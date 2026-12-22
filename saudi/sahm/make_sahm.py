# Short vertical (1080x1920, 40-59 s) «سهم X» de Saudi Arabia AI Stocks (plan de crecimiento elegido por Daniel el 5-dic-2026): una de las 25
# empresas que sigue el canal, con el nombre de la acción delante (es lo que la gente busca: «سهم جرير», «سهم سابك»…).
# Escenas en acciones/<base>/short.json: gancho (precio y variación), grafico (velas de ~6 meses, medias de 50 y 200 sesiones, soporte y
# resistencia), cifras (hasta 4 cajas de datos fundamentales y de mercado), fin. Subtítulos en árabe. Zonas seguras: texto entre y=0.25 y 0.90.
# Uso: AUD=<scratch> VELAS=<velas.json> [VOZ_DIR=<wav de Azure>] python3 make_sahm.py <carpeta de la acción> [preview]
import os, sys, json, textwrap, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "educativo"), os.path.join(HERE, "..", "diario"), os.path.join(HERE, "..", "fotos")]
from comun_leccion import *
import campana, fotos

DIR = os.path.abspath(sys.argv[1]); PREVIEW = len(sys.argv) > 2 and sys.argv[2] == "preview"
AUD = os.environ.get("AUD", "aud"); os.makedirs(AUD, exist_ok=True)
SJ = json.load(open(f"{DIR}/short.json")); BASE = SJ["base"]; OUT = f"{DIR}/short-{BASE}-saudi.mp4"
W, H, FPS, MAXDUR, MINDUR = 1080, 1920, 30, 59.0, 35.0
PUB = dt.date.fromisoformat(SJ["publicar"])
ESC = [dict(e) for e in SJ["escenas"]]; CTA = campana.activa(PUB)
if CTA: ESC[-1]["voz"] = campana.VOZ_CORTA + " " + ESC[-1]["voz"]
PROHIBIDO = ("اشتر", "بيع السهم", "رخيص", "سعر مستهدف", "توصية بالشراء", "فرصة ذهبية", "مضمون")
for e in ESC:
    assert not any(p in e["voz"] for p in PROHIBIDO), f"palabra no permitida en {e['id']}"
fv = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).date()
VEL = json.load(open(os.environ.get("VELAS", f"{DIR}/velas.json")))["series"][SJ["simbolo"]]["velas"]
VEL = [v for v in VEL if fv(v["t"]).isoformat() <= SJ["ultima_vela"]]
assert fv(VEL[-1]["t"]).isoformat() == SJ["ultima_vela"], "faltan velas hasta ultima_vela"
XR = 0.86; LG = load_logo(150)
NOMBRE = SJ["nombre"]; TICKER = SJ["simbolo"].split(":")[1]


def T(f, x, y, s, c=FG, fs=30, w="normal", ha="right", ancho=None, **k):
    return f.text(x, y, ar(s, ancho), color=col(c), fontsize=fs, weight=w, ha=ha, **k)


def L(f, x, y, s, c=FG, fs=30, ancho=26, alpha=1.0, inter=1.6):
    """Texto en varias líneas, una llamada por línea (el salto de línea de matplotlib no es fiable con árabe). Devuelve la y siguiente."""
    for r in textwrap.wrap(str(s), ancho):
        T(f, x, y, r, c, fs, "bold", va="top", alpha=alpha); y -= fs * inter / H
    return y


def caja(f, x0, y0, w, h, c=PANEL, ec=DIM, alpha=1.0):
    from matplotlib.patches import FancyBboxPatch
    f.patches.append(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.006,rounding_size=0.018", transform=f.transFigure,
                                    fc=c, ec=ec, lw=2, alpha=alpha, figure=f))


def top(f):
    T(f, XR, 0.875, f"سهم {NOMBRE} · {TICKER}", GOLD, 34, "bold")


def pct(x):
    return f"{'+' if x >= 0 else '−'}{abs(x):.1f}%"


def s_gancho(e, t):
    f = fig(W, H); a = ease(t / 0.4)
    f.patches.append(plt.Rectangle((0, 0.69), 1.0, 0.13, transform=f.transFigure, color=GOLD, alpha=a, figure=f))
    T(f, XR, 0.755, f"سهم {NOMBRE}", BG, 84 if len(NOMBRE) <= 5 else (64 if len(NOMBRE) <= 9 else 54), "bold", va="center", alpha=a)
    T(f, 0.14, 0.755, TICKER, BG, 40, "bold", ha="left", va="center", alpha=a)
    if e.get("pregunta"): L(f, XR, 0.66, e["pregunta"], FG, 48, 24, ease((t - 0.1) / 0.4))
    b = ease((t - 0.2) / 0.4)
    T(f, XR, 0.53, f"{e['precio']}", FG, 110, "bold", va="center", alpha=b)
    T(f, 0.14, 0.53, "ريال", MUTED, 40, "bold", ha="left", va="center", alpha=b)
    T(f, XR, 0.465, f"إغلاق {e['fecha']}", MUTED, 30, "bold", va="center", alpha=b)
    ch = e.get("cambios", [])[:3]; nb = len(ch); gap = 0.03; bw = (0.76 - gap * (nb - 1)) / max(nb, 1)
    for i, (k, v) in enumerate(ch):
        c = ease((t - 0.3 - i * 0.08) / 0.35); x1 = 0.88 - i * (bw + gap)
        caja(f, x1 - bw, 0.345, bw, 0.085, alpha=c)
        T(f, x1 - bw / 2, 0.405, k, MUTED, 28, "bold", ha="center", va="center", alpha=c)
        T(f, x1 - bw / 2, 0.37, pct(v), TEAL if v >= 0 else NEG, 40, "bold", ha="center", va="center", alpha=c)
    return with_logo(to_arr(f), LG, x=80, y=150)


def s_grafico(e, t):
    f = fig(W, H); top(f); a = ease(t / 0.4)
    L(f, XR, 0.84, e["titulo"], FG, 44, 30, a)
    n = e.get("velas", 125); i0 = len(VEL) - n; V = VEL[i0:]; xs = np.arange(n); rev = max(2, int(n * ease(t * 1.4)))
    ax = f.add_axes([0.08, 0.375, 0.84, 0.32]); clean(ax)
    o = np.array([v["o"] for v in V]); h = np.array([v["h"] for v in V]); l = np.array([v["l"] for v in V]); c = np.array([v["c"] for v in V])
    for j in range(rev):
        cc = TEAL if c[j] >= o[j] else NEG
        ax.plot([j, j], [l[j], h[j]], color=cc, lw=1.4)
        ax.add_patch(plt.Rectangle((j - 0.35, min(o[j], c[j])), 0.7, max(abs(c[j] - o[j]), (h.max() - l.min()) * 0.002), color=cc))
    todos = [v["c"] for v in VEL]
    leyenda = []
    for m in e.get("medias", [50, 200]):
        y = sma(todos, m)[i0:]; cm = COL_MEDIAS.get(m, MUTED)
        ax.plot(xs[:rev], y[:rev], color=cm, lw=3, alpha=0.95); leyenda.append((f"متوسط {m} جلسة", cm))
    lo, hi = l.min(), h.max()
    for k, nv in enumerate(e.get("niveles", [])):
        b = ease((t - 0.45 - k * 0.12) / 0.3); cn = TEAL if nv["tipo"] == "soporte" else NEG
        ax.axhline(nv["precio"], color=cn, lw=2.5, ls="--", alpha=b)
        ax.text(n * 0.02, nv["precio"], ar(nv["texto"]), color=cn, fontsize=26, weight="bold", ha="left",
                va="bottom" if nv["tipo"] == "resistencia" else "top", alpha=b, bbox=dict(boxstyle="round,pad=0.2", fc=BG, ec="none", alpha=0.85 * b))
        lo, hi = min(lo, nv["precio"]), max(hi, nv["precio"])
    pad = (hi - lo) * 0.12; ax.set_ylim(lo - pad, hi + pad); ax.set_xlim(-1, n + 1)
    ax.yaxis.tick_right(); ax.tick_params(labelsize=22, colors=MUTED); ax.grid(axis="y", color=DIM, lw=0.6, alpha=0.6)
    meses = [(j, fv(v["t"])) for j, v in enumerate(V) if j == 0 or fv(v["t"]).month != fv(V[j - 1]["t"]).month][1:]
    MES = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
    ax.set_xticks([j for j, _ in meses], [ar(MES[d.month - 1]) for _, d in meses]); ax.tick_params(axis="x", labelsize=20)
    for k, (txt, cm) in enumerate(leyenda):
        T(f, XR - k * 0.36, 0.745, "— " + txt, cm, 26, "bold", alpha=a)
    T(f, XR, 0.718, f"شموع يومية حتى {SJ['ultima_vela']} · البيانات: TradingView", MUTED, 20, alpha=a)
    return with_logo(to_arr(f), LG, x=80, y=150)


def s_cifras(e, t):
    # Foto libre de la empresa (regla de Daniel 13-dic-2026, saudi/fotos/): banda encima de las cajas, con crédito; sin foto, diseño de siempre
    f = fig(W, H); top(f); a = ease(t / 0.4); hayf = fotos.hay(TICKER)
    L(f, XR, 0.84, e["titulo"], FG, 46, 28, a)
    cj = e["cajas"][:4]; bw, bh, gx, gy = (0.37, 0.11, 0.04, 0.025) if hayf else (0.37, 0.13, 0.04, 0.03)
    for i, cx in enumerate(cj):
        b = ease((t - 0.15 - i * 0.1) / 0.35); r, cl = divmod(i, 2)
        x0 = 0.90 - (cl + 1) * bw - cl * gx; y0 = (0.545 if hayf else 0.60) - r * (bh + gy)
        caja(f, x0, y0, bw, bh, alpha=b)
        T(f, x0 + bw / 2, y0 + bh * 0.72, cx[0], MUTED, 28, "bold", ha="center", va="center", alpha=b)
        T(f, x0 + bw / 2, y0 + bh * 0.33, cx[1], col(cx[2]) if len(cx) > 2 else GOLD, 46 if len(cx[1]) <= 10 else 36, "bold", ha="center", va="center", alpha=b)
    if e.get("fuente"): L(f, XR, 0.385 if hayf else 0.405, e["fuente"], MUTED, 22, 62, a, 1.5)
    arr = to_arr(f)
    if hayf: fotos.poner(arr, TICKER, int(0.10 * W), int((1 - 0.785) * H), int(0.80 * W), int(0.122 * H), alpha=ease((t - 0.1) / 0.4))
    return with_logo(arr, LG, x=80, y=150)


def s_fin(e, t):
    f = fig(W, H); a = ease(t / 0.4)
    if e.get("resumen"):
        T(f, XR, 0.84, "الخلاصة", MUTED, 32, "bold", alpha=a)
        y = 0.815
        for r in (e["resumen"] if isinstance(e["resumen"], list) else [e["resumen"]])[:2]:
            y = L(f, XR, y, r, GOLD, 50, 22, a, 1.5)
    T(f, XR, 0.63, "Saudi Arabia AI Stocks", FG, 54, "bold", alpha=a)
    T(f, XR, 0.585, "تحليل الأسهم السعودية سهماً سهماً", MUTED, 32, "bold", alpha=a)
    y = 0.53
    if CTA:
        T(f, XR, y, campana.CORTA1, BLUE, 28, "bold", alpha=a); T(f, XR, y - 0.03, campana.CORTA2, BLUE, 28, "bold", alpha=a); y -= 0.07
    L(f, XR, y, "محتوى تعليمي وليس توصية استثمارية. الأداء السابق لا يضمن النتائج المستقبلية. صُنع بأدوات الذكاء الاصطناعي.", MUTED, 24, 52, a, 1.5)
    return with_logo(to_arr(f), LG, x=80, y=150)


TIPOS = {"gancho": s_gancho, "grafico": s_grafico, "cifras": s_cifras, "fin": s_fin}
SUB = {}


def overlay(marcas, leads):
    def sub(s):
        if s not in SUB: SUB[s] = [tira_texto(l, FG, 40, 70, "bold") for l in (partir(sub_pantalla(s), 34) or [s])]
        return SUB[s]

    def ov(fr, j, ts, tg):
        for a, b, s in marcas[j]:
            if a + leads[j] <= ts < b + leads[j] + 0.25:
                ls = sub(s); lh = 70; h = lh * len(ls); y0 = int(H * 0.68) + 10; wmax = max(l.shape[1] for l in ls); x0 = max((W - wmax) // 2 - 24, 0)
                fr = fr.copy()
                fr[y0 - 10:y0 + h + 8, x0:x0 + wmax + 48] = (fr[y0 - 10:y0 + h + 8, x0:x0 + wmax + 48].astype(np.float32) * 0.25 + np.array([6, 25, 26], np.float32) * 0.75).astype(np.uint8)
                for k, l in enumerate(ls): pegar(fr, l, (W - l.shape[1]) // 2, y0 + k * lh)
                break
        return fr
    return ov


if __name__ == "__main__":
    if PREVIEW:
        ov = overlay([[(0, 99, frases(e["voz"])[0])] for e in ESC], [0] * len(ESC))
        for j, e in enumerate(ESC): Image.fromarray(ov(TIPOS[e["tipo"]](e, 1.0), j, 1.0, 3.0)).save(os.path.join(AUD, f"sahm_{j:02d}_{e['id']}.png"))
        print("palabras", sum(len(e["voz"].split()) for e in ESC)); sys.exit()
    VV = [voz_frases(e["voz"], AUD, gap=0.15) for e in ESC]; sr = VV[0][1]
    if len({v[1] for v in VV}) > 1 or len({v[3] for v in VV}) > 1: sys.exit("voces mezcladas")
    durs = [0.1 + len(a) / sr + 0.4 for a, _, _, _ in VV]; durs[-1] += 0.6
    tot = sum(durs); print("duración", round(tot, 1), "s", [round(d, 1) for d in durs])
    if tot > MAXDUR: sys.exit(f"Short de {tot:.1f} s: acorta la locución (máx. {MAXDUR} s)")
    if tot < MINDUR: print(f"aviso: Short de {tot:.1f} s, por debajo de {MINDUR} s")
    leads = [0.1] * len(ESC)
    times, t0 = render([lambda t, e=e: TIPOS[e["tipo"]](e, t) for e in ESC], durs, ([v[0] for v in VV], leads), sr, W, H, FPS, OUT,
                       os.path.join(AUD, "sahm-silent.mp4"), os.path.join(AUD, "sahm.wav"), overlay=overlay([v[2] for v in VV], leads))
    json.dump({"_total": round(t0, 2), **{e["id"]: t for e, t in zip(ESC, times)}}, open(f"{DIR}/times.json", "w"))
    print("listo sahm", round(t0, 1), "s | voz:", VV[0][3], OUT)
