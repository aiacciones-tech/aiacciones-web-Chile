"""Common pieces of the daily Arabic video of @BahrainAIStocks (Bahrain AI Stocks): Noto Naskh Arabic font, right-to-left text with joined letters
(arabic-reshaper; python-bidi only for matplotlib < 3.11), brand colours, logo and Piper voice."""
import os, subprocess, wave, textwrap, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
for w in (400, 700):
    font_manager.fontManager.addfont(os.path.join(HERE, "fonts", f"NotoNaskhArabic-{w}.ttf"))
plt.rcParams.update({"font.family": ["Noto Naskh Arabic", "DejaVu Sans"], "text.parse_math": False, "axes.unicode_minus": False})
LOGO = os.environ.get("LOGO", "/mnt/project-files/bahrain-pipeline/kits/avatar-bahrain.png")
VOICE = os.environ.get("VOICE", "/mnt/project-files/bahrain-pipeline/voice/ar_JO-kareem-medium.onnx")
CANAL = "https://www.youtube.com/@BahrainAIStocks"
CANAL_CORTO = "youtube.com/@BahrainAIStocks"
# Daniel (8-nov-2026): for two weeks, every video and Short asks viewers to comment and to subscribe (voice, end screen and
# description). From 23-nov the normal ending comes back by itself.
CTA_HASTA = "2026-11-22"
CTA_VOZ = "شاركنا رأيك في التعليقات لنطوّر القناة، ولا تنسَ الاشتراك."
CTA_VOZ_CORTO = "اكتب لنا تعليقًا، واشترك في القناة."
CTA_TXT = "شاركنا رأيك في التعليقات لنطوّر القناة · اشترك"
CTA_DESC = "💬 شاركنا رأيك في التعليقات: ما الذي تريد أن نضيفه أو نحسّنه في الملخص اليومي؟ تعليقك يساعدنا على تطوير القناة.\n🔔 اشترك في القناة لتصلك الملخصات بعد إغلاق كل جلسة: "


def cta_activa(fecha=None):
    """True until CTA_HASTA. fecha: 'YYYY-MM-DD' or date (session date); by default, today in Manama (UTC+3)."""
    import datetime as _dt
    if fecha is None: fecha = (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(hours=3)).date()
    return str(fecha) <= CTA_HASTA
# Bahrain AI Stocks brand: Bahrain red #C2152F and white. BAND = red band (white text on it, e.g. the session date);
# GOLD = pale rose for kickers and accents; gains in green, losses in coral so they are not confused with the brand red.
BG = "#160A0D"; FG = "#F7F2F3"; MUTED = "#C3A9AE"; GOLD = "#F6B9C3"; BAND = "#C2152F"; TEAL = "#2FBF71"; NEG = "#FF7A6B"; DIM = "#4A2830"; BLUE = "#7DB8F2"
COLS = {"band": BAND, "gold": GOLD, "teal": TEAL, "neg": NEG, "fg": FG, "muted": MUTED, "blue": BLUE, "acc": TEAL, "acc2": BLUE}
col = lambda c: COLS.get(c, c)


# matplotlib 3.11+ ya ordena el texto de derecha a izquierda (libraqm); en versiones anteriores lo hace python-bidi.
# arabic-reshaper une las letras siempre (formas de presentación), lo que funciona en las dos.
BIDI_NATIVO = tuple(int(x) for x in matplotlib.__version__.split(".")[:2]) >= (3, 11)


def ar(s, ancho=None):
    """Texto árabe listo para matplotlib: letras unidas (reshaper) y orden visual de derecha a izquierda (bidi), línea a línea."""
    out = []
    for l in str(s).split("\n"):
        partes = textwrap.wrap(l, ancho) if ancho and len(l) > ancho else [l]
        out += [p if BIDI_NATIVO else get_display(p) for p in (arabic_reshaper.reshape(x) for x in partes)]
    return "\n".join(out)


num = lambda v, d=2: f"{v:,.{d}f}"
pct = lambda v, d=2: f"{v:+.{d}f}%"
ease = lambda t: 1 - (1 - min(max(t, 0), 1)) ** 3


def fig(W, H):
    f = plt.figure(figsize=(W / 100, H / 100), dpi=100); f.patch.set_facecolor(BG); return f


def to_arr(f):
    f.canvas.draw(); a = np.asarray(f.canvas.buffer_rgba())[:, :, :3].copy(); plt.close(f); return a


def logo_img(w):
    """The square avatar cut into a circle (white ring), RGBA of w x w."""
    from PIL import ImageDraw
    im = Image.open(LOGO).convert("RGBA").resize((w, w), Image.LANCZOS)
    m = Image.new("L", (w * 4, w * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, w * 4 - 1, w * 4 - 1), fill=255)
    im.putalpha(m.resize((w, w), Image.LANCZOS)); return im


def load_logo(w):
    im = logo_img(w); h = w
    a = np.asarray(im).astype(np.float32) / 255.0; return a[:, :, :3] * 255.0, a[:, :, 3:4]


def with_logo(arr, lg, x, y):
    rgb, al = lg; h, w = al.shape[:2]
    reg = arr[y:y + h, x:x + w].astype(np.float32); arr[y:y + h, x:x + w] = (reg * (1 - al) + rgb * al).astype(np.uint8); return arr


def clean(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=16, length=0)


TTS = ["--length-scale", os.environ.get("LENGTH_SCALE", "0.76"), "--noise-scale", "0.6", "--noise-w-scale", "0.7", "--sentence-silence", "0.12"]


def voz(texto, wav):
    """Locución Piper ar_JO-kareem (piper-tts 1.8+ pone la vocalización/tashkeel). Devuelve (muestras recortadas, sr)."""
    subprocess.run(["python3", "-m", "piper", "-m", VOICE, "-f", wav] + TTS, input=(texto + "\n").encode(), check=True, capture_output=True)
    w = wave.open(wav); sr = w.getframerate()
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
    nz = np.where(np.abs(a) > 300)[0]; a = a[max(nz[0] - int(0.03 * sr), 0):nz[-1] + int(0.08 * sr)]
    fi, fo = int(0.015 * sr), int(0.06 * sr); a[:fi] *= np.linspace(0, 1, fi); a[-fo:] *= np.linspace(1, 0, fo)
    return a, sr


def render(frames, durs, clips, sr, W, H, FPS, out, silent, wav, loud=-16, ANIM=30, XF=8):
    """frames: lista de funciones t->array; durs en segundos; clips de audio. Escribe el mp4 con voz y devuelve los tiempos de inicio."""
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
            proc.stdin.write(fr.astype(np.uint8).tobytes())
        n = int(round(total / FPS * sr)); seg = np.zeros(n, np.float32); st = int(lead * sr); seg[st:st + len(a)] = a[:n - st]
        audio.append(seg); times.append(round(t0, 2)); t0 += total / FPS
    proc.stdin.close(); proc.wait()
    full = np.clip(np.concatenate(audio), -32768, 32767).astype(np.int16)
    w = wave.open(wav, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(full.tobytes()); w.close()
    AF = f"highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=250,loudnorm=I={loud}:TP=-1.5:LRA=9"
    subprocess.run([ff, "-y", "-i", silent, "-i", wav, "-af", AF, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out],
                   check=True, stderr=subprocess.DEVNULL)
    return times, t0

# Affiliate tools landing (Daniel, 11-dic-2026, permanent): every new video description of this channel carries this line,
# with the affiliate disclosure. Mention TradingView in the video only when a figure came from it, never as a recommendation.
HERRAMIENTAS_URL = "https://aiacciones.es/bahrain/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas"
HERRAMIENTAS_DESC = ("أدوات الرسوم البيانية والبيانات التي نستخدمها (TradingView): " + HERRAMIENTAS_URL +
                     "\nإفصاح: رابط تابع (إحالة)، قد نحصل على عمولة إذا اشتركت عبره دون أي تكلفة إضافية عليك. ليس توصية استثمارية.")
