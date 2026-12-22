#!/usr/bin/env python3
"""Publica en el canal de Telegram de AI Azioni Italia (https://t.me/aiazioniitalia).

  python3 italia/telegram/telegram_it.py verificar                  prueba el bot y el canal (no publica)
  python3 italia/telegram/telegram_it.py texto <json> <carpeta>     escribe <carpeta>/post-telegram.txt de un vídeo o Short
  python3 italia/telegram/telegram_it.py publicar <carpeta> [--fijar]

Credenciales: secreto TELEGRAM_IT_BOT_TOKEN (llega como TELEGRAM_BOT_TOKEN) y, opcional, TELEGRAM_CHANNEL
(por defecto @aiazioniitalia). El bot tiene que ser administrador del canal con permiso para publicar.

texto: usa "redes"."telegram" del JSON si existe ({youtube} se cambia por el enlace); si no, el post-facebook.txt
(vídeos, ya trae el enlace) o el post-instagram.txt (Shorts) de la carpeta, más el enlace del vídeo. Necesita
youtube.json (en la carpeta o junto al JSON) con privacy "public"; si no, no escribe nada (no se anuncia un vídeo
privado) y publicar no hace nada.

publicar: post-telegram.txt (+ imagen.png si existe, como foto con pie; si el texto pasa de 1024, foto y luego
mensaje). Sin imagen va como mensaje con la vista previa del enlace de youtube.json. Deja telegram.json con el id
del mensaje, así relanzar no repite. --fijar fija el mensaje en el canal.
"""
import json, os, re, sys, time, urllib.error, urllib.request, uuid

API = "https://api.telegram.org/bot{token}/{metodo}"
REGISTRO = "telegram.json"


def llamar(metodo, campos=None, archivo=None):
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        sys.exit("Falta el secreto TELEGRAM_IT_BOT_TOKEN.")
    url = API.format(token=token, metodo=metodo)
    campos = {k: v for k, v in (campos or {}).items() if v is not None}
    if archivo:
        limite = uuid.uuid4().hex
        partes = []
        for k, v in campos.items():
            v = json.dumps(v) if isinstance(v, (dict, list, bool)) else v
            partes.append(f'--{limite}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        campo, ruta = archivo
        partes.append((f'--{limite}\r\nContent-Disposition: form-data; name="{campo}"; filename="{os.path.basename(ruta)}"'
                       f'\r\nContent-Type: application/octet-stream\r\n\r\n').encode())
        partes.append(open(ruta, "rb").read())
        partes.append(f"\r\n--{limite}--\r\n".encode())
        datos, tipo = b"".join(partes), f"multipart/form-data; boundary={limite}"
    else:
        datos, tipo = json.dumps(campos).encode(), "application/json"
    req = urllib.request.Request(url, data=datos, headers={"Content-Type": tipo})
    for intento in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)["result"]
        except urllib.error.HTTPError as e:
            cuerpo = json.loads(e.read().decode() or "{}")
            espera = cuerpo.get("parameters", {}).get("retry_after")
            if e.code == 429 and espera and intento < 2:
                time.sleep(int(espera) + 1)
                continue
            sys.exit(f"Telegram {metodo}: error {e.code}: {cuerpo.get('description', cuerpo)}")


def canal():
    c = os.environ.get("TELEGRAM_CHANNEL", "").strip() or "@aiazioniitalia"
    if c.startswith(("https://t.me/", "t.me/")):
        c = "@" + c.rstrip("/").rsplit("/", 1)[1]
    elif not c.startswith("@") and not c.lstrip("-").isdigit():
        c = "@" + c
    return c


def verificar():
    bot = llamar("getMe")
    print(f"Bot: @{bot['username']} ({bot['first_name']})")
    chat = llamar("getChat", {"chat_id": canal()})
    print(f"Canal: {chat.get('title')} (@{chat.get('username', '-')}, id {chat['id']})")
    if "itali" not in (chat.get("title") or "").lower():
        sys.exit("El canal no parece el de AI Azioni Italia: revisa TELEGRAM_CHANNEL_IT.")
    try:
        yo = llamar("getChatMember", {"chat_id": chat["id"], "user_id": bot["id"]})
    except SystemExit as e:
        # "member list is inaccessible": el bot no está en el canal (hay que añadirlo como administrador).
        sys.exit(f"{e}\nAñade el bot como administrador del canal con permiso para publicar.")
    if yo.get("status") not in ("administrator", "creator") or not yo.get("can_post_messages", yo["status"] == "creator"):
        sys.exit("El bot no es administrador del canal o no tiene permiso para publicar mensajes.")
    print("El bot es administrador y puede publicar.")


def texto(ruta_json, carpeta):
    destino = os.path.join(carpeta, "post-telegram.txt")
    if os.path.exists(destino):
        return print(f"{destino} ya existe")
    res = os.path.join(carpeta, "youtube.json")
    if not os.path.exists(res):
        res = os.path.join(os.path.dirname(ruta_json), "youtube.json")
    if not os.path.exists(res):
        return print("No hay youtube.json: el vídeo no se subió, no se anuncia en Telegram.")
    yres = json.load(open(res, encoding="utf-8"))
    if yres.get("privacy") != "public":
        return print(f"El vídeo quedó {yres.get('privacy')} en YouTube: no se anuncia en Telegram.")
    url = yres["url"]
    if "shorts" in os.path.normpath(ruta_json).split(os.sep) and yres.get("videoId"):
        url = f"https://www.youtube.com/shorts/{yres['videoId']}"
    d = json.load(open(ruta_json, encoding="utf-8"))
    t = ((d.get("redes") or {}).get("telegram") or "").strip()
    if not t:
        for nombre in ("post-facebook.txt", "post-instagram.txt") if "videos" in ruta_json else ("post-instagram.txt", "post-facebook.txt"):
            p = os.path.join(carpeta, nombre)
            if os.path.exists(p):
                t = open(p, encoding="utf-8").read().strip()
                break
    if not t:
        yt = d.get("youtube") or {}
        t = (re.sub(r"\s*#shorts\b", "", yt.get("title", ""), flags=re.I) + "\n\n" + yt.get("description", "")).strip()
    t = re.sub(r"\s*#Shorts\b", "", t)
    if "{youtube}" in t:
        t = t.replace("{youtube}", url)
    elif url not in t and yres.get("videoId", "-") not in t:
        t += f"\n\n▶️ {url}"
    os.makedirs(carpeta, exist_ok=True)
    open(destino, "w", encoding="utf-8").write(t.strip() + "\n")
    open(os.path.join(carpeta, "telegram-enlace.txt"), "w").write(url + "\n")
    print(f"{destino}: {len(t)} caracteres, enlace {url}")


def publicar(carpeta, fijar=False):
    reg = os.path.join(carpeta, REGISTRO)
    if os.path.exists(reg):
        return print(f"{carpeta}: ya publicado en Telegram ({open(reg).read().strip()})")
    archivo = os.path.join(carpeta, "post-telegram.txt")
    if not os.path.exists(archivo):
        return print(f"{carpeta}: sin post-telegram.txt, no se publica en Telegram.")
    t = open(archivo, encoding="utf-8").read().strip()
    if len(t) > 4096:
        sys.exit(f"{carpeta}: el texto tiene {len(t)} caracteres (máximo 4096).")
    chat, imagen = canal(), os.path.join(carpeta, "imagen.png")
    enlace = os.path.join(carpeta, "telegram-enlace.txt")
    ids = []
    if os.path.exists(imagen):
        pie = t if len(t) <= 1024 else None
        ids.append(llamar("sendPhoto", {"chat_id": chat, "caption": pie}, ("photo", imagen))["message_id"])
        if pie is None:
            ids.append(llamar("sendMessage", {"chat_id": chat, "text": t,
                                              "link_preview_options": {"is_disabled": True}})["message_id"])
    else:
        vista = {"is_disabled": False}
        if os.path.exists(enlace):
            vista = {"url": open(enlace).read().strip(), "prefer_large_media": True}
        ids.append(llamar("sendMessage", {"chat_id": chat, "text": t, "link_preview_options": vista})["message_id"])
    if fijar:
        llamar("pinChatMessage", {"chat_id": chat, "message_id": ids[0], "disable_notification": True})
    json.dump({"mensajes": ids, "canal": chat, "fijado": fijar, "fecha": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
              open(reg, "w"), indent=1)
    nombre = chat.lstrip("@")
    print(f"{carpeta}: publicado https://t.me/{nombre}/{ids[0]}" + (" (fijado)" if fijar else ""))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["verificar"]:
        verificar()
    elif args[:1] == ["texto"] and len(args) == 3:
        texto(args[1], args[2])
    elif args[:1] == ["publicar"] and len(args) >= 2:
        publicar(args[1], "--fijar" in args)
    else:
        sys.exit(__doc__)
