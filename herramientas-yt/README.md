# Línea de herramientas en los videos ya publicados (@aiaccioneschile)

Workflow `herramientas-yt-chile.yml` + `scripts/herramientas-yt-chile.py`. Los videos nuevos ya la llevan (`scripts/youtube.py`).
Claude lo lanza a mano cambiando `pedir.txt` en la rama del push trigger, o con *Run workflow*.

## Token de edición (una vez, con la cuenta Google dueña del canal)
1. https://developers.google.com/oauthplayground > engranaje > *Use your own OAuth credentials* > el mismo Client ID y Secret
   que usaste para `YT_STATS_REFRESH_TOKEN`.
2. Paso 1: escribir `https://www.googleapis.com/auth/youtube.force-ssl` > *Authorize APIs* > cuenta del canal @aiaccioneschile.
   Paso 2: *Exchange authorization code for tokens* > copiar el **Refresh token**.
3. GitHub > Settings > Secrets and variables > Actions > New secret `YT_EDIT_REFRESH_TOKEN`. No cambiar los otros tokens.
