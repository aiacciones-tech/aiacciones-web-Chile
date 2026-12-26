# Biblioteca de fotos de empresas para los vídeos de AI Azioni Italia (regla heredada de los demás canales: cada vídeo de acciones
# lleva una foto de la empresa de la que habla). Solo Wikimedia Commons con licencia libre (CC0, dominio público, CC BY, CC BY-SA),
# con crédito del autor. italia/fotos/fotos.json: {"<CLAVE>": {"archivo": "img/<clave>.jpg", "titulo", "autor", "licencia", "pagina", "y"}}
# (clave = ticker de Borsa Italiana, p. ej. RACE, ISP; "y" 0-1 = encuadre vertical; "x" opcional 0-1 = encuadre horizontal). foto(clave, w, h) -> array RGB, o None si no hay foto.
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
        y0 = round((im.height - h) * e.get("y", 0.5)); x0 = round((im.width - w) * e.get("x", 0.5))
        r = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)))
    _C[k] = r; return r
def credito(t):
    e = lib().get(t)
    if not e: return ""
    a = e.get("autor") or "Wikimedia Commons"
    return f"Foto: {a[:40]}, {e['licencia']} (Wikimedia Commons)"
def creditos_descripcion(claves):
    """Líneas para la descripción de YouTube: autor, licencia y página de cada foto usada."""
    out, L = [], lib()
    for t in dict.fromkeys(claves):
        e = L.get(t)
        if e: out.append(f"• {t}: «{e['titulo'].replace('File:', '')}», {e.get('autor') or 'autor en Wikimedia Commons'}, {e['licencia']}, {e['pagina']}")
    return out
