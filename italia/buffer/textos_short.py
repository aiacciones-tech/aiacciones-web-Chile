"""Escribe post-facebook.txt, post-instagram.txt, post-threads.txt y post-linkedin.txt de un Short de AI Azioni Italia junto a su short.json.

  python3 italia/buffer/textos_short.py italia/shorts/<id>/short.json <carpeta_destino>

Si short.json trae "redes": {"facebook": "...", "instagram": "...", "threads": "...", "linkedin": "..."} usa esos textos; si no, los arma
con el título (sin #Shorts) y la descripción de "youtube". Threads (máx. 500): si no hay texto propio, se recorta por
párrafos el de Instagram (o el armado) y se quitan las líneas de solo hashtags. LinkedIn (máx. 3000): si no hay texto
propio, el de Facebook (o el armado). No pisa textos que ya existan.
"""
import json, os, re, sys

ruta, destino = sys.argv[1], sys.argv[2]
d = json.load(open(ruta, encoding="utf-8"))
redes = d.get("redes") or {}
yt = d.get("youtube") or {}
titulo = re.sub(r"\s*#shorts\b", "", yt.get("title", ""), flags=re.I).strip()
base = (titulo + "\n\n" + yt.get("description", "")).strip()
base = re.sub(r"\s*#Shorts\b", "", base).strip()
os.makedirs(destino, exist_ok=True)


def corto(texto, limite=500):
    """Quita las líneas de solo hashtags y recorta por párrafos hasta el límite."""
    lineas = [l for l in texto.splitlines() if not re.fullmatch(r"\s*(#\w+\s*)+", l)]
    parrafos, salida = re.split(r"\n\s*\n", "\n".join(lineas).strip()), ""
    for p in parrafos:
        prueba = (salida + "\n\n" + p).strip()
        if len(prueba) > limite:
            break
        salida = prueba
    return salida or texto[:limite - 1].rstrip() + "…"


for red, limite in (("facebook", 63206), ("instagram", 2200), ("threads", 500), ("linkedin", 3000)):
    archivo = os.path.join(destino, f"post-{red}.txt")
    if os.path.exists(archivo):
        continue
    texto = (redes.get(red) or "").strip()
    if not texto and red == "threads":
        texto = corto(redes.get("instagram") or base)
    if not texto and red == "linkedin":
        texto = (redes.get("facebook") or base).strip()
        texto = texto if len(texto) <= limite else corto(texto, limite)
    texto = (texto or base).strip()
    if not texto:
        sys.exit(f"Sin texto para {red}: añade \"redes\" o \"youtube\" a {ruta}")
    if len(texto) > limite:
        sys.exit(f"El texto de {red} tiene {len(texto)} caracteres (máximo {limite}).")
    open(archivo, "w", encoding="utf-8").write(texto + "\n")
    print(f"{archivo}: {len(texto)} caracteres")
