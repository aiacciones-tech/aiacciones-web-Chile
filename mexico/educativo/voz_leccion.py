"""Locución de un capítulo de «Bolsa explicada fácil» (serie educativa de AI Acciones México, presentada por Mateo) partida en frases,
para los subtítulos y la voz frase a frase, y la clave del mp3 de cada frase. Lo usan make_leccion.py, make_short_leccion.py (render) y
voz_edge_leccion.py (workflow educativo-mexico.yml): los tres deben partir igual. Sin dependencias pesadas.
Cifras en formato mexicano: coma de miles y punto decimal («69,502», «197.92»)."""
import os, re, json, hashlib, datetime as dt

VOZ = os.environ.get("VOZ_MX", "es-MX-JorgeNeural")   # Mateo, el presentador con IA del canal (Daniel, dic-2026)
RATE = os.environ.get("VOZ_RATE", "+8%")   # Mateo a +8%: con +0% salía 2.5 palabras/s y los capítulos pasaban de 7 minutos
MAX_PALABRAS = 18  # una frase más larga se parte en la coma más cercana a la mitad, para que el subtítulo quepa en dos líneas

def cta(VJ):
    return False   # la campaña de comentarios de España no aplica a México


CTA_VOZ = CTA_VOZ_CORTA = ""


_U = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce", "trece", "catorce", "quince",
      "dieciséis", "diecisiete", "dieciocho", "diecinueve", "veinte", "veintiuno", "veintidós", "veintitrés", "veinticuatro", "veinticinco",
      "veintiséis", "veintisiete", "veintiocho", "veintinueve"]
_D = {30: "treinta", 40: "cuarenta", 50: "cincuenta", 60: "sesenta", 70: "setenta", 80: "ochenta", 90: "noventa"}
_C = {100: "ciento", 200: "doscientos", 300: "trescientos", 400: "cuatrocientos", 500: "quinientos", 600: "seiscientos", 700: "setecientos",
      800: "ochocientos", 900: "novecientos"}


def palabras(n):
    """Entero en palabras, para la voz: 2025 → «dos mil veinticinco»."""
    if n < 30: return _U[n]
    if n < 100: return _D[n // 10 * 10] + ("" if n % 10 == 0 else " y " + _U[n % 10])
    if n < 1000: return "cien" if n == 100 else _C[n // 100 * 100] + ("" if n % 100 == 0 else " " + palabras(n % 100))
    if n < 1_000_000:
        m, r = divmod(n, 1000); pre = "mil" if m == 1 else re.sub(r"(veinti)?uno$", lambda g: "veintiún" if g.group(1) else "un", palabras(m))+ " mil"
        return pre + ("" if r == 0 else " " + palabras(r))
    m = n // 1_000_000; r = n % 1_000_000
    return ("un millón" if m == 1 else re.sub(r"(veinti)?uno$", lambda g: "veintiún" if g.group(1) else "un", palabras(m)) + " millones") + ("" if r == 0 else " " + palabras(r))


def hablar(x):
    """Texto que se manda a la voz: las cifras escritas con dígitos (como en los subtítulos) pasan a palabras.
    «197.92» → «ciento noventa y siete punto noventa y dos»; «69,502» → «sesenta y nueve mil quinientos dos»; «%» → «por ciento».
    Para el femenino («doscientas sesiones», «una sesión») escribe el número con letras en el guion."""
    def dec(m):
        ent = palabras(int(m.group(1).replace(",", "")))
        if not m.group(2): return ent
        d = m.group(2)
        return ent + " punto " + ("cero " * (len(d) - len(d.lstrip("0")))) + (palabras(int(d)) if d.strip("0") else "")
    x = re.sub(r"\bP/U\b", "pe u", x); x = re.sub(r"\bP/E\b", "pe e", x); x = re.sub(r"\bPER\b", "per", x)
    x = re.sub(r"(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?", dec, x)
    return x.replace("%", " por ciento").replace(" ,", ",").replace("  ", " ").strip()


def frases(texto):
    out = []
    for f in re.split(r"(?<=[.!?])\s+", " ".join(str(texto).split())):
        f = f.strip()
        if not f: continue
        pend = [f]
        while pend:
            x = pend.pop(0); w = x.split()
            if len(w) <= MAX_PALABRAS: out.append(x); continue
            comas = [i for i, p in enumerate(w[:-1]) if p.endswith((",", ";", ":")) and 3 <= i < len(w) - 3]
            i = min(comas, key=lambda i: abs(i - len(w) / 2)) if comas else len(w) // 2
            pend[:0] = [" ".join(w[:i + 1]), " ".join(w[i + 1:])]
    return out


def clave(frase):
    return hashlib.sha1((VOZ + "|" + RATE + "|" + " ".join(str(frase).split())).encode()).hexdigest()[:16]


def textos(carpeta):
    """Todas las frases de la lección (escenas del vídeo y del Short en video.json, y la llamada a comentar si toca), sin repetir."""
    VJ = json.load(open(os.path.join(carpeta, "video.json")))
    T = [e["voz"] for e in VJ.get("escenas", []) if e.get("voz")] + [e["voz"] for e in VJ.get("short", []) if e.get("voz")]
    if cta(VJ): T += [CTA_VOZ, CTA_VOZ_CORTA]
    F, vistos = [], set()
    for t in T:
        for x in frases(t):
            if clave(x) not in vistos: vistos.add(clave(x)); F.append(x)
    return F
