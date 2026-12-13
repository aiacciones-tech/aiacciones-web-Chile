# Biblioteca común de fotos de empresas de @AIStocksUAE (Daniel, 13-dic-2026: cada vídeo de acciones lleva una foto de la empresa de la que habla).
# Una sola biblioteca para todo el canal (diario, serie fundamental, calendario, dividendos...). Une las dos versiones de los PR #461 y #465.
# eau/fotos/fotos.json: {"<TICKER>": {"archivo": "img/<ticker>.jpg", "titulo", "autor", "licencia", "pagina", "y" (0-1, encuadre vertical), "que"}}.
# Ticker = el de TradingView sin mercado (EMAAR, FAB, ADNOCGAS...). Solo Wikimedia Commons con licencia libre (CC0, dominio público, CC BY,
# CC BY-SA) y crédito en pantalla y en la descripción. Sin foto libre la escena sale sin foto: foto() devuelve None.
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))


def lib():
    p = os.path.join(D, "fotos.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def tk(t):
    return (t or "").split(":")[-1].upper()  # acepta "DFM:EMAAR" o "EMAAR"


def tiene(t):
    """¿Hay foto libre de la empresa en la biblioteca?"""
    e = lib().get(tk(t))
    return bool(t) and bool(e) and os.path.exists(os.path.join(D, e["archivo"]))


_C = {}
def foto(t, w, h):
    """Recorte RGB (h, w, 3) de la foto de la empresa, o None si no hay foto libre."""
    k = (tk(t), w, h)
    if k in _C: return _C[k]
    e = lib().get(k[0]); r = None
    if e and os.path.exists(os.path.join(D, e["archivo"])):
        im = Image.open(os.path.join(D, e["archivo"])).convert("RGB"); s = max(w / im.width, h / im.height)
        im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
        y0 = round((im.height - h) * e.get("y", 0.5)); x0 = (im.width - w) // 2
        r = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)))
    _C[k] = r; return r


def _autor(e):
    return ((e.get("autor") or "").strip() or "Wikimedia Commons")[:40]


def credito(t):
    """Crédito corto para la pantalla (en latín, para que el nombre del autor no se desordene en RTL)."""
    e = lib().get(tk(t))
    return f"Photo: {_autor(e)} · {e['licencia']} · Wikimedia Commons" if e else ""


def credito_ar(t):
    """Crédito en árabe (el nombre del autor y la licencia quedan en latín)."""
    e = lib().get(tk(t))
    return f"صورة: {_autor(e)} · {e['licencia']} · ويكيميديا كومنز" if e else ""


def credito_desc(t):
    """Línea para la descripción de YouTube: autor, licencia y página del archivo."""
    e = lib().get(tk(t))
    if not e: return ""
    return f"📷 صورة {tk(t)}: {e.get('autor') or 'Wikimedia Commons'}، {e['licencia']}، عبر ويكيميديا كومنز: {e['pagina']}"


def creditos_desc(tickers):
    """Líneas de crédito para la descripción, sin repetir empresas y solo de las que tienen foto."""
    vistos = []
    for t in tickers:
        if t and tk(t) not in vistos and tiene(t): vistos.append(tk(t))
    return "\n".join(credito_desc(t) for t in vistos)


def pegar(arr, t, x, y, w, h, radio=0, alpha=1.0, degradado=False, fondo=(7, 23, 37)):
    """Pega la foto en un fotograma (array RGB) con la esquina superior izquierda en (x, y) en píxeles. Devuelve True si había foto.
    Opcional: esquinas redondeadas (radio px; w//2 = círculo), opacidad (alpha) y degradado al color de fondo en el borde inferior."""
    p = foto(t, w, h)
    if p is None or alpha <= 0: return False
    if not radio and not degradado and alpha >= 1:
        arr[y:y + h, x:x + w] = p; return True
    m = np.ones((h, w, 1), np.float32)
    if radio:
        mk = Image.new("L", (w, h), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, w - 1, h - 1), radio, fill=255)
        m = np.asarray(mk.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[:, :, None] / 255.0
    fl = p.astype(np.float32)
    if degradado:
        g = np.ones((h, 1, 1), np.float32); n = h // 3; g[-n:, 0, 0] = np.linspace(1, 0.15, n)
        fl = fl * g + np.array(fondo, np.float32) * (1 - g)
    a = m * alpha; reg = arr[y:y + h, x:x + w].astype(np.float32)
    arr[y:y + h, x:x + w] = (reg * (1 - a) + fl * a).astype(np.uint8)
    return True
