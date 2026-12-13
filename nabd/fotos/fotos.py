# Biblioteca de fotos de empresas para los vídeos de Nabd Wall Street (regla de Daniel del 13-dic-2026: cada vídeo de acciones lleva una foto
# de la empresa de la que habla). Solo Wikimedia Commons con licencia libre (CC0, dominio público, CC BY, CC BY-SA) y con el crédito del autor.
# nabd/fotos/fotos.json: {"<TICKER>": {"archivo": "img/<ticker>.jpg", "titulo", "autor", "licencia", "pagina", "y" (0-1, encuadre vertical)}}.
# Sin foto en la biblioteca, foto() devuelve None y la escena sale igual, sin foto.
#   foto(ticker, w, h)            -> array RGB recortado (o None)
#   credito(ticker)               -> «Photo: Autor / CC BY-SA 4.0 / Wikimedia Commons» (latino, para pantalla y descripción)
#   creditos_desc(tickers)        -> bloque para la descripción de YouTube (una línea por foto usada, con el enlace a Commons)
#   poner_foto(arr, ticker, x, y, w, h, alpha=1, credito_en_pantalla=True) -> pega la foto con esquinas redondeadas y el crédito debajo
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
FUENTE = os.path.join(D, "..", "diario", "fonts", "Tajawal-Medium.ttf")
NOMBRES = {"GOOG": "GOOGL", "BRK.B": "BRK", "BRK-B": "BRK"}


def lib():
    p = os.path.join(D, "fotos.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def _k(t): return NOMBRES.get(str(t).upper(), str(t).upper())


_C = {}
def foto(t, w, h):
    t = _k(t); k = (t, w, h)
    if k in _C: return _C[k]
    e = lib().get(t); r = None
    if e and os.path.exists(os.path.join(D, e["archivo"])):
        im = Image.open(os.path.join(D, e["archivo"])).convert("RGB"); s = max(w / im.width, h / im.height)
        im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
        y0 = round((im.height - h) * e.get("y", 0.5)); x0 = (im.width - w) // 2
        r = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)))
    _C[k] = r; return r


def tiene(t): return foto(t, 8, 8) is not None


def credito(t):
    e = lib().get(_k(t))
    if not e: return ""
    a = (e.get("autor") or "").strip() or "Wikimedia Commons"
    return f"Photo: {a[:42]} / {e['licencia']} / Wikimedia Commons"


def creditos_desc(tickers):
    vistos, out = set(), []
    for t in tickers:
        t = _k(t); e = lib().get(t)
        if not e or t in vistos or not tiene(t): continue
        vistos.add(t); out.append(f"• {credito(t)} – {e.get('pagina', '')}".rstrip(" –"))
    return ("📷 الصور (رخص حرة، ويكيميديا كومنز):\n" + "\n".join(out)) if out else ""


def _mascara(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    return np.asarray(m, np.float32)[:, :, None] / 255.0


_F = {}
def _texto(s, fs):
    """RGBA con el crédito (texto latino pequeño) sobre fondo transparente."""
    k = (s, fs)
    if k in _F: return _F[k]
    f = ImageFont.truetype(FUENTE, fs); bb = f.getbbox(s); w, h = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), s, font=f, fill=(169, 180, 200, 255))
    _F[k] = np.asarray(im); return _F[k]


def poner_foto(arr, t, x, y, w, h, alpha=1.0, credito_en_pantalla=True, r=22, fs=20):
    """Pega la foto de la empresa t en (x, y, w, h) del fotograma, con esquinas redondeadas y el crédito debajo, alineado a la derecha.
    Devuelve True si había foto. alpha (0-1) para las entradas animadas."""
    im = foto(t, w, h)
    if im is None or alpha <= 0: return False
    al = _mascara(w, h, r) * alpha
    reg = arr[y:y + h, x:x + w].astype(np.float32); arr[y:y + h, x:x + w] = (reg * (1 - al) + im.astype(np.float32) * al).astype(np.uint8)
    if credito_en_pantalla:
        c = _texto(credito(t), fs); ch, cw = c.shape[:2]; cw = min(cw, x + w); c = c[:, c.shape[1] - cw:]
        cx, cy = x + w - cw, y + h + 4
        if cy + ch <= arr.shape[0]:
            a2 = c[:, :, 3:4].astype(np.float32) / 255.0 * alpha
            reg = arr[cy:cy + ch, cx:cx + cw].astype(np.float32); arr[cy:cy + ch, cx:cx + cw] = (reg * (1 - a2) + c[:, :, :3] * a2).astype(np.uint8)
    return True


def fondo(arr, t, bg, op=0.24, credito_y=None, fs=18):
    """Foto de la empresa como fondo oscurecido detrás de la escena ya dibujada (para escenas sin hueco libre, p. ej. los Shorts del
    calendario): los píxeles del color de fondo bg pasan a bg*(1-op) + foto*op. credito_y (px) pone el crédito abajo a la izquierda."""
    H_, W_ = arr.shape[:2]; im = foto(t, W_, H_)
    if im is None: return False
    b = np.array([int(bg[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    m = (np.abs(arr.astype(np.float32) - b).sum(axis=2, keepdims=True) < 18).astype(np.float32) * op
    arr[:] = (arr * (1 - m) + (b * (1 - op) + im.astype(np.float32) * op) * m).astype(np.uint8)
    if credito_y is not None:
        c = _texto(credito(t), fs); ch, cw = c.shape[:2]; cw = min(cw, W_ - 60)
        a2 = c[:, :cw, 3:4].astype(np.float32) / 255.0; cx = 60
        reg = arr[credito_y:credito_y + ch, cx:cx + cw].astype(np.float32)
        arr[credito_y:credito_y + ch, cx:cx + cw] = (reg * (1 - a2) + c[:, :cw, :3] * a2).astype(np.uint8)
    return True
