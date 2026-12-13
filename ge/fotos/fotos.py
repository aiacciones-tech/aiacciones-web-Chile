# Biblioteca de fotos de empresas para los vídeos de Wall Street auf Deutsch (Daniel, 13-dic-2026, permanente: cada vídeo de acciones lleva
# una foto de la empresa de la que habla). ge/fotos/fotos.json: {"<TICKER>": {"archivo": "img/<ticker>.jpg", "titulo", "autor", "licencia",
# "pagina", "y" (0-1, encuadre vertical)}}. Solo Wikimedia Commons con licencia libre (CC0, dominio público, CC BY, CC BY-SA).
# foto(ticker, w, h) -> array RGB recortado, o None si no hay foto (la escena sale igual, sin foto). credito(ticker) -> texto para la pantalla.
import json, os
import numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
def lib():
    p = os.path.join(D, "fotos.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
_C = {}
def foto(t, w, h):
    k = (t, w, h)
    if k in _C: return _C[k]
    e = lib().get(t); r = None
    if e and os.path.exists(os.path.join(D, e["archivo"])):
        im = Image.open(os.path.join(D, e["archivo"])).convert("RGB"); s = max(w / im.width, h / im.height)
        im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
        y0 = round((im.height - h) * e.get("y", 0.5)); x0 = (im.width - w) // 2
        r = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)))
    _C[k] = r; return r
def credito(t, corto=False):
    e = lib().get(t)
    if not e: return ""
    a = (e.get("autor") or "Wikimedia Commons")[:40]
    return f"Foto: {a}, {e['licencia']}" + ("" if corto else " (Wikimedia Commons)")
def creditos_desc(ticks):
    """Líneas de crédito para la descripción (con el enlace a la página del archivo, como piden CC BY y CC BY-SA)."""
    L = lib(); out = []
    for t in dict.fromkeys(ticks):
        e = L.get(t)
        if e: out.append(f"Foto {t}: {e.get('autor') or 'Wikimedia Commons'}, {e['licencia']}, {e.get('pagina', '')}".rstrip(", "))
    return ("Fotos (Wikimedia Commons):\n" + "\n".join(out)) if out else ""
