"""Company photos for every stock video of @BahrainAIStocks (Daniel, 13-dic-2026, permanent): when a video talks about a company,
it shows a photo of that company. Only Wikimedia Commons files with a free licence (CC0, public domain, CC BY, CC BY-SA), with the
author and licence on screen. No free photo in the library -> the scene goes out without a photo (never press, stock or company-site images).

Library: photos-bahrain.json {"<TICKER>": {"archivo": "img/<ticker>.jpg", "titulo", "autor", "licencia", "pagina", "y" (0-1 vertical framing),
"nombre" (Arabic company name, optional)}}. Tickers are Bahrain Bourse symbols (ALBH, NBB, BBK...) or US tickers for the calendar Short.
  photo(t, w, h)            -> RGB numpy array w x h (cropped), or None
  credit(t)                 -> "Photo: <author> · <licence> · Wikimedia Commons" (Latin text: no right-to-left issues)
  paste(arr, t, x, y, w, h) -> pastes the photo with a thin frame and the credit line under it; returns True if pasted
  data_uri(t, w, h)         -> JPEG data URI for the HTML renderers (calendar, dividends), or None
Adding photos: see README.md (search and download run in GitHub Actions through fotos-cl/pedir.sh, Wikimedia is blocked from the container)."""
import base64, io, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(D, "..", "daily-bahrain", "fonts", "NotoNaskhArabic-400.ttf")


def lib():
    p = os.path.join(D, "photos-bahrain.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def entry(t):
    e = lib().get((t or "").upper())
    return e if e and os.path.exists(os.path.join(D, e["archivo"])) else None


_C = {}


def _img(t, w, h):
    k = (t, w, h)
    if k not in _C:
        e = entry(t); r = None
        if e:
            im = Image.open(os.path.join(D, e["archivo"])).convert("RGB"); s = max(w / im.width, h / im.height)
            im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
            y0 = round((im.height - h) * e.get("y", 0.5)); x0 = (im.width - w) // 2
            r = im.crop((x0, y0, x0 + w, y0 + h))
        _C[k] = r
    return _C[k]


def photo(t, w, h):
    im = _img(t, w, h)
    return None if im is None else np.asarray(im)


def credit(t):
    e = entry(t)
    if not e:
        return ""
    a = (e.get("autor") or "unknown author").strip()
    return f"Photo: {a[:48]} · {e['licencia']} · Wikimedia Commons"


def paste(arr, t, x, y, w, h, fs=None):
    """Photo w x h at (x, y) with a 4 px white frame, credit in small grey text under it. arr is modified in place."""
    p = photo(t, w, h)
    if p is None:
        return False
    H_, W_ = arr.shape[:2]
    arr[max(0, y - 4):min(H_, y + h + 4), max(0, x - 4):min(W_, x + w + 4)] = 235
    arr[y:y + h, x:x + w] = p
    fs = fs or max(16, w // 42)
    f = ImageFont.truetype(FONT, fs); lines, cur = [], ""
    for wd in credit(t).split(" "):  # wrap the credit to the photo width
        if cur and f.getlength(cur + " " + wd) > w: lines.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    lines.append(cur); lh = int(fs * 1.5); y1 = y + h + 6; y2 = min(H_, y1 + lh * len(lines) + 4)
    im = Image.fromarray(arr[y1:y2, x:x + w].copy()); d = ImageDraw.Draw(im)
    for k, l in enumerate(lines): d.text((0, k * lh), l, font=f, fill=(170, 160, 165))
    arr[y1:y2, x:x + w] = np.asarray(im)
    return True


def data_uri(t, w, h):
    im = _img(t, w, h)
    if im is None:
        return None
    b = io.BytesIO(); im.save(b, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
