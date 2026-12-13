# Biblioteca común de fotos de empresas de @AIStocksUAE (Daniel, 13-dic-2026: cada vídeo de acciones lleva una foto de la empresa de la que habla).
# eau/fotos/fotos.json: {"<TICKER>": {"archivo": "img/<ticker>.jpg", "titulo", "autor", "licencia", "pagina", "y" (0-1, encuadre vertical)}}.
# Ticker = el de TradingView sin mercado (EMAAR, FAB, ADNOCGAS...). Solo Wikimedia Commons con licencia libre (CC0, dominio público, CC BY,
# CC BY-SA) y crédito en pantalla y en la descripción. Sin foto libre la escena sale sin foto: foto() devuelve None.
import json, os
import numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))


def lib():
    p = os.path.join(D, "fotos.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def tk(t):
    return (t or "").split(":")[-1].upper()  # acepta "DFM:EMAAR" o "EMAAR"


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


def credito(t):
    """Crédito corto para la pantalla (en latín, para que el nombre del autor no se desordene en RTL)."""
    e = lib().get(tk(t))
    if not e: return ""
    a = (e.get("autor") or "Wikimedia Commons")[:40]
    return f"Photo: {a} · {e['licencia']} · Wikimedia Commons"


def credito_desc(t):
    """Línea para la descripción de YouTube: autor, licencia y página del archivo."""
    e = lib().get(tk(t))
    if not e: return ""
    return f"📷 صورة {tk(t)}: {e.get('autor') or 'Wikimedia Commons'}، {e['licencia']}، عبر ويكيميديا كومنز: {e['pagina']}"


def pegar(arr, t, x, y, w, h):
    """Pega la foto en un fotograma (array RGB) con la esquina superior izquierda en (x, y) en píxeles. Devuelve True si había foto."""
    p = foto(t, w, h)
    if p is None: return False
    arr[y:y + h, x:x + w] = p
    return True


def credito_ar(t):
    """Crédito en árabe (el nombre del autor y la licencia quedan en latín)."""
    e = lib().get(tk(t))
    if not e: return ""
    return f"صورة: {(e.get('autor') or 'Wikimedia Commons')[:40]} · {e['licencia']} · ويكيميديا كومنز"


def creditos_desc(tickers):
    """Líneas de crédito para la descripción, sin repetir empresas y solo de las que tienen foto."""
    vistos = []
    for t in tickers:
        if t and tk(t) not in vistos and lib().get(tk(t)): vistos.append(tk(t))
    return "\n".join(credito_desc(t) for t in vistos)
