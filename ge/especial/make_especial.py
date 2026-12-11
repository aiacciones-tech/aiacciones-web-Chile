# Vídeo exprés horizontal (máx. 4 min) de Wall Street auf Deutsch: caída de Wall Street y su efecto en el DAX y el euro, con 3 canales
# de contagio y 4 formas de cubrir la cartera (plantilla de Daniel, 11-dic-2026). Reutiliza la marca, la voz y el render del diario (ge/diario/comun.py).
# Uso: AUD=<scratch> [VOZ_DIR=<wav de Azure>] python3 make_especial.py <carpeta> [preview]
# La carpeta tiene video.json (voz por escena; voz-especial-GE.yml genera los wav en la rama voz-ge-especial). Todas las cifras
# en pantalla están en DATOS (abajo) con su fuente; se cambian aquí si se actualiza el vídeo.
import os, sys, json, textwrap, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "diario"))
from comun import *
from voz_frases import frases
DIR = os.path.abspath(sys.argv[1]); PREVIEW = len(sys.argv) > 2 and sys.argv[2] == "preview"
W, H, FPS = 1920, 1080, 30
AUD = os.environ.get("AUD", "aud")
VJ = json.load(open(f"{DIR}/video.json")); V = VJ["voz"]
OUT = os.path.join(DIR, VJ["out"])
D = VJ["datos"]
LG = load_logo(120); LGB = load_logo(230)
NAVY = "#13294B"
AVISO_CORTO = "Nur Bildung · keine Anlageberatung"
SECS = ["Der Einbruch", "Ansteckung", "Absicherung", "Fazit"]


def T(f, x, y, s, c=FG, fs=24, w="normal", ha="left", **k):
    return f.text(x, y, s, color=c, fontsize=fs, weight=w, ha=ha, **k)


def rect(f, x, y, w, h, c, a=1.0, **k):
    f.patches.append(plt.Rectangle((x, y), w, h, transform=f.transFigure, color=c, alpha=a, figure=f, **k))


def cab(f, n, kicker, titulo):
    T(f, 0.05, 0.905, kicker, GOLD, 24, "bold")
    T(f, 0.05, 0.825, titulo, FG, 44 if len(titulo) < 48 else 36, "bold")
    w = 0.6 / len(SECS)
    for i, s in enumerate(SECS):
        rect(f, 0.05 + i * w, 0.975, w - 0.006, 0.008, GOLD if i < n else DIM)
    T(f, 0.89, 0.93, f"{SECS[n - 1]}", MUTED, 19, "bold", ha="right")
    T(f, 0.89, 0.895, AVISO_CORTO, DIM, 16, "bold", ha="right")


def fuente(f, s):
    T(f, 0.05, 0.155, "\n".join(textwrap.wrap(s, 190)), MUTED, 13, linespacing=1.35)


def kpi(f, x, y, w, h, val, lab, c, a=1.0, fs=50, lfs=17):
    rect(f, x, y, w, h, NAVY, 0.85 * a); rect(f, x, y, 0.005, h, c, a)
    T(f, x + 0.018, y + h * 0.52, val, c, fs, "bold", va="center", alpha=a)
    T(f, x + 0.018, y + h * 0.17, lab, MUTED, lfs, "bold", va="center", alpha=a)


def barras(f, box, filas, e=1.0, fs=20, titulo=None):
    """filas: [(etiqueta, valor %)] en barras horizontales."""
    ax = f.add_axes(box); clean(ax); vals = [v for _, v in filas]; y = np.arange(len(vals))[::-1]
    lim = max(abs(v) for v in vals) * 1.6
    ax.barh(y, [v * e for v in vals], color=[TEAL if v >= 0 else NEG for v in vals], height=0.6)
    ax.axvline(0, color=DIM, lw=1.5); ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(-lim if min(vals) < 0 else -lim * 0.25, lim if max(vals) > 0 else lim * 0.25); ax.set_ylim(-0.7, len(vals) - 0.3)
    for (lab, v), yy in zip(filas, y):
        ax.text(-0.01, yy, lab, transform=ax.get_yaxis_transform(), ha="right", va="center", color=FG, fontsize=fs, weight="bold")
        if e > 0.6:
            ax.text(v * e + (lim * 0.03 if v >= 0 else -lim * 0.03), yy, pct(v), va="center", ha="left" if v >= 0 else "right", color=FG, fontsize=fs - 2, weight="bold")
    if titulo: ax.set_title(titulo, color=MUTED, fontsize=18, weight="bold", loc="left", pad=10)
    return ax


# ---------- 1. Gancho ----------
def s_gancho(t):
    f = fig(W, H); a = ease(t / 0.5)
    T(f, 0.05, 0.90, "EXPRESS · " + D["fecha_txt"], GOLD, 28, "bold", alpha=a)
    T(f, 0.05, 0.775, "Wall Street im Ausverkauf", FG, 76, "bold", alpha=a)
    T(f, 0.05, 0.70, "Was der Einbruch für DAX, Euro und Ihr Depot bedeutet", BLUE, 34, "bold", alpha=a)
    for i, (val, lab, c) in enumerate(D["gancho"]):
        b = ease((t - 0.1 - i * 0.1) / 0.45)
        x = 0.05 + (i % 3) * 0.305; y = 0.45 - (i // 3) * 0.2
        kpi(f, x, y, 0.29, 0.17, val, lab, col(c), b, 56)
    fuente(f, D["fuente_gancho"])
    return with_logo(to_arr(f), LGB, x=W - 230 - 90, y=60)


# ---------- 2. Ansteckung: esquema con 3 flechas ----------
CANALES = ["Zinsen &\nGeldströme", "Wechselkurs\nEUR/USD", "Rohstoffe &\nRisikoappetit"]


def esquema(f, activo, a):
    # origen
    rect(f, 0.05, 0.50, 0.19, 0.24, NEG, 0.18); rect(f, 0.05, 0.50, 0.004, 0.24, NEG)
    T(f, 0.145, 0.685, "Wall Street", FG, 30, "bold", ha="center", va="center")
    T(f, 0.145, 0.625, "S&P 500", MUTED, 24, "bold", ha="center", va="center")
    T(f, 0.145, 0.555, D["spx_txt"], NEG, 40, "bold", ha="center", va="center")
    # destino
    rect(f, 0.76, 0.50, 0.19, 0.24, NEG, 0.18); rect(f, 0.946, 0.50, 0.004, 0.24, NEG)
    T(f, 0.855, 0.665, "DAX", FG, 30, "bold", ha="center", va="center")
    T(f, 0.855, 0.575, D["dax_txt"], NEG, 38, "bold", ha="center", va="center")
    ys = [0.715, 0.62, 0.525]
    for i, (lab, y) in enumerate(zip(CANALES, ys)):
        on = (i + 1 == activo); c = GOLD if on else DIM; al = 1.0 if on else 0.55
        b = ease((t_ := a) - 0)  # noqa
        f.patches.append(plt.matplotlib.patches.FancyArrowPatch((0.25, 0.62), (0.40, y), transform=f.transFigure, figure=f,
                                                                 arrowstyle="-|>", mutation_scale=28, lw=4 if on else 2.5, color=c, alpha=al))
        rect(f, 0.405, y - 0.04, 0.19, 0.08, NAVY if not on else GOLD, 0.95 if on else 0.6)
        T(f, 0.415, y, f"{i + 1}", BG if on else MUTED, 30, "bold", va="center")
        T(f, 0.44, y, lab, BG if on else FG, 19, "bold", va="center", linespacing=1.05)
        f.patches.append(plt.matplotlib.patches.FancyArrowPatch((0.60, y), (0.755, 0.62), transform=f.transFigure, figure=f,
                                                                 arrowstyle="-|>", mutation_scale=28, lw=4 if on else 2.5, color=c, alpha=al))


def s_k(n, t):
    f = fig(W, H); a = ease(t / 0.5)
    cab(f, 2, f"Drei Wege der Ansteckung · Kanal {n} von 3", ["Zinsen und globale Geldströme", "Der Wechselkurs", "Rohstoffe und Risikoappetit"][n - 1])
    esquema(f, n, a); e = ease((t - 0.15) / 0.7)
    K = D[f"k{n}"]
    if K.get("kpis"):
        for i, (val, lab, c) in enumerate(K["kpis"]):
            kw = 0.142 if len(K["kpis"]) > 2 else 0.2
            kpi(f, 0.05 + i * (kw + 0.01), 0.235, kw, 0.2, val, lab, col(c), e, 34 if len(K["kpis"]) > 2 else 40, 14 if len(K["kpis"]) > 2 else 16)
    if K.get("barras"):
        barras(f, [0.70 if K.get("kpis") and len(K["kpis"]) > 2 else 0.64, 0.235, 0.24 if K.get("kpis") and len(K["kpis"]) > 2 else 0.30, 0.2], K["barras"], e, 18, K.get("titulo_barras"))
    fuente(f, K["fuente"])
    return to_arr(f)


# ---------- 3. Cuatro medidas ----------
def s_m(n, t):
    M = D[f"m{n}"]; f = fig(W, H); a = ease(t / 0.5); b = ease((t - 0.2) / 0.5)
    cab(f, 3, f"Absicherung · Weg {n} von 4", M["titulo"])
    for i in range(4):
        rect(f, 0.05 + i * 0.05, 0.765, 0.04, 0.012, GOLD if i + 1 == n else DIM)
    # izquierda: cómo funciona
    rect(f, 0.05, 0.21, 0.43, 0.51, NAVY, 0.85 * a); rect(f, 0.05, 0.21, 0.005, 0.51, TEAL, a)
    T(f, 0.07, 0.675, "So funktioniert es", TEAL, 24, "bold", alpha=a)
    y = 0.615
    for p in M["como"]:
        ls = textwrap.wrap(p, 42); T(f, 0.07, y, "•  " + "\n    ".join(ls), FG, 21, "bold", va="top", alpha=a, linespacing=1.3); y -= 0.05 * len(ls) + 0.025
    # derecha: dato y riesgos
    rect(f, 0.52, 0.55, 0.43, 0.17, NAVY, 0.85 * b); rect(f, 0.52, 0.55, 0.005, 0.17, GOLD, b)
    T(f, 0.54, 0.675, M["dato_lab"], GOLD, 20, "bold", alpha=b)
    T(f, 0.54, 0.615, M["dato"], FG, 40 if len(M["dato"]) < 22 else 30, "bold", va="center", alpha=b)
    T(f, 0.54, 0.565, M["dato_nota"], MUTED, 16, alpha=b)
    rect(f, 0.52, 0.21, 0.43, 0.31, NEG, 0.12 * b); rect(f, 0.52, 0.21, 0.005, 0.31, NEG, b)
    T(f, 0.54, 0.475, "Risiken und Kosten", NEG, 22, "bold", alpha=b)
    y = 0.445
    for p in M["riesgos"]:
        ls = textwrap.wrap(p, 52); T(f, 0.54, y, "–  " + "\n    ".join(ls), FG, 18, va="top", alpha=b, linespacing=1.25); y -= 0.04 * len(ls) + 0.012
    fuente(f, M["fuente"])
    return to_arr(f)


# ---------- 4. Error fatal ----------
def s_error(t):
    E = D["error"]; f = fig(W, H); a = ease(t / 0.5)
    cab(f, 4, "Der größte Fehler", "Alles in der Panik verkaufen")
    rect(f, 0.05, 0.50, 0.9, 0.2, NEG, 0.14 * a); rect(f, 0.05, 0.50, 0.005, 0.2, NEG, a)
    T(f, 0.07, 0.60, "Wer am schwächsten Tag aussteigt,\nverpasst oft die Erholung.", FG, 36, "bold", va="center", alpha=a, linespacing=1.2)
    for i, (val, lab, c) in enumerate(E["kpis"]):
        b = ease((t - 0.2 - i * 0.1) / 0.5)
        kpi(f, 0.05 + i * 0.305, 0.24, 0.29, 0.2, val, lab, col(c), b, 52)
    fuente(f, E["fuente"])
    return to_arr(f)


# ---------- 5. Cierre ----------
def s_fin(t):
    f = fig(W, H); a = ease(t / 0.5); b = ease((t - 0.25) / 0.5)
    T(f, 0.05, 0.86, MARCA, FG, 46, "bold", alpha=a)
    T(f, 0.05, 0.79, "Ihre Meinung in die Kommentare:", MUTED, 28, "bold", alpha=a)
    rect(f, 0.05, 0.47, 0.62, 0.27, GOLD, 0.14 * b); rect(f, 0.05, 0.47, 0.005, 0.27, GOLD, b)
    T(f, 0.07, 0.605, "Wie hoch ist Ihre Liquidität heute –\nund welche Aktie hält sich für Sie\nam stärksten?", GOLD, 38, "bold", va="center", alpha=b, linespacing=1.2)
    T(f, 0.05, 0.40, "Telegram: " + TELEGRAM.replace("https://", "") + "   ·   Tagesbericht jeden Morgen vor Börsenstart", BLUE, 22, "bold", alpha=a)
    aviso = ("Wichtiger Hinweis: Dieses Video dient nur der Information und Bildung. Keine Anlageberatung und keine Kauf- oder Verkaufsempfehlung "
             "für ein Wertpapier oder Finanzprodukt. Quellen: " + D["fuentes_fin"] + "; eigene Berechnungen sind mit «berechnet» gekennzeichnet. "
             "Wir halten keine Positionen in den genannten Werten. Aktien, Short-ETFs, Optionen und Hebelprodukte sind mit Risiken bis zum Totalverlust verbunden; "
             "frühere Wertentwicklungen sind kein verlässlicher Indikator für künftige Ergebnisse. Text, Stimme (synthetische Stimme) und Grafiken mit KI erstellt.")
    T(f, 0.05, 0.19, "\n".join(textwrap.wrap(aviso, 165)), MUTED, 15, linespacing=1.5, alpha=a)
    return with_logo(to_arr(f), LGB, x=W - 230 - 110, y=110)


ESC = [("s_gancho", s_gancho), ("s_k1", lambda t: s_k(1, t)), ("s_k2", lambda t: s_k(2, t)), ("s_k3", lambda t: s_k(3, t))]
ESC += [(f"s_m{i}", (lambda t, i=i: s_m(i, t))) for i in range(1, 5)] + [("s_error", s_error), ("s_fin", s_fin)]
BIG = {"s_gancho", "s_fin"}


def frame(nombre, fn, t):
    arr = fn(t); return arr if nombre in BIG else with_logo(arr, LG, x=W - 120 - 40, y=40)


SUB = {}


def subtitulo(s):
    if s not in SUB: SUB[s] = [tira_texto(l, FG, 27, 50, "bold") for l in (textwrap.wrap(s, 80) or [s])]
    return SUB[s]


def hacer_overlay(marcas, leads):
    def ov(fr, j, ts, tg):
        fr = fr.copy()
        for a, b, s in marcas[j]:
            if a + leads[j] <= ts < b + leads[j] + 0.25:
                ls = subtitulo(s); h = 50 * len(ls); y0 = H - 24 - h; wmax = max(l.shape[1] for l in ls)
                x0 = (W - wmax) // 2 - 24
                fr[y0 - 8:y0 + h + 6, x0:x0 + wmax + 48] = (fr[y0 - 8:y0 + h + 6, x0:x0 + wmax + 48].astype(np.float32) * 0.28 + np.array([11, 26, 46], np.float32) * 0.72).astype(np.uint8)
                for i, l in enumerate(ls): pegar(fr, l, (W - l.shape[1]) // 2, y0 + i * 50)
                break
        return fr
    return ov


if __name__ == "__main__":
    os.makedirs(AUD, exist_ok=True)
    if PREVIEW:
        ov = hacer_overlay([[(0, 99, frases(V[n])[0])] for n, _ in ESC], [0] * len(ESC))
        for j, (n, fn) in enumerate(ESC): Image.fromarray(ov(frame(n, fn, 1.0), j, 1.0, 3.0)).save(os.path.join(AUD, "prev_" + n + ".png"))
        sys.exit()
    VV = [voz_frases(V[n], AUD) for n, _ in ESC]; sr = VV[0][1]; motor = VV[0][3]
    if len({v[1] for v in VV}) > 1 or len({v[3] for v in VV}) > 1: sys.exit("voces mezcladas")
    LEAD, TAIL = 0.15, 0.5
    durs = [LEAD + len(a) / sr + TAIL for a, _, _, _ in VV]; durs[-1] += 2.0
    print("voz", motor, "duración prevista", round(sum(durs), 1), [round(d, 1) for d in durs])
    if sum(durs) > 240: sys.exit(f"Duración {sum(durs):.0f} s: pasa de 4 minutos, acorta la locución")
    leads = [LEAD] * len(ESC)
    times, t0 = render([lambda t, n=n, fn=fn: frame(n, fn, t) for n, fn in ESC], durs, ([v[0] for v in VV], leads), sr, W, H, FPS, OUT,
                       os.path.join(AUD, "silent.mp4"), os.path.join(AUD, "full.wav"), overlay=hacer_overlay([v[2] for v in VV], leads))
    json.dump([(n, tt) for (n, _), tt in zip(ESC, times)] + [("_total", round(t0, 2)), ("_voz", motor)], open(os.path.join(DIR, "times.json"), "w"))
    mmss = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
    L = [f"# Guion · {MARCA} · Express {D['fecha_txt']}", "", f"Voz: {motor}. Duración: {mmss(t0)}.", "", "| Tiempo | Escena | Locución |", "|---|---|---|"]
    L += [f"| {mmss(tt)} | {n} | {V[n]} |" for (n, _), tt in zip(ESC, times)]
    open(os.path.join(DIR, f"guion-{VJ['fecha']}-GE.md"), "w").write("\n".join(L) + "\n")
    print("listo", round(t0, 1), "s", OUT)
