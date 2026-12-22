"""Telegram del canal en inglés UAE Stocks & Dividends (t.me/UAEDividends, código uaeen). Lo usa .github/workflows/telegram-UAEEN.yml.

Anuncia en el canal de Telegram, en inglés, cada vídeo y Short de cola-uaeen/ (rama youtube-cola) que ya es público en YouTube.
Reutiliza scripts/telegram.py (sin cambiarlo) para hablar con la API de Telegram.

  - Vídeo largo: foto (miniatura.png) con el pie: título, resumen sacado de la descripción y enlace al vídeo.
  - Short (carpeta con "short" en el nombre): el vídeo nativo (video.mp4) con pie y enlaces al Short y al vídeo completo.
  - Si la carpeta trae post-telegram.txt, se usa ese texto ({youtube} = enlace del vídeo, {video:<slug>} = enlace de otro vídeo).
  - Siempre termina con el enlace al canal de YouTube y el aviso de IA / no asesoramiento.
Lo publicado queda en <carpeta>/telegram.json y no se repite. Las carpetas prueba-* y los vídeos no públicos se ignoran.

  python3 uaeen/telegram/telegram-UAEEN.py verificar               # bot y canal (no publica)
  python3 uaeen/telegram/telegram-UAEEN.py ver <cola-uaeen>         # muestra lo que publicaría (no publica)
  python3 uaeen/telegram/telegram-UAEEN.py publicar <cola-uaeen>    # publica lo pendiente

Variables: TELEGRAM_BOT_TOKEN (secreto TELEGRAM_BOT_TOKEN_UAEEN), TELEGRAM_CHANNEL (TELEGRAM_CHANNEL_UAEEN, p. ej. @UAEDividends),
opcional TELEGRAM_DESDE (ISO: ignora lo subido antes). Solo biblioteca estándar.
"""
import html, importlib.util, json, os, re, sys, time

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_spec = importlib.util.spec_from_file_location("tg_comun", os.path.join(RAIZ, "scripts", "telegram.py"))
tg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tg)

YOUTUBE = "https://www.youtube.com/@UAEDividends"
PIE = ("🔔 Subscribe on YouTube: " + YOUTUBE + "\n"
       "🤖 Presented by Oliver, our AI virtual presenter (synthetic voice). Education only, not financial advice.")
LIMITE = 1024          # pie de foto/vídeo en Telegram
LIMITE_VIDEO = 48 * 1024 * 1024
REGISTRO = "telegram.json"


def resultado(base, slug):
    p = os.path.join(base, slug, "resultado.json")
    return json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else None


def enlace(res, short):
    return f"https://youtube.com/shorts/{res['videoId']}" if short else f"https://youtu.be/{res['videoId']}"


def resumen(desc, cupo):
    """Primeros bloques de la descripción de YouTube (sin capítulos, fuentes, aviso de IA, hashtags ni enlaces internos)."""
    cuerpo = ""
    for bloque in desc.split("\n\n"):
        b = bloque.strip()
        if not b:
            continue
        if b.lower().startswith(("chapters", "sources", "source", "prices", "data:", "past dividends", "subscribe", "🤖", "#")) \
                or "{video:" in b or b.lower().startswith("full video"):
            if cuerpo:
                break
            continue
        if cuerpo and len(cuerpo) + len(b) + 2 > cupo:
            break
        if not cuerpo and len(b) > cupo:
            b = b[:cupo - 1].rsplit(" ", 1)[0] + "…"
        cuerpo += ("\n\n" if cuerpo else "") + b
    return cuerpo


def texto_de(base, slug, res, short):
    carpeta = os.path.join(base, slug)
    yt_url = enlace(res, short)

    def video_de(m):
        r = resultado(base, m.group(1))
        return enlace(r, "short" in m.group(1)) if r else ""

    propio = os.path.join(carpeta, "post-telegram.txt")
    if os.path.isfile(propio):
        t = open(propio, encoding="utf-8").read().strip().replace("{youtube}", yt_url)
        t = html.escape(re.sub(r"\{video:([^}]+)\}", video_de, t), quote=False)
        return t if YOUTUBE.split("//")[1].lower() in t.lower() else f"{t}\n\n{html.escape(PIE, quote=False)}"

    meta = json.load(open(os.path.join(carpeta, "meta.json"), encoding="utf-8"))
    titulo = re.sub(r"\s*#shorts?\b", "", meta.get("title", ""), flags=re.I).strip()
    completo = re.search(r"\{video:([^}]+)\}", meta.get("description", ""))
    lineas = [("🎬 Watch the Short: " if short else "▶️ Watch the video: ") + yt_url]
    if short and completo and video_de(completo):
        lineas.append("📺 Full video: " + video_de(completo))
    fijo = len(titulo) + sum(len(l) + 1 for l in lineas) + len(PIE) + 12
    cuerpo = resumen(meta.get("description", ""), LIMITE - fijo)
    partes = [f"<b>{html.escape(titulo, quote=False)}</b>"]
    if cuerpo:
        partes.append(html.escape(cuerpo, quote=False))
    partes.append(html.escape("\n".join(lineas), quote=False))
    partes.append(html.escape(PIE, quote=False))
    return "\n\n".join(partes)


def pendientes(base):
    desde = os.environ.get("TELEGRAM_DESDE", "").strip()
    lista = []
    for slug in sorted(os.listdir(base)):
        carpeta = os.path.join(base, slug)
        if slug.startswith("prueba") or not os.path.isdir(carpeta) or os.path.exists(os.path.join(carpeta, REGISTRO)):
            continue
        res = resultado(base, slug)
        if not res:
            if os.path.isfile(os.path.join(carpeta, "meta.json")):
                print(f"{slug}: esperando que se suba a YouTube")
            continue
        if res.get("privacy") != "public":
            print(f"{slug}: no es público todavía ({res.get('privacy')})")
            continue
        if desde and res.get("subido", "") < desde:
            continue
        short = "short" in slug.lower()
        # Si el Short se subió a la vez que su vídeo largo, el largo va antes.
        lista.append((res.get("subido", "")[:16], short, slug, res))
    lista.sort()
    return [(slug, res, short) for _, short, slug, res in lista]


def publicar(base, solo_ver=False):
    destino = None if solo_ver else tg.canal()
    lista = pendientes(base)
    if not lista:
        print("No hay nada pendiente para Telegram.")
        return
    for slug, res, short in lista:
        carpeta = os.path.join(base, slug)
        texto = texto_de(base, slug, res, short)
        video = os.path.join(carpeta, "video.mp4")
        foto = os.path.join(carpeta, "miniatura.png")
        if short and os.path.isfile(video) and os.path.getsize(video) <= LIMITE_VIDEO:
            modo, archivo = "sendVideo", ("video", video)
        elif os.path.isfile(foto):
            modo, archivo = "sendPhoto", ("photo", foto)
        else:
            modo, archivo = "sendMessage", None
        if solo_ver:
            print(f"===== {slug} ({modo}, {len(texto)} caracteres)\n{texto}\n")
            continue
        ids = []
        campos = {"chat_id": destino, "parse_mode": "HTML"}
        if modo == "sendMessage":
            ids.append(tg.llamar("sendMessage", dict(campos, text=texto))["message_id"])
        elif len(texto) <= LIMITE:
            extra = {"supports_streaming": "true"} if modo == "sendVideo" else {}
            ids.append(tg.llamar(modo, dict(campos, caption=texto, **extra), archivo)["message_id"])
        else:
            ids.append(tg.llamar(modo, {"chat_id": destino}, archivo)["message_id"])
            ids.append(tg.llamar("sendMessage", dict(campos, text=texto))["message_id"])
        with open(os.path.join(carpeta, REGISTRO), "w", encoding="utf-8") as f:
            json.dump({"canal": destino, "mensajes": ids, "modo": modo, "texto": texto,
                       "fecha": time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime())}, f, ensure_ascii=False, indent=1)
        print(f"{slug}: publicado en {destino} ({modo}, mensajes {ids})")
        time.sleep(3)


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "verificar":
        tg.verificar()
    elif len(sys.argv) >= 3 and sys.argv[1] in ("publicar", "ver"):
        publicar(sys.argv[2], solo_ver=sys.argv[1] == "ver")
    else:
        sys.exit(__doc__)
