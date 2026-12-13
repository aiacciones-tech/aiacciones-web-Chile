"""Fotos de empresas de ADX y DFM para los videos de @AIStocksUAE (módulo compartido por todos los generadores de eau/).
Regla de Daniel (13-dic-2026): cada video de acciones lleva una foto de la empresa de la que habla, solo con licencia libre
(Wikimedia Commons: CC0, dominio público, CC BY, CC BY-SA) y con el crédito del autor. Sin foto libre, la escena sale sin foto.

Biblioteca: eau/fotos/fotos.json {"<TICKER ADX/DFM>": {"archivo": "img/<ticker>.jpg", "titulo", "autor", "licencia", "pagina", "y"}}
(`y` 0-1 = encuadre vertical del recorte). Uso desde cualquier generador:
    sys.path.insert(0, "<repo>/eau/fotos"); import fotos
    a = fotos.foto("EMAAR", 900, 520)        # array RGB recortado, o None
    fotos.credito("EMAAR")                  # «صورة: autor · CC BY-SA 4.0 · Wikimedia Commons» (para pantalla)
    fotos.creditos_desc(["EMAAR", "DEWA"])  # líneas para la descripción de YouTube
    fotos.pegar(arr, "EMAAR", x, y, w, h)   # pega la foto (con esquinas redondeadas y degradado inferior) en un fotograma
"""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))


def lib():
    p = os.path.join(D, "fotos.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def tiene(t):
    e = lib().get(t)
    return bool(e) and os.path.exists(os.path.join(D, e["archivo"]))


_C = {}
def foto(t, w, h):
    k = (t, w, h)
    if k in _C: return _C[k]
    r = None
    if t and tiene(t):
        e = lib()[t]
        im = Image.open(os.path.join(D, e["archivo"])).convert("RGB"); s = max(w / im.width, h / im.height)
        im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
        y0 = round((im.height - h) * e.get("y", 0.5)); x0 = (im.width - w) // 2
        r = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)))
    _C[k] = r
    return r


def _autor(e):
    a = (e.get("autor") or "").strip()
    return a[:40] if a else "Wikimedia Commons"


def credito(t):
    """Crédito corto para pantalla (autor y licencia van en latín: así salen en Commons)."""
    e = lib().get(t)
    return f"صورة: {_autor(e)} · {e['licencia']} · Wikimedia Commons" if e else ""


def creditos_desc(ts):
    """Líneas de crédito para la descripción de YouTube, una por foto usada (con el enlace a su página de Commons)."""
    L, vistos = [], set()
    for t in ts:
        e = lib().get(t)
        if not e or t in vistos or not tiene(t): continue
        vistos.add(t); L.append(f"• {t}: {_autor(e)}، {e['licencia']}، {e.get('pagina', '')}".rstrip("، "))
    return ("📷 الصور من ويكيميديا كومنز (رخصة حرة):\n" + "\n".join(L)) if L else ""


def pegar(arr, t, x, y, w, h, radio=28, alpha=1.0, fondo=(7, 23, 37)):
    """Pega la foto del ticker en arr (H×W×3 uint8) en (x, y) con tamaño w×h; degradado al color de fondo en el borde inferior.
    No hace nada si no hay foto. Devuelve True si la pegó."""
    f = foto(t, w, h)
    if f is None or alpha <= 0: return False
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radio, fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[:, :, None] / 255.0
    g = np.ones((h, 1, 1), np.float32); n = h // 3; g[-n:, 0, 0] = np.linspace(1, 0.15, n)
    fl = f.astype(np.float32) * g + np.array(fondo, np.float32) * (1 - g)
    a = m * alpha; reg = arr[y:y + h, x:x + w].astype(np.float32)
    arr[y:y + h, x:x + w] = (reg * (1 - a) + fl * a).astype(np.uint8)
    return True
