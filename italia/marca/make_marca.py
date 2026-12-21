# Kit de marca de AI Azioni Italia: logo (800x800), foto de perfil (800x800), banner de YouTube (2560x1440) e imagen de bienvenida
# para redes (1080x1350). Misma familia que los demás canales (cuadrado redondeado, barras, flecha), con la bandera italiana
# (verde #009246, blanco, rojo #CE2B37) y el azzurro como color de acento para no confundirse con México (que usa oro).
# uso: python3 italia/marca/make_marca.py   (escribe los PNG en italia/marca/)
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
BG = (11, 16, 26); VERDE = (0, 146, 70); BIANCO = (244, 245, 240); ROSSO = (206, 43, 55); AZZURRO = (46, 134, 222)
MUTED = (169, 180, 196)
SS = 4  # supermuestreo


def fuente(peso, tam):
    for f in (f"/usr/share/fonts/opentype/inter/InterDisplay-{peso}.otf", f"/usr/share/fonts/opentype/inter/Inter-{peso}.otf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def simbolo(d, cx, cy, s, borde=True):
    """Dibuja el símbolo centrado en (cx, cy) con lado s (en píxeles ya supermuestreados)."""
    h = s / 2
    if borde:
        d.rounded_rectangle((cx - h, cy - h, cx + h, cy + h), radius=s * 0.2, outline=VERDE, width=int(s * 0.034))
    # tres barras tricolor ascendentes, con la base común
    bw = s * 0.155; gap = s * 0.075; base = cy + s * 0.30
    x0 = cx - (3 * bw + 2 * gap) / 2
    alturas = (0.27, 0.40, 0.53)
    for i, (c, a) in enumerate(zip((VERDE, BIANCO, ROSSO), alturas)):
        x = x0 + i * (bw + gap)
        d.rounded_rectangle((x, base - s * a, x + bw, base), radius=s * 0.022, fill=c)
    # línea ascendente azzurra con punta de flecha, por encima de las barras
    pts = [(cx - s * 0.36, cy + s * 0.02), (cx - s * 0.10, cy - s * 0.12), (cx + s * 0.06, cy - s * 0.06), (cx + s * 0.30, cy - s * 0.30)]
    d.line(pts, fill=AZZURRO, width=int(s * 0.045), joint="curve")
    tip = (cx + s * 0.385, cy - s * 0.385)
    import math
    ang = math.atan2(tip[1] - pts[-1][1], tip[0] - pts[-1][0]); L = s * 0.13; W = s * 0.075
    bx, by = tip[0] - L * math.cos(ang), tip[1] - L * math.sin(ang)
    px, py = -math.sin(ang) * W, math.cos(ang) * W
    d.polygon([tip, (bx + px, by + py), (bx - px, by - py)], fill=AZZURRO)


def lienzo(w, h):
    return Image.new("RGB", (w * SS, h * SS), BG)


def fin(im, w, h):
    return im.resize((w, h), Image.LANCZOS)


def logo():
    # El render de Shorts recorta (110,110)-(690,690): el símbolo cabe dentro con margen.
    # Fondo transparente fuera del cuadrado (para que no se vea un recuadro oscuro sobre la foto de los Shorts); dentro, el azul noche.
    im = Image.new("RGBA", (800 * SS, 800 * SS), BG + (0,)); d = ImageDraw.Draw(im)
    s = 540 * SS; c = 400 * SS
    d.rounded_rectangle((c - s / 2, c - s / 2, c + s / 2, c + s / 2), radius=s * 0.2, fill=BG + (255,))
    simbolo(d, c, c, s)
    fin(im, 800, 800).save(os.path.join(AQUI, "logo-aiazioni-italia.png"))


def perfil():
    # Foto de perfil (YouTube la recorta en círculo): símbolo sin borde, más grande, con una franja tricolor fina abajo.
    im = lienzo(800, 800); d = ImageDraw.Draw(im)
    simbolo(d, 400 * SS, 380 * SS, 560 * SS, borde=False)
    y = 640 * SS
    for i, c in enumerate((VERDE, BIANCO, ROSSO)):
        d.rectangle(((310 + i * 60) * SS, y, (310 + (i + 1) * 60) * SS, y + 10 * SS), fill=c)
    fin(im, 800, 800).save(os.path.join(AQUI, "perfil-aiazioni-italia.png"))


def banner():
    # 2560x1440; zona segura para todos los dispositivos: 1546x423 centrada (x 507-2053, y 508-931).
    W, H = 2560, 1440
    im = lienzo(W, H); d = ImageDraw.Draw(im)
    # fondo: barras tenues de un gráfico a los lados (fuera de la zona segura)
    import random
    random.seed(7)
    for lado in (0, 1):
        for k in range(14):
            x = (60 + k * 32) if lado == 0 else (W - 60 - (k + 1) * 32)
            hh = random.randint(120, 520) + (k * 18 if lado else (13 - k) * 18)
            d.rectangle((x * SS, (H // 2 + 300 - hh) * SS, (x + 20) * SS, (H // 2 + 300) * SS), fill=(22, 30, 46))
    # franja tricolor fina arriba y abajo de la zona segura
    for i, c in enumerate((VERDE, BIANCO, ROSSO)):
        d.rectangle(((507 + i * 515) * SS, 500 * SS, (507 + (i + 1) * 515) * SS, 506 * SS), fill=c)
        d.rectangle(((507 + i * 515) * SS, 934 * SS, (507 + (i + 1) * 515) * SS, 940 * SS), fill=c)
    simbolo(d, 700 * SS, 720 * SS, 330 * SS)
    f1 = fuente("Bold", 150 * SS); f2 = fuente("SemiBold", 54 * SS); f3 = fuente("Medium", 40 * SS)
    d.text((910 * SS, 560 * SS), "AI Azioni Italia", font=f1, fill=BIANCO)
    d.text((914 * SS, 745 * SS), "Piazza Affari e FTSE MIB in numeri", font=f2, fill=AZZURRO)
    d.text((914 * SS, 830 * SS), "Short ogni giorno dopo la chiusura · Dati, non raccomandazioni", font=f3, fill=MUTED)
    fin(im, W, H).save(os.path.join(AQUI, "banner-youtube.png"))


def bienvenida():
    # Imagen 4:5 para el primer post de Facebook, Instagram, Threads, LinkedIn y Telegram.
    W, H = 1080, 1350
    im = lienzo(W, H); d = ImageDraw.Draw(im)
    simbolo(d, 540 * SS, 400 * SS, 420 * SS)
    f1 = fuente("Bold", 92 * SS); f2 = fuente("SemiBold", 44 * SS); f3 = fuente("Medium", 34 * SS)
    def centro(y, t, f, c):
        w = d.textlength(t, font=f); d.text(((W * SS - w) / 2, y * SS), t, font=f, fill=c)
    centro(690, "AI Azioni Italia", f1, BIANCO)
    centro(820, "Piazza Affari in numeri", f2, AZZURRO)
    centro(905, "Un Short al giorno sulle aziende del FTSE MIB", f3, MUTED)
    centro(955, "Presenta Luca, presentatore virtuale con IA", f3, MUTED)
    for i, c in enumerate((VERDE, BIANCO, ROSSO)):
        d.rectangle(((390 + i * 100) * SS, 1060 * SS, (390 + (i + 1) * 100) * SS, 1070 * SS), fill=c)
    centro(1130, "Dati, non raccomandazioni.", f3, MUTED)
    fin(im, W, H).save(os.path.join(AQUI, "bienvenida.png"))


if __name__ == "__main__":
    logo(); perfil(); banner(); bienvenida(); print("ok")
