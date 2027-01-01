# Express Arabic video (horizontal, max 4 min) for @BahrainAIStocks on a market shock: hook, 3 contagion channels, 4 hedging ideas,
# fatal mistake + question. Same voice (Piper ar_JO-kareem), logo and colours as the daily video (bahrain/daily-bahrain/common-bahrain.py).
# Usage: AUD=<scratch> python3 make-express-bahrain.py <folder with express-bahrain.json> [preview]
import os, sys, json, textwrap, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DAILY = os.path.join(HERE, "..", "daily-bahrain")
import importlib.util
sp = importlib.util.spec_from_file_location("common_bahrain", os.path.join(DAILY, "common-bahrain.py")); _C = importlib.util.module_from_spec(sp); sp.loader.exec_module(_C)
globals().update({k: getattr(_C, k) for k in dir(_C) if not k.startswith("__")})
DIR = os.path.abspath(sys.argv[1]); PREVIEW = len(sys.argv) > 2 and sys.argv[2] == "preview"
W, H, FPS = 1920, 1080, 30
AUD = os.environ.get("AUD", "aud"); os.makedirs(AUD, exist_ok=True)
S = json.load(open(f"{DIR}/express-bahrain.json"))
SECS = S["secciones"]; NS = len(SECS)
LG = load_logo(120); LGB = load_logo(260)
AVISO = "محتوى تعليمي وإعلامي فقط ولا يُعد نصيحة أو توصية استثمارية"


def T(f, x, y, s, c=FG, fs=24, w="normal", ha="right", **k):
    return f.text(x, y, ar(s), color=c, fontsize=fs, weight=w, ha=ha, **k)


def rect(f, x, y, w, h, c, a=1.0):
    f.patches.append(plt.Rectangle((x, y), w, h, transform=f.transFigure, color=c, alpha=a, figure=f))


def base(sc, n):
    f = fig(W, H)
    T(f, 0.94, 0.895, sc["kicker"], GOLD, 26, "bold")
    T(f, 0.94, 0.80, sc["titulo"], FG, 46 if len(sc["titulo"]) <= 45 else 38, "bold")
    w = 0.88 / NS
    for i in range(NS):  # progress bar, right to left
        rect(f, 0.94 - (i + 1) * w + 0.008, 0.975, w - 0.008, 0.008, GOLD if i <= n else DIM)
    T(f, 0.11, 0.915, f"{n + 1}/{NS} · {SECS[n]}", MUTED, 19, "bold", ha="left")
    rect(f, 0, 0, 1, 0.085, "#22100F")
    T(f, 0.94, 0.05, "المصادر: " + sc["fuente"], MUTED, 15)
    T(f, 0.94, 0.017, AVISO, GOLD, 15, "bold")
    T(f, 0.06, 0.03, CANAL_CORTO, MUTED, 16, "bold", ha="left")
    return f


def s_hook(sc, t):
    f = fig(W, H); a = ease(t / 0.5)
    T(f, 0.94, 0.90, sc["kicker"], GOLD, 28, "bold", alpha=a)
    rect(f, 0, 0.70, 1, 0.14, BAND, a)
    T(f, 0.94, 0.77, sc["titulo"], FG, 60, "bold", va="center", alpha=a)
    # left: Wall Street bars
    ax = f.add_axes([0.06, 0.16, 0.30, 0.42]); clean(ax); e = ease(t / 0.7)
    L = sc["barras"]; y = np.arange(len(L))[::-1]; v = [x[1] for x in L]; lim = max(abs(x) for x in v) * 1.6
    if max(v) > 0:  # mixed signs (e.g. yearly review): room for the labels on both sides
        lo = min(min(v), 0) * 1.3; hi = max(v) + (max(v) - lo) * 0.25
    else: lo, hi = -lim, lim * 0.25
    ax.barh(y, [x * e for x in v], color=[NEG if x < 0 else TEAL for x in v], height=0.55); ax.set_xlim(lo, hi); ax.axvline(0, color=DIM, lw=1.5)
    ax.set_yticks(y, [ar(n) for n, _ in L]); ax.yaxis.tick_right(); ax.tick_params(colors=FG, labelsize=22); ax.set_xticks([])
    if t > 0.5:
        pad = (hi - lo) * 0.02
        for yy, x in zip(y, v): ax.text(x * e + (pad if x >= 0 else -pad), yy, pct(x, 1), va="center", ha="left" if x >= 0 else "right", color=FG, fontsize=22, weight="bold")
    T(f, 0.46, 0.615, sc["barras_titulo"], MUTED, 20)
    # right: cards
    for i, (lab, val, sub, cc) in enumerate(sc["tarjetas"]):
        b = ease((t - 0.25 - i * 0.15) / 0.4)
        if b <= 0: continue
        y0 = 0.47 - i * 0.215
        rect(f, 0.52, y0, 0.42, 0.18, "#2A1418", b); rect(f, 0.935, y0, 0.005, 0.18, col(cc), b)
        T(f, 0.925, y0 + 0.125, lab, MUTED, 22, "bold", alpha=b)
        f.text(0.925, y0 + 0.035, val, color=col(cc), fontsize=44, weight="bold", ha="right", alpha=b)
        T(f, 0.535, y0 + 0.13, sub, FG, 19, ha="left", alpha=b)
    rect(f, 0, 0, 1, 0.085, "#22100F")
    T(f, 0.94, 0.05, "المصادر: " + sc["fuente"], MUTED, 15)
    T(f, 0.94, 0.017, AVISO, GOLD, 15, "bold")
    return with_logo(to_arr(f), LG, x=60, y=40)


def s_arrows(sc, t, n):
    f = base(sc, n)
    # source box on the right, three arrows to three boxes on the left
    a = ease(t / 0.4)
    rect(f, 0.76, 0.33, 0.18, 0.22, BAND, a)
    T(f, 0.85, 0.47, sc["origen"][0], FG, 30, "bold", ha="center", alpha=a)
    T(f, 0.85, 0.39, sc["origen"][1], FG, 22, ha="center", alpha=a)
    for i, (tag, l1, l2, cc) in enumerate(sc["canales"]):
        b = ease((t - 0.2 - i * 0.2) / 0.35)
        if b <= 0: continue
        yc = 0.62 - i * 0.2
        f.patches.append(plt.matplotlib.patches.FancyArrow(0.755, 0.44 + (1 - i) * 0.05, -(0.755 - 0.60) * b, (yc - 0.44 - (1 - i) * 0.05) * b,
                                                            width=0.006, head_width=0.025, head_length=0.02, length_includes_head=True,
                                                            transform=f.transFigure, color=col(cc), figure=f))
        rect(f, 0.06, yc - 0.075, 0.535, 0.15, "#2A1418", b); rect(f, 0.59, yc - 0.075, 0.005, 0.15, col(cc), b)
        T(f, 0.58, yc + 0.03, f"{i + 1}. {tag}", col(cc), 28, "bold", alpha=b)
        T(f, 0.58, yc - 0.022, l1, FG, 20, alpha=b)
        T(f, 0.58, yc - 0.058, l2, MUTED, 18, alpha=b)
    return with_logo(to_arr(f), LG, x=60, y=40)


def s_medida(sc, t, n):
    f = base(sc, n)
    a = ease(t / 0.4)
    rect(f, 0.80, 0.42, 0.14, 0.24, BAND, a)
    f.text(0.87, 0.50, sc["numero"], color=FG, fontsize=110, weight="bold", ha="center", alpha=a)
    for i, txt in enumerate(sc["puntos"]):
        b = ease((t - 0.15 - i * 0.15) / 0.35)
        if b <= 0: continue
        y = 0.66 - i * 0.12
        rect(f, 0.765, y - 0.008, 0.012, 0.03, TEAL if i < len(sc["puntos"]) - 1 or not sc.get("ultimo_aviso") else NEG, b)
        T(f, 0.75, y, txt, FG, 27 if len(txt) <= 60 else 23, alpha=b)
    if sc.get("dato"):
        b = ease((t - 0.6) / 0.3)
        T(f, 0.75, 0.15, sc["dato"], BLUE, 24, "bold", alpha=b)
    return with_logo(to_arr(f), LG, x=60, y=40)


def s_cierre(sc, t, n):
    f = base(sc, n)
    a = ease(t / 0.4)
    rect(f, 0.06, 0.54, 0.88, 0.14, "#2A1418", a); rect(f, 0.935, 0.54, 0.005, 0.14, NEG, a)
    T(f, 0.92, 0.625, sc["error"][0], NEG, 32, "bold", alpha=a)
    T(f, 0.92, 0.565, sc["error"][1], FG, 22, alpha=a)
    b = ease((t - 0.3) / 0.4)
    rect(f, 0.06, 0.24, 0.88, 0.22, BAND, b)
    T(f, 0.5, 0.40, "سؤال للتعليقات", FG, 24, "bold", ha="center", alpha=b)
    T(f, 0.5, 0.30, sc["pregunta"], FG, 36, "bold", ha="center", alpha=b)
    c = ease((t - 0.55) / 0.4)
    T(f, 0.5, 0.15, sc["aviso_largo"], GOLD, 20, "bold", ha="center", alpha=c)
    return with_logo(to_arr(f), LG, x=60, y=40)


def frame_fn(i, sc):
    k = sc["tipo"]
    if k == "hook": return lambda t: s_hook(sc, t)
    if k == "flechas": return lambda t: s_arrows(sc, t, i)
    if k == "medida": return lambda t: s_medida(sc, t, i)
    return lambda t: s_cierre(sc, t, i)


SC = S["escenas"]
if PREVIEW:
    os.makedirs(f"{DIR}/preview", exist_ok=True)
    from PIL import Image
    for i, sc in enumerate(SC):
        Image.fromarray(frame_fn(i, sc)(1.0)).save(f"{DIR}/preview/s{i:02d}.png")
    print("preview ok", len(SC)); sys.exit()

frames, durs, clips, leads = [], [], [], []
for i, sc in enumerate(SC):
    a, sr = voz(sc["voz"], f"{AUD}/x{i:02d}.wav")
    d = len(a) / sr; lead = 0.45
    frames.append(frame_fn(i, sc)); durs.append(d + lead + 0.5); clips.append(a); leads.append(lead)
    print(i, sc["tipo"], round(d, 1), "s", len(sc["voz"].split()), "palabras")
out = f"{DIR}/{S['salida']}"
times, total = render(frames, durs, (clips, leads), sr, W, H, FPS, out, f"{AUD}/silent.mp4", f"{AUD}/voz.wav", ANIM=36)
json.dump({"inicios": times, "total": round(total, 1)}, open(f"{DIR}/times-bahrain.json", "w"))
print("total", round(total, 1), "s ->", out)
