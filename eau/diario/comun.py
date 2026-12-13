"""Piezas comunes del video diario en árabe de @AIStocksUAE: fuente Noto Naskh Arabic, texto RTL con letras unidas
(arabic-reshaper + python-bidi, porque matplotlib no une ni reordena el árabe), colores de la marca, logo y locución Piper."""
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
LOGO = os.environ.get("LOGO", "/mnt/project-files/aistocksuae/logo-800x800.png")
VOICE = os.environ.get("VOICE", "/mnt/project-files/aistocksuae/pipeline/voz/ar_JO-kareem-medium.onnx")
CANAL = "https://www.youtube.com/@AIStocksUAE"
# Campaña de Daniel (8-nov-2026): hasta el 22-nov-2026 incluido (fecha de la sesión), cada video y Short pedía un comentario y la suscripción.
# Desde el 7-dic-2026 (análisis de YouTube Analytics, Daniel: «Aplica a todo») la suscripción se pide siempre, con un motivo concreto,
# en la voz del cierre del video y del Short, en la pantalla final y al principio de la descripción.
CTA_HASTA = "2026-11-22"; SUB_DESDE = "2026-12-07"
_CTA_COMENT = ("اترك لنا تعليقًا يساعدنا على تحسين القناة، واشترك ليصلك ملخص كل جلسة.",
               "اترك تعليقًا يساعدنا على تحسين القناة · واشترك في القناة",  # sin emojis: la fuente no los tiene
               "💬 اترك لنا تعليقًا: ما الذي تريد أن نضيفه أو نحسّنه؟ ملاحظاتك تساعدنا على تحسين القناة.\n🔔 اشترك في القناة ليصلك ملخص كل جلسة: " + CANAL)
_CTA_SUB = ("اشترك ليصلك بعد كل إغلاق ملخص أبوظبي ودبي ومستويات الدعم والمقاومة.",
            "اشترك: ملخص أبوظبي ودبي بعد كل إغلاق · مع الدعم والمقاومة",
            "🔔 اشترك ليصلك بعد كل إغلاق ملخص سوقي أبوظبي ودبي ومستويات الدعم والمقاومة في أقل من خمس دقائق: " + CANAL)
def cta(fecha):
    """(voz, texto en pantalla, descripción) de la llamada a la acción de esa sesión, o None."""
    f = str(fecha)
    return _CTA_COMENT if f <= CTA_HASTA else _CTA_SUB if f >= SUB_DESDE else None
cta_activa = lambda fecha: cta(fecha) is not None
# Conclusión primero (desde el 7-dic-2026): la mayoría se iba en los primeros 30 s del video largo. La primera frase es la conclusión
# del día (video.json → "conclusion"), luego lo que viene al final del video, y después la fecha y el resto de la apertura.
AVANCE = "وفي نهاية الفيديو: مستويات الدعم والمقاومة لمؤشري أبوظبي ودبي."
# Landing de herramientas del canal (Daniel, 11-dic-2026): cada descripción de YouTube lleva el enlace con UTM y el aviso de afiliado.
# Solo se nombra TradingView porque los datos del video salen de ahí; nunca en tono de recomendación. Ver eau/landing/README.md.
HERRAMIENTAS = "https://aiacciones.es/uae/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas"
HERR_LINEA = ("🛠️ الأداة التي نستخدم بياناتها في الفيديو (TradingView): " + HERRAMIENTAS +
              "\nإفصاح: رابط تسويق بالعمولة؛ قد نحصل على عمولة إذا اشتركت في خطة مدفوعة، دون أي تكلفة إضافية عليك. ليس توصية استثمارية.")
# Búsqueda en YouTube (7 % de las vistas): términos que siempre van en las etiquetas.
TAGS_BUSQUEDA = ["أسهم الإمارات اليوم", "سوق دبي المالي اليوم", "سوق أبوظبي اليوم", "مؤشر سوق دبي", "مؤشر سوق أبوظبي",
                 "تحليل الأسهم الإماراتية", "بورصة دبي", "بورصة أبوظبي"]
# Marca AI Stocks UAE: azul noche, oro, verde azulado
BG = "#071725"; FG = "#F0F4F8"; MUTED = "#96AAB9"; GOLD = "#F1CF7A"; TEAL = "#2BB3A3"; NEG = "#EF6F6C"; DIM = "#2A4A63"; BLUE = "#6FA8F5"
COLS = {"gold": GOLD, "teal": TEAL, "neg": NEG, "fg": FG, "muted": MUTED, "blue": BLUE, "acc": TEAL, "acc2": BLUE}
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


def load_logo(w):
    im = Image.open(LOGO).convert("RGBA"); h = int(im.height * w / im.width); im = im.resize((w, h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0; return a[:, :, :3] * 255.0, a[:, :, 3:4]


def with_logo(arr, lg, x, y):
    rgb, al = lg; h, w = al.shape[:2]
    reg = arr[y:y + h, x:x + w].astype(np.float32); arr[y:y + h, x:x + w] = (reg * (1 - al) + rgb * al).astype(np.uint8); return arr


# Foto de la empresa (Daniel, 13-dic-2026): biblioteca común del canal en eau/fotos/ (solo Wikimedia Commons con licencia libre y crédito).
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fotos"))
import fotos as FOTOS


def con_foto(arr, t, x, y, w, h, a=1.0):
    """Pega la foto de la empresa t (ticker) en (x, y) px, con opacidad a. Sin foto libre no hace nada."""
    p = FOTOS.foto(t, w, h) if t else None
    if p is None or a <= 0: return arr
    reg = arr[y:y + h, x:x + w].astype(np.float32); arr[y:y + h, x:x + w] = (reg * (1 - a) + p.astype(np.float32) * a).astype(np.uint8); return arr


def clean(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=16, length=0)


TTS = ["--length-scale", os.environ.get("LENGTH_SCALE", "0.8"), "--noise-scale", "0.6", "--noise-w-scale", "0.7", "--sentence-silence", "0.12"]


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
