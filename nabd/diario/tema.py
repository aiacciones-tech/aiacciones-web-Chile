"""Colores por tema para los vídeos nuevos de Nabd Wall Street (Daniel, 30-dic-2026: «más bonitos y coloridos» y siempre con foto).
Cada tema tiene un degradado de fondo propio, un color de acento (sustituye al dorado en cabeceras, bandas y barras de progreso) y la foto
libre de nabd/fotos/ integrada en el fondo. El logo y el nombre de Nabd no cambian.

Uso en un generador que hace `from comun import *` (make_short.py) o `from comun_fund import *` (make_capitulo.py):
    import tema; tema.aplicar(globals(), "historias", W, H, foto="LEHMAN")
Cambia en ese módulo fig() (fondo transparente a ese tamaño), to_arr() (pega la escena sobre el fondo del tema) y GOLD (el acento).
Figuras de otro tamaño (miniaturas) salen como siempre. Paletas: materias, marcas, historias, semanal, especial (campo "paleta" del JSON del Short o del video.json)."""
import numpy as np
from PIL import Image, ImageFilter
import matplotlib.pyplot as plt

PALETAS = {
    # arriba, abajo, acento, segundo acento (manchas de luz)
    "materias": ("#7A4B00", "#1A0E00", "#FFC233", "#FF7A1A"),   # oro, petróleo y dólar: ámbar
    "marcas": ("#006A85", "#001820", "#3DE0FF", "#22C55E"),     # «لماذا تحرك السهم؟»: turquesa
    "historias": ("#651A86", "#16051F", "#FF7AC0", "#8A7CFF"),  # قصص المال: violeta
    "semanal": ("#0F57A8", "#061529", "#FFB547", "#3DE0FF"),    # قصة الأسبوع (largo del viernes): azul
    "especial": ("#2A1F6E", "#07051A", "#FFD166", "#FF5FA2"),   # especiales (Año Nuevo 2027, nabd/especial/): índigo con dorado
}
_rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def fondo(nombre, W, H, foto=None, op=0.34):
    """Imagen de fondo HxWx3 uint8: degradado, dos manchas de luz del acento y la foto (si hay) oscurecida."""
    top, bot, acc, acc2 = (_rgb(c) for c in PALETAS[nombre])
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    img = top * (1 - y) + bot * y
    img = np.broadcast_to(img, (H, W, 3)).copy()
    # manchas de luz a un cuarto de tamaño (desenfoque barato)
    w4, h4 = max(W // 4, 1), max(H // 4, 1)
    m = Image.new("L", (w4, h4), 0); from PIL import ImageDraw
    d = ImageDraw.Draw(m); r = int(min(w4, h4) * 0.45)
    d.ellipse((int(w4 * 0.80) - r, int(h4 * 0.12) - r, int(w4 * 0.80) + r, int(h4 * 0.12) + r), fill=255)
    m2 = Image.new("L", (w4, h4), 0); d2 = ImageDraw.Draw(m2)
    d2.ellipse((int(w4 * 0.10) - r, int(h4 * 0.92) - r, int(w4 * 0.10) + r, int(h4 * 0.92) + r), fill=255)
    for mk, c, a in ((m, acc, 0.30), (m2, acc2, 0.22)):
        mk = mk.filter(ImageFilter.GaussianBlur(r * 0.6)).resize((W, H), Image.BILINEAR)
        k = np.asarray(mk, np.float32)[:, :, None] / 255.0 * a
        img = img * (1 - k) + c * k
    if foto is not None:
        f = foto.astype(np.float32)
        f *= min(0.55, 62.0 / max(float(f.mean()), 1.0))  # oscurecida (más si la foto es clara) para que el texto se lea
        img = img * (1 - op) + f * op
    return np.clip(img, 0, 255).astype(np.uint8)


def aplicar(g, nombre, W, H, foto=None, op=0.34):
    """Activa el tema en el módulo cuyo globals() es g. foto: clave de nabd/fotos/fotos.json (o None). Devuelve el acento."""
    if nombre not in PALETAS: return None
    im = None
    if foto:
        try:
            import fotos
            im = fotos.foto(foto, W, H)
        except Exception:
            im = None
    BGI = fondo(nombre, W, H, im, op)
    base_fig, BG = g["fig"], g.get("BG", "#0B1A2E")

    def fig(w, h):
        f = base_fig(w, h)
        if (w, h) == (W, H): f.patch.set_alpha(0)
        return f

    def to_arr(f):
        f.canvas.draw(); a = np.asarray(f.canvas.buffer_rgba()).astype(np.float32); plt.close(f)
        if a.shape[:2] != (H, W):
            return a[:, :, :3].astype(np.uint8)
        al = a[:, :, 3:4] / 255.0
        return (a[:, :, :3] * al + BGI.astype(np.float32) * (1 - al)).astype(np.uint8)

    g["fig"], g["to_arr"] = fig, to_arr
    g["GOLD"] = PALETAS[nombre][2]
    g["TEMA_FONDO"] = BGI
    return PALETAS[nombre][2]
