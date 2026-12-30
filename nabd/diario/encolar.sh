#!/bin/bash
# bash encolar.sh <carpeta del día>: encola el video diario en árabe de Wall Street y su Short en cola-nabd/bolsa-<fecha>[-short]/ de la rama youtube-cola.
# Después youtube-Nabd.yml los sube al canal Nabd Wall Street (نبض وول ستريت).
# El post de Telegram (post-telegram-<fecha>-Nabd.txt) va como post-telegram.txt del video largo: telegram-Nabd.yml lo publica
# con la miniatura cuando el video ya está en YouTube. El post de LinkedIn (post-linkedin-<fecha>-Nabd.txt) va como
# post-linkedin.txt del Short: buffer-Nabd.yml lo manda a la página de LinkedIn con el Short adjunto. El post de X (post-x-<fecha>-Nabd.txt)
# va como post-x.txt del video largo: buffer-Nabd.yml lo manda a X con el enlace al video (si X no está conectado en Buffer, espera).
# El post de TikTok (post-tiktok-<fecha>-Nabd.txt) va como post-tiktok.txt del Short: buffer-Nabd.yml sube el Short a TikTok con ese texto.
# El de Instagram (post-instagram-<fecha>-Nabd.txt) va como post-instagram.txt del Short: buffer-Nabd.yml lo publica como Reel.
# El resto se queda en la carpeta del día.
# Hora de publicación (Daniel, 5-dic-2026): por defecto NO se sube al momento. Deja cada pieza en espera-nabd/<slug>/ de youtube-cola con
# publicar.txt (hora UTC) y liberar-Nabd.yml la pasa a cola-nabd/ y la sube a su hora (Riad): video 7:30, Short 13:00, Short 3
# «لماذا تحرك السهم؟» (2.ª acción) 16:45 y Short 2 «سهم اليوم» 21:00. Telegram y Buffer salen a esas horas.
# NABD_INMEDIATO=1 bash encolar.sh ... sube video y Short al momento como antes (los Shorts extra siguen esperando su hora).
set -e
B=$(cd "$1" && pwd); F=$(python3 -c "import json;print(json.load(open('$B/info.json'))['fecha'])"); S=${SCRATCH:-/tmp/nabd-scratch}; mkdir -p $S
# Días sin vídeo largo (Daniel, 30-dic-2026; info.json "sin_largo": true): solo los tres Shorts, cada uno con sin_largo.txt para que
# liberar-Nabd.yml no espere a un largo que no existe; X y Telegram van con el Short 1.
SOLO=$(python3 -c "import json;print(1 if json.load(open('$B/info.json')).get('sin_largo') else '')")
NEC="video-bolsa-$F-Nabd.mp4 short-bolsa-$F-Nabd.mp4 meta-youtube-$F-Nabd.json meta-short-$F-Nabd.json miniatura-$F-Nabd.png"
[ -n "$SOLO" ] && NEC="short-bolsa-$F-Nabd.mp4 meta-short-$F-Nabd.json"
for f in $NEC; do
  test -s "$B/$f" || { echo "falta $B/$f"; exit 1; }
done
ID=UCRU3n034y5dJBEGnhAKjhfQ
{ [ -n "$SOLO" ] || grep -q "$ID" $B/meta-youtube-$F-Nabd.json; } && grep -q "$ID" $B/meta-short-$F-Nabd.json || { echo "falta el enlace del canal en los metadatos"; exit 1; }
[ -d $S/cola ] || git clone -q --depth 1 -b youtube-cola https://github.com/aiacciones-tech/aiacciones-web-Chile.git $S/cola; cd $S/cola; git pull -q origin youtube-cola 2>/dev/null
git config user.name "aiacciones-bot"; git config user.email "aiacciones-bot@users.noreply.github.com"
python3 - <<PY
import json,glob,datetime as dt
now=dt.datetime.now(dt.timezone.utc); n=0
for p in glob.glob('cola-nabd/*/resultado.json'):
    try: s=dt.datetime.fromisoformat(json.load(open(p))['subido'].replace('Z','+00:00'))
    except Exception: continue
    if now-s<dt.timedelta(hours=24): n+=1
print('subidas a YouTube (Nabd) en 24 h:',n); assert n<=8, 'límite de YouTube (~10/24 h por canal): espera antes de encolar'
PY
Q=${NABD_INMEDIATO:+cola-nabd}; Q=${Q:-espera-nabd}
C=$Q/bolsa-$F; CS=$Q/bolsa-$F-short
[ -f cola-nabd/bolsa-$F/resultado.json ] && { echo "ya subido: cola-nabd/bolsa-$F"; exit 1; }
[ -n "$SOLO" ] && C=$S/sin-largo-$F && rm -rf $C   # sin largo: su carpeta no va a la cola
mkdir -p $C $CS
# Hora de Riad del día de publicación (la sesión de Nueva York termina a las 00:00 de Riad: se publica esa misma mañana)
hora() { python3 -c "import datetime as d;r=d.timezone(d.timedelta(hours=3));h,m=map(int,'$1'.split(':'));print(d.datetime.combine(d.datetime.now(r).date(),d.time(h,m),r).astimezone(d.timezone.utc).isoformat(timespec='minutes'))"; }
if [ "$Q" = espera-nabd ]; then hora 07:30 > $C/publicar.txt; hora 13:00 > $CS/publicar.txt; fi
if [ -z "$SOLO" ]; then
  cp $B/video-bolsa-$F-Nabd.mp4 $C/video.mp4; cp $B/meta-youtube-$F-Nabd.json $C/meta.json; cp $B/miniatura-$F-Nabd.png $C/miniatura.png
  [ -s $B/post-telegram-$F-Nabd.txt ] && cp $B/post-telegram-$F-Nabd.txt $C/post-telegram.txt
  [ -s $B/post-x-$F-Nabd.txt ] && cp $B/post-x-$F-Nabd.txt $C/post-x.txt
else
  echo "Short sin vídeo largo (semana de Nabd: el largo sale los viernes)" > $CS/sin_largo.txt
  [ -s $B/post-telegram-$F-Nabd.txt ] && cp $B/post-telegram-$F-Nabd.txt $CS/post-telegram.txt
  [ -s $B/post-x-$F-Nabd.txt ] && cp $B/post-x-$F-Nabd.txt $CS/post-x.txt
fi
cp $B/short-bolsa-$F-Nabd.mp4 $CS/video.mp4; cp $B/meta-short-$F-Nabd.json $CS/meta.json
[ -s $B/post-linkedin-$F-Nabd.txt ] && cp $B/post-linkedin-$F-Nabd.txt $CS/post-linkedin.txt
[ -s $B/post-tiktok-$F-Nabd.txt ] && cp $B/post-tiktok-$F-Nabd.txt $CS/post-tiktok.txt
[ -s $B/post-instagram-$F-Nabd.txt ] && cp $B/post-instagram-$F-Nabd.txt $CS/post-instagram.txt
# Shorts extra del mismo guion (short-2.json «سهم اليوم» y short-3.json, desde el 12-dic-2026 también «لماذا تحرك السهم؟»)
for k in 2 3; do
  [ -s $B/short-$k-bolsa-$F-Nabd.mp4 ] && [ -s $B/meta-short$k-$F-Nabd.json ] || continue
  E=espera-nabd/bolsa-$F-short$k; [ -d $E ] || [ -d cola-nabd/bolsa-$F-short$k ] && { echo "ya encolado: bolsa-$F-short$k"; continue; }
  mkdir -p $E; cp $B/short-$k-bolsa-$F-Nabd.mp4 $E/video.mp4; cp $B/meta-short$k-$F-Nabd.json $E/meta.json
  [ -n "$SOLO" ] && echo "Short sin vídeo largo" > $E/sin_largo.txt
  [ -s $B/post-tiktok-short$k-$F-Nabd.txt ] && cp $B/post-tiktok-short$k-$F-Nabd.txt $E/post-tiktok.txt
  [ -s $B/post-instagram-short$k-$F-Nabd.txt ] && cp $B/post-instagram-short$k-$F-Nabd.txt $E/post-instagram.txt
  hora $([ $k = 2 ] && echo 21:00 || echo 16:45) > $E/publicar.txt; echo "Short $k en espera hasta $(cat $E/publicar.txt) UTC"
done
[ -n "$SOLO" ] && rm -rf $C
git add -A $Q; [ -d espera-nabd ] && git add -A espera-nabd; git commit -qm "Cola Nabd: video diario de Wall Street $F (en espera de su hora)"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
if [ "$Q" = espera-nabd ]; then
  # Arranca la cadena de liberar-Nabd.yml (duerme hasta la hora de cada pieza): el cron de GitHub se retrasa horas en este repo.
  (command -v gh >/dev/null && gh api -X POST repos/aiacciones-tech/aiacciones-web-Chile/actions/workflows/liberar-Nabd.yml/dispatches -f ref=main >/dev/null 2>&1 && echo "liberar-Nabd.yml lanzado") || echo "aviso: no pude lanzar liberar-Nabd.yml (lo hará su cron)"
  V="video 7:30, "; [ -n "$SOLO" ] && V="sin video largo, "
  echo "diario Nabd $F: programado (Riad: ${V}Short 13:00, Short 3 16:45, Short 2 21:00; liberar-Nabd.yml)" | tee -a $B/ids.txt; exit 0
fi
for i in $(seq 80); do git pull -q origin youtube-cola 2>/dev/null; [ -f $C/resultado.json ] && [ -f $CS/resultado.json ] && break; sleep 15; done
V=$(python3 -c "import json;print(json.load(open('$C/resultado.json'))['videoId'])"); SH=$(python3 -c "import json;print(json.load(open('$CS/resultado.json'))['videoId'])")
echo "diario Nabd $F: YouTube $V, Short $SH" | tee -a $B/ids.txt
