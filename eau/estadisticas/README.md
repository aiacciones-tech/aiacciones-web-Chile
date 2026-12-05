# Estadísticas de AI Stocks UAE (@AIStocksUAE)

- Workflow `estadisticas-eau.yml` (lunes 08:00 Dubái, últimos 7 días; solo lectura) con `scripts/estadisticas-eau.py`.
- Resultado: issue «Informe semanal EAU AAAA-MM-DD» y rama `estadisticas-eau` (`informes-eau/informe-AAAA-MM-DD-UAE.md` + `snapshot-UAE.json`).
- *Actions > Informe semanal de estadísticas (EAU) > Run workflow* lo genera en el momento (`dias=28` para un mes).
  Claude lo lanza cambiando `eau/estadisticas/pedir.txt` en la rama de su hilo (ver `push` del workflow).
- YouTube: suscriptores, vistas y vídeos (Data API); con Analytics, vistas, minutos vistos, duración media, suscriptores
  ganados/perdidos, fuentes de tráfico y los 10 vídeos más vistos del período. Además Buffer (X, Instagram, TikTok, LinkedIn,
  Threads) y Telegram. El pie del informe dice qué permisos tiene el token.
- La subida de vídeos no se toca: `youtube-eau.yml` sigue con `YT_EAU_REFRESH_TOKEN`.

## Token de estadísticas (una vez, ~10 min, con la cuenta Google dueña del canal)
1. Google Cloud (el proyecto del cliente OAuth de `YT_EAU_CLIENT_ID`) > APIs y servicios > Biblioteca > **YouTube Analytics API** > Habilitar.
2. https://developers.google.com/oauthplayground > engranaje > *Use your own OAuth credentials* > el Client ID y Client Secret de EAU.
3. Paso 1: escribe `https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/yt-analytics.readonly`
   > *Authorize APIs* > entra con la cuenta de @AIStocksUAE (si pide elegir canal, el de AI Stocks UAE).
   Paso 2: *Exchange authorization code for tokens* > copia el **Refresh token**.
4. GitHub > Settings > Secrets and variables > Actions > *New repository secret* `YT_EAU_STATS_REFRESH_TOKEN` con ese valor.
   **No cambies `YT_EAU_REFRESH_TOKEN`.**
Si sale `redirect_uri_mismatch`, añade `https://developers.google.com/oauthplayground` a los URI de redirección autorizados del cliente.
Si la pantalla de consentimiento está en modo «Prueba», el token caduca a los 7 días: ponla «En producción».
