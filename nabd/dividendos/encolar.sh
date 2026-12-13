#!/bin/bash
# bash encolar.sh <carpeta de la semana>: deja el Short «توزيعات الأسبوع» en espera-nabd/<base>-short/ de la rama youtube-cola con
# publicar.txt = el domingo a las 12:05 de Riad (09:05 UTC; franja de Daniel: 12:00-14:00, 13-dic-2026) y sin_largo.txt (Short suelto).
# liberar-Nabd.yml lo pasa a cola-nabd/ a su hora y lanza youtube-Nabd.yml (Short público), telegram-Nabd.yml (post-telegram.txt con la
# portada) y buffer-Nabd.yml (X, LinkedIn con el vídeo, TikTok e Instagram Reel). Facebook y Threads: fuera hasta nuevo aviso (22-nov-2026).
# Termina enseguida: no hace falta esperar. Si se llama pasada la franja (después de las 11:00 UTC), publica en 5 min con aviso; desde las
# 13:00 UTC no publica (choca con el calendario de resultados de las 16:00 UTC) y hay que avisar a Daniel. ESPERAR_ID=1 espera el ID de YouTube.
set -e
B=$(cd "$1" && pwd); BASE=$(python3 -c "import json;print(json.load(open('$B/video.json'))['base'])"); S=${SCRATCH:-/tmp/nabd-scratch}; mkdir -p $S
POSTS="x telegram linkedin tiktok instagram"
for f in $BASE-Nabd.mp4 meta-short-$BASE-Nabd.json miniatura-$BASE-Nabd.png $(for p in $POSTS; do echo post-$p-$BASE-Nabd.txt; done); do
  test -s "$B/$f" || { echo "falta $B/$f"; exit 1; }
done
grep -q UCRU3n034y5dJBEGnhAKjhfQ $B/meta-short-$BASE-Nabd.json || { echo "falta el enlace del canal"; exit 1; }
grep -q "aiacciones.es/nabd" $B/meta-short-$BASE-Nabd.json || { echo "falta el enlace de herramientas"; exit 1; }
HOY=$(date -u +%F); AHORA=$(date -u +%H%M)
if [ "$(date -u +%u)" = 7 ] && [ "$AHORA" -lt 0905 ]; then PUB="${HOY}T09:05:00+00:00"
elif [ "$(date -u +%u)" = 7 ] && [ "$AHORA" -lt 1300 ]; then
  PUB=$(date -u -d '+5 min' +%FT%H:%M:00+00:00); [ "$AHORA" -lt 1100 ] || echo "AVISO: pasan las 11:00 UTC (14:00 Riad); se publica igual en 5 min."
elif [ "$(date -u +%u)" = 7 ]; then echo "ERROR: pasan las 13:00 UTC (16:00 Riad): no se publica; avisa a Daniel."; exit 1
else PUB="$(date -u -d 'next sunday' +%F)T09:05:00+00:00"; echo "No es domingo: queda para el domingo $PUB"; fi
[ -n "$PUBLICAR" ] && PUB="$PUBLICAR"
if [ ! -d $S/cola ]; then
  git clone -q --depth 1 --filter=blob:none --sparse -b youtube-cola https://github.com/aiacciones-tech/aiacciones-web-Chile.git $S/cola
  (cd $S/cola && git sparse-checkout set cola-nabd espera-nabd)
fi
cd $S/cola; git pull -q origin youtube-cola 2>/dev/null || true
git config user.name "aiacciones-bot"; git config user.email "aiacciones-bot@users.noreply.github.com"
C=espera-nabd/$BASE-short
{ [ -e $C ] || [ -e cola-nabd/$BASE-short ]; } && { echo "ya encolado: $BASE-short"; exit 1; }
mkdir -p $C
cp $B/$BASE-Nabd.mp4 $C/video.mp4; cp $B/meta-short-$BASE-Nabd.json $C/meta.json; cp $B/miniatura-$BASE-Nabd.png $C/miniatura.png
for p in $POSTS; do cp $B/post-$p-$BASE-Nabd.txt $C/post-$p.txt; done
echo "$PUB" > $C/publicar.txt; echo "Short semanal suelto (nabd/dividendos)" > $C/sin_largo.txt
git add $C; git commit -qm "Espera Nabd: dividendos de la semana, $BASE (Short, $PUB)"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
echo "programado: $C para $PUB"
# Lanza la cadena de liberar-Nabd.yml (duerme hasta la hora y publica; el cron de GitHub se retrasa)
gh api -X POST repos/aiacciones-tech/aiacciones-web-chile/actions/workflows/liberar-Nabd.yml/dispatches -f ref=main 2>/dev/null || echo "no pude lanzar liberar-Nabd.yml (lo hará su cron)"
if [ "$ESPERAR_ID" = 1 ]; then
  for i in $(seq 240); do git pull -q origin youtube-cola 2>/dev/null; [ -f cola-nabd/$BASE-short/resultado.json ] && break; sleep 30; done
  SH=$(python3 -c "import json;print(json.load(open('cola-nabd/$BASE-short/resultado.json'))['videoId'])")
  echo "dividendos Nabd $BASE: Short https://youtube.com/shorts/$SH" | tee -a $B/ids.txt
fi
