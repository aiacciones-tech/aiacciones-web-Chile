"""Shared pieces of the weekly Arabic lesson series «التحليل الفني ببساطة» of @BahrainAIStocks (bahrain/educativo/), adapted from
saudi/educativo/comun_leccion.py: Piper voice sentence by sentence (the channel's voice, ar_JO-kareem), subtitles and render() with overlay.
Brand, colours, ar(), logo and Piper settings come from bahrain/daily-bahrain/common-bahrain.py. Load with load("lesson-common-bahrain")."""
import os, re, sys, subprocess, wave, hashlib, importlib.util, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); DAILY = os.path.join(HERE, "..", "daily-bahrain")


def load(name, folder=None):
    """Imports a module whose file name has hyphens (repo rule: English names ending in -bahrain)."""
    p = os.path.join(folder or HERE, name + ".py"); s = importlib.util.spec_from_file_location(name.replace("-", "_"), p)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


_C = load("common-bahrain", DAILY)
globals().update({k: v for k, v in vars(_C).items() if not k.startswith("__")})
MESES = load("technical-bahrain", DAILY).MESES

MARCA = "Bahrain AI Stocks"
SERIE = "التحليل الفني ببساطة"
DIA = "سبت"  # one lesson every Saturday (Bahrain Bourse closed, no daily video)
# In the voice, Latin names are written in Arabic letters so Piper reads them; the subtitles show them in their original form.
LATINO = {"بحرين إيه آي ستوكس": "Bahrain AI Stocks"}
sub_pantalla = lambda s: [s := s.replace(a, b) for a, b in LATINO.items()][-1]
PANEL = "#2A1218"; BANDA = (0x5A, 0x0A, 0x16); CAJA = np.array([24, 8, 12], np.float32)
MAX_PALABRAS = 16  # a longer sentence is cut at the comma nearest the middle, so the subtitle fits in two lines


def frases(texto):
    out = []
    for f in re.split(r"(?<=[.!?؟])\s+", " ".join(str(texto).split())):
        if not f.strip(): continue
        pend = [f.strip()]
        while pend:
            x = pend.pop(0); w = x.split()
            if len(w) <= MAX_PALABRAS: out.append(x); continue
            comas = [i for i, p in enumerate(w[:-1]) if p.endswith(("،", ",", "؛", ";", ":")) and 3 <= i < len(w) - 3]
            i = min(comas, key=lambda i: abs(i - len(w) / 2)) if comas else len(w) // 2
            pend[:0] = [" ".join(w[:i + 1]), " ".join(w[i + 1:])]
    return out


def clave(frase):
    return hashlib.sha1(("piper|" + " ".join(TTS) + "|" + " ".join(str(frase).split())).encode()).hexdigest()[:16]


def voz_frases(texto, wav_dir, gap=0.28):
    """Piper voice sentence by sentence (cached by sentence in wav_dir), for the subtitles. Returns (samples, sr, [(start, end, sentence)])."""
    F = frases(texto); trozos, sr = [], None
    for x in F:
        p = os.path.join(wav_dir, f"piper_{clave(x)}.wav")
        if not os.path.exists(p):
            subprocess.run(["python3", "-m", "piper", "-m", VOICE, "-f", p] + TTS, input=(x + "\n").encode(), check=True, capture_output=True)
        w = wave.open(p); sr = w.getframerate(); trozos.append(np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32))
    out, marcas, t = [], [], 0.0
    for x, a in zip(F, trozos):
        nz = np.where(np.abs(a) > 300)[0]
        if len(nz): a = a[max(nz[0] - int(0.03 * sr), 0):nz[-1] + int(0.08 * sr)].copy()
        fi, fo = min(int(0.015 * sr), len(a)), min(int(0.06 * sr), len(a))
        a[:fi] *= np.linspace(0, 1, fi); a[len(a) - fo:] *= np.linspace(1, 0, fo)
        marcas.append((round(t, 3), round(t + len(a) / sr, 3), x)); out += [a, np.zeros(int(gap * sr), np.float32)]; t += len(a) / sr + gap
    return np.concatenate(out[:-1]), sr, marcas


def sma(cierres, n):
    """Simple moving average of n sessions over the closes (NaN until there are n closes). Computed by the channel («محسوب»)."""
    c = np.asarray(cierres, dtype=float); o = np.full(len(c), np.nan)
    if len(c) >= n: o[n - 1:] = np.convolve(c, np.ones(n) / n, "valid")
    return o


COL_MEDIAS = {20: "#C792EA", 50: "#6FB6F5", 100: "#F2A65A", 200: "#E3C45E"}


def medias_rango(velas, V, medias):
    """For each moving average of a scene ({n, texto?, color?}), its values on the candles V (a contiguous slice of velas)."""
    if not medias: return []
    i0 = next(k for k, v in enumerate(velas) if v["t"] == V[0]["t"]); c = [v["c"] for v in velas]
    out = []
    for m in medias:
        n = m["n"] if isinstance(m, dict) else int(m); m = m if isinstance(m, dict) else {}
        out.append({"n": n, "texto": m.get("texto", f"متوسط {n} جلسة"), "color": col(m.get("color", COL_MEDIAS.get(n, "#9DB5AA"))),
                    "y": sma(c, n)[i0:i0 + len(V)]})
    return out


def tira_texto(s, color, fs, H, w="bold"):
    """RGBA image of one line of text (Arabic, joined letters, RTL) cut to its width, for the subtitles."""
    W_ = max(400, int(len(str(s)) * fs * 1.2) + 160)
    f = plt.figure(figsize=(W_ / 100, H / 100), dpi=100); f.patch.set_alpha(0)
    f.text(0.5, 0.5, ar(s), color=color, fontsize=fs, weight=w, ha="center", va="center")
    f.canvas.draw(); a = np.asarray(f.canvas.buffer_rgba()).copy(); plt.close(f)
    cols = np.where(a[:, :, 3].max(axis=0) > 0)[0]
    return a[:, max(cols[0] - 4, 0):cols[-1] + 5] if len(cols) else a[:, :10]


def pegar(arr, rgba, x, y):
    h, w = rgba.shape[:2]; W_ = arr.shape[1]; x0, x1 = max(x, 0), min(x + w, W_)
    if x1 <= x0: return arr
    src = rgba[:, x0 - x:x1 - x].astype(np.float32); al = src[:, :, 3:4] / 255.0
    reg = arr[y:y + h, x0:x1].astype(np.float32); arr[y:y + h, x0:x1] = (reg * (1 - al) + src[:, :, :3] * al).astype(np.uint8)
    return arr


def partir(s, n):
    L, cur = [], ""
    for wd in s.split():
        if cur and len(cur) + 1 + len(wd) > n: L.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    return L + ([cur] if cur else [])


def render(frames, durs, clips, sr, W, H, FPS, out, silent, wav, loud=-16, ANIM=30, XF=8, overlay=None):
    """Writes the mp4: frames are functions t->array (animated during the first ANIM frames), crossfade XF, voice clips with lead-in,
    overlay(frame, scene, second_in_scene, second_total) for the subtitles. Returns the start time of each scene and the total."""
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


def lineas_rango(velas, V, lineas):
    """Trend and channel lines of a scene, on the candles V (a contiguous slice of velas).
    Each line: {p1: [date, price], p2: [date, price] | paralela: <index of another line>, texto, color, desde?, hasta?, ls?}.
    The slope is per session (candle), not per calendar day; the line is drawn from «desde» (default p1) to «hasta» (default the end)."""
    import datetime as dt
    fv = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).date().isoformat()
    gi = {fv(v["t"]): k for k, v in enumerate(velas)}; i0 = gi[fv(V[0]["t"])]; g = np.arange(i0, i0 + len(V))
    fechas = np.array([fv(v["t"]) for v in V]); out = []
    for L in lineas:
        g1, y1 = gi[L["p1"][0]], float(L["p1"][1])
        if "paralela" in L: m = out[L["paralela"]]["m"]
        else: m = (float(L["p2"][1]) - y1) / (gi[L["p2"][0]] - g1)
        y = y1 + m * (g - g1)
        y[(fechas < L.get("desde", L["p1"][0])) | (fechas > L.get("hasta", "9999"))] = np.nan
        out.append({"m": m, "y": y, "texto": L.get("texto", ""), "color": col(L.get("color", "gold")), "ls": L.get("ls", "-")})
    return out


def fmt_vol(x):
    """Shares traded, in Arabic words for the screen: 382 ألف / 2.23 مليون."""
    if x >= 1e6: return (f"{x / 1e6:.2f}".rstrip("0").rstrip(".")) + " مليون"
    return f"{round(x / 1e3):,}" + " ألف"


def panel_volumen(av, V, cfg, rev, cols, ar, gold, fg, bg, fs=16, wd=0.7, x_lab=None, alpha=1.0):
    """Volume panel of a volume lesson (lesson 4…) in the axes av, for the candles V (bars coloured like the candles).
    cfg = {"tope": shares at which bars are cut, so a single very large deal does not flatten the other bars (cut bars get a ▲),
           "ref": [{"valor": shares, "texto": …}] dashed reference lines (e.g. a typical session = median of the previous sessions),
           "marcas": [{"fecha": "YYYY-MM-DD", "texto": …}] circles on bars with their text}."""
    import datetime as _dt
    vv = np.array([v["v"] or 0 for v in V], float); n = len(V); xs = np.arange(n)
    top = float(cfg.get("tope") or vv.max()); h = top * 1.32
    av.bar(xs[:rev], np.minimum(vv, top)[:rev], color=cols[:rev], width=wd, alpha=0.85)
    cut = [j for j in range(rev) if vv[j] > top]
    if cut: av.plot(cut, [top * 1.06] * len(cut), "^", color=fg, ms=fs * 0.55, alpha=alpha)
    xl = n * 0.99 if x_lab is None else x_lab
    for r in cfg.get("ref", []):
        av.axhline(r["valor"], color=gold, lw=1.8, ls="--", alpha=0.9 * alpha)
        av.text(xl, r["valor"] + top * 0.04, ar(r["texto"]), color=gold, fontsize=fs, weight="bold", ha="right", va="bottom", alpha=alpha,
                bbox=dict(boxstyle="round,pad=0.15", fc=bg, ec="none", alpha=0.75 * alpha))
    idx = {_dt.datetime.fromtimestamp(v["t"], _dt.timezone.utc).date().isoformat(): j for j, v in enumerate(V)}
    for m in cfg.get("marcas", []):
        j = idx.get(m["fecha"])
        if j is None or j >= rev: continue
        y = min(vv[j], top); av.plot([j], [y], marker="o", ms=fs * 1.1, mfc="none", mec=fg, mew=2.6, alpha=alpha)
        if m.get("texto"):
            ha = "left" if j < n * 0.5 else "right"; dx = n * 0.025 * (1 if ha == "left" else -1)
            av.text(j + dx, min(y + top * 0.12, top * 1.22), ar(m["texto"]), color=fg, fontsize=fs, weight="bold", ha=ha, va="center", alpha=alpha,
                    bbox=dict(boxstyle="round,pad=0.2", fc=bg, ec="none", alpha=0.8 * alpha))
    av.set_ylim(0, h); av.set_xlim(-1, n + 1); av.set_yticks([])
    return av


def rsi(cierres, n=14):
    """Wilder's RSI of the closes (None for the first n sessions)."""
    out = [None] * len(cierres)
    if len(cierres) <= n: return out
    g = sum(max(cierres[i] - cierres[i - 1], 0) for i in range(1, n + 1)) / n
    l = sum(max(cierres[i - 1] - cierres[i], 0) for i in range(1, n + 1)) / n
    out[n] = 100.0 if l == 0 else 100 - 100 / (1 + g / l)
    for i in range(n + 1, len(cierres)):
        d = cierres[i] - cierres[i - 1]; g = (g * (n - 1) + max(d, 0)) / n; l = (l * (n - 1) + max(-d, 0)) / n
        out[i] = 100.0 if l == 0 else 100 - 100 / (1 + g / l)
    return out


def panel_rsi(av, velas, V, cfg, rev, ar, gold, fg, bg, teal, neg, muted, fs=16, x_lab=None, alpha=1.0):
    """RSI panel of the RSI lesson (lesson 5…) in the axes av, under the candles V (a contiguous slice of velas; RSI computed on all of velas).
    cfg = {"n": 14, "marcas": [{"fecha": "YYYY-MM-DD", "texto": …}]}: line, 70/30 bands, circles with text. Returns the RSI values on V."""
    import datetime as _dt
    n_ = int(cfg.get("n", 14)); i0 = next(k for k, v in enumerate(velas) if v["t"] == V[0]["t"])
    y = np.array([np.nan if x is None else x for x in rsi([v["c"] for v in velas], n_)[i0:i0 + len(V)]], float); n = len(V); xs = np.arange(n)
    av.axhspan(70, 100, color=neg, alpha=0.13 * alpha, lw=0); av.axhspan(0, 30, color=teal, alpha=0.13 * alpha, lw=0)
    for lv in (70, 30): av.axhline(lv, color=muted, lw=1.2, ls="--", alpha=0.8 * alpha)
    av.axhline(50, color=muted, lw=0.8, ls=":", alpha=0.6 * alpha)
    av.plot(xs[:rev], y[:rev], color=gold, lw=2.4, alpha=alpha)
    xl = n * 0.99 if x_lab is None else x_lab
    av.text(xl, 85, ar("تشبع شرائي") + " 70+", color=neg, fontsize=fs, weight="bold", ha="right", va="center", alpha=alpha)
    av.text(xl, 15, ar("تشبع بيعي") + " 30-", color=teal, fontsize=fs, weight="bold", ha="right", va="center", alpha=alpha)
    idx = {_dt.datetime.fromtimestamp(v["t"], _dt.timezone.utc).date().isoformat(): j for j, v in enumerate(V)}
    for m in cfg.get("marcas", []):
        j = idx.get(m["fecha"])
        if j is None or j >= rev or np.isnan(y[j]): continue
        av.plot([j], [y[j]], marker="o", ms=fs * 1.0, mfc="none", mec=fg, mew=2.4, alpha=alpha)
        if m.get("texto"):
            arriba = y[j] < 50; ha = "left" if j < n * 0.6 else "right"; dx = n * 0.03 * (1 if ha == "left" else -1)
            av.text(j + dx, y[j] + (24 if arriba else -22), ar(m["texto"]), color=fg, fontsize=fs, weight="bold", ha=ha, va="center", alpha=alpha,
                    bbox=dict(boxstyle="round,pad=0.2", fc=bg, ec="none", alpha=0.8 * alpha))
    av.set_ylim(0, 100); av.set_xlim(-1, n + 1); av.set_yticks([30, 50, 70]); av.tick_params(labelsize=fs - 2, colors=muted)
    return y


def ema(x, n):
    k = 2 / (n + 1); o = [x[0]]
    for v in x[1:]: o.append(o[-1] + k * (v - o[-1]))
    return o


def macd(cierres, rapida=12, lenta=26, senal=9):
    """MACD line (EMA fast − EMA slow), signal line (EMA of the MACD) and histogram (MACD − signal)."""
    m = [a - b for a, b in zip(ema(cierres, rapida), ema(cierres, lenta))]; s = ema(m, senal)
    return m, s, [a - b for a, b in zip(m, s)]


def panel_macd(av, velas, V, cfg, rev, ar, gold, fg, bg, teal, neg, blue, muted, fs=16, x_lab=None, alpha=1.0):
    """MACD panel of the MACD lesson (lesson 6…) under the candles V (a contiguous slice of velas; computed on all of velas).
    cfg = {"rapida": 12, "lenta": 26, "senal": 9, "marcas": [{"fecha": "YYYY-MM-DD", "texto": …}]}: histogram bars, MACD line (blue),
    signal line (gold), zero line, circles on the MACD line with their text."""
    import datetime as _dt
    i0 = next(k for k, v in enumerate(velas) if v["t"] == V[0]["t"]); n = len(V); xs = np.arange(n)
    m, s, h = (np.array(a[i0:i0 + n], float) for a in macd([v["c"] for v in velas], cfg.get("rapida", 12), cfg.get("lenta", 26), cfg.get("senal", 9)))
    lim = max(np.abs(m).max(), np.abs(s).max(), np.abs(h).max()) * 1.35
    av.bar(xs[:rev], h[:rev], color=[teal if q >= 0 else neg for q in h[:rev]], width=0.75, alpha=0.55 * alpha)
    av.axhline(0, color=muted, lw=1.0, ls="--", alpha=0.8 * alpha)
    av.plot(xs[:rev], m[:rev], color=blue, lw=2.4, alpha=alpha); av.plot(xs[:rev], s[:rev], color=gold, lw=2.2, alpha=alpha)
    xl = n * 0.99 if x_lab is None else x_lab
    bb = dict(boxstyle="round,pad=0.15", fc=bg, ec="none", alpha=0.85 * alpha)  # legend stays readable over the lines
    if ar("خط الماكد"):  # the thumbnail passes ar=lambda: "" to hide the legend
      av.text(xl, lim * 0.72, ar("خط الماكد") + "  ━━", color=blue, fontsize=fs, weight="bold", ha="right", va="center", alpha=alpha, bbox=bb, zorder=6)
      av.text(xl, lim * 0.40, ar("خط الإشارة") + "  ━━", color=gold, fontsize=fs, weight="bold", ha="right", va="center", alpha=alpha, bbox=bb, zorder=6)
      av.text(xl, -lim * 0.55, ar("الأعمدة = الفرق بينهما"), color=muted, fontsize=fs - 1, weight="bold", ha="right", va="center", alpha=alpha, bbox=bb, zorder=6)
    idx = {_dt.datetime.fromtimestamp(v["t"], _dt.timezone.utc).date().isoformat(): j for j, v in enumerate(V)}
    for q in cfg.get("marcas", []):
        j = idx.get(q["fecha"])
        if j is None or j >= rev: continue
        av.plot([j], [m[j]], marker="o", ms=fs * 0.95, mfc="none", mec=fg, mew=2.4, alpha=alpha)
        if q.get("texto"):
            arriba = q.get("arriba", m[j] < 0); dy = lim * 0.42 * (1 if arriba else -1)
            av.text(j, max(min(m[j] + dy, lim * 0.9), -lim * 0.9), ar(q["texto"]), color=fg, fontsize=fs, weight="bold", ha="center", va="center", alpha=alpha,
                    bbox=dict(boxstyle="round,pad=0.2", fc=bg, ec="none", alpha=0.8 * alpha), zorder=7)
    av.set_ylim(-lim, lim); av.set_xlim(-1, n + 1); av.set_yticks([])
    return m, s, h
