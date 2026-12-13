# Short vertical (1080x1920, 45-60 s) «UAE Dividends This Week» de @UAEDividends, en inglés, presentado por Oliver (IA, voz Piper
# en_GB-northern_english_male-medium a +5%; con Azure, en-GB-RyanNeural). Pedido de Daniel del 13-dic-2026.
# Lee uaeen/dividendos/semanas/<lunes>/short.json y escribe el mp4 en spec["out"] (relativo a la carpeta del JSON).
# Uso: VOICE=<.onnx> AUD=<scratch> python3 uaeen/dividendos/make_dividendos-UAEEN.py <dir>/short.json [preview]
# Escenas: gancho, pago (una por empresa que paga de lunes a viernes), lista («Newly announced» / «Paid last week»), fin.
import subprocess, os, sys, wave, json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import imageio_ffmpeg
from PIL import Image
plt.rcParams['text.parse_math'] = False
U = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # uaeen/
sys.path.insert(0, os.path.join(U, "fotos"))
import fotos  # foto de la empresa (regla de Daniel del 13-dic-2026)

W, H, FPS = 1080, 1920, 30
# Identidad del canal: #0B1F2A / #2BB673
BG = "#0B1F2A"; FG = "#F2F5F7"; MUTED = "#8FA3B0"; ACC = "#2BB673"; ACC2 = "#5FC9F0"; NEG = "#F2A541"; DIM = "#2A4656"; CARD = "#12303F"
LOGO = os.environ.get("LOGO", os.path.join(U, "marca/logo-sin-texto-800-UAE.png"))  # fondo = BG, se pega tal cual
VOICE = os.environ.get("VOICE", "/mnt/project-files/uaeen-pipeline/voice/en_GB-northern_english_male-medium.onnx")
AUD = os.environ.get("AUD", "aud")
MINDUR, MAXDUR = 45.0, 60.0
ROTULO = "Oliver · AI virtual presenter · synthetic voice"  # rótulo fijo del presentador (Daniel, 9-dic-2026)
# Zonas seguras de Shorts: arriba ~8%, abajo ~22% y franja derecha (botones). Contenido entre y=0.24 y y=0.88.

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def fig():
    f = plt.figure(figsize=(W / 100, H / 100), dpi=100); f.patch.set_facecolor(BG); return f
def to_arr(f):
    f.canvas.draw(); a = np.asarray(f.canvas.buffer_rgba())[:, :, :3].copy(); plt.close(f); return a
def load_logo(w):
    im = Image.open(LOGO).convert("RGB"); return np.asarray(im.resize((w, int(im.height * w / im.width)), Image.LANCZOS))
LG = load_logo(140); LGB = load_logo(220)
def with_logo(arr, lg=LG, y=150):
    h, w = lg.shape[:2]; x = (W - w) // 2; arr[y:y + h, x:x + w] = lg; return arr
def rect(f, x, y, w, h, c, a=1.0):
    f.patches.append(plt.Rectangle((x, y), w, h, transform=f.transFigure, color=c, alpha=a, figure=f))
def rotulo(f, a=1.0, y=0.83):
    f.text(0.07, y, ROTULO, color=MUTED, fontsize=24, alpha=a)

def banda(f, t, a, y0=0.555, y1=0.855):
    # Foto de la empresa a todo lo ancho detrás del nombre, fundida con el fondo abajo para que el texto se lea. Sin foto, nada.
    px = fotos.foto(t, W, int(round((y1 - y0) * H))) if t else None
    if px is None: return False
    ax = f.add_axes([0, y0, 1, y1 - y0]); ax.axis("off"); ax.imshow(px, aspect="auto", alpha=a)
    g = np.zeros((px.shape[0], 1, 4)); g[:, :, :3] = [int(BG[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    g[:, 0, 3] = np.concatenate([np.linspace(0.62, 0.5, px.shape[0] // 3), np.linspace(0.5, 1.0, px.shape[0] - px.shape[0] // 3)])
    ax.imshow(g, aspect="auto", extent=(0, px.shape[1], px.shape[0], 0))
    return True
def pie_foto(f, t, a, y=0.245):
    c = fotos.credito(t) if t else ""
    if c: f.text(0.07, y, c, color=MUTED, fontsize=19, alpha=a)

def cabecera(f, e):
    f.text(0.07, 0.80, f"UAE DIVIDENDS THIS WEEK · {S['rango']}", color=ACC, fontsize=28, weight="bold")
    pg = [x for x in S["escenas"] if x["tipo"] == "pago"]
    if e in pg:
        i0 = pg.index(e); n = len(pg); wd = 0.80 / n
        for i in range(n): rect(f, 0.07 + i * wd, 0.785, wd - 0.012, 0.006, ACC if i <= i0 else DIM)

def s_gancho(e, t):
    f = fig(); a = ease(t / 0.45); b = ease((t - 0.25) / 0.45)
    rotulo(f, a, 0.79)
    if banda(f, e.get("foto"), a, 0.33, 0.62): pie_foto(f, e.get("foto"), a, 0.30)
    f.text(0.07, 0.72, "UAE DIVIDENDS THIS WEEK", color=ACC, fontsize=44, weight="bold", alpha=a)
    f.text(0.07, 0.675, S["semana"], color=ACC2, fontsize=34, weight="bold", alpha=a)
    f.text(0.07, 0.56, e.get("frase", "Paying this week:"), color=FG, fontsize=54, alpha=a)
    fs = 150 if len(e["top"]) <= 8 else (110 if len(e["top"]) <= 12 else 84)
    f.text(0.07, 0.465, e["top"], color=FG, fontsize=fs, weight="bold", alpha=b)
    n = e.get("n_mas", 0)
    if n:  # con una sola empresa no hay «and N more»
        mas = "… and 1 more company" if n == 1 else f"… and {n} more companies"
        f.text(0.07, 0.395, mas, color=NEG, fontsize=56, weight="bold", alpha=ease((t - 0.45) / 0.4))
        f.text(0.07, 0.345, "on the Dubai and Abu Dhabi exchanges", color=MUTED, fontsize=36, alpha=ease((t - 0.45) / 0.4))
    return with_logo(to_arr(f), LGB, y=130)

def s_pago(e, t):
    # Una empresa que paga esta semana: día de pago, nombre, importe por acción, tipo, fecha límite para tener derecho y pago.
    f = fig(); a = ease(t / 0.35); b = ease((t - 0.15) / 0.4); c = ease((t - 0.3) / 0.4)
    banda(f, e.get("foto"), a); cabecera(f, e); rotulo(f, a)
    f.text(0.07, 0.715, "PAID ON " + e["dia"].upper(), color=FG, fontsize=60, weight="bold", alpha=a)
    ln = len(e["nombre"]); fs = 96 if ln <= 14 else (80 if ln <= 17 else (64 if ln <= 21 else 50))
    f.text(0.07, 0.62, e["nombre"], color=FG, fontsize=fs, weight="bold", alpha=b)
    f.text(0.07, 0.58, e["ticker"], color=ACC, fontsize=38, weight="bold", alpha=b)
    f.text(0.07, 0.535, "Dividend per share", color=MUTED, fontsize=30, alpha=c)
    ms = e["montos"]; n = len(ms); wd = 0.86 / n
    for i, m in enumerate(ms):
        x = 0.07 + i * wd
        rect(f, x, 0.40, wd - 0.02, 0.12, CARD, a=c)
        f.text(x + 0.025, 0.487, m["lab"], color=NEG if "pecial" in m["lab"] else ACC2, fontsize=28, weight="bold", alpha=c)
        v = m["v"]; vs = 64 if len(v) <= 9 and n <= 2 else (52 if len(v) <= 12 else 44)
        f.text(x + 0.025, 0.42, v, color=FG, fontsize=vs, weight="bold", alpha=c)
    y = 0.36
    if e.get("nota"): f.text(0.07, y, e["nota"], color=FG, fontsize=32, alpha=c); y -= 0.035
    f.text(0.07, y, f"Last day to buy: {e['limite']}  ·  Paid: {e['pago']}", color=MUTED, fontsize=28, alpha=c)
    f.text(0.07, 0.27, "Sources: " + e["src"], color=MUTED, fontsize=23, alpha=c)
    pie_foto(f, e.get("foto"), c)
    return with_logo(to_arr(f))

def s_lista(e, t):
    # Lista corta: «Newly announced» (pagos de semanas siguientes) o «Paid last week».
    f = fig(); a = ease(t / 0.35); rotulo(f, a)
    f.text(0.07, 0.80, f"UAE DIVIDENDS THIS WEEK · {S['rango']}", color=ACC, fontsize=28, weight="bold", alpha=a)
    f.text(0.07, 0.72, e["titulo"], color=FG, fontsize=64, weight="bold", alpha=a)
    if e.get("sub"): f.text(0.07, 0.685, e["sub"], color=ACC2, fontsize=34, weight="bold", alpha=a)
    y = 0.60
    for i, it in enumerate(e["items"]):
        c = ease((t - 0.12 - i * 0.12) / 0.35)
        rect(f, 0.07, y - 0.062, 0.86, 0.085, CARD, a=c)
        px = fotos.foto(it["foto"], 163, 163) if it.get("foto") else None
        x = 0.10
        if px is not None:
            ax = f.add_axes([0.07, y - 0.062, 163 / W, 0.085]); ax.axis("off"); ax.set_zorder(2); ax.imshow(px, aspect="auto", alpha=c); x = 0.07 + 163 / W + 0.02
        f.text(x, y - 0.012, it["nombre"], color=FG, fontsize=42 if len(it["nombre"]) <= 14 else 34, weight="bold", alpha=c)
        f.text(x, y - 0.048, it["det"], color=MUTED, fontsize=26, alpha=c)
        f.text(0.90, y - 0.024, it["monto"], color=ACC, fontsize=46 if len(it["monto"]) <= 8 else 36, weight="bold", alpha=c, ha="right")
        y -= 0.10
    f.text(0.07, 0.27, "Sources: " + e["src"], color=MUTED, fontsize=23, alpha=a)
    if any(it.get("foto") and fotos.credito(it["foto"]) for it in e["items"]):
        f.text(0.07, 0.245, "Photos: Wikimedia Commons (authors and licences in the description)", color=MUTED, fontsize=19, alpha=a)
    return with_logo(to_arr(f))

def s_fin(e, t):
    f = fig(); a = ease(t / 0.45); b = ease((t - 0.2) / 0.45); rotulo(f, a, 0.79)
    f.text(0.07, 0.64, "Follow the channel", color=FG, fontsize=72, weight="bold", alpha=a)
    f.text(0.07, 0.585, "for UAE dividends every Sunday", color=ACC, fontsize=40, weight="bold", alpha=a)
    f.text(0.07, 0.50, "▶ YouTube @UAEDividends", color=ACC2, fontsize=42, weight="bold", alpha=b)
    f.text(0.07, 0.27, S["fuente"] + "\nInformation only, not investment advice.\nGross amounts per share in AED.",
           color=MUTED, fontsize=23, linespacing=1.45, alpha=a)
    return with_logo(to_arr(f), LGB, y=130)

RND = {"gancho": s_gancho, "pago": s_pago, "lista": s_lista, "fin": s_fin}
def frame(e, t): return RND[e["tipo"]](e, t)

def tts(texto, p):
    # Piper a +5% (length_scale 0.95, elección de Daniel del 9-dic-2026). Acepta tanto el CLI nuevo (piper-tts >= 1.3) como el antiguo.
    subprocess.run([sys.executable, "-m", "piper", "-m", VOICE, "-f", p, "--length-scale", "0.95", "--sentence-silence", "0.1"],
                   input=(texto + "\n").encode(), check=True, stderr=subprocess.DEVNULL)

if __name__ == "__main__":
    S = json.load(open(sys.argv[1], encoding="utf-8")); E = S["escenas"]
    S["out"] = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), S["out"]); os.makedirs(AUD, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "preview":
        for i, e in enumerate(E): Image.fromarray(frame(e, 1.0)).save(os.path.join(AUD, f"div_prev_{i}.png"))
        sys.exit()
    LEAD, TAIL = 0.10, 0.30
    clips = []
    for i, e in enumerate(E):
        p = os.path.join(AUD, f"div_{i}.wav"); tts(e["voz"], p)
        w = wave.open(p); sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)
        nz = np.where(np.abs(a) > 300)[0]; a = a[max(nz[0] - int(0.03 * sr), 0):nz[-1] + int(0.08 * sr)]
        fi, fo = int(0.015 * sr), int(0.06 * sr); a[:fi] *= np.linspace(0, 1, fi); a[-fo:] *= np.linspace(1, 0, fo); clips.append(a)
    # Las listas se quedan un poco más en pantalla para poder leerlas.
    durs = [LEAD + len(a) / sr + TAIL + (0.6 if e["tipo"] == "lista" else 0) for a, e in zip(clips, E)]; durs[-1] += 1.2
    tot = sum(durs); print("duraciones", [round(d, 1) for d in durs], "total", round(tot, 1))
    if tot > MAXDUR: sys.exit(f"Short demasiado largo: {tot:.1f} s (máx {MAXDUR}). Acorta las locuciones.")
    if tot < MINDUR: durs[-1] += MINDUR - tot  # el cierre se queda en pantalla hasta llegar a 45 s
    ANIM = 20; XF = 6; ff = imageio_ffmpeg.get_ffmpeg_exe(); silent = os.path.join(AUD, "div-silent.mp4")
    proc = subprocess.Popen([ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "medium", silent], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    audio = []; bgc = np.array([int(BG[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    for j, (e, dur, a) in enumerate(zip(E, durs, clips)):
        total = int(round(dur * FPS)); last = None
        nxt = frame(E[j + 1], 0).astype(np.float32) if j + 1 < len(E) else np.zeros((H, W, 3), np.float32) + bgc
        anim = 40 if e["tipo"] == "lista" else ANIM  # las filas de la lista entran una a una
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
    subprocess.run([ff, "-y", "-i", silent, "-i", wf, "-af", AF, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", S["out"]], check=True, stderr=subprocess.DEVNULL)
    print("listo", S["out"], round(sum(durs), 1), "s")
