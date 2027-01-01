# YouTube Short vertical (1080x1920, <60 s) de AI Acciones México, presentado por Mateo (presentador virtual con IA).
# Estilo basado en espana/diario/make_short.py, con la marca B Tricolor de México.
# Uso: python3 mexico/shorts/make_short_mx.py mexico/shorts/<id>/short.json [preview]
# La voz (es-MX-JorgeNeural) la genera antes voz_mx.py en <carpeta>/voz/<i>.mp3; sin voz no se renderiza.
import subprocess, os, sys, wave, json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import imageio_ffmpeg
from PIL import Image
plt.rcParams['text.parse_math'] = False
_fams = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams['font.family'] = [f for f in ("Inter Display", "Inter", "DejaVu Sans") if f in _fams] or ["DejaVu Sans"]

W, H, FPS = 1080, 1920, 30
# Marca B Tricolor (ver /channel_private/marca-mexico.md)
BG = "#0E1420"; FG = "#FFFFFF"; MUTED = "#A9B4C4"; VERDE = "#00A86B"; VERDE_OSC = "#006847"; ROJO = "#CE1126"; ORO = "#F2B705"; DIM = "#2A3446"
C = {"verde": VERDE, "rojo": ROJO, "oro": ORO, "fg": FG, "muted": MUTED, "dim": DIM}
AQUI = os.path.dirname(os.path.abspath(__file__))
LOGO = os.environ.get("LOGO", os.path.join(AQUI, "..", "marca", "logo-aiacciones-mexico.png"))
MAXDUR = 59.0
sys.path.insert(0, os.path.join(AQUI, "..", "fotos"))
try:
    import fotos_mx  # foto libre de la empresa (regla de Daniel, 13-dic-2026); clave "foto" de short.json
except ImportError:
    fotos_mx = None
_FONDO = {}
def fondo_foto(f, zoom=1.0):
    """Pone de fondo la foto de la empresa (S["foto"]), oscurecida para que el texto se lea, y su crédito abajo.
    zoom > 1 recorta el centro y lo amplía (movimiento del gancho)."""
    k = S.get("foto")
    if not k or fotos_mx is None: return
    if k not in _FONDO:
        im = fotos_mx.foto(k, W, H)
        if im is None: _FONDO[k] = None
        else:
            y = np.linspace(0, 1, H)[:, None, None]  # 0 arriba
            al = np.clip(0.62 - 0.9 * y, 0.16, 0.62) + np.clip((y - 0.80) * 0.8, 0, 0.12)  # más visible arriba
            bg = np.array([int(BG[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
            _FONDO[k] = (im.astype(np.float32) * al + bg * (1 - al)).astype(np.uint8)
    if _FONDO[k] is None: return
    im = _FONDO[k]
    if zoom > 1.001:
        cw, ch = int(W / zoom), int(H / zoom); x0, y0 = (W - cw) // 2, (H - ch) // 2
        im = np.asarray(Image.fromarray(im[y0:y0 + ch, x0:x0 + cw]).resize((W, H), Image.BILINEAR))
    f.figimage(im, 0, 0, zorder=-10, origin="upper")
    f.text(0.07, 0.234, fotos_mx.credito(k), color=MUTED, fontsize=19, alpha=0.9)
# Zonas seguras de Shorts: arriba ~8%, abajo ~22% y franja derecha. El contenido va entre y=0.25 y y=0.90.

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def col(c): return C.get(c, c)
def fig():
    f = plt.figure(figsize=(W / 100, H / 100), dpi=100); f.patch.set_facecolor(BG); return f
def to_arr(f):
    f.canvas.draw(); a = np.asarray(f.canvas.buffer_rgba())[:, :, :3].copy(); plt.close(f); return a

def load_logo(w):
    im = Image.open(LOGO).convert("RGBA"); im = im.crop((110, 110, 690, 690))
    im = im.resize((w, w), Image.LANCZOS); a = np.asarray(im).astype(np.float32) / 255.0
    return a[:, :, :3] * 255.0, a[:, :, 3:4]
LG = load_logo(170); LGB = load_logo(260)
def with_logo(arr, lg=LG, y=175):
    rgb, al = lg; h, w = al.shape[:2]; x = (W - w) // 2
    reg = arr[y:y + h, x:x + w].astype(np.float32); arr[y:y + h, x:x + w] = (reg * (1 - al) + rgb * al).astype(np.uint8); return arr

def mateo(f, a, y=0.262):
    """Rótulo fijo: deja claro en pantalla que el presentador es una IA."""
    f.text(0.07, y, "● MATEO · presentador virtual con IA · voz sintética", color=ORO, fontsize=26, weight="bold", alpha=a)

def top(f, e):
    f.text(0.07, 0.80, f"{S['empresa'].upper()} · {S['periodo'].upper()}", color=VERDE, fontsize=30, weight="bold")
    if "n" in e:
        tot = sum(1 for x in S["escenas"] if "n" in x)
        for i in range(tot):
            f.patches.append(plt.Rectangle((0.07 + i * 0.075, 0.776), 0.06, 0.006, transform=f.transFigure,
                                           color=VERDE if i < e["n"] else DIM, figure=f))

def confeti(arr, t, n=120):
    """Confeti tricolor y oro cayendo (escenas con "confeti": true). Se dibuja con numpy, fotograma a fotograma."""
    h, w = arr.shape[:2]; r = np.random.default_rng(2027)
    cols = np.array([[0x00, 0xA8, 0x6B], [255, 255, 255], [0xCE, 0x11, 0x26], [0xF2, 0xB7, 0x05]], np.uint8)
    for i in range(n):
        x0, y0, v, fase, s, c = r.random(), r.random(), r.uniform(0.10, 0.22), r.uniform(0, 6.3), r.integers(12, 26), r.integers(4)
        y = int(((y0 + v * t) % 1.0) * h); x = int(x0 * w + 22 * np.sin(1.6 * t + fase))
        an = max(3, int(s * abs(np.cos(2.5 * t + fase)))); al = s
        if 0.19 * h < y < 0.77 * h and 0.05 * w < x < 0.93 * w: continue  # no tapar el texto
        x1, x2, y2 = max(x, 0), min(x + an, w), min(y + al, h)
        if x2 > x1: arr[y:y2, x1:x2] = cols[c]
    return arr


def bars(ax, b, t, fmt, hl):
    ax.set_facecolor(BG)
    for s in ax.spines.values(): s.set_visible(False)
    labels = [x[0] for x in b]; vals = [x[1] for x in b]; e = ease(t)
    colors = [DIM] * (len(vals) - 1) + [col(hl)]
    y = np.arange(len(vals))[::-1]; ax.barh(y, [v * e for v in vals], color=colors, height=0.6)
    ax.set_yticks(y, labels); ax.tick_params(colors=FG, labelsize=30, length=0); ax.set_xticks([]); ax.set_xlim(0, max(vals) * 1.6)
    if t >= 0.5:
        for yy, v in zip(y, vals): ax.text(v * e + max(vals) * 0.03, yy, fmt.format(v), va="center", color=FG, fontsize=32, weight="bold")

def s_titulo(e, t):
    f = fig(); fondo_foto(f); a = ease(t / 0.5)
    # Insignia de Mateo (sin cara: aún no hay imagen aprobada del presentador)
    f.patches.append(plt.Circle((0.135, 0.735), 0.05, transform=f.transFigure, color=VERDE_OSC, figure=f, alpha=a))
    f.text(0.135, 0.735, "M", color=FG, fontsize=64, weight="bold", ha="center", va="center", alpha=a)
    f.text(0.215, 0.748, "Mateo", color=FG, fontsize=44, weight="bold", alpha=a)
    f.text(0.215, 0.722, "presentador virtual · IA", color=ORO, fontsize=30, weight="bold", alpha=a)
    f.text(0.07, 0.665, e["kicker"].upper(), color=VERDE, fontsize=32, weight="bold", alpha=a)
    f.text(0.07, 0.525, e["titulo"], color=FG, fontsize=80, weight="bold", alpha=a, linespacing=1.05)
    b = ease((t - 0.2) / 0.5)
    f.text(0.07, 0.385, e["big"], color=col(e["color"]), fontsize=e.get("big_fs", 165), weight="bold", alpha=b)
    f.text(0.07, 0.35, e["big_label"], color=FG, fontsize=40, weight="bold", alpha=b)
    f.text(0.07, 0.305, e.get("pregunta", ""), color=MUTED, fontsize=34, alpha=ease((t - 0.4) / 0.5))
    mateo(f, a)
    return with_logo(to_arr(f), LGB, y=150)

import re as _re
def contar(txt, p):
    """Cuenta hasta la cifra: «+81%» con p=0.5 -> «+40%», con los mismos decimales y comas."""
    m = _re.search(r"\d[\d,]*(\.\d+)?", txt)
    if not m or p >= 1: return txt
    num = float(m.group(0).replace(",", "")); dec = len(m.group(1)) - 1 if m.group(1) else 0
    v = num * p; fmt = f"{{:,.{dec}f}}" if "," in m.group(0) else f"{{:.{dec}f}}"
    return txt[:m.start()] + fmt.format(v) + txt[m.end():]

def s_gancho(e, t):
    """Gancho (Daniel, 19-dic-2026): la cifra en grande desde el segundo 0, contando hasta su valor, con zoom sobre la foto;
    debajo el contraste o pregunta. Mateo se presenta en voz hacia el segundo 3; el rótulo de IA está en pantalla desde el inicio."""
    f = fig(); fondo_foto(f, zoom=1.0 + 0.12 * (1 - ease(t)))
    f.text(0.07, 0.765, e["kicker"].upper(), color=VERDE, fontsize=32, weight="bold")
    f.text(0.06, 0.585, contar(e["big"], 0.35 + 0.65 * ease(t / 0.7)), color=col(e["color"]), fontsize=e.get("big_fs", 215), weight="bold")
    f.text(0.07, 0.545, e["big_label"], color=FG, fontsize=42, weight="bold")
    b = ease((t - 0.25) / 0.5)
    f.text(0.07, 0.40, e["titulo"], color=FG, fontsize=66, weight="bold", alpha=b, linespacing=1.05)
    f.text(0.07, 0.31, e.get("pregunta", ""), color=ORO, fontsize=44, weight="bold", alpha=ease((t - 0.45) / 0.5), linespacing=1.15)
    mateo(f, 1.0)
    return with_logo(to_arr(f), LG, y=150)

def s_cifra(e, t):
    f = fig(); top(f, e); a = ease(t / 0.4)
    f.text(0.07, 0.715, f"{e['n']}. {e['label']}", color=MUTED, fontsize=42, weight="bold", alpha=a)
    f.text(0.07, 0.625, e["big"], color=FG, fontsize=112 if len(e["big"]) < 10 else 88, weight="bold", alpha=a)
    f.text(0.07, 0.58, e["delta"], color=col(e["color"]), fontsize=48, weight="bold", alpha=ease((t - 0.15) / 0.4))
    if e.get("barras"):
        ax = f.add_axes([0.22, 0.40, 0.60, 0.14]); bars(ax, e["barras"], t, e.get("fmt", "{:,.0f}"), e["color"])
    if e.get("nota"): f.text(0.07, 0.315, e["nota"], color=MUTED, fontsize=30, alpha=ease((t - 0.4) / 0.5))
    mateo(f, a)
    return with_logo(to_arr(f))

def s_kpis(e, t):
    f = fig(); top(f, e)
    f.text(0.07, 0.715, e["label"], color=MUTED, fontsize=42, weight="bold", alpha=ease(t / 0.4))
    for i, (big, lab, c) in enumerate(e["items"]):
        b = ease((t - i * 0.15) / 0.4); y = 0.59 - i * 0.13
        f.text(0.07, y, big, color=col(c), fontsize=e.get("big_fs", 104), weight="bold", alpha=b)
        f.text(0.51, y + 0.008, lab, color=FG, fontsize=34, alpha=b, linespacing=1.3)
    if e.get("nota"): f.text(0.07, 0.315, e["nota"], color=MUTED, fontsize=30, alpha=ease((t - 0.4) / 0.5))
    mateo(f, ease(t / 0.4))
    return with_logo(to_arr(f))

def s_fin(e, t):
    f = fig(); fondo_foto(f); a = ease(t / 0.5)
    f.text(0.07, 0.69, e["nombre"], color=FG, fontsize=58, weight="bold", alpha=a)
    f.text(0.07, 0.585, e["titular"], color=VERDE, fontsize=44, weight="bold", alpha=a, linespacing=1.3)
    f.text(0.07, 0.48, "▶ " + e["cta"], color=FG, fontsize=40, weight="bold", alpha=ease((t - 0.2) / 0.5))
    f.text(0.07, 0.44, "YouTube @aiaccionesmexico", color=ORO, fontsize=38, weight="bold", alpha=ease((t - 0.2) / 0.5))
    f.text(0.07, 0.30, S["fuente"] + "\nSon datos, no recomendación. AI Acciones México\nno tiene posiciones en las empresas analizadas.",
           color=MUTED, fontsize=24, linespacing=1.45, alpha=a)
    mateo(f, a, y=0.262)
    return with_logo(to_arr(f), LGB, y=150)

R = {"gancho": s_gancho, "titulo": s_titulo, "cifra": s_cifra, "kpis": s_kpis, "fin": s_fin}
def frame(e, t): return R[e["tipo"]](e, t)

if __name__ == "__main__":
    SPEC = os.path.abspath(sys.argv[1]); DIR = os.path.dirname(SPEC)
    S = json.load(open(SPEC)); E = S["escenas"]; OUT = os.path.join(DIR, S["out"]); AUD = os.path.join(DIR, "aud"); os.makedirs(AUD, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "preview":
        for i, e in enumerate(E): Image.fromarray(confeti(frame(e, 1.0), 1.0) if e.get("confeti") else frame(e, 1.0)).save(os.path.join(AUD, f"prev_{i}.png"))
        sys.exit()
    LEAD, TAIL = 0.10, 0.35
    ff = imageio_ffmpeg.get_ffmpeg_exe(); clips = []
    for i, e in enumerate(E):
        mp = os.path.join(DIR, "voz", f"{i}.mp3"); p = os.path.join(AUD, f"{i}.wav")
        if not os.path.exists(mp): sys.exit(f"Falta la voz de la escena {i} ({mp}). Ejecuta antes voz_mx.py.")
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", mp, "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", p], check=True)
        w = wave.open(p); sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
        nz = np.where(np.abs(a) > 300)[0]; a = a[max(nz[0] - int(0.03 * sr), 0):nz[-1] + int(0.08 * sr)]
        fi, fo = int(0.015 * sr), int(0.06 * sr); a[:fi] *= np.linspace(0, 1, fi); a[-fo:] *= np.linspace(1, 0, fo); clips.append(a)
    durs = [LEAD + len(a) / sr + TAIL for a in clips]; durs[-1] += 1.0
    print("duraciones", [round(d, 1) for d in durs], "total", round(sum(durs), 1), "s", flush=True)
    if sum(durs) > MAXDUR: sys.exit(f"Short demasiado largo: {sum(durs):.1f} s (máx {MAXDUR}). Acorta el guion.")
    ANIM = 24; XF = 6; silent = os.path.join(AUD, "silent.mp4")
    proc = subprocess.Popen([ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", silent], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    audio = []; bgc = np.array([int(BG[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    for j, (e, dur, a) in enumerate(zip(E, durs, clips)):
        total = int(round(dur * FPS)); last = None
        nxt = frame(E[j + 1], 0).astype(np.float32) if j + 1 < len(E) else np.zeros((H, W, 3), np.float32) + bgc
        for k in range(total):
            if k < ANIM: last = frame(e, k / (ANIM - 1))
            fr = (confeti(last.copy(), k / FPS) if e.get("confeti") else last).astype(np.float32)
            if k >= total - XF: al = (total - k) / (XF + 1); fr = fr * al + nxt * (1 - al)
            proc.stdin.write(fr.astype(np.uint8).tobytes())
        n = int(round(total / FPS * sr)); seg = np.zeros(n, np.float32); st = int(LEAD * sr); seg[st:st + len(a)] = a[:n - st]; audio.append(seg)
    proc.stdin.close(); proc.wait()
    full = np.clip(np.concatenate(audio), -32768, 32767).astype(np.int16)
    wf = os.path.join(AUD, "full.wav"); w = wave.open(wf, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(full.tobytes()); w.close()
    AF = "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=250,loudnorm=I=-14:TP=-1.5:LRA=9"
    subprocess.run([ff, "-y", "-i", silent, "-i", wf, "-af", AF, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", OUT], check=True, stderr=subprocess.DEVNULL)
    print("listo", OUT, round(sum(durs), 1), "s")
