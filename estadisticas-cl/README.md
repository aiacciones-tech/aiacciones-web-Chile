# Estadísticas del canal YouTube @aiaccioneschile

- Workflow `estadisticas-chile.yml` (diario 07:30 Santiago, últimos 28 días; solo lectura) con `scripts/estadisticas-chile.py`.
- Resultados en la rama `estadisticas-chile`: `informes/AAAA-MM-DD/estadisticas-chile.json` (todo) y `resumen.md`.
- Claude lo lanza a mano cambiando `estadisticas-cl/pedir.txt` en la rama de su hilo (ver `paths` del workflow) o con *Run workflow*.
- Datos: suscriptores, vistas, videos (Data API); por video vistas, minutos, % medio visto, suscriptores ganados; tráfico, países,
  edad/sexo, dispositivo, Shorts vs largos, búsquedas, curva de retención de los 3 largos más recientes (Analytics API).
- La subida de videos no se toca: sigue con `YT_REFRESH_TOKEN`.

## Token de estadísticas (una vez, con la cuenta Google dueña del canal)
1. Google Cloud (proyecto del cliente OAuth de `YT_CLIENT_ID`) > APIs y servicios > Biblioteca > **YouTube Analytics API** > Habilitar.
2. https://developers.google.com/oauthplayground > engranaje > *Use your own OAuth credentials* > Client ID y Secret de Chile.
3. Paso 1: `https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/yt-analytics.readonly` > *Authorize APIs*
   > cuenta del canal. Paso 2: *Exchange authorization code for tokens* > copiar el **Refresh token**.
4. GitHub > Settings > Secrets and variables > Actions > New secret `YT_STATS_REFRESH_TOKEN`. No cambiar `YT_REFRESH_TOKEN`.
Si sale `redirect_uri_mismatch`, añadir `https://developers.google.com/oauthplayground` a los URI de redirección del cliente.
