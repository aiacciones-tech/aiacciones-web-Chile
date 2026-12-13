# Short semanal «توزيعات الأسبوع» (dividendos de la semana) de @QatarAIStocks: 1080x1920, 45-60 s, árabe, voz Piper del canal.
# Pedido por Daniel el 13-dic-2026. Uso: AUD=<scratch> python3 make_dividendos.py <carpeta de la semana>/dividendos.json [preview]
# Escenas: gancho (la empresa más importante y su cifra desde el primer fotograma), pago (una por empresa que paga de domingo a jueves),
# lista («أعلنت هذا الأسبوع» = anuncios nuevos / «وزّعت الأسبوع الماضي» = pagados la semana anterior), fin.
# Cada escena con "foto": "<TICKER>" lleva la foto libre de la empresa (qatar/fotos/); las filas de las listas, una miniatura.
# Reutiliza fuente, colores, logo, voz y render de ../diario/comun.py. Texto entre y=0.25 y 0.86, alineado a la derecha en x=0.86.
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "diario")); sys.path.insert(0, os.path.join(HERE, "..", "fotos"))
from comun import *  # noqa: F401,F403
import fotos  # foto de la empresa (Daniel, 13-dic-2026)
W, H, FPS = 1080, 1920, 30
AUD = os.environ.get("AUD", "aud"); MAXDUR = 60.0; MINDUR = 45.0; MINPAGO = float(os.environ.get("MINPAGO", "6.0"))
LG = load_logo(150); LGB = load_logo(260)
XR = 0.86


def T(f, x, y, s, c=FG, fs=30, w="normal", ha="right", **k):
    return f.text(x, y, ar(s), color=col(c), fontsize=fs, weight=w, ha=ha, **k)


def L(f, x, y, s, c=FG, fs=30, w="normal", ha="right", **k):  # cifras y tickers sin reshaper
    return f.text(x, y, s, color=col(c), fontsize=fs, weight=w, ha=ha, **k)


def R(f, x, y, w, h, c, a=1.0):
    f.patches.append(plt.Rectangle((x, y), w, h, transform=f.transFigure, color=c, alpha=a, figure=f))


def cabecera(f, e):
    T(f, XR, 0.835, S["cabecera"], GOLD, 30, "bold")
    pg = [x for x in S["escenas"] if x["tipo"] == "pago"]
    if e in pg:
        for i in range(len(pg)):
            R(f, XR - (i + 1) * 0.075 + 0.015, 0.82, 0.06, 0.006, GOLD if i <= pg.index(e) else DIM)


def s_gancho(e, t):
    # Cifra clave en los primeros 2 s (regla de Daniel, 12-dic-2026): todo visible desde el primer fotograma, sin animación de entrada.
    f = fig(W, H)
    T(f, XR, 0.80, e["kicker"] + " · " + e["semana"], GOLD, 34, "bold")
    R(f, 0, 0.665, 1.0, 0.11, GOLD)
    T(f, XR, 0.72, e["linea1"], BG, 60, "bold", va="center")
    T(f, XR, 0.585, e["estrella"], FG, 92, "bold")
    L(f, XR, 0.48, e["cifra"], TEAL, 120, "bold")
    T(f, XR, 0.435, e.get("cifra_sub", "للسهم"), MUTED, 36, "bold")
    if e.get("linea2"): T(f, XR, 0.36, e["linea2"], FG, 52, "bold", alpha=ease((t - 0.2) / 0.4))
    if e.get("nota"): T(f, XR, 0.30, e["nota"], MUTED, 30, va="top", linespacing=1.5, alpha=ease((t - 0.35) / 0.4))
    return with_logo(to_arr(f), LG, x=90, y=150)


def s_pago(e, t):
    f = fig(W, H); cabecera(f, e); a = ease(t / 0.35); b = ease((t - 0.12) / 0.4); c = ease((t - 0.28) / 0.4)
    R(f, 0.14, 0.715, XR - 0.14 + 0.02, 0.07, DIM, a)
    T(f, XR, 0.75, e["dia"], GOLD, 44, "bold", va="center", alpha=a)
    T(f, XR, 0.625, e["nombre"], FG, 84 if len(e["nombre"]) <= 14 else 66, "bold", alpha=b)
    L(f, XR, 0.575, e["ticker"], BLUE, 42, "bold", alpha=b)
    T(f, XR, 0.515, e.get("tipo_div", "توزيع نقدي"), MUTED, 36, "bold", alpha=c)
    L(f, XR, 0.425, e["monto"], TEAL, 120, "bold", alpha=c)
    T(f, XR, 0.39, "ريال قطري للسهم", FG, 34, "bold", alpha=c)
    y = 0.335
    for lab, v in e.get("fechas", []):
        T(f, XR, y, f"{lab}: {v}", FG, 34, alpha=c); y -= 0.038
    if e.get("nota"): T(f, XR, y - 0.005, e["nota"], MUTED, 30, alpha=c)
    T(f, XR, 0.215, "المصدر: " + e["src"], MUTED, 24, alpha=c)
    return with_logo(to_arr(f), LG, x=90, y=150)


def s_lista(e, t):
    f = fig(W, H); a = ease(t / 0.35)
    T(f, XR, 0.835, S["cabecera"], GOLD, 30, "bold", alpha=a)
    T(f, XR, 0.75, e["titulo"], FG, 64, "bold", alpha=a)
    if e.get("sub"): T(f, XR, 0.71, e["sub"], BLUE, 34, "bold", alpha=a)
    y = 0.63
    for i, it in enumerate(e["items"]):
        c = ease((t - 0.12 - i * 0.12) / 0.35)
        R(f, 0.07, y - 0.062, 0.86, 0.085, "#2A0E1A", c)
        px = fotos.foto(it["foto"], 163, 163) if it.get("foto") else None
        xr = XR + 0.05
        if px is not None:
            ax = f.add_axes([0.93 - 163 / W, y - 0.062, 163 / W, 0.085]); ax.axis("off"); ax.set_zorder(2); ax.imshow(px, aspect="auto", alpha=c)
            xr = 0.93 - 163 / W - 0.02
        T(f, xr, y - 0.012, it["nombre"], FG, 42, "bold", alpha=c)
        T(f, xr, y - 0.048, it["det"], MUTED, 27, alpha=c)
        L(f, 0.10, y - 0.026, it["monto"], TEAL, 44 if len(it["monto"]) <= 9 else 34, "bold", ha="left", alpha=c)
        y -= 0.10
    T(f, XR, 0.215, "المصدر: " + e["src"], MUTED, 24, alpha=a)
    if any(it.get("foto") and fotos.hay(it["foto"]) for it in e["items"]):
        f.text(0.07, 0.19, "Photos: Wikimedia Commons (authors and licences in the description)", color=MUTED, fontsize=18, alpha=a)
    return with_logo(to_arr(f), LG, x=90, y=150)


def s_fin(e, t):
    f = fig(W, H); a = ease(t / 0.4); b = ease((t - 0.2) / 0.5)
    T(f, XR, 0.70, e.get("titular", "تابع القناة لتوزيعات كل أسبوع"), GOLD, 54, "bold", alpha=a, linespacing=1.3, va="top")
    f.text(XR, 0.565, "youtube.com/@QatarAIStocks", color=col(BLUE), fontsize=42, weight="bold", ha="right", alpha=b)
    T(f, XR, 0.48, "محتوى معلوماتي، وليس توصية استثمارية.", FG, 34, "bold", alpha=a)
    T(f, XR, 0.44, "المبالغ إجمالية للسهم وبالريال القطري.", MUTED, 28, alpha=a)
    T(f, XR, 0.40, S["fuente"], MUTED, 24, linespacing=1.5, alpha=a, va="top")
    return with_logo(to_arr(f), LGB, x=(W - 260) // 2, y=150)


RX = {"gancho": s_gancho, "pago": s_pago, "lista": s_lista, "fin": s_fin}
def frame(e, t): return fotos.aplicar(RX[e["tipo"]](e, t), e, t)


if __name__ == "__main__":
    S = json.load(open(sys.argv[1], encoding="utf-8")); E = S["escenas"]
    S["out"] = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), S["out"]); os.makedirs(AUD, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "preview":
        for i, e in enumerate(E): Image.fromarray(frame(e, 1.0)).save(os.path.join(AUD, f"div_prev_{i}.png"))
        sys.exit()
    clips = [voz(e["voz"], os.path.join(AUD, f"div_{i}.wav")) for i, e in enumerate(E)]; sr = clips[0][1]
    LEAD, TAIL = 0.08, 0.3
    durs = [max(LEAD + len(a) / sr + TAIL + (0.8 if e["tipo"] == "lista" else 0), MINPAGO if e["tipo"] == "pago" else 0) for (a, _), e in zip(clips, E)]
    durs[-1] += 1.2
    print("duración prevista", round(sum(durs), 1), [round(d, 1) for d in durs])
    if sum(durs) > MAXDUR: sys.exit(f"Short demasiado largo: {sum(durs):.1f} s (máx {MAXDUR}). Acorta la voz o quita una fila.")
    if sum(durs) < MINDUR: durs[-1] += MINDUR - sum(durs)  # 45-60 s (pedido de Daniel): alarga el cierre
    times, t0 = render([lambda t, e=e: frame(e, t) for e in E], durs, ([a for a, _ in clips], [LEAD] * len(E)), sr, W, H, FPS, S["out"],
                       os.path.join(AUD, "div-silent.mp4"), os.path.join(AUD, "div-full.wav"), loud=-14, ANIM=24, XF=6)
    print("listo", S["out"], round(t0, 1), "s")
