# Fotos de las empresas en los vídeos de Saudi Arabia AI Stocks (regla permanente de Daniel, 13-dic-2026): si el vídeo habla de una
# empresa concreta, sale una foto de ESA empresa. Solo Wikimedia Commons con licencia libre (CC0, dominio público, CC BY, CC BY-SA),
# con autor y licencia en pantalla y en la descripción. Sin foto libre en la biblioteca, la escena sale sin foto (nunca otra imagen).
# saudi/fotos/fotos.json: {"<ticker Tadawul o EE. UU.>": {"archivo": "img/<ticker>.jpg", "empresa", "titulo", "autor", "licencia", "pagina", "y"}}
#   foto(t, w, h)            -> array RGB recortado (y = encuadre vertical 0-1) o None
#   poner(arr, t, x, y, w, h) -> pega la foto con esquinas redondeadas y la tira de crédito; devuelve True si había foto
#   credito(t)               -> "Photo: <autor>, <licencia> (Wikimedia Commons)" para pantalla y descripciones
#   creditos(tickers)        -> líneas de crédito (sin repetir) para la descripción de YouTube y los posts largos
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
FUENTE = next((p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf") if os.path.exists(p)), None)
FUENTE_AR = os.path.join(D, "..", "diario", "fonts", "NotoNaskhArabic-700.ttf")  # créditos con nombre de autor en árabe


def _texto(c):
    """(texto listo para dibujar, fuente): si el crédito lleva árabe, se da forma y orden visual con Noto Naskh."""
    import re
    if re.search(r"[\u0600-\u06FF]", c) and os.path.exists(FUENTE_AR):
        from PIL import features
        if features.check("raqm"): return c, FUENTE_AR  # Pillow con raqm ya da forma y orden: dárselo hecho lo desordena
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(c)), FUENTE_AR
    return c, FUENTE
_L = None; _C = {}


def lib():
    global _L
    if _L is None:
        p = os.path.join(D, "fotos.json")
        _L = {k: v for k, v in (json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}).items() if not k.startswith("_")}
    return _L


def hay(t):
    e = lib().get(str(t)); return bool(e) and os.path.exists(os.path.join(D, e["archivo"]))


def foto(t, w, h):
    k = (str(t), w, h)
    if k in _C: return _C[k]
    r = None
    if hay(t):
        e = lib()[str(t)]; im = Image.open(os.path.join(D, e["archivo"])).convert("RGB"); s = max(w / im.width, h / im.height)
        im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
        y0 = round((im.height - h) * e.get("y", 0.5)); x0 = (im.width - w) // 2
        r = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)))
    _C[k] = r; return r


def credito(t):
    e = lib().get(str(t))
    if not e: return ""
    a = (e.get("autor") or "Wikimedia Commons").strip()
    return f"Photo: {a[:42]}, {e['licencia']} (Wikimedia Commons)"


def creditos(tickers):
    """Para descripciones: «الصور: ...» con autor, licencia y página de cada foto usada."""
    L = []
    for t in dict.fromkeys(str(x) for x in tickers if x):
        e = lib().get(t)
        if e and hay(t): L.append(f"{e.get('empresa', t)}: {(e.get('autor') or 'Wikimedia Commons')[:60]}, {e['licencia']}, {e['pagina']}")
    return L


def poner(arr, t, x, y, w, h, alpha=1.0, radio=22):
    """Pega la foto de `t` en arr (array RGB del fotograma) en (x, y) con tamaño w x h y el crédito abajo. False si no hay foto."""
    f = foto(t, w, h)
    if f is None or alpha <= 0: return False
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radio, fill=int(255 * min(alpha, 1)))
    im = Image.fromarray(f.copy()); d = ImageDraw.Draw(im, "RGBA")
    fs = 17; c, fu = _texto(credito(t)); fnt = ImageFont.truetype(fu, fs) if fu else ImageFont.load_default()
    tw = d.textlength(c, font=fnt)
    while fu and tw > w - 24 and fs > 11:  # crédito largo: letra más pequeña para que quepa entero en la foto
        fs -= 1; fnt = ImageFont.truetype(fu, fs); tw = d.textlength(c, font=fnt)
    d.rectangle((w - tw - 22, h - fs - 14, w, h), fill=(0, 0, 0, 150)); d.text((w - tw - 12, h - fs - 9), c, fill=(235, 235, 235, 255), font=fnt)
    reg = Image.fromarray(arr[y:y + h, x:x + w]); reg.paste(im, (0, 0), m); arr[y:y + h, x:x + w] = np.asarray(reg)
    return True
