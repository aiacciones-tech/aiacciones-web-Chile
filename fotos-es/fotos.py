# Biblioteca de fotos de empresas para los vídeos de @AIAccionesEspaña (Daniel, 13-dic-2026: cada escena de empresa del Short «Dividendos de la semana» lleva su foto).
# fotos-es/fotos.json: {"<TICKER>": {"archivo": "img/<ticker>.jpg", "titulo", "autor", "licencia", "pagina", "y" (0-1, encuadre vertical)}}.
# Solo Wikimedia Commons con licencia libre. foto(ticker, w, h) -> array RGB recortado, o None si no hay foto (el video sale igual, sin foto).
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
def credito(t):
    e = lib().get(t)
    if not e: return ""
    a = (e.get("autor") or "Wikimedia Commons").split(" from ")[0]
    a = a if len(a) <= 32 else a[:31] + "…"
    return f"Foto: {a} · {e['licencia']} · Wikimedia Commons"
def credito_largo(t):
    # Línea para la descripción de YouTube: obra, autor, licencia y página de Commons.
    e = lib().get(t)
    if not e: return ""
    a = e.get("autor") or "autor en Wikimedia Commons"
    return f"{e['titulo'].replace('File:', '')}, de {a} ({e['licencia']}), {e['pagina']}"
