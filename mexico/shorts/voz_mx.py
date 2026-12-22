"""Voz de Mateo (es-MX-JorgeNeural, edge-tts) para un Short de México: una pista por escena en <carpeta>/voz/<i>.mp3.
Se ejecuta en GitHub Actions (short-mexico.yml): el contenedor de Claude no llega al servicio de voz.
uso: python3 voz_mx.py mexico/shorts/<id>/short.json"""
import asyncio, json, os, sys
import edge_tts

async def main(spec):
    S = json.load(open(spec)); out = os.path.join(os.path.dirname(os.path.abspath(spec)), "voz"); os.makedirs(out, exist_ok=True)
    voz = S.get("voz", "es-MX-JorgeNeural"); rate = S.get("rate", "+0%")
    for i, e in enumerate(S["escenas"]):
        for intento in range(4):
            try:
                await edge_tts.Communicate(e["voz"], voz, rate=rate).save(os.path.join(out, f"{i}.mp3")); break
            except Exception as ex:
                print("reintento", i, ex); await asyncio.sleep(3 * (intento + 1))
        else:
            sys.exit(f"sin audio para la escena {i}")
        print("ok", i)

asyncio.run(main(sys.argv[1]))
