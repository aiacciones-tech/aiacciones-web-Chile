"""Genera locuciones sueltas con edge-tts para revisar voces o un guion antes de publicar (lo usa voz-italia.yml en GitHub Actions:
el contenedor de Claude no llega al servicio de voz).
pedido: {"listar": "it-IT" (opcional, escribe voces.txt), "items": [{"archivo": "diego.mp3", "voz": "it-IT-DiegoNeural", "rate": "+5%", "texto": "..."}]}
uso: python3 italia/voz/voz_pedido.py <pedido.json> <carpeta_salida>"""
import asyncio, json, os, re, sys
import edge_tts


async def main(ped, out):
    P = json.load(open(ped, encoding="utf-8")); os.makedirs(out, exist_ok=True)
    if P.get("listar"):  # {"listar": "it-"}: escribe voces.txt con las voces cuyo nombre empieza así
        vs = [v for v in await edge_tts.list_voices() if v["ShortName"].startswith(P["listar"])]
        open(os.path.join(out, "voces.txt"), "w").write("\n".join(f'{v["ShortName"]}\t{v["Gender"]}\t{v.get("FriendlyName", "")}' for v in vs) + "\n")
    for it in P.get("items", []):
        nombre = it["archivo"]
        if not re.fullmatch(r"[A-Za-z0-9_.-]+\.mp3", nombre):
            sys.exit(f"nombre de archivo no válido: {nombre}")
        for intento in range(4):
            try:
                await edge_tts.Communicate(it["texto"], it.get("voz", "it-IT-DiegoNeural"), rate=it.get("rate", "+0%")).save(os.path.join(out, nombre))
                break
            except Exception as ex:
                print("reintento", nombre, ex); await asyncio.sleep(3 * (intento + 1))
        else:
            sys.exit(f"sin audio para {nombre}")
        print("ok", nombre)

asyncio.run(main(sys.argv[1], sys.argv[2]))
