# Short vertical (1080x1920, 45-60 s) «توزيعات الأسبوع» (dividendos de la semana) de @AIStocksUAE. Pedido de Daniel del 13-dic-2026.
# Lo que pagan de lunes a viernes las acciones de ADX y DFM (primero las del FADGI y el DFMGI), una empresa por escena con el monto por
# acción, el tipo, el último día para comprar con derecho y la fecha de pago; luego los anuncios nuevos y lo que se pagó la semana anterior.
# Cada escena lleva la foto libre de la empresa (eau/fotos/, regla de Daniel del 13-dic-2026) con su crédito; sin foto, sale sin foto.
# Voz Piper del canal (ar_JO-kareem, eau/diario/comun.py).
# Uso: AUD=<scratch> python3 make_short.py <carpeta de la semana>/short.json [preview]
# Escenas: gancho, pago (una por empresa), lista (anunciados / pagados), fin. Texto entre y=0.2 y 0.88, a la derecha en x=0.86.
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "diario")); sys.path.insert(0, os.path.join(HERE, "..", "fotos"))
from comun import *
import comun, fotos
W, H, FPS = 1080, 1920, 30
AUD = os.environ.get("AUD", "aud"); MINDUR, MAXDUR = 45.0, 60.0
LG = load_logo(150); LGB = load_logo(240)
XR = 0.86
AVISO = "محتوى إعلامي، وليس توصية استثمارية."
PX = lambda fy: int(round((1 - fy) * H))  # coordenada de figura (desde abajo) -> píxel (desde arriba)


def T(f, x, y, s, c=FG, fs=30, w="normal", ha="right", **k):
    return f.text(x, y, ar(s), color=col(c), fontsize=fs, weight=w, ha=ha, **k)


def L(f, x, y, s, c=FG, fs=30, w="bold", ha="right", **k):  # latín/cifras, sin reshaper
    return f.text(x, y, s, color=col(c), fontsize=fs, weight=w, ha=ha, **k)


def caja(f, x0, y0, w, h, c, a=1.0):
    f.patches.append(plt.Rectangle((x0, y0), w, h, transform=f.transFigure, color=col(c), alpha=a, figure=f))


def top(f, e):
    T(f, XR, 0.865, S["cabecera"], GOLD, 30, "bold")
    tot = sum(1 for x in S["escenas"] if "n" in x)
    for i in range(tot):
        caja(f, XR - (i + 1) * 0.075 + 0.015, 0.85, 0.06, 0.006, GOLD if i < e["n"] else DIM)


def con_foto(arr, t, fy0, fy1, a, credito_y):
    """Foto de la empresa entre las alturas de figura fy1 (arriba) y fy0 (abajo), a todo el ancho útil; crédito debajo."""
    x0, x1 = int(0.08 * W), int(0.92 * W); y0, y1 = PX(fy1), PX(fy0)
    return fotos.pegar(arr, t, x0, y0, x1 - x0, y1 - y0, radio=28, alpha=a, degradado=True)


def credito(f, t, y, a):
    c = fotos.credito_ar(t)
    if c: f.text(XR, y, ar(c), color=MUTED, fontsize=17, ha="right", alpha=a)


def s_gancho(e, t):
    f = fig(W, H); a = ease(t / 0.4); hay = fotos.tiene(e.get("foto"))
    T(f, XR, 0.865, e["kicker"], GOLD, 40, "bold", alpha=a)
    if hay: credito(f, e["foto"], 0.583, a)
    y = 0.47 if hay else 0.64
    caja(f, 0, y, 1.0, 0.085, GOLD, a)
    T(f, XR, y + 0.042, e["semana"], BG, 58, "bold", va="center", alpha=a)
    b = ease((t - 0.15) / 0.4)
    T(f, XR, y - 0.075, e["estrella"], FG, 80 if len(e["estrella"]) < 16 else 62, "bold", alpha=b)
    L(f, XR, y - 0.115, e["ticker"], BLUE, 40, alpha=b)
    T(f, XR, y - 0.175, e["cifra"], GOLD, 52, "bold", alpha=ease((t - 0.2) / 0.4))  # conclusión con la cifra (Daniel, 6-dic-2026)
    if e.get("mas"): T(f, XR, y - 0.215, e["mas"], TEAL, 46, "bold", alpha=ease((t - 0.3) / 0.4), va="top", linespacing=1.3)
    if e.get("nota"): T(f, XR, y - 0.30, e["nota"], MUTED, 30, alpha=ease((t - 0.45) / 0.4), va="top", linespacing=1.4)
    arr = to_arr(f)
    if hay: con_foto(arr, e["foto"], 0.598, 0.835, a, 0.583)
    return with_logo(arr, LG, x=90, y=120)


def s_pago(e, t):
    f = fig(W, H); top(f, e); a = ease(t / 0.35); hay = fotos.tiene(e.get("foto"))
    if hay: credito(f, e["foto"], 0.592, a)
    yb = 0.555 if hay else 0.70  # caja del día (sin foto, el bloque baja para centrarse)
    caja(f, 0.08, yb - 0.03, 0.84, 0.058, "gold" if e.get("destacado") else "blue", 0.22 * a)
    T(f, XR - 0.02, yb, e["dia"], FG, 38, "bold", va="center", alpha=a)
    b = ease((t - 0.12) / 0.4)
    T(f, XR, yb - 0.085, e["nombre"], FG, 70 if len(e["nombre"]) < 16 else 54, "bold", alpha=b)
    L(f, XR, yb - 0.122, e["ticker"], BLUE, 36, alpha=b)
    if e.get("indice"): T(f, 0.12, yb - 0.118, e["indice"], GOLD, 28, "bold", ha="left", alpha=b)
    # monto y tipo
    c = ease((t - 0.25) / 0.4); y = yb - 0.21
    caja(f, 0.08, y - 0.045, 0.84, 0.095, DIM, 0.55 * c)
    T(f, XR - 0.02, y + 0.018, e["clase"], MUTED, 30, alpha=c, va="center")
    if e.get("sub"): T(f, XR - 0.02, y - 0.022, e["sub"], FG, 24, alpha=c, va="center")
    L(f, 0.12, y, e["monto"], TEAL, 60, ha="left", va="center", alpha=c)
    # fechas
    for i, (lab, v) in enumerate(e["fechas"]):
        d = ease((t - 0.4 - i * 0.12) / 0.4); yy = y - 0.085 - i * 0.05
        T(f, XR - 0.02, yy, lab, MUTED, 28, alpha=d, va="center")
        T(f, 0.12, yy, v, GOLD if i == len(e["fechas"]) - 1 else FG, 32, "bold", ha="left", alpha=d, va="center")
    if e.get("nota"): T(f, XR, y - 0.085 - len(e["fechas"]) * 0.05 - 0.005, e["nota"], MUTED, 24, alpha=ease((t - 0.55) / 0.4), va="top", linespacing=1.35)
    arr = to_arr(f)
    if hay: con_foto(arr, e["foto"], 0.605, 0.835, a, 0.592)
    return with_logo(arr, LG, x=90, y=120)


def s_lista(e, t):
    f = fig(W, H); top(f, e); a = ease(t / 0.4)
    T(f, XR, 0.74, e["titular"], GOLD, 54, "bold", alpha=a)
    if e.get("sub"): T(f, XR, 0.705, e["sub"], MUTED, 28, alpha=a)
    filas = e["filas"]; paso = 0.105; fotos_px = []
    for i, r in enumerate(filas):
        b = ease((t - 0.15 - i * 0.12) / 0.4); y = 0.625 - i * paso
        caja(f, 0.08, y - 0.042, 0.84, 0.088, DIM, 0.45 * b)
        hay = fotos.tiene(r.get("foto")); xr = XR - (0.115 if hay else 0.02)
        T(f, xr, y + 0.016, r["nombre"], FG, 34, "bold", alpha=b, va="center")
        T(f, xr, y - 0.02, r["detalle"], MUTED, 24, alpha=b, va="center")
        L(f, 0.12, y + 0.012, r["monto"], TEAL, 36, ha="left", va="center", alpha=b)
        T(f, 0.12, y - 0.022, r["fecha"], GOLD, 24, ha="left", va="center", alpha=b)
        if hay: fotos_px.append((r["foto"], y, b))
    tks = [r["foto"] for r in filas if fotos.tiene(r.get("foto"))]
    if tks:
        cr = "\n".join(fotos.credito_ar(k) for k in dict.fromkeys(tks))  # una línea de crédito por foto
        T(f, XR, 0.625 - len(filas) * paso + 0.025, cr, MUTED, 17, alpha=a, va="top", linespacing=1.5)
    arr = to_arr(f)
    for k, y, b in fotos_px:  # miniatura cuadrada a la derecha de la fila
        s = int(0.078 * H * 0.95); x = int((XR - 0.005) * W) - s + 30; yy = PX(y) - s // 2
        fotos.pegar(arr, k, x, yy, s, s, radio=s // 2, alpha=b)
    return with_logo(arr, LG, x=90, y=120)


def s_fin(e, t):
    f = fig(W, H); a = ease(t / 0.5)
    T(f, XR, 0.74, e["titular"], GOLD, 48, "bold", alpha=a, va="top", linespacing=1.1)
    T(f, XR, 0.59, "◀ " + e["cta"], FG, 40, "bold", alpha=ease((t - 0.15) / 0.5))
    L(f, XR, 0.545, "youtube.com/@AIStocksUAE", BLUE, 40, alpha=ease((t - 0.15) / 0.5))
    T(f, XR, 0.45, S["fuente"] + "\n" + AVISO + "\nلا نملك مراكز في الأسهم المذكورة.", MUTED, 24, linespacing=1.5, alpha=a, va="top")
    return with_logo(to_arr(f), LGB, x=(W - 240) // 2, y=150)


RX = {"gancho": s_gancho, "pago": s_pago, "lista": s_lista, "fin": s_fin}
def frame(e, t): return RX[e["tipo"]](e, t)


def valida(S):
    """Reglas del formato (README): cifra en el gancho, suscripción con motivo, dos fuentes por dato, una empresa por escena."""
    E = S["escenas"]; err = []
    if E[0]["tipo"] != "gancho" or not E[0].get("cifra"): err.append("el gancho debe ir primero y llevar 'cifra' (conclusión con la cifra clave)")
    if E[-1]["tipo"] != "fin" or "اشترك" not in E[-1]["voz"] or "اشترك" not in E[-1]["cta"]: err.append("el cierre debe pedir la suscripción con un motivo (اشترك ليصلك ...)")
    pagos = [e for e in E if e["tipo"] == "pago"]
    if not pagos: err.append("sin pagos de lunes a viernes no se publica (regla de Daniel)")
    for e in pagos + [r for x in E if x["tipo"] == "lista" for r in x["filas"]]:
        if len(set(e.get("fuentes", []))) < 2: err.append(f"{e.get('nombre')}: hacen falta dos fuentes distintas en 'fuentes' (si no, se deja fuera)")
    for x in E:
        if x["tipo"] == "lista" and not 1 <= len(x["filas"]) <= 4: err.append("cada lista lleva de 1 a 4 filas (si está vacía, quita la escena)")
    if err: sys.exit("short.json no cumple el formato:\n- " + "\n- ".join(err))


if __name__ == "__main__":
    S = json.load(open(sys.argv[1])); E = S["escenas"]; valida(S)
    S["out"] = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), S["out"]); os.makedirs(AUD, exist_ok=True)
    sin = sorted({e.get("foto") or e.get("nombre") for e in E if e["tipo"] in ("gancho", "pago") and not fotos.tiene(e.get("foto"))})
    if sin: print("sin foto libre (la escena sale sin foto):", ", ".join(map(str, sin)))
    if len(sys.argv) > 2 and sys.argv[2] == "preview":
        for i, e in enumerate(E): Image.fromarray(frame(e, 1.0)).save(os.path.join(AUD, f"div_prev_{i}.png"))
        sys.exit()
    clips = [comun.voz(e["voz"], os.path.join(AUD, f"div_{i}.wav")) for i, e in enumerate(E)]; sr = clips[0][1]
    LEAD, TAIL = 0.08, 0.25
    durs = [LEAD + len(a) / sr + TAIL for a, _ in clips]; durs[-1] += 0.8
    print("duración prevista", round(sum(durs), 1), [round(d, 1) for d in durs])
    if sum(durs) > MAXDUR: sys.exit(f"Short demasiado largo: {sum(durs):.1f} s (máx {MAXDUR}). Acorta la voz.")
    if sum(durs) < MINDUR:
        extra = MINDUR - sum(durs); durs[-1] += extra; print(f"Short corto: se alarga el cierre {extra:.1f} s hasta {MINDUR:.0f} s")
    times, t0 = render([lambda t, e=e: frame(e, t) for e in E], durs, ([a for a, _ in clips], [LEAD] * len(E)), sr, W, H, FPS, S["out"],
                       os.path.join(AUD, "div-silent.mp4"), os.path.join(AUD, "div-full.wav"), loud=-14, ANIM=20, XF=6)
    print("listo", S["out"], round(t0, 1), "s")
