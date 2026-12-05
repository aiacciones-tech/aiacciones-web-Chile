#!/bin/bash
# bash encolar.sh <carpeta del día>: encola el video diario en árabe de la Bolsa de Qatar y su Short en cola-qa/bolsa-<fecha>[-short]/
# de la rama youtube-cola. Después: youtube-qatar.yml sube a YouTube (@QatarAIStocks), buffer.yml publica en X y Threads (Buffer 1; Facebook cerró la cuenta el 12-nov-2026)
# y en LinkedIn, TikTok e Instagram (Buffer 2), y telegram-qatar.yml en Telegram (post-telegram.txt).
set -e
B=$(cd "$1" && pwd); F=$(python3 -c "import json;print(json.load(open('$B/info.json'))['fecha'])"); S=${SCRATCH:-/tmp/qa-scratch}; mkdir -p $S
[ -d $S/cola ] || git clone -q --depth 1 -b youtube-cola https://github.com/aiacciones-tech/aiacciones-web-Chile.git $S/cola; cd $S/cola; git pull -q origin youtube-cola 2>/dev/null
git config user.name "aiacciones-bot"; git config user.email "aiacciones-bot@users.noreply.github.com"
python3 - <<PY
import json,glob,datetime as dt
now=dt.datetime.now(dt.timezone.utc); n=0
for p in glob.glob('cola-qa/*/resultado.json'):
    try: s=dt.datetime.fromisoformat(json.load(open(p))['subido'].replace('Z','+00:00'))
    except Exception: continue
    if now-s<dt.timedelta(hours=24): n+=1
print('subidas a YouTube Qatar en 24 h:',n); assert n<=7, 'límite de YouTube (~10/24 h, compartido con los videos de resultados): espera antes de encolar'
PY
C=cola-qa/bolsa-$F; CS=cola-qa/bolsa-$F-short; CA=cola-qa/accion-$F-short
# Plan de crecimiento (Daniel, 5-dic-2026): vídeo largo solo los jueves (resumen semanal). Sin video-bolsa-<fecha>-qatar.mp4 se encola solo el Short
# y los posts de X, Threads, LinkedIn y Telegram van en la carpeta del Short ({youtube} = enlace del Short).
VIDEO=0; [ -f $B/video-bolsa-$F-qatar.mp4 ] && VIDEO=1
P=$CS; [ $VIDEO = 1 ] && P=$C
[ -f $P/resultado.json ] && { echo "ya subido: $P"; exit 1; }
mkdir -p $CS
if [ $VIDEO = 1 ]; then mkdir -p $C; cp $B/video-bolsa-$F-qatar.mp4 $C/video.mp4; cp $B/meta-youtube-$F-qatar.json $C/meta.json; cp $B/miniatura-$F-qatar.png $C/miniatura.png; fi
cp $B/short-bolsa-$F-qatar.mp4 $CS/video.mp4; cp $B/meta-short-$F-qatar.json $CS/meta.json
git add cola-qa; git commit -qm "Cola Qatar: bolsa $F ($([ $VIDEO = 1 ] && echo 'resumen semanal y Short' || echo 'Short'))"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
# Los posts van en un segundo push, cuando el video ya está en la rama (Buffer toma el video del Short desde GitHub).
cp $B/post-x-$F-qatar.txt $P/post-x.txt; cp $B/post-linkedin-$F-qatar.txt $P/post-linkedin.txt; cp $B/post-telegram-$F-qatar.txt $P/post-telegram.txt
[ -f $B/post-threads-$F-qatar.txt ] && cp $B/post-threads-$F-qatar.txt $P/post-threads.txt
cp $B/post-tiktok-$F-qatar.txt $CS/post-tiktok.txt; cp $B/post-instagram-$F-qatar.txt $CS/post-instagram.txt
git add cola-qa; git diff --cached --quiet || git commit -qm "Cola Qatar: posts de la bolsa $F"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
for i in $(seq 80); do git pull -q origin youtube-cola 2>/dev/null; [ -f $P/resultado.json ] && [ -f $CS/resultado.json ] && break; sleep 15; done
V=$(python3 -c "import json;print(json.load(open('$P/resultado.json'))['videoId'])"); SH=$(python3 -c "import json;print(json.load(open('$CS/resultado.json'))['videoId'])")
echo "diario Qatar $F: $([ $VIDEO = 1 ] && echo "resumen semanal $V, ")Short $SH" | tee -a $B/ids.txt
# Short «سهم اليوم»: después del Short del día, para que su descripción enlace a él ({video:bolsa-<fecha>-short}).
if [ -f $B/short-accion-$F-qatar.mp4 ] && [ -f $B/meta-accion-$F-qatar.json ] && [ ! -f $CA/resultado.json ]; then
  mkdir -p $CA; cp $B/short-accion-$F-qatar.mp4 $CA/video.mp4; cp $B/meta-accion-$F-qatar.json $CA/meta.json
  git add cola-qa; git commit -qm "Cola Qatar: Short acción del día $F"
  for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
  cp $B/post-tiktok-accion-$F-qatar.txt $CA/post-tiktok.txt; cp $B/post-instagram-accion-$F-qatar.txt $CA/post-instagram.txt
  git add cola-qa; git diff --cached --quiet || git commit -qm "Cola Qatar: posts de la acción del día $F"
  for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
  for i in $(seq 80); do git pull -q origin youtube-cola 2>/dev/null; [ -f $CA/resultado.json ] && break; sleep 15; done
  [ -f $CA/resultado.json ] && echo "acción del día Qatar $F: Short $(python3 -c "import json;print(json.load(open('$CA/resultado.json'))['videoId'])")" | tee -a $B/ids.txt
fi
