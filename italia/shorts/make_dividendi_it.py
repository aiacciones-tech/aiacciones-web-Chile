# Short vertical (1080x1920, 45-60 s) «Dividendi della settimana» de AI Azioni Italia, presentado por Luca (presentador con IA,
# voz it-IT-DiegoNeural que genera antes italia/shorts/voz_it.py en <carpeta>/voz/<i>.mp3). Copia de make_dividendos_mx.py (México).
# Uso: python3 italia/shorts/make_dividendi_it.py italia/shorts/dividendi-<lunes>/short.json [preview]
# short.json lleva "plantilla": "dividendi"; los workflows usan entonces este render en vez de make_short_it.py.
# Escenas: gancho, pago (una por empresa que paga de lunes a viernes), lista («Ya anunciados» / «Ya pagaron»), fin.
# Foto de cada empresa (regla de Daniel, 13-dic-2026): clave "foto" = clave de italia/fotos/fotos.json; sin foto libre, sin foto.
import subprocess, os, sys, wave, json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import imageio_ffmpeg
from PIL import Image
plt.rcParams['text.parse_math'] = False
_fams = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams['font.family'] = [f for f in ("Inter Display", "Inter", "DejaVu Sans") if f in _fams] or ["DejaVu Sans"]
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "fotos"))
import fotos_it as fotos

W, H, FPS = 1080, 1920, 30
BG = "#0B101A"; FG = "#FFFFFF"; MUTED = "#A9B4C4"; VERDE = "#00A651"; VERDE_OSC = "#009246"; ROJO = "#E03A45"; ORO = "#4A9BEA"; DIM = "#2A3446"; CARD = "#18212F"  # ORO = azzurro
LOGO = os.environ.get("LOGO", os.path.join(AQUI, "..", "marca", "logo-aiazioni-italia.png"))
MINDUR, MAXDUR = 45.0, 59.5
# Zonas seguras de Shorts: arriba ~8%, abajo ~22% y franja derecha. Contenido entre y=0.25 y y=0.88.

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def fig():
    f = plt.figure(figsize=(W / 100, H / 100), dpi=100); f.patch.set_facecolor(BG); return f
def to_arr(f):
    f.canvas.draw(); a = np.asarray(f.canvas.buffer_rgba())[:, :, :3].copy(); plt.close(f); return a
def load_logo(w):
    im = Image.open(LOGO).convert("RGBA"); im = im.crop((110, 110, 690, 690))
    im = im.resize((w, w), Image.LANCZOS); a = np.asarray(im).astype(np.float32) / 255.0
    return a[:, :, :3] * 255.0, a[:, :, 3:4]
LG = load_logo(150); LGB = load_logo(220)
def with_logo(arr, lg=LG, y=165):
    rgb, al = lg; h, w = al.shape[:2]; x = (W - w) // 2
    reg = arr[y:y + h, x:x + w].astype(np.float32); arr[y:y + h, x:x + w] = (reg * (1 - al) + rgb * al).astype(np.uint8); return arr
def rect(f, x, y, w, h, c, a=1.0):
    f.patches.append(plt.Rectangle((x, y), w, h, transform=f.transFigure, color=c, alpha=a, figure=f))
def mateo(f, a, y=0.228):
    """Rótulo fijo: deja claro en pantalla que el presentador es una IA."""
    f.text(0.07, y, "● LUCA · presentatore virtuale con IA · voce sintetica", color=ORO, fontsize=24, weight="bold", alpha=a)

def banda(f, t, a, y0=0.555, y1=0.775):
    # Foto de la empresa a todo lo ancho, fundida con el fondo abajo para que el texto se lea. Sin foto, nada.
    px = fotos.foto(t, W, int(round((y1 - y0) * H))) if t else None
    if px is None: return False
    ax = f.add_axes([0, y0, 1, y1 - y0]); ax.axis("off"); ax.imshow(px, aspect="auto", alpha=a)
    g = np.zeros((px.shape[0], 1, 4)); g[:, :, :3] = [int(BG[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    g[:, 0, 3] = np.concatenate([np.linspace(0.62, 0.5, px.shape[0] // 3), np.linspace(0.5, 1.0, px.shape[0] - px.shape[0] // 3)])
    ax.imshow(g, aspect="auto", extent=(0, px.shape[1], px.shape[0], 0))
    return True
def pie_foto(f, t, a, y=0.255):
    c = fotos.credito(t) if t else ""
    if c: f.text(0.07, y, c, color=MUTED, fontsize=19, alpha=a)

def cabecera(f, e, a=1.0):
    f.text(0.07, 0.80, f"DIVIDENDI DELLA SETTIMANA · {S['rango']}", color=VERDE, fontsize=28, weight="bold", alpha=a)
    pg = [x for x in S["escenas"] if x["tipo"] == "pago"]
    if e in pg:
        i0 = pg.index(e); n = len(pg); wd = 0.80 / n
        for i in range(n): rect(f, 0.07 + i * wd, 0.785, wd - 0.012, 0.006, VERDE if i <= i0 else DIM)

def s_gancho(e, t):
    # Arranque directo (Daniel, 27-dic-2026): todo visible desde el primer fotograma, sin fundido desde negro.
    f = fig(); a = b = 1.0
    if banda(f, e.get("foto"), a, 0.33, 0.62): pie_foto(f, e.get("foto"), a, 0.30)
    f.text(0.07, 0.72, "DIVIDENDI DELLA SETTIMANA", color=VERDE, fontsize=40, weight="bold", alpha=a)
    f.text(0.07, 0.675, f"Settimana del {S['semana']}", color=ORO, fontsize=34, weight="bold", alpha=a)
    f.text(0.07, 0.56, e.get("frase", "Questa settimana paga"), color=FG, fontsize=54, alpha=a)
    fs = 150 if len(e["top"]) <= 8 else 110
    f.text(0.07, 0.465, e["top"], color=FG, fontsize=fs, weight="bold", alpha=b)
    n = e.get("n_mas", 0)
    if n:
        mas = "… e un'altra società" if n == 1 else f"… e altre {n} società"
        f.text(0.07, 0.395, mas, color=ORO, fontsize=56, weight="bold")
        f.text(0.07, 0.345, "di Piazza Affari", color=MUTED, fontsize=44)
    mateo(f, a)
    return with_logo(to_arr(f), LGB, y=140)

def s_pago(e, t):
    # Una empresa que paga esta semana: día de pago, nombre, monto(s) por acción, tipo, fecha límite de compra y de pago.
    f = fig(); a = ease(t / 0.35); b = ease((t - 0.15) / 0.4); c = ease((t - 0.3) / 0.4)
    banda(f, e.get("foto"), a); cabecera(f, e)
    f.text(0.07, 0.715, "PAGA " + e["dia"].upper(), color=FG, fontsize=60, weight="bold", alpha=a)
    fs = 96 if len(e["nombre"]) <= 14 else (80 if len(e["nombre"]) <= 16 else 62)
    f.text(0.07, 0.62, e["nombre"], color=FG, fontsize=fs, weight="bold", alpha=b)
    f.text(0.07, 0.58, e["ticker"], color=VERDE, fontsize=38, weight="bold", alpha=b)
    f.text(0.07, 0.535, "Dividendo per azione", color=MUTED, fontsize=30, alpha=c)
    ms = e["montos"]; n = len(ms); wd = 0.86 / n
    for i, m in enumerate(ms):
        x = 0.07 + i * wd
        rect(f, x, 0.40, wd - 0.02, 0.12, CARD, a=c)
        f.text(x + 0.025, 0.487, m["lab"], color=ORO if "xtraord" in m["lab"] else VERDE, fontsize=28, weight="bold", alpha=c)
        v = m["v"]; vs = 64 if len(v) <= 8 and n <= 2 else (52 if len(v) <= 11 else 44)
        f.text(x + 0.025, 0.42, v, color=FG, fontsize=vs, weight="bold", alpha=c)
    y = 0.37
    if e.get("nota"): f.text(0.07, y, e["nota"], color=FG, fontsize=32, alpha=c); y -= 0.034
    f.text(0.07, y, f"Stacco: {e['stacco']}  ·  Record date: {e['record']}", color=MUTED, fontsize=28, alpha=c)
    f.text(0.07, y - 0.028, f"Pagamento: {e['pago']}", color=MUTED, fontsize=28, alpha=c)
    f.text(0.07, 0.272, "Fonte: " + e["src"], color=MUTED, fontsize=22, alpha=c)
    pie_foto(f, e.get("foto"), c)
    mateo(f, a)
    return with_logo(to_arr(f))

def s_lista(e, t):
    # «Ya anunciados» (pagos de las semanas siguientes) o «Ya pagaron» (semana anterior). Máx. 4 filas.
    f = fig(); a = ease(t / 0.35); cabecera(f, e, a)
    f.text(0.07, 0.72, e["titulo"], color=FG, fontsize=64, weight="bold", alpha=a)
    if e.get("sub"): f.text(0.07, 0.685, e["sub"], color=ORO, fontsize=34, weight="bold", alpha=a)
    y = 0.60
    for i, it in enumerate(e["items"]):
        c = ease((t - 0.12 - i * 0.12) / 0.35)
        rect(f, 0.07, y - 0.062, 0.86, 0.085, CARD, a=c)
        px = fotos.foto(it["foto"], 163, 163) if it.get("foto") else None
        x = 0.10
        if px is not None:
            ax = f.add_axes([0.07, y - 0.062, 163 / W, 0.085]); ax.axis("off"); ax.set_zorder(2); ax.imshow(px, aspect="auto", alpha=c); x = 0.07 + 163 / W + 0.02
        f.text(x, y - 0.012, it["nombre"], color=FG, fontsize=42 if len(it["nombre"]) <= 12 else 34, weight="bold", alpha=c)
        f.text(x, y - 0.048, it["det"], color=MUTED, fontsize=26, alpha=c)
        f.text(0.90, y - 0.024, it["monto"], color=VERDE, fontsize=46 if len(it["monto"]) <= 8 else 36, weight="bold", alpha=c, ha="right")
        y -= 0.10
    f.text(0.07, 0.282, "Fonte: " + e["src"], color=MUTED, fontsize=22, alpha=a)
    if any(it.get("foto") and fotos.credito(it["foto"]) for it in e["items"]):
        f.text(0.07, 0.255, "Foto: Wikimedia Commons (autori e licenze nella descrizione)", color=MUTED, fontsize=19, alpha=a)
    mateo(f, a)
    return with_logo(to_arr(f))

def s_fin(e, t):
    f = fig(); a = ease(t / 0.45); b = ease((t - 0.2) / 0.45)
    f.text(0.07, 0.64, "Iscriviti al canale", color=FG, fontsize=78, weight="bold", alpha=a)
    f.text(0.07, 0.585, "per i dividendi di ogni settimana", color=VERDE, fontsize=38, weight="bold", alpha=a)
    f.text(0.07, 0.50, "▶ YouTube @aiazioniitalia", color=ORO, fontsize=42, weight="bold", alpha=b)
    f.text(0.07, 0.29, S["fuente"] + "\nSono dati, non una raccomandazione. AI Azioni Italia non ha posizioni.\nImporti lordi per azione, prima delle imposte.",
           color=MUTED, fontsize=23, linespacing=1.45, alpha=a)
    mateo(f, a)
    return with_logo(to_arr(f), LGB, y=140)

RND = {"gancho": s_gancho, "pago": s_pago, "lista": s_lista, "fin": s_fin}
def frame(e, t): return RND[e["tipo"]](e, t)

if __name__ == "__main__":
    SPEC = os.path.abspath(sys.argv[1]); DIR = os.path.dirname(SPEC)
    S = json.load(open(SPEC, encoding="utf-8")); E = S["escenas"]; OUT = os.path.join(DIR, S["out"])
    AUD = os.environ.get("AUD", os.path.join(DIR, "aud")); os.makedirs(AUD, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "preview":
        for i, e in enumerate(E): Image.fromarray(frame(e, 1.0)).save(os.path.join(AUD, f"div_prev_{i}.png"))
        sys.exit()
    LEAD, TAIL = 0.10, 0.30
    ff = imageio_ffmpeg.get_ffmpeg_exe(); clips = []
    for i, e in enumerate(E):
        mp = os.path.join(DIR, "voz", f"{i}.mp3"); p = os.path.join(AUD, f"div_{i}.wav")
        if not os.path.exists(mp): sys.exit(f"Falta la voz de la escena {i} ({mp}). Ejecuta antes voz_it.py.")
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", mp, "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", p], check=True)
        w = wave.open(p); sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
        nz = np.where(np.abs(a) > 300)[0]; a = a[max(nz[0] - int(0.03 * sr), 0):nz[-1] + int(0.08 * sr)]
        fi, fo = int(0.015 * sr), int(0.06 * sr); a[:fi] *= np.linspace(0, 1, fi); a[-fo:] *= np.linspace(1, 0, fo); clips.append(a)
    # Las listas se quedan un poco más en pantalla para poder leerlas.
    durs = [LEAD + len(a) / sr + TAIL + (0.6 if e["tipo"] == "lista" else 0) for a, e in zip(clips, E)]; durs[-1] += 1.2
    tot = sum(durs); print("duraciones", [round(d, 1) for d in durs], "total", round(tot, 1), flush=True)
    if tot > MAXDUR: sys.exit(f"Short demasiado largo: {tot:.1f} s (máx {MAXDUR}). Acorta las locuciones.")
    if tot < MINDUR: durs[-1] += MINDUR - tot  # el cierre se queda en pantalla hasta llegar a 45 s
    ANIM = 20; XF = 6; silent = os.path.join(AUD, "div-silent.mp4")
    proc = subprocess.Popen([ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", silent], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    audio = []; bgc = np.array([int(BG[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    for j, (e, dur, a) in enumerate(zip(E, durs, clips)):
        total = int(round(dur * FPS)); last = None
        nxt = frame(E[j + 1], 0).astype(np.float32) if j + 1 < len(E) else np.zeros((H, W, 3), np.float32) + bgc
        anim = 40 if e["tipo"] == "lista" else ANIM
        for k in range(total):
            if k < anim: last = frame(e, k / (anim - 1))
            fr = last.astype(np.float32)
            if k >= total - XF: al = (total - k) / (XF + 1); fr = fr * al + nxt * (1 - al)
            proc.stdin.write(fr.astype(np.uint8).tobytes())
        n = int(round(total / FPS * sr)); seg = np.zeros(n, np.float32); st = int(LEAD * sr); seg[st:st + len(a)] = a[:n - st]; audio.append(seg)
    proc.stdin.close(); proc.wait()
    full = np.clip(np.concatenate(audio), -32768, 32767).astype(np.int16)
    wf = os.path.join(AUD, "div-full.wav"); w = wave.open(wf, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(full.tobytes()); w.close()
    AF = "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=250,loudnorm=I=-14:TP=-1.5:LRA=9"
    subprocess.run([ff, "-y", "-i", silent, "-i", wf, "-af", AF, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", OUT], check=True, stderr=subprocess.DEVNULL)
    print("listo", OUT, round(sum(durs), 1), "s")
