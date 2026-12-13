"""Foto de la empresa en cada vídeo de acciones de @QatarAIStocks (regla de Daniel, 13-dic-2026, permanente).
Biblioteca qatar/fotos/fotos.json: {"<TICKER>": {"archivo": "img/<ticker>-qatar.jpg", "titulo", "autor", "licencia", "pagina", "y"}}
(y 0-1 = encuadre vertical del recorte). Solo Wikimedia Commons con licencia libre (CC0, dominio público, CC BY, CC BY-SA).
Sin foto libre en la biblioteca, la escena sale sin foto (nunca se usa otra imagen).

Uso en cualquier renderizador (funciona con cualquier escena, sin tocar su diseño):
    from fotos import aplicar
    def frame(e, t): return aplicar(RX[e["tipo"]](e, t), e, t)
Si la escena trae "foto": "<TICKER>", la foto aparece detrás del contenido, solo en los píxeles de fondo (el texto y los gráficos quedan
intactos y legibles), oscurecida y fundida en los bordes, con el crédito (autor, licencia, Wikimedia Commons) en letra pequeña.
"foto_caja": [x0, y0, x1, y1] en fracciones del fotograma (desde arriba) cambia la zona; por defecto, vertical = franja superior,
horizontal = mitad izquierda. Para las descripciones: con_creditos(texto, tickers) añade la lista de créditos antes del enlace del canal."""
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
BG = (0x1C, 0x07, 0x10)  # fondo de la marca (qatar/diario/comun.py)
_FONT = None
_C = {}


def lib():
    p = os.path.join(D, "fotos.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def hay(t):
    e = lib().get(t or "")
    return bool(e) and os.path.exists(os.path.join(D, e["archivo"]))


def foto(t, w, h):
    """Recorte RGB (h, w, 3) uint8 de la foto de la empresa t, o None si no hay foto libre."""
    k = (t, w, h)
    if k in _C: return _C[k]
    r = None
    if hay(t):
        e = lib()[t]; im = Image.open(os.path.join(D, e["archivo"])).convert("RGB"); s = max(w / im.width, h / im.height)
        im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
        y0 = round((im.height - h) * e.get("y", 0.5)); x0 = (im.width - w) // 2
        r = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)))
    _C[k] = r
    return r


def credito(t):
    """Crédito corto en caracteres latinos (sin problemas de dirección del texto): 'Photo: Autor · CC BY-SA 4.0 · Wikimedia Commons'."""
    e = lib().get(t or "")
    if not e: return ""
    a = (e.get("autor") or "unknown author").strip()
    if len(a) > 38: a = a[:37] + "…"
    return f"Photo: {a} · {e['licencia']} · Wikimedia Commons"


def _font(px):
    global _FONT
    if _FONT is None or _FONT.size != px:
        for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", os.path.join(os.path.dirname(__import__("matplotlib").__file__), "mpl-data/fonts/ttf/DejaVuSans.ttf")):
            if os.path.exists(p): _FONT = ImageFont.truetype(p, px); break
        else: _FONT = ImageFont.load_default()
    return _FONT


def _media(m, r):
    """Media de m en una ventana cuadrada de lado 2r+1 (sumas acumuladas)."""
    p = np.pad(m, r + 1, mode="edge"); c = p.cumsum(0).cumsum(1); k = 2 * r + 1
    h, w = m.shape
    return (c[k:k + h, k:k + w] - c[:h, k:k + w] - c[k:k + h, :w] + c[:h, :w]) / (k * k)


def aplicar(arr, e, t=1.0, opacidad=0.8):
    """Devuelve el fotograma con la foto de e["foto"] detrás del contenido (si la hay). arr: (H, W, 3) uint8."""
    tk = e.get("foto") if isinstance(e, dict) else None
    if not tk or not hay(tk): return arr
    H, W = arr.shape[:2]
    x0, y0, x1, y1 = e.get("foto_caja") or ((0, 0.075, 1, 0.47) if H > W else (0, 0, 0.5, 1))
    X0, Y0, X1, Y1 = int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)
    px = foto(tk, X1 - X0, Y1 - Y0)
    if px is None: return arr
    bg = np.array(BG, np.float32)
    reg = arr[Y0:Y1, X0:X1].astype(np.float32)
    ph = px.astype(np.float32) * 0.66 + bg * 0.34  # oscurecida hacia el granate de la marca: el texto blanco/dorado se sigue leyendo
    # Solo donde el píxel es fondo (o casi): texto, barras y gráficos no se tocan.
    m = np.clip(1.0 - np.abs(reg - bg).max(axis=2) / 38.0, 0, 1)
    # ...y solo en zonas amplias de fondo: un texto oscuro (color del fondo) sobre una franja dorada no se rellena con la foto.
    m = m * np.clip((_media(m, max(9, W // 36)) - 0.55) / 0.3, 0, 1)
    # Fundido en los bordes de la caja (más largo abajo / hacia el centro)
    h, w = m.shape
    fy = np.ones(h); fx = np.ones(w)
    n = max(1, h // 8); fy[:n] = np.linspace(0, 1, n)
    n2 = max(1, h // 3); fy[-n2:] = np.linspace(1, 0, n2)
    if w < W:
        n3 = max(1, w // 4)
        if X0 == 0: fx[-n3:] = np.linspace(1, 0, n3)
        else: fx[:n3] = np.linspace(0, 1, n3)
    a = min(max(t / 0.4, 0), 1) * opacidad
    k = (m * fy[:, None] * fx[None, :] * a)[:, :, None]
    out = arr.copy()
    out[Y0:Y1, X0:X1] = (reg * (1 - k) + ph * k).astype(np.uint8)
    # Crédito (obligatorio con CC BY / CC BY-SA)
    c = credito(tk)
    if c:
        im = Image.fromarray(out); dr = ImageDraw.Draw(im); f = _font(max(15, W // 60))
        if H > W:  # vertical: arriba a la derecha, bajo la zona de búsqueda de Shorts y sobre la cabecera (no tapa texto)
            tx = W - int(0.05 * W) - int(dr.textlength(c, font=f)); ty = int(0.088 * H)
        else:  # horizontal: abajo, dentro de la caja
            tx = X0 + int(0.02 * W) if X0 == 0 else X1 - int(0.02 * W) - int(dr.textlength(c, font=f)); ty = Y1 - int(0.05 * H)
        col = tuple(int(v) for v in (190 * a / opacidad + 28 * (1 - a / opacidad),) * 3)
        dr.text((tx, ty), c, font=f, fill=col, stroke_width=2, stroke_fill=BG)
        out = np.asarray(im).copy()
    return out


def tickers_de(escenas):
    """Tickers con foto en una lista de escenas (incluye filas de listas: items[].foto), sin repetir y en orden."""
    vistos = []
    for e in escenas:
        for t in [e.get("foto")] + [it.get("foto") for it in e.get("items", []) if isinstance(it, dict)]:
            if t and hay(t) and t not in vistos: vistos.append(t)
    return vistos


def creditos_desc(tickers):
    L = lib(); out = []
    for t in tickers:
        e = L.get(t)
        if e and hay(t): out.append(f"• {t}: {e.get('autor') or 'unknown author'}, {e['licencia']}, Wikimedia Commons — {e['pagina']}")
    return ("📷 الصور (ويكيميديا كومنز، رخص حرة):\n" + "\n".join(out)) if out else ""


def con_creditos(desc, tickers):
    """Añade los créditos de las fotos a una descripción de YouTube, antes de la última línea con el enlace del canal (o al final)."""
    c = creditos_desc(tickers)
    if not c or "📷 الصور" in desc: return desc
    L = desc.rstrip("\n").split("\n")
    for i in range(len(L) - 1, -1, -1):
        if "youtube.com/@QatarAIStocks" in L[i] and i >= len(L) - 3:
            return "\n".join(L[:i] + [c, ""] + L[i:])
    return desc.rstrip("\n") + "\n\n" + c
