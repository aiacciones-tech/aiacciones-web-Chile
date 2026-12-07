"""Escribe post-facebook.txt y post-instagram.txt de un Short de México junto a su short.json.

  python3 mexico/buffer/textos_short.py mexico/shorts/<id>/short.json <carpeta_destino>

Si short.json trae "redes": {"facebook": "...", "instagram": "..."} usa esos textos; si no, los arma con el título
(sin #Shorts) y la descripción de "youtube". No pisa textos que ya existan en la carpeta destino.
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
for red, limite in (("facebook", 63206), ("instagram", 2200)):
    archivo = os.path.join(destino, f"post-{red}.txt")
    if os.path.exists(archivo):
        continue
    texto = (redes.get(red) or base).strip()
    if not texto:
        sys.exit(f"Sin texto para {red}: añade \"redes\" o \"youtube\" a {ruta}")
    if len(texto) > limite:
        sys.exit(f"El texto de {red} tiene {len(texto)} caracteres (máximo {limite}).")
    open(archivo, "w", encoding="utf-8").write(texto + "\n")
    print(f"{archivo}: {len(texto)} caracteres")
