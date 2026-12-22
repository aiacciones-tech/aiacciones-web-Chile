# UAE Stocks & Dividends (@UAEDividends) — canal en inglés, código `uaeen`

Canal de YouTube en inglés sobre acciones de los Emiratos (DFM + ADX). Todo lo suyo vive en `uaeen/`, en los workflows
`*-UAEEN.yml` y en `cola-uaeen/` de la rama `youtube-cola`. Sus secretos terminan en `_UAEEN`.
**No toca nada del canal árabe @AIStocksUAE** (`eau/`, `cola-eau/`, `*-eau.yml`, secretos `_EAU`).

## Subida a YouTube
- `uaeen/youtube/subir-UAEEN.py` reutiliza `scripts/youtube.py` sin cambiarlo y añade:
  - **comprobación del canal antes de subir**: si el token no es de "UAE Stocks & Dividends" (o de la variable
    `YT_UAEEN_CHANNEL_ID`, si existe), para sin subir nada;
  - inglés (`en` / audio `en-GB`), categoría Education (27), privado por defecto, `containsSyntheticMedia: true`
    y la línea de aviso de IA al final de la descripción si falta.
- `youtube-UAEEN.yml`: se lanza al subir un `meta.json` a `cola-uaeen/` de `youtube-cola`, o a mano con
  *Run workflow* > `modo` = `verificar` (no sube nada), `subir` o `miniaturas`. El código se toma siempre de `main`.
- Cada vídeo: `cola-uaeen/<slug>/` con `video.mp4`, `miniatura.png` (opcional) y `meta.json`
  (`{"title", "description", "tags", "privacy"}`); `{video:<slug>}` en la descripción enlaza a otro vídeo ya subido.
  Al subir queda `resultado.json` con el ID.

## Secretos (Settings > Secrets and variables > Actions)
Guía clic a clic: https://claude.ai/artifact/Enz6QdRppVBokUob3WUKHP

| Secreto | Permisos (OAuth Playground) | Uso |
|---|---|---|
| `YT_UAEEN_CLIENT_ID` / `YT_UAEEN_CLIENT_SECRET` | — | cliente OAuth (web, redirect `https://developers.google.com/oauthplayground`, app «En producción») |
| `YT_UAEEN_REFRESH_TOKEN` | `youtube.upload youtube` | subida, miniaturas, títulos, listas |
| `YT_UAEEN_STATS_REFRESH_TOKEN` | `youtube.readonly yt-analytics.readonly` | estadísticas (solo lectura) |
| `YT_UAEEN_COMENTARIOS_REFRESH_TOKEN` (opcional) | `youtube.force-ssl` | comentarios |
| `AZURE_SPEECH_KEY_UAEEN` / `AZURE_SPEECH_REGION_UAEEN` | — | voz `en-GB-RyanNeural` |
| `BUFFER_API_KEY_UAEEN` / `BUFFER_API_KEY_UAEEN2` | — | redes (cuenta 1: X, Instagram, LinkedIn; cuenta 2: TikTok, Threads) |
| `TELEGRAM_BOT_TOKEN_UAEEN` / `TELEGRAM_CHANNEL_UAEEN` | — | Telegram (bot administrador del canal) |

Variable (no secreto): `YT_UAEEN_CHANNEL_ID`, el ID que muestra `modo=verificar`.
Canal verificado por teléfono (youtube.com/verify) o las miniaturas dan 403.

## Puesta en marcha
1. Daniel crea los secretos y fusiona en `main` el PR con este README, el subidor y `youtube-UAEEN.yml`
   (GitHub solo deja lanzar a mano workflows que ya están en `main`).
2. *Actions > Subir videos a YouTube (UAE Stocks & Dividends) > Run workflow* con `modo=verificar`: tiene que decir
   `OK subida: canal "UAE Stocks & Dividends"`, `OK estadísticas` y `OK Azure`. Guardar el ID del canal como variable.
3. Copiar `youtube-UAEEN.yml` a la rama `youtube-cola` (los `push` usan la copia de esa rama).
4. Vídeo de prueba **privado** en `cola-uaeen/prueba-*`; Daniel confirma el canal y se borra.

## Telegram (t.me/UAEDividends)
- `uaeen/telegram/telegram-UAEEN.py` (reutiliza `scripts/telegram.py` sin cambiarlo) + `telegram-UAEEN.yml`: al terminar cada
  subida a YouTube anuncia en el canal de Telegram, en inglés, lo que ya es público: vídeo largo = miniatura + resumen de la
  descripción + enlace; Short = vídeo nativo + enlaces al Short y al vídeo completo. Siempre cierra con el enlace a
  @UAEDividends y el aviso de Oliver (IA, voz sintética, no es asesoramiento).
- Texto propio opcional: `post-telegram.txt` en la carpeta de la cola (`{youtube}` y `{video:<slug>}` se reemplazan).
- Queda `telegram.json` en la carpeta y no se repite. `prueba-*` y vídeos no públicos se ignoran.
- *Run workflow* > `modo` = `verificar` (bot y canal), `ver` (muestra los posts sin publicar) o `publicar`.
- Secretos: `TELEGRAM_BOT_TOKEN_UAEEN` y `TELEGRAM_CHANNEL_UAEEN` (si falta el canal, usa `@UAEDividends`).

## Short semanal «UAE Dividends This Week» (domingos 12:00-14:00 EAU)
Pedido de Daniel del 13-dic-2026: dividendos que pagan las acciones de DFM y ADX de lunes a viernes, los nuevos anuncios y lo pagado la
semana anterior, 45-60 s, Oliver con voz Piper. Si en la semana no paga nadie, no se publica. Todo en `uaeen/dividendos/README.md`
(datos: `dividendos-semana-UAEEN.yml` → `semana/` de la rama `datos-uaeen`).

## Foto de la empresa en cada vídeo (13-dic-2026, Daniel, permanente)
Cada vídeo de acciones lleva una foto de la empresa de la que habla, solo de Wikimedia Commons con licencia libre y crédito; sin foto libre,
sin foto. Biblioteca y pasos en `uaeen/fotos/README.md` (`fotos-UAEEN.yml`).
