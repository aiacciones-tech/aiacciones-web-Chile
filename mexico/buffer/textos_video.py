"""Escribe post-facebook.txt, post-threads.txt y post-linkedin.txt de un vídeo horizontal de México con el enlace real del vídeo de YouTube.

  python3 mexico/buffer/textos_video.py mexico/videos/<id>/video.json <carpeta_destino>

Toma "redes"."facebook" del JSON (o, si no hay, el título y la descripción de "youtube") y cambia {youtube} por la URL
de youtube.json, que deja mexico/youtube/subir_short.py al subir. Sin youtube.json no escribe nada (el vídeo no se subió).
Threads (máx. 500): "redes"."threads" o, si no hay, el título con el enlace.
LinkedIn (máx. 3000): "redes"."linkedin" o, si no hay, el mismo texto de Facebook. Instagram necesita un vídeo vertical o una imagen, y para eso está el Short.
"""
import json, os, sys

ruta, destino = sys.argv[1], sys.argv[2]
d = json.load(open(ruta, encoding="utf-8"))
res = os.path.join(os.path.dirname(ruta), "youtube.json")
if not os.path.exists(res):
    sys.exit(f"No hay {res}: el vídeo no se subió a YouTube, no se publica en Facebook.")
yres = json.load(open(res)); url = yres["url"]
if yres.get("privacy") != "public":
    sys.exit(f"El vídeo quedó {yres.get('privacy')} en YouTube (no público): no se publica el enlace en Facebook.")
yt = d.get("youtube") or {}
texto = ((d.get("redes") or {}).get("facebook") or (yt.get("title", "") + "\n\n▶️ {youtube}")).strip()
texto = texto.replace("{youtube}", url) if "{youtube}" in texto else texto + f"\n\n▶️ {url}"
os.makedirs(destino, exist_ok=True)
archivo = os.path.join(destino, "post-facebook.txt")
if not os.path.exists(archivo):
    open(archivo, "w", encoding="utf-8").write(texto + "\n")
print(f"{archivo}: {len(texto)} caracteres, enlace {url}")
hilo = ((d.get("redes") or {}).get("threads") or (yt.get("title", "") + "\n\n▶️ {youtube}")).strip()
hilo = hilo.replace("{youtube}", url) if "{youtube}" in hilo else hilo + f"\n\n▶️ {url}"
if len(hilo) > 500:
    sys.exit(f"El texto de Threads tiene {len(hilo)} caracteres (máximo 500).")
archivo = os.path.join(destino, "post-threads.txt")
if not os.path.exists(archivo):
    open(archivo, "w", encoding="utf-8").write(hilo + "\n")
print(f"{archivo}: {len(hilo)} caracteres")
lk = ((d.get("redes") or {}).get("linkedin") or "").strip()
lk = (lk.replace("{youtube}", url) if "{youtube}" in lk else lk + f"\n\n▶️ {url}") if lk else texto
if len(lk) > 3000:
    sys.exit(f"El texto de LinkedIn tiene {len(lk)} caracteres (máximo 3000).")
archivo = os.path.join(destino, "post-linkedin.txt")
if not os.path.exists(archivo):
    open(archivo, "w", encoding="utf-8").write(lk + "\n")
print(f"{archivo}: {len(lk)} caracteres")
