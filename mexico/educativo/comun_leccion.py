"""Piezas comunes de la serie educativa «Bolsa explicada fácil» de AI Acciones México (mexico/educativo/), port de espana/educativo/:
marca B Tricolor, indicadores calculados de las velas, voz de Mateo frase a frase (mp3 de es-MX-JorgeNeural en VOZ_DIR; si falta
alguno, se detiene: nunca otra voz), subtítulos (tira_texto, pegar, partir) y render() con overlay."""
import os, sys, json, subprocess, wave, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
plt.rcParams["text.parse_math"] = False
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from voz_leccion import frases, clave

MARCA = "AI Acciones México"
SERIE = "Bolsa explicada fácil"
CANAL = "https://www.youtube.com/@aiaccionesmexico"
CANAL_TXT = CANAL
LOGO = os.environ.get("LOGO", os.path.join(HERE, "..", "marca", "logo-aiacciones-mexico.png"))
VOICE = os.environ.get("VOICE", "")   # sin Piper de respaldo: si falta la voz de Mateo, el render se detiene
TTS = []
from matplotlib import font_manager
_fams = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams["font.family"] = [f for f in ("Inter Display", "Inter", "DejaVu Sans") if f in _fams] or ["DejaVu Sans"]
# marca B Tricolor (mexico/marca, Daniel 7-dic-2026): fondo #0E1420, verde #00A86B, rojo #CE1126, oro #F2B705
BG = "#0E1420"; FG = "#FFFFFF"; MUTED = "#A9B4C4"; ACC = "#00A86B"; ACC2 = "#F2B705"; NEG = "#E5484D"; DIM = "#2A3446"; PUR = "#7FB3FF"
PANEL = "#172133"; BANDA = (0x09, 0x0D, 0x16)
COLS = {"acc": ACC, "acc2": ACC2, "neg": NEG, "fg": FG, "muted": MUTED, "pur": PUR, "dim": DIM,
        "verde": ACC, "oro": ACC2, "rojo": NEG, "azul": PUR, "teal": ACC, "blue": PUR, "orange": ACC2, "gold": ACC2}
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
MESES_L = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
col = lambda c: COLS.get(c, c)
num = lambda v, d=2: f"{v:,.{d}f}"   # formato mexicano: 1,234.56
fecha_txt = lambda d: f"{d.day} de {MESES_L[d.month - 1]} de {d.year}"


def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3


def fig(W, H):
    f = plt.figure(figsize=(W / 100, H / 100), dpi=100); f.patch.set_facecolor(BG); return f


def to_arr(f):
    f.canvas.draw(); a = np.asarray(f.canvas.buffer_rgba())[:, :, :3].copy(); plt.close(f); return a


def load_logo(w):
    im = Image.open(LOGO).convert("RGBA").crop((110, 110, 690, 690)); h = int(im.height * w / im.width); im = im.resize((w, h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0; return a[:, :, :3] * 255.0, a[:, :, 3:4]


def with_logo(arr, lg, x, y):
    rgb, al = lg; h, w = al.shape[:2]
    reg = arr[y:y + h, x:x + w].astype(np.float32); arr[y:y + h, x:x + w] = (reg * (1 - al) + rgb * al).astype(np.uint8); return arr


def clean(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=15, length=0)


# ---------- indicadores (calculados sobre toda la serie y luego recortados al rango de cada gráfico) ----------
def sma(a, n):
    a = np.asarray(a, float); return np.array([a[i - n + 1:i + 1].mean() if i >= n - 1 else np.nan for i in range(len(a))])


def ema(a, n):
    a = np.asarray(a, float); k = 2 / (n + 1); out = np.empty(len(a)); out[0] = a[0]
    for i in range(1, len(a)): out[i] = a[i] * k + out[i - 1] * (1 - k)
    return out


def rsi(c, n=14):
    c = np.asarray(c, float); d = np.diff(c); g = np.where(d > 0, d, 0); l = np.where(d < 0, -d, 0); out = [np.nan] * (n + 1)
    ag, al = g[:n].mean(), l[:n].mean()
    for i in range(n, len(d)):
        ag = (ag * (n - 1) + g[i]) / n; al = (al * (n - 1) + l[i]) / n; out.append(100 - 100 / (1 + ag / al) if al else 100.0)
    return np.array(out[:len(c)])


def indicadores(V):
    """Series calculadas de las velas: smaN/emaN (cualquier N), rsi, macd/senal/hist (12,26,9), boll_m/boll_s/boll_i (20,2),
    stoch_k/stoch_d (14,3,3), vol, vol_m20."""
    c = np.array([v["c"] for v in V], float); h = np.array([v["h"] for v in V], float); l = np.array([v["l"] for v in V], float)
    vol = np.array([v["v"] or 0 for v in V], float)

    class S(dict):
        def __missing__(self, k):
            if k.startswith("sma"): self[k] = sma(c, int(k[3:]))
            elif k.startswith("ema"): self[k] = ema(c, int(k[3:]))
            else: raise KeyError(k)
            return self[k]
    I = S(c=c, vol=vol, vol_m20=sma(vol, 20), rsi=rsi(c))
    I["macd"] = ema(c, 12) - ema(c, 26); I["senal"] = ema(I["macd"], 9); I["hist"] = I["macd"] - I["senal"]
    m = sma(c, 20); s = np.array([c[i - 19:i + 1].std() if i >= 19 else np.nan for i in range(len(c))])
    I["boll_m"], I["boll_s"], I["boll_i"] = m, m + 2 * s, m - 2 * s
    fk = np.array([np.nan] * 13 + [(c[i] - l[i - 13:i + 1].min()) / max(h[i - 13:i + 1].max() - l[i - 13:i + 1].min(), 1e-9) * 100 for i in range(13, len(c))])
    I["stoch_k"] = sma(fk, 3); I["stoch_d"] = sma(I["stoch_k"], 3)
    return I


# ---------- voz ----------
def voz_frases(texto, wav_dir, gap=0.28):
    """Locución frase a frase, para los subtítulos, con el mp3 de Mateo de cada frase en VOZ_DIR (educativo-mexico.yml). Devuelve (muestras, sr, [(inicio, fin, frase)], motor)."""
    import imageio_ffmpeg
    F = frases(texto); vd = os.environ.get("VOZ_DIR")
    mp3 = [os.path.join(vd, clave(x) + ".mp3") for x in F] if vd else []
    motor = "neuronal" if mp3 and all(os.path.exists(p) and os.path.getsize(p) > 0 for p in mp3) else "piper"
    paths = []
    if motor == "neuronal":
        for x, m in zip(F, mp3):
            p = os.path.join(wav_dir, f"n_{clave(x)}.wav")
            if not os.path.exists(p):
                subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", m, "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", p], check=True)
            paths.append(p)
    else:
        sys.exit("faltan mp3 de la voz de Mateo (VOZ_DIR) para: " + texto[:60])
    trozos, sr = [], None
    for p in paths:
        w = wave.open(p); sr = w.getframerate(); trozos.append(np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32))
    out, marcas, t = [], [], 0.0
    for x, a in zip(F, trozos):
        nz = np.where(np.abs(a) > 300)[0]
        if len(nz): a = a[max(nz[0] - int(0.03 * sr), 0):nz[-1] + int(0.08 * sr)].copy()
        fi, fo = min(int(0.015 * sr), len(a)), min(int(0.06 * sr), len(a))
        a[:fi] *= np.linspace(0, 1, fi); a[len(a) - fo:] *= np.linspace(1, 0, fo)
        marcas.append((round(t, 3), round(t + len(a) / sr, 3), x)); out += [a, np.zeros(int(gap * sr), np.float32)]; t += len(a) / sr + gap
    return np.concatenate(out[:-1]), sr, marcas, motor


# ---------- subtítulos ----------
def tira_texto(s, color, fs, H, w="bold"):
    """Imagen RGBA de una línea de texto recortada a su ancho, para los subtítulos."""
    W_ = max(400, int(len(str(s)) * fs * 0.75) + 160)
    f = plt.figure(figsize=(W_ / 100, H / 100), dpi=100); f.patch.set_alpha(0)
    f.text(0.5, 0.5, s, color=color, fontsize=fs, weight=w, ha="center", va="center")
    f.canvas.draw(); a = np.asarray(f.canvas.buffer_rgba()).copy(); plt.close(f)
    cols = np.where(a[:, :, 3].max(axis=0) > 0)[0]
    return a[:, max(cols[0] - 4, 0):cols[-1] + 5] if len(cols) else a[:, :10]


def pegar(arr, rgba, x, y):
    h, w = rgba.shape[:2]; H_, W_ = arr.shape[:2]
    x0, x1 = max(x, 0), min(x + w, W_)
    if x1 <= x0: return arr
    src = rgba[:, x0 - x:x1 - x].astype(np.float32); al = src[:, :, 3:4] / 255.0
    reg = arr[y:y + h, x0:x1].astype(np.float32); arr[y:y + h, x0:x1] = (reg * (1 - al) + src[:, :, :3] * al).astype(np.uint8)
    return arr


def partir(s, n):
    """Parte un subtítulo en líneas de como mucho n caracteres, por palabras."""
    L, cur = [], ""
    for wd in s.split():
        if cur and len(cur) + 1 + len(wd) > n: L.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    return L + ([cur] if cur else [])


def render(frames, durs, clips, sr, W, H, FPS, out, silent, wav, loud=-16, ANIM=30, XF=8, overlay=None):
    """Vídeo fotograma a fotograma (animación los primeros ANIM, fundido de XF al siguiente), overlay(fotograma, escena, s_escena, s_total)
    para los subtítulos, y el audio con el mismo filtro que el vídeo diario."""
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    proc = subprocess.Popen([ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                             "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", silent], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    bgc = np.array([int(BG[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    t0, times, audio = 0, [], []
    for j, (fn, dur, a, lead) in enumerate(zip(frames, durs, clips[0], clips[1])):
        total = int(round(dur * FPS)); last = None
        nxt = frames[j + 1](0).astype(np.float32) if j + 1 < len(frames) else np.zeros((H, W, 3), np.float32) + bgc
        for k in range(total):
            if k < ANIM: last = fn(k / (ANIM - 1))
            fr = last.astype(np.float32)
            if k >= total - XF: al = (total - k) / (XF + 1); fr = fr * al + nxt * (1 - al)
            fr = fr.astype(np.uint8)
            if overlay: fr = overlay(fr, j, k / FPS, t0 + k / FPS)
            proc.stdin.write(fr.tobytes())
        n = int(round(total / FPS * sr)); seg = np.zeros(n, np.float32); st = int(lead * sr); seg[st:st + len(a)] = a[:n - st]
        audio.append(seg); times.append(round(t0, 2)); t0 += total / FPS
    proc.stdin.close(); proc.wait()
    full = np.clip(np.concatenate(audio), -32768, 32767).astype(np.int16)
    w = wave.open(wav, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(full.tobytes()); w.close()
    AF = f"highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=250,loudnorm=I={loud}:TP=-1.5:LRA=9"
    subprocess.run([ff, "-y", "-i", silent, "-i", wav, "-af", AF, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out],
                   check=True, stderr=subprocess.DEVNULL)
    return times, t0


# ---------- fotos con licencia libre (Wikimedia Commons; fotos.json del workflow, carpeta FOTOS_DIR) ----------
def foto_arr(archivo, W, H, oscurecer=0.0, enfoque=0.5):
    """Foto recortada a W x H (cover), oscurecida un factor y desplazable en vertical (enfoque 0 arriba, 1 abajo)."""
    d = os.environ.get("FOTOS_DIR", ""); im = Image.open(os.path.join(d, archivo)).convert("RGB")
    k = max(W / im.width, H / im.height); im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS)
    x0 = (im.width - W) // 2; y0 = int((im.height - H) * enfoque); a = np.asarray(im.crop((x0, y0, x0 + W, y0 + H))).astype(np.float32)
    return a * (1 - oscurecer)


def credito(f_):
    """Atribución corta de una foto de fotos.json: «Foto: autor · licencia · Wikimedia Commons»."""
    import json as _j
    d = os.environ.get("FOTOS_DIR", "")
    for x in _j.load(open(os.path.join(d, "fotos.json"))):
        if x.get("archivo") == f_: return f"Foto: {x['autor'] or 'autor en Wikimedia Commons'} · {x['licencia']} · Wikimedia Commons"
    return "Foto: Wikimedia Commons"


# Capturas de TradingView (decisión de Daniel, 22-dic-2026): sus condiciones permiten publicar capturas con atribución visible,
# pero no descargar datos con programas. captura_tv.py las hace en Actions; aquí se leen de CAPTURAS_DIR.
def cargar_velas(VJ, DIR):
    p = os.environ.get("VELAS", f"{DIR}/velas.json")
    if os.path.exists(p): return json.load(open(p))
    return {"series": {VJ["simbolo"]: {"velas": [], "fuente": "TradingView (capturas)"}}}


def captura_img(e):
    from PIL import Image as _I
    im = _I.open(os.path.join(os.environ.get("CAPTURAS_DIR", ""), e["captura"])).convert("RGB")
    if e.get("recorte"): im = im.crop(tuple(e["recorte"]))
    return np.asarray(im)


def dibujar_trazos(ax, e, t):
    """Líneas y rótulos propios sobre la captura, en píxeles de la imagen (ya recortada). Se dibujan poco a poco."""
    for k, l in enumerate(e.get("trazos", [])):
        b = ease((t - 0.15 - 0.12 * k) / 0.45)
        if b <= 0: continue
        x2 = l["x1"] + (l["x2"] - l["x1"]) * b; y2 = l["y1"] + (l["y2"] - l["y1"]) * b
        ax.plot([l["x1"], x2], [l["y1"], y2], color=col(l.get("color", "acc2")), lw=l.get("grosor", 5), solid_capstyle="round", ls=l.get("estilo", "-"))
    for k, r in enumerate(e.get("rotulos", [])):
        b = ease((t - 0.3 - 0.1 * k) / 0.4)
        if b <= 0: continue
        ax.text(r["x"], r["y"], r["texto"], color=col(r.get("color", "fg")), fontsize=r.get("fs", 22), weight="bold", alpha=b,
                ha=r.get("ha", "left"), va="center", bbox=dict(boxstyle="round,pad=0.35", fc=BG, ec=col(r.get("color", "fg")), alpha=0.92 * b))
