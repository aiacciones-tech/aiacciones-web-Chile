# Vídeo horizontal (1920x1080) de AI Acciones México, presentado por Mateo (presentador virtual con IA).
# Misma marca B Tricolor y mismo formato de guion que los Shorts (mexico/shorts/make_short_mx.py):
# un JSON con "escenas" (cada una con su "voz"), "out" y la clave "youtube". Además genera miniatura.png (1280x720)
# a partir de la clave "miniatura".
# Uso: python3 mexico/videos/make_video_mx.py mexico/videos/<id>/video.json [preview]
# La voz (es-MX-JorgeNeural) la genera antes mexico/shorts/voz_mx.py en <carpeta>/voz/<i>.mp3.
import subprocess, os, sys, wave, json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches
from matplotlib import font_manager
import imageio_ffmpeg
from PIL import Image
plt.rcParams['text.parse_math'] = False
_fams = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams['font.family'] = [f for f in ("Inter Display", "Inter", "DejaVu Sans") if f in _fams] or ["DejaVu Sans"]

W, H, FPS = 1920, 1080, 30
BG = "#0E1420"; FG = "#FFFFFF"; MUTED = "#A9B4C4"; VERDE = "#00A86B"; VERDE_OSC = "#006847"; ROJO = "#CE1126"; ORO = "#F2B705"; DIM = "#2A3446"
C = {"verde": VERDE, "rojo": ROJO, "oro": ORO, "fg": FG, "muted": MUTED, "dim": DIM, "blanco": FG}
AQUI = os.path.dirname(os.path.abspath(__file__))
LOGO = os.environ.get("LOGO", os.path.join(AQUI, "..", "marca", "logo-aiacciones-mexico.png"))
S = {}


def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def col(c): return C.get(c, c)


def fig(w=W, h=H):
    f = plt.figure(figsize=(w / 100, h / 100), dpi=100); f.patch.set_facecolor(BG); return f


def to_arr(f):
    f.canvas.draw(); a = np.asarray(f.canvas.buffer_rgba())[:, :, :3].copy(); plt.close(f); return a


def load_logo(w):
    im = Image.open(LOGO).convert("RGBA").crop((110, 110, 690, 690)).resize((w, w), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    return a[:, :, :3] * 255.0, a[:, :, 3:4]


LG = load_logo(84); LGB = load_logo(230)


def pegar(arr, lg, x, y):
    rgb, al = lg; h, w = al.shape[:2]
    reg = arr[y:y + h, x:x + w].astype(np.float32); arr[y:y + h, x:x + w] = (reg * (1 - al) + rgb * al).astype(np.uint8); return arr


def tricolor(f, x, y, w, h=0.006):
    for i, c in enumerate((VERDE_OSC, FG, ROJO)):
        f.patches.append(plt.Rectangle((x + i * w / 3, y), w / 3, h, transform=f.transFigure, color=c, figure=f))


def marco(f, e, a=1.0):
    """Cabecera (marca + tema) y pie con el rótulo de Mateo, que deja claro que es una IA."""
    f.text(0.085, 0.933, "AI ACCIONES MÉXICO", color=FG, fontsize=26, weight="bold")
    tricolor(f, 0.0855, 0.915, 0.14, 0.005)
    tema = e.get("tema", S.get("tema", ""))
    if tema: f.text(0.965, 0.933, tema.upper(), color=VERDE, fontsize=24, weight="bold", ha="right")
    # pie: insignia M (aún no hay imagen aprobada de Mateo) + rótulo
    f.patches.append(plt.Circle((0.052, 0.075), 0.034, transform=f.transFigure, color=VERDE_OSC, figure=f))
    f.text(0.052, 0.074, "M", color=FG, fontsize=34, weight="bold", ha="center", va="center")
    f.text(0.085, 0.085, "Mateo", color=FG, fontsize=26, weight="bold")
    f.text(0.085, 0.047, "presentador con IA", color=ORO, fontsize=20, weight="bold")
    if e.get("fuente_corta"): f.text(0.965, 0.06, e["fuente_corta"], color=MUTED, fontsize=18, ha="right")


def onda(arr, nivel, t):
    """Ecualizador junto al rótulo de Mateo, al ritmo de la voz (se dibuja con numpy, sin matplotlib)."""
    x0, yb, n, bw, gap = 470, 1000, 9, 7, 6
    oro = np.array([0xF2, 0xB7, 0x05], np.uint8)
    for i in range(n):
        h = int(4 + 34 * nivel * (0.55 + 0.45 * np.sin(t * 13 + i * 1.7) ** 2))
        x = x0 + i * (bw + gap); arr[yb - h:yb, x:x + bw] = oro
    return arr


def barras(ax, b, t, fmt, hl):
    ax.set_facecolor(BG)
    for s in ax.spines.values(): s.set_visible(False)
    labels = [x[0] for x in b]; vals = [x[1] for x in b]; e = ease(t)
    colors = [DIM] * (len(vals) - 1) + [col(hl)]
    y = np.arange(len(vals))[::-1]; ax.barh(y, [v * e for v in vals], color=colors, height=0.62)
    ax.set_yticks(y, labels); ax.tick_params(colors=FG, labelsize=28, length=0); ax.set_xticks([]); ax.set_xlim(0, max(vals) * 1.35)
    if t >= 0.5:
        for yy, v in zip(y, vals): ax.text(v * e + max(vals) * 0.02, yy, fmt.format(v), va="center", color=FG, fontsize=30, weight="bold")


def s_portada(e, t, p):
    f = fig(); a = ease(t / 0.5); marco(f, e)
    f.text(0.085, 0.75, e.get("kicker", "").upper(), color=VERDE, fontsize=32, weight="bold", alpha=a)
    f.text(0.085, 0.50, e["titulo"], color=FG, fontsize=e.get("titulo_fs", 76), weight="bold", alpha=a, linespacing=1.08)
    b = ease((t - 0.25) / 0.5)
    if e.get("big"):
        f.text(0.085, 0.27, e["big"], color=col(e.get("color", "verde")), fontsize=e.get("big_fs", 130), weight="bold", alpha=b)
        f.text(0.085, 0.215, e.get("big_label", ""), color=FG, fontsize=32, weight="bold", alpha=b)
    elif e.get("sub"):
        f.text(0.085, 0.33, e["sub"], color=MUTED, fontsize=36, alpha=b, linespacing=1.35)
    arr = to_arr(f); pegar(arr, LG, 60, 32)
    if e.get("logo_grande"): pegar(arr, LGB, 1540, 330)
    return arr


def s_cifra(e, t, p):
    f = fig(); a = ease(t / 0.4); marco(f, e)
    f.text(0.085, 0.78, e["label"], color=MUTED, fontsize=40, weight="bold", alpha=a)
    f.text(0.085, 0.62, e["big"], color=FG, fontsize=e.get("big_fs", 120 if len(e["big"]) < 11 else 96), weight="bold", alpha=a)
    f.text(0.085, 0.53, e.get("delta", ""), color=col(e.get("color", "verde")), fontsize=46, weight="bold", alpha=ease((t - 0.15) / 0.4))
    if e.get("nota"): f.text(0.085, 0.475, e["nota"], color=MUTED, fontsize=28, alpha=ease((t - 0.3) / 0.5), linespacing=1.4, va="top")
    if e.get("barras"):
        ax = f.add_axes([0.13, 0.15, 0.55, 0.19]); barras(ax, e["barras"], t, e.get("fmt", "{:,.0f}"), e.get("color", "verde"))
    arr = to_arr(f); pegar(arr, LG, 60, 32); return arr


def s_kpis(e, t, p):
    f = fig(); marco(f, e)
    f.text(0.085, 0.78, e["label"], color=MUTED, fontsize=40, weight="bold", alpha=ease(t / 0.4))
    n = len(e["items"]); ancho = 0.88 / n
    for i, it in enumerate(e["items"]):
        big, lab, c = it[:3]; b = ease((t - i * 0.18) / 0.4); x = 0.085 + i * ancho
        f.patches.append(plt.Rectangle((x, 0.58), ancho - 0.03, 0.006, transform=f.transFigure, color=col(c), alpha=b, figure=f))
        f.text(x, 0.45, big, color=col(c), fontsize=e.get("big_fs", 92 if n < 3 else 78), weight="bold", alpha=b)
        f.text(x, 0.30, lab, color=FG, fontsize=30, alpha=b, linespacing=1.35, va="center")
    if e.get("nota"): f.text(0.085, 0.17, e["nota"], color=MUTED, fontsize=24, alpha=ease((t - 0.4) / 0.5))
    arr = to_arr(f); pegar(arr, LG, 60, 32); return arr


def s_puntos(e, t, p):
    """Lista que se va revelando a lo largo de la escena (p = avance de 0 a 1)."""
    f = fig(); marco(f, e)
    f.text(0.085, 0.78, e["label"], color=FG, fontsize=50, weight="bold", alpha=ease(t / 0.4))
    items = e["items"]; n = len(items); paso = min(0.13, 0.58 / max(n, 1))
    for i, it in enumerate(items):
        txt, c = (it, "verde") if isinstance(it, str) else (it[0], it[1])
        b = ease((p - (0.04 + 0.8 * i / n)) / 0.06) if e.get("progresivo", True) else ease((t - i * 0.15) / 0.4)
        y = 0.64 - i * paso
        f.patches.append(plt.Rectangle((0.088, y + 0.004), 0.012, 0.03, transform=f.transFigure, color=col(c), alpha=b, figure=f))
        f.text(0.115, y, txt, color=FG, fontsize=e.get("fs", 36), alpha=b, va="bottom")
    arr = to_arr(f); pegar(arr, LG, 60, 32); return arr


def s_fin(e, t, p):
    f = fig(); a = ease(t / 0.5); marco(f, e)
    f.text(0.085, 0.77, e["nombre"], color=FG, fontsize=60, weight="bold", alpha=a)
    f.text(0.085, 0.72, e["titular"], color=VERDE, fontsize=40, weight="bold", alpha=a, linespacing=1.3, va="top")
    b = ease((t - 0.2) / 0.5)
    f.text(0.085, 0.47, "▶ " + e["cta"], color=FG, fontsize=40, weight="bold", alpha=b)
    f.text(0.085, 0.41, "YouTube @aiaccionesmexico", color=ORO, fontsize=36, weight="bold", alpha=b)
    f.text(0.085, 0.20, S.get("fuente", "") + "\nSon datos, no recomendación. AI Acciones México no tiene posiciones en las empresas analizadas.",
           color=MUTED, fontsize=22, linespacing=1.5, alpha=a)
    arr = to_arr(f); pegar(arr, LG, 60, 32); pegar(arr, LGB, 1540, 330); return arr


def s_esquema(e, t, p):
    """Esquema: un origen a la izquierda y 3 flechas hacia 3 cajas (canales). Se revela con el avance p."""
    f = fig(); marco(f, e)
    f.text(0.085, 0.80, e["label"], color=FG, fontsize=46, weight="bold", alpha=ease(t / 0.4))
    o = e["origen"]; a = ease(t / 0.4)
    f.patches.append(plt.Rectangle((0.085, 0.36), 0.22, 0.26, transform=f.transFigure, color=DIM, alpha=a, figure=f))
    f.text(0.195, 0.53, o[0], color=col(o[2] if len(o) > 2 else "rojo"), fontsize=58, weight="bold", ha="center", va="center", alpha=a)
    f.text(0.195, 0.43, o[1], color=FG, fontsize=26, ha="center", va="center", alpha=a, linespacing=1.3)
    ys = [0.66, 0.49, 0.32]
    for i, it in enumerate(e["items"][:3]):
        titulo, txt, c = it[:3]
        b = ease((p - (0.05 + 0.28 * i)) / 0.06) if e.get("progresivo", True) else ease((t - 0.2 * i) / 0.4)
        y = ys[i]
        f.add_artist(matplotlib.patches.FancyArrowPatch((0.315, 0.49), (0.45, y + 0.04), transform=f.transFigure,
                     arrowstyle="-|>", mutation_scale=40, lw=6, color=col(c), alpha=b))
        f.patches.append(plt.Rectangle((0.46, y - 0.015), 0.006, 0.11, transform=f.transFigure, color=col(c), alpha=b, figure=f))
        f.text(0.48, y + 0.055, titulo, color=col(c), fontsize=38, weight="bold", alpha=b, va="center")
        f.text(0.48, y + 0.005, txt, color=FG, fontsize=26, alpha=b, va="center")
    arr = to_arr(f); pegar(arr, LG, 60, 32); return arr


R = {"portada": s_portada, "cifra": s_cifra, "kpis": s_kpis, "puntos": s_puntos, "esquema": s_esquema, "fin": s_fin}


def frame(e, t, p=1.0): return R[e["tipo"]](e, t, p)


def miniatura(m, ruta):
    """Miniatura 1280x720: titular corto, cifra grande y la marca."""
    f = fig(1280, 720)
    f.text(0.06, 0.80, m.get("kicker", "").upper(), color=VERDE, fontsize=34, weight="bold")
    f.text(0.06, 0.50, m["titulo"], color=FG, fontsize=m.get("titulo_fs", 66), weight="bold", linespacing=1.02)
    if m.get("big"): f.text(0.06, 0.15, m["big"], color=col(m.get("color", "verde")), fontsize=m.get("big_fs", 120), weight="bold")
    tricolor(f, 0.06, 0.065, 0.40, 0.012)
    f.text(0.94, 0.065, "Mateo · IA", color=ORO, fontsize=26, weight="bold", ha="right")
    arr = to_arr(f); pegar(arr, load_logo(m.get("logo", 220)), 1280 - m.get("logo", 220) - 50, 50)
    Image.fromarray(arr).save(ruta)


if __name__ == "__main__":
    SPEC = os.path.abspath(sys.argv[1]); DIR = os.path.dirname(SPEC)
    S.update(json.load(open(SPEC))); E = S["escenas"]; OUT = os.path.join(DIR, S["out"]); AUD = os.path.join(DIR, "aud"); os.makedirs(AUD, exist_ok=True)
    if S.get("miniatura"): miniatura(S["miniatura"], os.path.join(DIR, "miniatura.png"))
    if len(sys.argv) > 2 and sys.argv[2] == "preview":
        for i, e in enumerate(E): Image.fromarray(onda(frame(e, 1.0, 1.0), 0.8, 1.0)).save(os.path.join(AUD, f"prev_{i}.png"))
        sys.exit()
    LEAD, TAIL = 0.25, 0.6
    ff = imageio_ffmpeg.get_ffmpeg_exe(); clips = []; sr = 24000
    for i, e in enumerate(E):
        mp = os.path.join(DIR, "voz", f"{i}.mp3"); pw = os.path.join(AUD, f"{i}.wav")
        if not os.path.exists(mp): sys.exit(f"Falta la voz de la escena {i} ({mp}). Ejecuta antes voz_mx.py.")
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", mp, "-ac", "1", "-ar", str(sr), "-c:a", "pcm_s16le", pw], check=True)
        w = wave.open(pw); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
        nz = np.where(np.abs(a) > 300)[0]; a = a[max(nz[0] - int(0.03 * sr), 0):nz[-1] + int(0.08 * sr)]
        fi, fo = int(0.015 * sr), int(0.06 * sr); a[:fi] *= np.linspace(0, 1, fi); a[-fo:] *= np.linspace(1, 0, fo); clips.append(a)
    durs = [LEAD + len(a) / sr + TAIL for a in clips]; durs[-1] += 1.5
    print("duraciones", [round(d, 1) for d in durs], "total", round(sum(durs), 1), "s", flush=True)
    ANIM = 24; XF = 8; silent = os.path.join(AUD, "silent.mp4")
    proc = subprocess.Popen([ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", silent], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    audio = []; bgc = np.array([int(BG[i:i + 2], 16) for i in (1, 3, 5)], np.float32); spf = sr // FPS
    for j, (e, dur, a) in enumerate(zip(E, durs, clips)):
        total = int(round(dur * FPS)); n = int(round(total / FPS * sr))
        seg = np.zeros(n, np.float32); st = int(LEAD * sr); seg[st:st + len(a)] = a[:n - st]; audio.append(seg)
        pico = max(np.abs(seg).max(), 1.0)
        nxt = frame(E[j + 1], 0, 0).astype(np.float32) if j + 1 < len(E) else np.zeros((H, W, 3), np.float32) + bgc
        cache_k, last = None, None
        progresivo = e["tipo"] in ("puntos", "esquema") and e.get("progresivo", True)
        for k in range(total):
            tt = k / (ANIM - 1); pp = k / max(total - 1, 1)
            # clave de caché: solo se vuelve a dibujar cuando cambia algo visible
            key = (min(k, ANIM), round(pp * 60) if progresivo else 0)
            if key != cache_k: last = frame(e, tt, pp); cache_k = key
            fr = last.copy()
            nivel = float(np.sqrt(np.mean((seg[k * spf:(k + 1) * spf] / pico) ** 2))) * 2.2 if k * spf < n else 0.0
            fr = onda(fr, min(nivel, 1.0), k / FPS)
            if k >= total - XF:
                al = (total - k) / (XF + 1); fr = (fr.astype(np.float32) * al + nxt * (1 - al)).astype(np.uint8)
            proc.stdin.write(fr.tobytes())
        print("escena", j, "lista", flush=True)
    proc.stdin.close(); proc.wait()
    full = np.clip(np.concatenate(audio), -32768, 32767).astype(np.int16)
    wf = os.path.join(AUD, "full.wav"); w = wave.open(wf, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(full.tobytes()); w.close()
    AF = "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=250,loudnorm=I=-14:TP=-1.5:LRA=9"
    subprocess.run([ff, "-y", "-i", silent, "-i", wf, "-af", AF, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", OUT], check=True, stderr=subprocess.DEVNULL)
    print("listo", OUT, round(sum(durs), 1), "s")
