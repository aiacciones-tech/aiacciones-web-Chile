# Lección de la serie educativa semanal «التحليل الفني ببساطة» (Saudi Arabia AI Stocks): un concepto de análisis técnico por vídeo,
# explicado sobre el gráfico real de una acción de Tadawul (Daniel, 18-nov-2026). 1920x1080, ~6 minutos, voz Azure ar-SA-HamedNeural,
# subtítulos en árabe. Diseño de derecha a izquierda (textos alineados a la derecha); el eje del tiempo del gráfico va de izquierda a derecha.
# Escenas en video.json → "escenas"; tipos: portada, esquema, puntos, grafico, fin. Velas: velas.json de la rama voz-saudi-educativo.
# Uso: AUD=<scratch> VELAS=<velas.json> [VOZ_DIR=<wav de Azure>] python3 make_leccion.py <carpeta de la lección> [preview]
#   Escribe lesson-<base>-saudi.mp4, times.json y script-<base>-saudi.md.
import os, sys, json, datetime as dt, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from comun_leccion import *
sys.path.insert(0, os.path.join(HERE, "..", "fotos")); import fotos
import campana
from tecnico import MESES

DIR = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else ""; PREVIEW = len(sys.argv) > 2 and sys.argv[2] == "preview"
AUD = os.environ.get("AUD", "aud"); os.makedirs(AUD, exist_ok=True)
VJ = json.load(open(f"{DIR}/video.json")); VEL = json.load(open(os.environ.get("VELAS", f"{DIR}/velas.json")))
W, H = 1920, 1080
MIN_S, MAX_S = 300, 450   # ~6 minutos (5 a 7,5)
BASE = VJ["base"]; OUT = f"{DIR}/lesson-{BASE}-saudi.mp4"
CTA = campana.activa()
ESC = [dict(e) for e in VJ["escenas"]]
if CTA:  # campaña de comentarios y suscripción (campana.py, hasta el 22-nov-2026): al final de la locución de la escena final
    ESC[-1]["voz"] = ESC[-1]["voz"] + " " + campana.VOZ
fecha_v = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).date()
fecha_ar = lambda d: f"{d.day} {MESES[d.month - 1]} {d.year}"
SER = VEL["series"][VJ["simbolo"]]
# solo sesiones cerradas hasta "ultima_vela" (la vela del día en curso puede ser intradía)
VELAS = [v for v in SER["velas"] if not VJ.get("ultima_vela") or fecha_v(v["t"]).isoformat() <= VJ["ultima_vela"]]; ULT = fecha_v(VELAS[-1]["t"])
FUENTE_DATOS = SER.get("fuente", "TradingView")
FUENTE = f"بيانات الأسعار: {FUENTE_DATOS} (شموع يومية، {VJ['simbolo']}، حتى {fecha_ar(ULT)}). المناطق والعلامات محسوبة ومرسومة من القناة."
DEC = VJ.get("decimales", 2)
LG = load_logo(120); LGB = load_logo(230)
CAP = [e.get("capitulo") for e in ESC if e.get("capitulo")]
CAP_IDX = [sum(1 for x in ESC[:i + 1] if x.get("capitulo")) for i in range(len(ESC))]
XR = 0.94


def T(f, x, y, s, c=FG, fs=24, w="normal", ha="right", ancho=None, **k):
    return f.text(x, y, ar(s, ancho), color=col(c), fontsize=fs, weight=w, ha=ha, **k)


def rect(f, x, y, w, h, c, a=1.0):
    f.patches.append(plt.Rectangle((x, y), w, h, transform=f.transFigure, color=col(c), alpha=a, figure=f))


def base(i, kicker, title):
    f = fig(W, H)
    T(f, XR, 0.905, kicker, GOLD, 26, "bold")
    T(f, XR, 0.825, title, FG, 42 if len(title) <= 55 else 34, "bold")
    T(f, 0.105, 0.925, f"{SERIE} · الحلقة {VJ['folge']}", MUTED, 20, "bold", ha="left")
    T(f, 0.105, 0.885, VJ["tema"], DIM if False else MUTED, 17, ha="left")
    n = max(len(CAP), 1); w = 0.88 / n
    for k in range(n):  # barra de progreso de derecha a izquierda
        rect(f, XR - (k + 1) * w + 0.008, 0.975, w - 0.008, 0.008, GOLD if k < CAP_IDX[i] else DIM)
    return f


def fuente(f, s): T(f, XR, 0.13, s, MUTED, 14, ancho=200, linespacing=1.35)


# ---------- escenas ----------
def s_portada(i, e, t):
    f = fig(W, H); a = ease(t / 0.6)
    T(f, XR, 0.88, f"{MARCA} · سلسلة «{SERIE}»", GOLD, 30, "bold", alpha=a)
    rect(f, 0, 0.62, 1.0, 0.2, GOLD, a)
    T(f, XR, 0.765, f"الحلقة {VJ['folge']}", BG, 34, "bold", va="center", alpha=a)
    T(f, XR, 0.672, VJ["tema"], BG, 70 if len(VJ["tema"]) <= 28 else 56, "bold", va="center", alpha=a)
    T(f, XR, 0.52, f"شرح على الرسم البياني الحقيقي لسهم {VJ['nombre']} ({VJ['ticker']})", FG, 40, "bold", alpha=ease((t - 0.15) / 0.5))
    if e.get("sub"): T(f, XR, 0.44, e["sub"], MUTED, 28, alpha=ease((t - 0.25) / 0.5))
    T(f, XR, 0.30, "محتوى تعليمي وليس توصية استثمارية", BLUE, 28, "bold", alpha=ease((t - 0.35) / 0.5))
    arr = with_logo(to_arr(f), LGB, x=80, y=40)
    # Foto libre de la empresa (regla de Daniel 13-dic-2026, saudi/fotos/): a la izquierda, bajo la banda; sin foto, la portada de siempre
    if fotos.hay(VJ["ticker"]): fotos.poner(arr, VJ["ticker"], 80, int(0.59 * H), int(0.27 * W), int(0.28 * H), alpha=ease((t - 0.2) / 0.5))
    return arr


def s_puntos(i, e, t):
    f = base(i, e["kicker"], e["titulo"]); P = e["puntos"][:5]; hh = min(0.12, 0.6 / len(P))
    for k, (tit, txt) in enumerate(P):
        b = ease((t - k * 0.1) / 0.4); y = 0.68 - (k + 1) * hh; ym = y + (hh - 0.014) / 2
        rect(f, 0.06, y, 0.88, hh - 0.014, PANEL, b); rect(f, XR - 0.005, y, 0.005, hh - 0.014, e.get("colores", [GOLD] * 5)[k], b)
        T(f, 0.925, ym, f"{k + 1}", GOLD, 34, "bold", va="center", alpha=b)
        T(f, 0.895, ym, tit, FG, 26, "bold", va="center", alpha=b)
        T(f, 0.64, ym, txt, MUTED, 21, va="center", alpha=b, ancho=70, linespacing=1.3)
    if e.get("fuente"): fuente(f, e["fuente"])
    return to_arr(f)


def _zigzag(modo):
    """Recorrido de precio esquemático (no son datos reales)."""
    if modo == "sr":
        pts = [(0, 40), (8, 78), (15, 32), (24, 80), (31, 30), (40, 79), (47, 33), (55, 70)]
    elif modo == "rollentausch":
        pts = [(0, 30), (8, 58), (14, 36), (22, 60), (28, 40), (36, 82), (42, 62), (48, 61), (56, 92)]
    elif modo == "rollentausch_baja":
        pts = [(0, 70), (8, 42), (14, 64), (22, 40), (28, 60), (36, 18), (42, 38), (48, 39), (56, 8)]
    elif modo == "tendencia":  # mínimos y máximos crecientes, en un canal (las líneas de s_esquema pasan por ellos)
        pts = [(0, 22), (8, 45), (14, 33), (22, 56), (28, 44), (36, 67), (42, 55), (50, 78), (56, 70)]
    else:  # fehlausbruch
        pts = [(0, 40), (8, 76), (15, 35), (24, 79), (30, 50), (37, 86), (41, 72), (48, 45), (56, 38)]
    x = np.arange(0, 57); y = np.interp(x, [p[0] for p in pts], [p[1] for p in pts])
    rng = np.random.default_rng(7); return x, y + rng.normal(0, 1.4, len(x))


def s_esquema(i, e, t):
    f = base(i, e["kicker"], e["titulo"]); modo = e.get("modo", "sr")
    ax = f.add_axes([0.06, 0.25, 0.54, 0.52]); clean(ax); ax.set_xticks([]); ax.set_yticks([])
    if modo in ("vela", "patrones"): return _esquema_velas(f, ax, e, t, modo)
    x, y = _zigzag(modo); n = max(2, int(len(x) * min(1, ease(t * 1.2)))); ax.set_xlim(-1, 58)
    ax.set_ylim(0, 100) if modo == "rollentausch_baja" else ax.set_ylim(15, 100)
    za = ease((t - 0.3) / 0.4); lab = lambda xx, yy, s, c, ha="right", a=za: ax.text(xx, yy, ar(s), color=c, fontsize=22, weight="bold", ha=ha, alpha=a)
    if modo == "sr":
        ax.axhspan(76, 82, color=NEG, alpha=0.25 * za); ax.axhspan(28, 34, color=TEAL, alpha=0.25 * za)
        lab(57, 85, "مقاومة", NEG); lab(57, 20, "دعم", TEAL)
    elif modo == "rollentausch":
        ax.axhspan(57, 63, color=GOLD, alpha=0.28 * za)
        lab(1, 66, "مقاومة أولًا…", NEG, "left"); lab(57, 50, "…ثم دعم", TEAL, a=ease((t - 0.6) / 0.3))
    elif modo == "rollentausch_baja":
        ax.axhspan(37, 43, color=GOLD, alpha=0.28 * za)
        lab(1, 30, "دعم أولًا…", TEAL, "left"); lab(57, 47, "…ثم مقاومة", NEG, a=ease((t - 0.6) / 0.3))
    elif modo == "tendencia":
        xx = np.array([-1, 58]); zb = ease((t - 0.6) / 0.3)
        ax.plot(xx, 22 + 11 / 14 * xx - 1.5, color=TEAL, lw=3.2, alpha=za); ax.plot(xx, 38.71 + 11 / 14 * xx + 1.5, color=TEAL, lw=2.4, ls="--", alpha=zb)
        lab(57, 24, "خط الاتجاه: يصل بين القيعان", TEAL); lab(1, 72, "خط موازٍ يصل بين القمم = قناة", TEAL, "left", zb)
    else:
        ax.axhspan(76, 81, color=NEG, alpha=0.25 * za)
        lab(1, 84, "مقاومة", NEG, "left")
        ax.annotate(ar("اختراق كاذب"), (37, 86), (46, 95), color=GOLD, fontsize=22, weight="bold", alpha=ease((t - 0.6) / 0.3),
                    arrowprops=dict(arrowstyle="->", color=GOLD, lw=2, alpha=ease((t - 0.6) / 0.3)))
    ax.plot(x[:n], y[:n], color=FG, lw=3.2)
    T(f, 0.60, 0.215, "رسم توضيحي، وليس بيانات أسعار حقيقية", MUTED, 17, "bold")
    for k, s in enumerate(e.get("notas", [])[:4]):
        b = ease((t - 0.2 - k * 0.12) / 0.4); yy = 0.70 - k * 0.135
        rect(f, 0.64, yy - 0.05, 0.30, 0.115, PANEL, b); rect(f, XR - 0.004, yy - 0.05, 0.004, 0.115, GOLD, b)
        T(f, 0.925, yy + 0.008, s, FG, 22, "bold", va="center", alpha=b, ancho=34, linespacing=1.15)
    return to_arr(f)


def _vela(ax, x, o, h, l, c, a=1.0, w=0.9):
    """Una vela dibujada a mano (esquemas de la lección de velas)."""
    cc = TEAL if c >= o else NEG
    ax.vlines(x, l, h, color=cc, lw=4, alpha=a); ax.bar(x, max(abs(c - o), 0.6), bottom=min(o, c), width=w, color=cc, alpha=a)


def _esquema_velas(f, ax, e, t, modo):
    """Esquemas de la lección de velas japonesas: anatomía de una vela (vela) o tres patrones (patrones). Dibujo, no datos."""
    za = ease((t - 0.25) / 0.4); lab = lambda xx, yy, s, c=FG, ha="right", a=za, fs=21: ax.text(xx, yy, ar(s), color=c, fontsize=fs, weight="bold", ha=ha, va="center", alpha=a)
    if modo == "vela":
        ax.set_xlim(0, 10); ax.set_ylim(0, 100)
        _vela(ax, 3, 35, 85, 15, 70, ease(t / 0.3), 1.4); _vela(ax, 7, 70, 88, 12, 30, ease((t - 0.15) / 0.3), 1.4)
        lab(2.1, 70, "الإغلاق"); lab(2.1, 35, "الافتتاح"); lab(2.6, 85, "أعلى سعر"); lab(2.6, 15, "أدنى سعر")
        lab(7.9, 70, "الافتتاح", ha="left"); lab(7.9, 30, "الإغلاق", ha="left"); lab(7.4, 88, "أعلى سعر", ha="left"); lab(7.4, 12, "أدنى سعر", ha="left")
        b_ = ease((t - 0.5) / 0.3)
        lab(3, 96, "شمعة صاعدة", TEAL, "center", b_, 24); lab(7, 97.5, "شمعة هابطة", NEG, "center", b_, 24)
        ax.annotate(ar("الجسم"), (5.0, 52), (5.0, 52), color=GOLD, fontsize=22, weight="bold", ha="center", alpha=b_)
        ax.annotate("", (3.75, 52), (4.45, 52), arrowprops=dict(arrowstyle="->", color=GOLD, lw=2, alpha=b_))
        ax.annotate("", (6.25, 50), (5.55, 52), arrowprops=dict(arrowstyle="->", color=GOLD, lw=2, alpha=b_))
        ax.text(5.0, 80, ar("الظل"), color=GOLD, fontsize=22, weight="bold", ha="center", va="center", alpha=b_)
        ax.annotate("", (3.1, 80), (4.55, 80), arrowprops=dict(arrowstyle="->", color=GOLD, lw=2, alpha=b_))
        ax.annotate("", (6.9, 80), (5.45, 80), arrowprops=dict(arrowstyle="->", color=GOLD, lw=2, alpha=b_))
    else:
        ax.set_xlim(0, 12); ax.set_ylim(0, 100)
        a1, a2, a3 = (ease((t - 0.1 - k * 0.2) / 0.3) for k in range(3))
        for k, (o_, h_, l_, c_) in enumerate([(70, 80, 60, 64), (64, 68, 50, 54), (54, 57, 42, 46)]): _vela(ax, 0.5 + k * 0.9, o_, h_, l_, c_, a1, 0.6)
        _vela(ax, 3.2, 43, 45.5, 22, 45, a1, 0.6)
        lab(2.0, 10, "مطرقة", GOLD, "center", a1, 24); lab(2.0, 3, "ظل سفلي طويل بعد هبوط", MUTED, "center", a1, 15)
        _vela(ax, 5.3, 60, 63, 40, 44, a2, 0.6); _vela(ax, 6.3, 42, 66, 40, 64, a2, 0.6)
        lab(5.8, 10, "ابتلاع شرائي", GOLD, "center", a2, 24); lab(5.8, 3, "جسم صاعد يغطي جسم الهابطة", MUTED, "center", a2, 15)
        for k, (o_, h_, l_, c_) in enumerate([(40, 52, 36, 50), (50, 62, 48, 60)]): _vela(ax, 8.5 + k * 0.9, o_, h_, l_, c_, a3, 0.6)
        ax.vlines(10.5, 52, 78, color=FG, lw=4, alpha=a3); ax.hlines(64, 10.2, 10.8, color=FG, lw=5, alpha=a3)
        lab(9.9, 10, "دوجي", GOLD, "center", a3, 24); lab(9.9, 3, "الافتتاح ≈ الإغلاق: تردد", MUTED, "center", a3, 15)
    T(f, 0.60, 0.215, "رسم توضيحي، وليس بيانات أسعار حقيقية", MUTED, 17, "bold")
    for k, s in enumerate(e.get("notas", [])[:4]):
        b = ease((t - 0.2 - k * 0.12) / 0.4); yy = 0.70 - k * 0.135
        rect(f, 0.64, yy - 0.05, 0.30, 0.115, PANEL, b); rect(f, XR - 0.004, yy - 0.05, 0.004, 0.115, GOLD, b)
        T(f, 0.925, yy + 0.008, s, FG, 22, "bold", va="center", alpha=b, ancho=34, linespacing=1.15)
    return to_arr(f)


def _rango(e):
    d0 = dt.date.fromisoformat(e["desde"]) if e.get("desde") else None; d1 = dt.date.fromisoformat(e["hasta"]) if e.get("hasta") else ULT
    return [v for v in VELAS if (d0 is None or fecha_v(v["t"]) >= d0) and fecha_v(v["t"]) <= d1]


def s_grafico(i, e, t):
    f = base(i, e["kicker"], e["titulo"]); V = _rango(e); n = len(V)
    vol = e.get("volumen", True)
    vg = vol and e.get("vol_grande")  # lección de volumen: panel de volumen más alto
    RS = e.get("rsi")  # lección de RSI: panel del RSI (n sesiones) bajo las velas, en lugar del volumen
    MC = e.get("macd")  # lección de MACD: panel del MACD (12, 26, 9) bajo las velas, en lugar del volumen
    if RS or MC: vol = vg = False
    ax = f.add_axes([0.06, 0.45, 0.80, 0.32] if (vg or RS or MC) else [0.06, 0.325 if vol else 0.24, 0.80, 0.445 if vol else 0.53]); clean(ax)
    rev = n if not e.get("animar_velas") else max(2, int(n * ease(t * 1.15)))
    o = np.array([v["o"] for v in V]); hi = np.array([v["h"] for v in V]); lo = np.array([v["l"] for v in V]); c = np.array([v["c"] for v in V])
    up = c >= o; xs = np.arange(n); wd = 0.65 if n < 160 else 0.75
    ymin, ymax = lo.min(), hi.max()
    for z in e.get("zonas", []): ymin = min(ymin, z["de"]); ymax = max(ymax, z["a"])
    MED = medias_rango(VELAS, V, e.get("medias", []))
    for m in MED: ymin = min(ymin, np.nanmin(m["y"])); ymax = max(ymax, np.nanmax(m["y"]))
    LIN = lineas_rango(VELAS, V, e.get("lineas", []))
    for m in LIN:
        if not np.all(np.isnan(m["y"])): ymin = min(ymin, np.nanmin(m["y"])); ymax = max(ymax, np.nanmax(m["y"]))
    pad = (ymax - ymin) * 0.08
    ax.set_ylim(ymin - pad * 2.0, ymax + pad * 1.8); ax.set_xlim(-1, n + (n * 0.25))
    ax.vlines(xs[:rev], lo[:rev], hi[:rev], color=[TEAL if u else NEG for u in up[:rev]], lw=1.1 if n > 160 else 1.6)
    ax.bar(xs[:rev], np.maximum(np.abs(c - o), (ymax - ymin) * 0.002)[:rev], bottom=np.minimum(o, c)[:rev], width=wd,
           color=[TEAL if u else NEG for u in up[:rev]])
    za = ease((t - 0.25) / 0.35)
    for k, z in enumerate(e.get("zonas", [])):
        a = ease((t - 0.25 - k * 0.12) / 0.35); cc = col(z.get("color", "gold"))
        ax.axhspan(z["de"], z["a"], color=cc, alpha=0.22 * a, lw=0)
        ax.axhline((z["de"] + z["a"]) / 2, color=cc, lw=1.4, ls="--", alpha=0.8 * a)
        ax.text(n + n * 0.245, (z["de"] + z["a"]) / 2, ar(z["texto"]) + f"\n{num(z['de'], DEC)}–{num(z['a'], DEC)}", color=cc, fontsize=18, weight="bold",
                ha="right", va="center", alpha=a, linespacing=1.15, bbox=dict(boxstyle="round,pad=0.25", fc=BG, ec="none", alpha=0.85 * a))
    # medias móviles (lecciones de medias, cruces…): líneas calculadas sobre los cierres y su último valor en la columna de etiquetas
    ma = ease((t - 0.2) / 0.4); ys_lab = []
    for m in sorted(MED, key=lambda m: -(m["y"][rev - 1] if not np.isnan(m["y"][rev - 1]) else 0)):
        ax.plot(xs[:rev], m["y"][:rev], color=m["color"], lw=2.6, alpha=0.95 * ma)
        yl = m["y"][rev - 1]
        if np.isnan(yl): continue
        for y0 in ys_lab:  # etiquetas de dos líneas: separación mínima
            if abs(yl - y0) < (ymax - ymin) * 0.26: yl = y0 - (ymax - ymin) * 0.26
        ys_lab.append(yl)
        ax.text(n + n * 0.245, yl, ar(m["texto"]) + f"\n{num(m['y'][rev - 1], DEC)}", color=m["color"], fontsize=17, weight="bold", ha="right", va="center",
                alpha=ma, linespacing=1.15, bbox=dict(boxstyle="round,pad=0.25", fc=BG, ec="none", alpha=0.85 * ma))
    # líneas de tendencia y de canal (lección 3…): se trazan tras las velas, con su valor en la última sesión en la columna de etiquetas
    for k, m in enumerate(LIN):
        a = ease((t - 0.25 - k * 0.15) / 0.35); ok = ~np.isnan(m["y"])
        ax.plot(xs[ok], m["y"][ok], color=m["color"], lw=3.0, ls=m["ls"], alpha=0.95 * a, solid_capstyle="round")
        if not ok[-1] or not m["texto"]: continue
        yl = m["y"][-1]
        for y0 in ys_lab:
            if abs(yl - y0) < (ymax - ymin) * 0.26: yl = y0 - (ymax - ymin) * 0.26
        ys_lab.append(yl)
        ax.text(n + n * 0.245, yl, ar(m["texto"]) + f"\n{num(m['y'][-1], DEC)}", color=m["color"], fontsize=17, weight="bold", ha="right", va="center",
                alpha=a, linespacing=1.15, bbox=dict(boxstyle="round,pad=0.25", fc=BG, ec="none", alpha=0.85 * a))
    idx = {fecha_v(v["t"]).isoformat(): j for j, v in enumerate(V)}
    for k, m in enumerate(e.get("marcas", [])):
        j = idx.get(m["fecha"])
        if j is None: continue
        if m.get("tipo") == "toque" and LIN:  # toque de una línea de tendencia: círculo sobre la línea m["linea"] (0 por defecto)
            a = ease((t - 0.5 - k * 0.08) / 0.3); yv = LIN[m.get("linea", 0)]["y"][j]
            ax.plot([j], [yv], marker="o", ms=17, mfc="none", mec=FG, mew=2.6, alpha=a)
            if m.get("texto"): ax.text(j, yv + (ymax - ymin) * 0.09 * (1 if m.get("arriba", True) else -1), ar(m["texto"]), color=FG, fontsize=16, weight="bold",
                                       ha="center", va="center", alpha=a, bbox=dict(boxstyle="round,pad=0.2", fc=BG, ec="none", alpha=0.8 * a))
            continue
        if m.get("tipo") == "vela":  # patrón de velas: recuadro dorado alrededor de la vela (y de las n-1 anteriores) con su nombre
            a = ease((t - 0.45 - k * 0.1) / 0.3); j0 = max(0, j - m.get("n", 1) + 1); pd_ = (ymax - ymin) * 0.03
            yb, yt = lo[j0:j + 1].min() - pd_, hi[j0:j + 1].max() + pd_
            ax.add_patch(plt.Rectangle((j0 - 0.6, yb), j - j0 + 1.2, yt - yb, fill=False, ec=GOLD, lw=2.6, alpha=a))
            arr_ = m.get("arriba", False)
            if m.get("texto"): ax.text((j0 + j) / 2, yt + (ymax - ymin) * 0.07 if arr_ else yb - (ymax - ymin) * 0.07, ar(m["texto"]), color=GOLD, fontsize=17,
                                       weight="bold", ha="center", va="center", alpha=a, bbox=dict(boxstyle="round,pad=0.2", fc=BG, ec="none", alpha=0.85 * a))
            continue
        if m.get("tipo") == "cruce" and MED:  # cruce de medias: círculo sobre la primera media
            a = ease((t - 0.5 - k * 0.07) / 0.3); yv = MED[0]["y"][j]; off = (ymax - ymin) * 0.09 * (1 if m.get("arriba", True) else -1)
            ax.plot([j], [yv], marker="o", ms=17, mfc="none", mec=FG, mew=2.6, alpha=a)
            if m.get("texto"): ax.text(j, yv + off, ar(m["texto"]), color=FG, fontsize=16, weight="bold", ha="center", va="center", alpha=a,
                                       bbox=dict(boxstyle="round,pad=0.2", fc=BG, ec="none", alpha=0.8 * a))
            continue
        a = ease((t - 0.45 - k * 0.07) / 0.3); arriba = m.get("tipo") == "techo"
        yv = hi[j] if arriba else lo[j]; off = (ymax - ymin) * (0.07 if arriba else -0.07)
        ax.plot([j], [yv + off * 0.35], marker="v" if arriba else "^", color=GOLD, ms=15, alpha=a)
        if m.get("texto"): ax.text(j, yv + off * 1.3, ar(m["texto"]), color=GOLD, fontsize=16, weight="bold", ha="center", va="center", alpha=a)
    if e.get("ultimo", True) and rev == n:
        ax.axhline(c[-1], color=FG, lw=0.8, alpha=0.5 * za)
        ax.text(n + 0.5, c[-1], f" {num(c[-1])} ", color=BG, fontsize=15, weight="bold", va="center",
                bbox=dict(boxstyle="square,pad=0.25", fc=FG, ec="none", alpha=za), alpha=za)
    ax.yaxis.tick_left(); ax.tick_params(labelsize=15)
    ydec = 0 if (ymax - ymin) > 8 else 1
    ax.set_yticks(ax.get_yticks()[1:-1]); ax.set_yticklabels([num(y, ydec) for y in ax.get_yticks()])
    ax.grid(axis="y", color=DIM, lw=0.6, alpha=0.6)
    tk, prev = [], None
    for j, v in enumerate(V):
        d = fecha_v(v["t"])
        if d.month != prev: tk.append((j, ar(MESES[d.month - 1]) + (f"\n{d.year}" if d.month == 1 or not tk else ""))); prev = d.month
    step = 1 if len(tk) <= 9 else 2
    ax.set_xticks([p[0] for p in tk[::step]], [p[1] for p in tk[::step]] if not vol else [])
    if vol:
        av = f.add_axes([0.06, 0.235, 0.80, 0.195] if vg else [0.06, 0.235, 0.80, 0.08]); clean(av)
        vv = np.array([v["v"] or 0 for v in V]) / 1e6
        tope = e.get("vol_tope") or vv.max() * 1.1  # millones de acciones; las barras más altas se cortan y llevan su cifra
        av.bar(xs[:rev], np.minimum(vv, tope * 0.97)[:rev], color=[TEAL if u else NEG for u in up[:rev]], width=wd, alpha=0.75 if vg else 0.55)
        av.set_xlim(ax.get_xlim()); av.set_ylim(0, tope)
        if vg:
            av.yaxis.tick_left(); av.tick_params(labelsize=14); av.set_yticks(av.get_yticks()[1:-1])
            av.set_yticklabels([f"{y:g}M" for y in av.get_yticks()]); av.grid(axis="y", color=DIM, lw=0.5, alpha=0.5)
            for j in np.where(vv[:rev] > tope * 0.97)[0]:
                av.text(j, tope * 0.98, f"{vv[j]:.1f}M", color=FG, fontsize=13, weight="bold", ha="center", va="top", bbox=dict(boxstyle="round,pad=0.15", fc=BG, ec="none", alpha=0.8))
        else: av.set_yticks([])
        vm = e.get("vol_media")  # media móvil del volumen (n sesiones), calculada de todas las velas
        if vm:
            i0 = next(k for k, v in enumerate(VELAS) if v["t"] == V[0]["t"])
            ym = sma([v["v"] or 0 for v in VELAS], vm)[i0:i0 + n] / 1e6; b_ = ease((t - 0.3) / 0.4)
            av.plot(xs[:rev], ym[:rev], color=GOLD, lw=2.6, alpha=b_)
            if not np.isnan(ym[rev - 1]):
                av.text(n + n * 0.245, ym[rev - 1], ar(f"متوسط الحجم {vm} جلسة") + f"\n{ym[rev - 1] * 1000:,.0f} " + ar("ألف سهم"), color=GOLD, fontsize=15, weight="bold",
                        ha="right", va="center", alpha=b_, linespacing=1.1, bbox=dict(boxstyle="round,pad=0.2", fc=BG, ec="none", alpha=0.85 * b_))
        for k, m in enumerate(e.get("vol_marcas", [])):  # [{fecha, texto}]: cifra sobre una barra de volumen
            j = {fecha_v(v["t"]).isoformat(): q for q, v in enumerate(V)}.get(m["fecha"])
            if j is None or j >= rev: continue
            b_ = ease((t - 0.5 - k * 0.08) / 0.3)
            av.text(j, min(vv[j], tope * 0.97) + tope * 0.04, ar(m["texto"]), color=GOLD, fontsize=15, weight="bold", ha="center", va="bottom", alpha=b_,
                    bbox=dict(boxstyle="round,pad=0.15", fc=BG, ec="none", alpha=0.8 * b_))
        av.set_xticks([p[0] for p in tk[::step]], [p[1] for p in tk[::step]]); av.tick_params(axis="x", labelsize=15)
        T(f, 0.86, 0.425 if vg else 0.318, "حجم التداول (عدد الأسهم)" if vg else "حجم التداول", MUTED, 17 if vg else 15, "bold" if vg else "normal")
    if RS:
        ax.set_xticks([p[0] for p in tk[::step]], [])
        rp = f.add_axes([0.06, 0.235, 0.80, 0.195]); clean(rp); R = rsi_rango(VELAS, V, RS); ra = ease((t - 0.2) / 0.4)
        rp.set_xlim(ax.get_xlim()); rp.set_ylim(0, 100)
        rp.axhspan(70, 100, color=NEG, alpha=0.10, lw=0); rp.axhspan(0, 30, color=TEAL, alpha=0.10, lw=0)
        for y_, c_ in ((70, NEG), (30, TEAL)): rp.axhline(y_, color=c_, lw=1.3, ls="--", alpha=0.9)
        rp.axhline(50, color=DIM, lw=0.9)
        rp.plot(xs[:rev], R[:rev], color="#C792EA", lw=2.6, alpha=ra)
        rp.yaxis.tick_left(); rp.set_yticks([30, 50, 70]); rp.tick_params(labelsize=14)
        rp.text(n + n * 0.245, 85, ar("تشبع شرائي") + "\n70+", color=NEG, fontsize=14, weight="bold", ha="right", va="center", linespacing=1.1)
        rp.text(n + n * 0.245, 15, ar("تشبع بيعي") + "\n30-", color=TEAL, fontsize=14, weight="bold", ha="right", va="center", linespacing=1.1)
        if not np.isnan(R[rev - 1]):
            rp.text(n + n * 0.245, 50, f"RSI {RS}\n{R[rev - 1]:.1f}", color="#C792EA", fontsize=15, weight="bold", ha="right", va="center", alpha=ra, linespacing=1.1,
                    bbox=dict(boxstyle="round,pad=0.2", fc=BG, ec="none", alpha=0.85 * ra))
        ix_ = {fecha_v(v["t"]).isoformat(): q for q, v in enumerate(V)}
        for k, m in enumerate(e.get("rsi_marcas", [])):  # [{fecha, texto, arriba?}]: círculo sobre el RSI con su valor
            j = ix_.get(m["fecha"])
            if j is None or j >= rev or np.isnan(R[j]): continue
            b_ = ease((t - 0.5 - k * 0.08) / 0.3); up_ = m.get("arriba", R[j] >= 50)
            rp.plot([j], [R[j]], marker="o", ms=13, mfc="none", mec=FG, mew=2.4, alpha=b_)
            rp.text(j, R[j] + (13 if up_ else -13), m.get("texto", f"{R[j]:.1f}"), color=FG, fontsize=14, weight="bold", ha="center", va="center", alpha=b_,
                    bbox=dict(boxstyle="round,pad=0.15", fc=BG, ec="none", alpha=0.8 * b_))
        if e.get("divergencia"):  # [[fecha1, fecha2]]: línea entre dos máximos del precio y la misma entre los dos valores del RSI
            for d1, d2 in e["divergencia"]:
                j1, j2 = ix_.get(d1), ix_.get(d2)
                if j1 is None or j2 is None or j2 >= rev: continue
                b_ = ease((t - 0.55) / 0.3)
                ax.plot([j1, j2], [hi[j1], hi[j2]], color=GOLD, lw=3, alpha=b_); rp.plot([j1, j2], [R[j1], R[j2]], color=GOLD, lw=3, alpha=b_)
        rp.set_xticks([p[0] for p in tk[::step]], [p[1] for p in tk[::step]]); rp.tick_params(axis="x", labelsize=15)
        T(f, 0.06, 0.425, f"مؤشر القوة النسبية RSI ({RS} جلسة)", MUTED, 17, "bold", ha="left")
    if MC:
        ax.set_xticks([p[0] for p in tk[::step]], [])
        mp = f.add_axes([0.06, 0.235, 0.80, 0.195]); clean(mp); ML, MS, MH = macd_rango(VELAS, V); ma_ = ease((t - 0.2) / 0.4)
        lim = np.nanmax(np.abs(np.concatenate([ML, MS]))) * 1.25
        mp.set_xlim(ax.get_xlim()); mp.set_ylim(-lim, lim); mp.axhline(0, color=DIM, lw=1.0)
        mp.bar(xs[:rev], np.nan_to_num(MH[:rev]), width=wd, color=[TEAL if h_ >= 0 else NEG for h_ in np.nan_to_num(MH[:rev])], alpha=0.55 * ma_)
        mp.plot(xs[:rev], ML[:rev], color=COL_MACD, lw=2.6, alpha=ma_); mp.plot(xs[:rev], MS[:rev], color=COL_SENAL, lw=2.2, alpha=ma_)
        mp.yaxis.tick_left(); mp.tick_params(labelsize=14); mp.set_yticks([-round(lim * 0.6, 1), 0, round(lim * 0.6, 1)])
        mp.set_yticklabels([num(y_, 1) for y_ in mp.get_yticks()])
        if not np.isnan(ML[rev - 1]):
            l1, l2 = ML[rev - 1], MS[rev - 1]; y1, y2 = (lim * 0.45, -lim * 0.45) if l1 >= l2 else (-lim * 0.45, lim * 0.45)
            mp.text(n + n * 0.245, y1, f"MACD\n{l1:.2f}", color=COL_MACD, fontsize=15, weight="bold", ha="right", va="center", alpha=ma_, linespacing=1.1,
                    bbox=dict(boxstyle="round,pad=0.2", fc=BG, ec="none", alpha=0.85 * ma_))
            mp.text(n + n * 0.245, y2, ar("خط الإشارة") + f"\n{l2:.2f}", color=COL_SENAL, fontsize=15, weight="bold", ha="right", va="center", alpha=ma_,
                    linespacing=1.1, bbox=dict(boxstyle="round,pad=0.2", fc=BG, ec="none", alpha=0.85 * ma_))
        ix_ = {fecha_v(v["t"]).isoformat(): q for q, v in enumerate(V)}
        for k, m in enumerate(e.get("macd_marcas", [])):  # [{fecha, texto, arriba?}]: círculo sobre la línea MACD (cruces con la señal)
            j = ix_.get(m["fecha"])
            if j is None or j >= rev or np.isnan(ML[j]): continue
            b_ = ease((t - 0.5 - k * 0.08) / 0.3); up_ = m.get("arriba", ML[j] < 0)
            mp.plot([j], [ML[j]], marker="o", ms=13, mfc="none", mec=FG, mew=2.4, alpha=b_)
            mp.text(j, ML[j] + lim * (0.42 if up_ else -0.42), ar(m["texto"]), color=FG, fontsize=14, weight="bold", ha="center", va="center", alpha=b_,
                    bbox=dict(boxstyle="round,pad=0.15", fc=BG, ec="none", alpha=0.8 * b_))
        mp.set_xticks([p[0] for p in tk[::step]], [p[1] for p in tk[::step]]); mp.tick_params(axis="x", labelsize=15)
        T(f, 0.06, 0.425, "مؤشر الماكد MACD · الأعمدة = الفرق بين الخطين", MUTED, 17, "bold", ha="left")
    T(f, XR, 0.785, f"{VJ['nombre']} ({VJ['ticker']}) · شموع يومية · بالريال السعودي", MUTED, 19, "bold")
    if e.get("nota"):
        b = ease((t - 0.5) / 0.4); T(f, 0.06, 0.785, e["nota"], GOLD, 21, "bold", ha="left", alpha=b)
    fuente(f, FUENTE)
    return to_arr(f)


def s_fin(i, e, t):
    f = fig(W, H); a = ease(t / 0.5)
    T(f, XR, 0.86, f"الحلقة {VJ['folge']}: {VJ['tema']}", FG, 44, "bold", alpha=a)
    T(f, XR, 0.795, "الخلاصة", GOLD, 32, "bold", alpha=a)
    for k, c in enumerate(e["claves"][:4]):
        T(f, XR, 0.725 - k * 0.062, "• " + c, FG, 26, alpha=ease((t - 0.1 - k * 0.1) / 0.4))
    b = ease((t - 0.3) / 0.5)
    if e.get("siguiente"): T(f, XR, 0.45, "الحلقة القادمة: " + e["siguiente"], GOLD, 28, "bold", alpha=b)
    if CTA: T(f, XR, 0.395, f"💬 {campana.TITULO}: {campana.LINEA1} 🔔 {campana.LINEA2}".replace("💬 ", "").replace("🔔 ", "· "), BLUE, 23, "bold", alpha=b)
    else: T(f, XR, 0.395, "اشترك في القناة ليصلك كل جديد · كل سبت حلقة جديدة", BLUE, 25, "bold", alpha=b)
    aviso = ("تنبيه مهم: هذا المحتوى تعليمي وإعلامي فقط، ولا يُعد توصية استثمارية ولا دعوة لشراء أو بيع أي ورقة مالية. "
             f"سهم {VJ['nombre']} مجرد مثال. التحليل الفني يصف حركة السعر في الماضي ولا يتنبأ بالمستقبل، والمناطق المرسومة ليست أسعارًا مستهدفة. "
             f"بيانات الأسعار من {FUENTE_DATOS}، والمناطق من حساب القناة. لا نملك مراكز في السهم المذكور. الاستثمار في الأسهم ينطوي على مخاطر قد تصل إلى خسارة رأس المال. "
             "النص والصوت (صوت اصطناعي) والرسوم من إعداد أدوات الذكاء الاصطناعي.")
    T(f, XR, 0.32, aviso, MUTED, 16, ancho=150, linespacing=1.6, alpha=a, va="top")
    return with_logo(to_arr(f), LGB, x=80, y=70)


TIPOS = {"portada": s_portada, "puntos": s_puntos, "esquema": s_esquema, "grafico": s_grafico, "fin": s_fin}
BIG = {"portada", "fin"}
SUB = {}


def overlay(marcas, leads):
    pie = tira_texto(f"{MARCA} · سلسلة «{SERIE}» · محتوى تعليمي وليس توصية استثمارية", GOLD, 18, 46); band = np.array(BANDA, np.float32)

    def sub(s):
        if s not in SUB: SUB[s] = [tira_texto(l, FG, 30, 56, "bold") for l in (partir(sub_pantalla(s), 72) or [s])]
        return SUB[s]

    def ov(fr, j, ts, tg):
        fr = fr.copy(); bh = 46
        fr[H - bh:] = (fr[H - bh:].astype(np.float32) * 0.1 + band * 0.9).astype(np.uint8); fr[H - bh - 2:H - bh] = (0xE3, 0xC4, 0x5E)
        pegar(fr, pie, (W - pie.shape[1]) // 2, H - bh)
        for a, b, s in marcas[j]:
            if a + leads[j] <= ts < b + leads[j] + 0.25:
                ls = sub(s); lh = 56; h = lh * len(ls); y0 = H - bh - 16 - h; wmax = max(l.shape[1] for l in ls); x0 = max((W - wmax) // 2 - 24, 0)
                fr[y0 - 8:y0 + h + 6, x0:x0 + wmax + 48] = (fr[y0 - 8:y0 + h + 6, x0:x0 + wmax + 48].astype(np.float32) * 0.28 + np.array([6, 25, 26], np.float32) * 0.72).astype(np.uint8)
                for k, l in enumerate(ls): pegar(fr, l, (W - l.shape[1]) // 2, y0 + k * lh)
                break
        return fr
    return ov


def frame(i, t):
    e = ESC[i]; a = TIPOS[e["tipo"]](i, e, t)
    return a if e["tipo"] in BIG else with_logo(a, LG, x=40, y=30)


def control():
    err = []
    for k in ("base", "folge", "simbolo", "ticker", "nombre", "tema", "escenas", "info", "miniatura", "short"):
        if not VJ.get(k): err.append(f"falta {k} en video.json")
    for k, e in enumerate(ESC):
        if e.get("tipo") not in TIPOS: err.append(f"escena {k}: tipo desconocido {e.get('tipo')}")
        if not e.get("voz"): err.append(f"escena {k} ({e.get('id')}): sin locución")
        if e.get("tipo") == "grafico":
            V = _rango(e)
            if len(V) < 20: err.append(f"escena {k}: menos de 20 velas en el rango")
            fechas = {fecha_v(v["t"]).isoformat() for v in V}
            for m in e.get("marcas", []):
                if m["fecha"] not in fechas: err.append(f"escena {k}: marca {m['fecha']} sin vela")
    if VJ.get("ultima_vela") and VJ["ultima_vela"] != ULT.isoformat(): err.append(f"velas.json acaba el {ULT}, video.json espera {VJ['ultima_vela']}")
    for p in ("توصية بالشراء", "اشترِ", "بِع ", "سعر مستهدف", "رخيص", "سيرتفع", "سينخفض", "سيصل"):
        for e in ESC:
            if p in e.get("voz", "") and "ليس" not in e["voz"]: err.append(f"escena {e.get('id')}: revisa «{p}» (las zonas van como condiciones)")
    if err: sys.exit("CONTROL DE CALIDAD:\n- " + "\n- ".join(err))


if __name__ == "__main__":
    control()
    if PREVIEW:
        ov = overlay([[(0, 99, frases(e["voz"])[0])] for e in ESC], [0] * len(ESC))
        for j, e in enumerate(ESC): Image.fromarray(ov(frame(j, 1.0), j, 1.0, 3.0)).save(os.path.join(AUD, f"prev_{j:02d}_{e.get('id', e['tipo'])}.png"))
        print("palabras", sum(len(e["voz"].split()) for e in ESC)); sys.exit()
    VV = [voz_frases(e["voz"], AUD) for e in ESC]; sr = VV[0][1]; motor = VV[0][3]
    if len({v[1] for v in VV}) > 1 or len({v[3] for v in VV}) > 1: sys.exit("voces mezcladas: " + str([v[3] for v in VV]))
    durs = [0.15 + len(a) / sr + 0.7 for a, _, _, _ in VV]; durs[-1] += 1.5
    print("voz", motor, "duración prevista", round(sum(durs), 1))
    if not MIN_S <= sum(durs) <= MAX_S: sys.exit(f"Duración {sum(durs):.0f} s fuera de {MIN_S}-{MAX_S} s")
    leads = [0.15] * len(ESC)
    times, t0 = render([lambda t, j=j: frame(j, t) for j in range(len(ESC))], durs, ([v[0] for v in VV], leads), sr, W, H, 30, OUT,
                       os.path.join(AUD, "lec-silent.mp4"), os.path.join(AUD, "lec.wav"), overlay=overlay([v[2] for v in VV], leads))
    json.dump([(e.get("id", str(j)), tt) for j, (e, tt) in enumerate(zip(ESC, times))] + [("_total", round(t0, 2)), ("_voz", motor)], open(f"{DIR}/times.json", "w"))
    with open(f"{DIR}/script-{BASE}-saudi.md", "w") as g:
        g.write(f"# {SERIE} · الحلقة {VJ['folge']}: {VJ['tema']} ({VJ['nombre']}, {VJ['ticker']})\n\nVoz: {motor} · Duración {t0:.0f} s\n\n| Tiempo | Escena | Texto |\n|---|---|---|\n")
        for e, tt in zip(ESC, times): g.write(f"| {int(tt) // 60}:{int(tt) % 60:02d} | {e.get('id', e['tipo'])} | {e['voz']} |\n")
    print("listo", round(t0, 1), "s", OUT)
