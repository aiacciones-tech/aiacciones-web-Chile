# Short vertical (1080x1920, 45-60 s) «Dividenden der Woche» de Wall Street auf Deutsch (Daniel, 13-dic-2026).
# Cada domingo: qué pagan de lunes a viernes las acciones del canal (las 22 de ge/serie20) y los ETF de los grandes índices (SPY, QQQ, DIA, IWM),
# lo recién anunciado, lo que vence pronto y lo que se pagó la semana anterior. Una empresa por escena, con importe en $ y €, tipo y fechas.
# Foto de la empresa (Daniel, 13-dic-2026, permanente): clave "foto" = ticker de ge/fotos/fotos.json; sin foto libre, la escena sale sin foto.
# Voz: Azure de-DE-ConradNeural si VOZ_DIR tiene los wav de TODAS las frases (dividendos-voz-GE.yml); si no, Piper (nunca se mezclan).
# Uso: AUD=<scratch> [VOZ_DIR=<wav>] [LOGOS_DIR=<clon datos-extra-ge>/logos] python3 make_dividendos.py <semana>/dividendos.json [preview]
# Escenas: gancho, pago (una por valor que paga de lunes a viernes), lista (neu angekündigt / demnächst / letzte Woche), fin.
# Zonas seguras de Shorts: el texto va entre y=0.22 y 0.90, x desde 0.08 y hasta 0.86 (botones a la derecha).
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "diario")); sys.path.insert(0, os.path.join(HERE, "..", "fotos"))
from comun import *
import fotos
from PIL import Image
W, H, FPS = 1080, 1920, 30
AUD = os.environ.get("AUD", "aud"); MAXDUR, MINDUR = 60.0, 45.0
LG = load_logo(150); LGB = load_logo(260)
XL, XR = 0.08, 0.86
CIERRE = "Folge dem Kanal für die Dividenden jeder Woche."


def T(f, x, y, s, c=FG, fs=30, w="normal", ha="left", **k):
    return f.text(x, y, ar(s), color=col(c), fontsize=fs, weight=w, ha=ha, **k)


def caja(f, x, y, w, h, c, alpha=1.0):
    f.patches.append(plt.Rectangle((x, y), w, h, transform=f.transFigure, color=col(c), alpha=alpha, figure=f))


def banda(f, t, a, y0, y1):
    """Foto de la empresa a todo lo ancho entre y0 e y1, fundida con el fondo abajo para que el texto se lea. Sin foto, nada."""
    px = fotos.foto(t, W, int(round((y1 - y0) * H))) if t else None
    if px is None: return False
    ax = f.add_axes([0, y0, 1, y1 - y0]); ax.axis("off"); ax.imshow(px, aspect="auto", alpha=a)
    g = np.zeros((px.shape[0], 1, 4)); g[:, :, :3] = [int(BG[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    n = px.shape[0]; g[:, 0, 3] = np.concatenate([np.linspace(0.35, 0.15, n // 2), np.linspace(0.15, 1.0, n - n // 2)])
    ax.imshow(g, aspect="auto", extent=(0, px.shape[1], px.shape[0], 0))
    return True


def miniatura(f, t, a, x, y, s):
    """Recuadro pequeño con la foto (filas de las listas). Devuelve True si había foto."""
    px = fotos.foto(t, int(s * W), int(s * W)) if t else None
    if px is None: return False
    ax = f.add_axes([x, y, s, s * W / H]); ax.axis("off"); ax.imshow(px, alpha=a); return True


def logo_empresa(arr, t, x, y, h=110):
    """Logo de la empresa (LOGOS_DIR, rama datos-extra-ge), si existe."""
    L = os.environ.get("LOGOS_DIR", ""); p = os.path.join(L, "us", f"{t}.png") if L and t else ""
    if not p or not os.path.exists(p) or os.path.getsize(p) == 0: return arr
    im = Image.open(p).convert("RGBA"); w = int(im.width * h / im.height)
    if w > 2.2 * h: w = int(2.2 * h); h = int(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS); return pegar(arr, np.asarray(im), x - w, y)


def cabecera(f, e):
    T(f, XL, 0.845, S["cabecera"], GOLD, 32, "bold")
    T(f, XL, 0.818, S["rango"], MUTED, 28, "bold")
    pg = [x for x in S["escenas"] if x["tipo"] in ("pago", "lista")]
    if e in pg:
        i0 = pg.index(e); n = len(pg); wd = (XR - XL) / n
        for i in range(n): caja(f, XL + i * wd, 0.80, wd - 0.012, 0.006, GOLD if i <= i0 else DIM)


def s_gancho(e, t):
    f = fig(W, H); a = ease(t / 0.5)
    T(f, XL, 0.81, S["cabecera"], GOLD, 38, "bold", alpha=a)
    caja(f, 0, 0.695, 1.0, 0.09, GOLD, a)
    T(f, XL, 0.74, S["rango"], BG, 52, "bold", va="center", alpha=a)
    T(f, XL, 0.665, e["titulo"], FG, 80, "bold", va="top", linespacing=1.05, alpha=ease((t - 0.1) / 0.5))
    y = 0.665 - (e["titulo"].count("\n") + 1) * 0.062 - 0.035
    for i, nom in enumerate(e.get("lista", [])):
        b = ease((t - 0.35 - i * 0.12) / 0.4); yy = y - i * 0.046
        caja(f, XL, yy - 0.004, 0.012, 0.022, GOLD, b)
        T(f, XL + 0.03, yy, nom, FG, 38, "bold", alpha=b)
    if banda(f, e.get("foto"), a, 0.235, 0.36): T(f, XR, 0.24, fotos.credito(e["foto"]), MUTED, 17, ha="right", alpha=a)
    return with_logo(to_arr(f), LG, x=W - 150 - 90, y=150)


def s_pago(e, t):
    f = fig(W, H); cabecera(f, e); a = ease(t / 0.4)
    hay = banda(f, e.get("foto"), a, 0.565, 0.79)
    if hay: T(f, XR, 0.775, fotos.credito(e["foto"]), FG, 17, ha="right", alpha=a,
              bbox=dict(facecolor=BG, alpha=0.55, edgecolor="none", pad=3))
    b = ease((t - 0.1) / 0.4)
    f.text(XL, 0.585, e["nombre"], color=FG, fontsize=100 if len(e["nombre"]) < 11 else 80, weight="bold", ha="left", alpha=b)
    T(f, XL, 0.55, e["ticker"] + (" · " + e["clase"] if e.get("clase") else ""), GOLD, 36, "bold", alpha=b)
    c = ease((t - 0.2) / 0.4)
    f.text(XL, 0.43, e["betrag"], color=TEAL if e.get("fijo", True) else BLUE, fontsize=120 if len(e["betrag"]) < 9 else 84,
           weight="bold", ha="left", alpha=c)
    if e.get("eur"): T(f, XR, 0.43, e["eur"], MUTED, 46, "bold", ha="right", alpha=c)
    T(f, XL, 0.395, e["art"], FG, 34, alpha=c)
    d = ease((t - 0.3) / 0.4)
    caja(f, 0, 0.30, 1.0, 0.07, GOLD, d)
    T(f, XL, 0.335, e["zahltag"], BG, 46, "bold", va="center", alpha=d)
    T(f, XL, 0.265, e["stichtag"], FG, 34, "bold", alpha=d)
    if e.get("nota"): T(f, XL, 0.232, e["nota"], MUTED, 26, alpha=ease((t - 0.45) / 0.4))
    arr = to_arr(f)
    arr = logo_empresa(arr, e["ticker"], int(XR * W), int((1 - 0.545) * H) - 20, 90)
    return with_logo(arr, LG, x=W - 150 - 90, y=150)


def s_lista(e, t):
    f = fig(W, H); cabecera(f, e); a = ease(t / 0.4)
    T(f, XL, 0.765, e["titulo"], GOLD, 54, "bold", va="top", alpha=a)
    if e.get("sub"): T(f, XL, 0.712, e["sub"], MUTED, 28, va="top", alpha=a)
    y0 = 0.655; paso = 0.105; cred = []
    for i, r in enumerate(e["filas"][:4]):
        b = ease((t - 0.15 - i * 0.12) / 0.4); y = y0 - i * paso
        x = XL
        if miniatura(f, r.get("foto"), b, XL, y - 0.065, 0.13):
            x = XL + 0.155; cred.append(f"{r['ticker']}: " + fotos.credito(r["foto"], True).replace("Foto: ", ""))
        T(f, x, y - 0.012, r["nombre"], FG, 40, "bold", alpha=b)
        T(f, x, y - 0.048, r["detalle"], MUTED, 27, alpha=b)
        T(f, XR, y - 0.012, r["betrag"], TEAL, 44, "bold", ha="right", alpha=b)
        if r.get("extra"): T(f, XR, y - 0.048, r["extra"], GOLD, 27, "bold", ha="right", alpha=b)
    if cred: T(f, XL, 0.232, "Fotos (Wikimedia Commons) – " + " · ".join(cred), MUTED, 15, alpha=a, wrap=True)
    arr = to_arr(f)
    return with_logo(arr, LG, x=W - 150 - 90, y=150)


def s_fin(e, t):
    f = fig(W, H); a = ease(t / 0.5)
    T(f, XL, 0.765, S["cabecera"], GOLD, 36, "bold", alpha=a)
    T(f, XL, 0.735, "Zahltage " + S["rango"], MUTED, 28, "bold", alpha=a)
    pg = [x for x in S["escenas"] if x["tipo"] == "pago"]
    for i, x in enumerate(pg):
        b = ease((t - 0.1 - i * 0.08) / 0.4); y = 0.68 - i * 0.05
        T(f, XL, y, x["dia_corto"], MUTED, 32, "bold", alpha=b)
        T(f, 0.30, y, x.get("corto") or f"{x['nombre']} ({x['ticker']})", FG, 32, "bold", alpha=b)
        T(f, XR, y, x["betrag"], TEAL if x.get("fijo", True) else BLUE, 32, "bold", ha="right", alpha=b)
    y0 = 0.68 - len(pg) * 0.05 - 0.03
    T(f, XL, y0, e["titular"], GOLD, 42, "bold", va="top", linespacing=1.15, alpha=ease((t - 0.2) / 0.5))
    T(f, XL, y0 - 0.115, "▶ " + MARCA, BLUE, 34, "bold", alpha=ease((t - 0.25) / 0.5))
    T(f, XL, y0 - 0.14, S["fuente"] + "\nBeträge brutto je Aktie bzw. ETF-Anteil.\n€-Werte umgerechnet: " + S["kurs"] + "."
      "\nKeine Anlageberatung. Nur zu Informationszwecken.\nText, Stimme und Grafiken mit KI erstellt.", MUTED, 22, linespacing=1.5, alpha=a, va="top")
    return with_logo(to_arr(f), LGB, x=(W - 260) // 2, y=120)


RX = {"gancho": s_gancho, "pago": s_pago, "lista": s_lista, "fin": s_fin}
def frame(e, t): return RX[e["tipo"]](e, t)


def control(S):
    """Control de calidad antes de renderizar: escenas completas, fuentes de cada valor, aviso legal y frase de cierre."""
    E = S["escenas"]; err = []; V = S.get("verificacion", {})
    if E[0]["tipo"] != "gancho" or E[-1]["tipo"] != "fin": err.append("la primera escena debe ser gancho y la última fin")
    pg = [e for e in E if e["tipo"] == "pago"]
    if not pg: err.append("sin pagos de lunes a viernes: esta semana no se publica (regla de Daniel)")
    if len(pg) > 4: err.append(f"{len(pg)} pagos (máx. 4 en 60 s; el resto, en una lista)")
    for e in pg:
        for k in ("nombre", "ticker", "betrag", "art", "zahltag", "stichtag", "dia_corto", "voz"):
            if not e.get(k): err.append(f"{e.get('ticker')}: falta {k}")
    tick = [e["ticker"] for e in pg] + [r["ticker"] for e in E if e["tipo"] == "lista" for r in e["filas"]]
    for t in tick:
        if t not in V: err.append(f"{t}: falta en verificacion")
        elif len(V[t].get("fuentes", [])) < 2: err.append(f"{t}: menos de 2 fuentes (regla de Daniel: si no, fuera)")
    if CIERRE not in E[-1]["voz"]: err.append("falta la frase de cierre")
    if "Keine Anlageberatung" not in E[-1]["voz"]: err.append("falta el aviso en la voz del cierre")
    if err: sys.exit("control de calidad:\n- " + "\n- ".join(err))


if __name__ == "__main__":
    S = json.load(open(sys.argv[1])); E = S["escenas"]; base = os.path.dirname(os.path.abspath(sys.argv[1]))
    S["out"] = os.path.join(base, S["out"]); os.makedirs(AUD, exist_ok=True); control(S)
    if len(sys.argv) > 2 and sys.argv[2] == "preview":
        for i, e in enumerate(E): Image.fromarray(frame(e, 1.0)).save(os.path.join(AUD, f"div_prev_{i}.png"))
        sys.exit()
    vd = os.environ.get("VOZ_DIR")
    if vd and not all(os.path.exists(os.path.join(vd, clave_frase(x) + ".wav")) for e in E for x in frases(e["voz"])):
        print("VOZ_DIR no tiene todas las frases: sale entero con Piper (no se mezclan voces)"); os.environ.pop("VOZ_DIR")
    clips = [voz_frases(e["voz"], AUD)[:2] for e in E]; sr = clips[0][1]
    print("voz:", "azure" if os.environ.get("VOZ_DIR") else "piper")
    LEAD, TAIL = 0.10, 0.35
    durs = [LEAD + len(a) / sr + TAIL for a, _ in clips]; durs[-1] += 1.5
    if sum(durs) < MINDUR: durs[-1] += MINDUR - sum(durs)   # bajo 45 s se alarga el cierre (pantalla de resumen)
    print("duración prevista", round(sum(durs), 1), [round(d, 1) for d in durs])
    if sum(durs) > MAXDUR: sys.exit(f"demasiado largo: {sum(durs):.1f} s (máx {MAXDUR}). Acorta la voz.")
    times, t0 = render([lambda t, e=e: frame(e, t) for e in E], durs, ([a for a, _ in clips], [LEAD] * len(E)), sr, W, H, FPS, S["out"],
                       os.path.join(AUD, "div-silent.mp4"), os.path.join(AUD, "div-full.wav"), loud=-14, ANIM=24, XF=6)
    # miniatura (YouTube, Telegram, Threads): la escena del primer pago (cifra grande + logo + foto)
    Image.fromarray(frame(next(e for e in E if e["tipo"] == "pago"), 1.0)).save(
        os.path.join(base, S["out"].replace(".mp4", ".png").replace("dividenden-", "miniatura-dividenden-")))
    json.dump({"duracion": round(t0, 1), "voz": "azure" if os.environ.get("VOZ_DIR") else "piper", "inicios": times},
              open(os.path.join(base, "times.json"), "w"))
    print("listo", S["out"], round(t0, 1), "s")
