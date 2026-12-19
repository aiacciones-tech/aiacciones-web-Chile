"""Baja los documentos oficiales de un capítulo fundamental (video.json → "documentos": [urls]) y los pasa a texto (pdftotext -layout).
Corre en Actions (educativo-mexico.yml): el contenedor de Claude no llega a gmexico.com. uso: python3 documentos.py <video.json> <salida>"""
import json, os, subprocess, sys, urllib.request
VJ = json.load(open(sys.argv[1])); out = os.path.join(sys.argv[2], "docs"); os.makedirs(out, exist_ok=True)
for k, u in enumerate(VJ.get("documentos", [])):
    p = os.path.join(out, f"{k:02d}.pdf")
    try:
        r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36"})
        open(p, "wb").write(urllib.request.urlopen(r, timeout=90).read())
        subprocess.run(["pdftotext", "-layout", p, p[:-4] + ".txt"], check=True); print("ok", u)
    except Exception as e:
        print("falló", u, e)
