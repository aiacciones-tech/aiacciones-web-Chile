#!/bin/bash
# bash encolar.sh <carpeta de la semana>: publica el Short «توزيعات الأسبوع» (dividendos de la semana) de @QatarAIStocks.
# Franja en hora de Doha con DESDE y HASTA (HHMM). Daniel (13-dic-2026): domingos, DESDE=1202 HASTA=1400, automático y sin revisión.
# Antes de DESDE espera; desde HASTA no publica (sale con código 3: avisa a Daniel en el hilo).
# Encola en cola-qa/dividendos-<semana>-short/ de la rama youtube-cola: youtube-qatar.yml sube el Short (público); buffer.yml publica X y
# Threads (Buffer 1) y TikTok e Instagram (Buffer 2); telegram-qatar.yml, Telegram. {youtube} = enlace del Short.
set -e
: "${DESDE:=1202}" "${HASTA:=1400}"
B=$(cd "$1" && pwd); F=$(python3 -c "import json;print(json.load(open('$B/dividendos.json'))['semana'])"); S=${SCRATCH:-/tmp/qa-scratch}; mkdir -p $S
python3 -c "import json,sys;sys.exit('es un ejemplo: no se publica' if json.load(open('$B/dividendos.json')).get('ejemplo') else 0)"
for f in short-dividendos-$F-qatar.mp4 meta-short-$F-qatar.json post-x-$F-qatar.txt post-threads-$F-qatar.txt post-telegram-$F-qatar.txt \
         post-tiktok-$F-qatar.txt post-instagram-$F-qatar.txt; do
  test -s "$B/$f" || { echo "falta $B/$f"; exit 1; }
done
grep -q "youtube.com/@QatarAIStocks" $B/meta-short-$F-qatar.json || { echo "falta el enlace del canal"; exit 1; }
grep -q "aiacciones.es/qatar" $B/meta-short-$F-qatar.json || { echo "falta el enlace de herramientas"; exit 1; }
while :; do
  H=$(TZ=Asia/Qatar date +%H%M)
  [ "$((10#$H))" -ge "$((10#$HASTA))" ] && { echo "Ya pasaron las $HASTA en Doha: no se publica fuera de la franja. Avisa a Daniel."; exit 3; }
  [ "$((10#$H))" -ge "$((10#$DESDE))" ] && break
  echo "esperando las $DESDE de Doha (ahora $H)"; sleep 60
done
if [ ! -d $S/colaf ]; then
  git clone -q --depth 1 --filter=blob:none --sparse -b youtube-cola https://github.com/aiacciones-tech/aiacciones-web-Chile.git $S/colaf
  (cd $S/colaf && git sparse-checkout set cola-qa)
fi
cd $S/colaf; git pull -q origin youtube-cola 2>/dev/null || true
git config user.name "aiacciones-bot"; git config user.email "aiacciones-bot@users.noreply.github.com"
python3 - <<PY
import json,glob,datetime as dt
now=dt.datetime.now(dt.timezone.utc); n=0
for p in glob.glob('cola-qa/*/resultado.json'):
    try: s=dt.datetime.fromisoformat(json.load(open(p))['subido'].replace('Z','+00:00'))
    except Exception: continue
    if now-s<dt.timedelta(hours=24): n+=1
print('subidas a YouTube Qatar en 24 h:',n); assert n<=8, 'límite de YouTube (~10/24 h, compartido): espera antes de encolar'
PY
CS=cola-qa/dividendos-$F-short
[ -e $CS ] && { echo "ya encolado: $CS"; exit 1; }
mkdir -p $CS
cp $B/short-dividendos-$F-qatar.mp4 $CS/video.mp4; cp $B/meta-short-$F-qatar.json $CS/meta.json
TZ=Asia/Qatar date +%F' '%H:%M > $CS/encolado.txt
git add cola-qa; git commit -qm "Cola Qatar: dividendos de la semana $F (Short)"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
# Los posts van en un segundo push, con el video ya en la rama (Buffer toma el video del Short desde GitHub).
for r in x threads telegram tiktok instagram; do cp $B/post-$r-$F-qatar.txt $CS/post-$r.txt; done
git add cola-qa; git diff --cached --quiet || git commit -qm "Cola Qatar: posts de dividendos de la semana $F"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
for i in $(seq 80); do git pull -q origin youtube-cola 2>/dev/null; [ -f $CS/resultado.json ] && break; sleep 15; done
SH=$(python3 -c "import json;print(json.load(open('$CS/resultado.json'))['videoId'])")
echo "dividendos Qatar $F: Short https://youtube.com/shorts/$SH" | tee -a $B/ids-$F-qatar.txt
