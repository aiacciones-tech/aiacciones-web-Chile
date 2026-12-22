#!/bin/bash
# bash eau/dividendos/encolar.sh <carpeta de la semana>: publica el Short «توزيعات الأسبوع» en cola-eau/dividendos-<fecha>/ de la rama youtube-cola.
# Franja (Daniel, 13-dic-2026): domingos entre las 12:00 y las 14:00 de EAU, automático y sin revisión. DESDE/HASTA en HHMM, hora de EAU
# (por defecto 1202 y 1400): antes de DESDE espera; desde HASTA no publica (sale con código 3 y se avisa a Daniel).
# youtube-eau.yml sube el Short (público); buffer.yml publica X, LinkedIn (el Short como video nativo), TikTok, Instagram y Threads;
# telegram-eau.yml, Telegram. Facebook no: Daniel desactivó la página de EAU el 27-nov-2026 (se marca omitido).
set -e
DESDE=${DESDE:-1202}; HASTA=${HASTA:-1400}
B=$(cd "$1" && pwd); F=$(python3 -c "import json;print(json.load(open('$B/info.json'))['fecha'])"); S=${SCRATCH:-/tmp/eau-scratch}; mkdir -p $S
for f in short-dividendos-$F-UAE.mp4 meta-short-$F-UAE.json post-x-$F-UAE.txt post-linkedin-$F-UAE.txt post-tiktok-$F-UAE.txt \
         post-instagram-$F-UAE.txt post-telegram-$F-UAE.txt post-threads-$F-UAE.txt; do [ -f "$B/$f" ] || { echo "falta $f"; exit 1; }; done
while :; do
  H=$(TZ=Asia/Dubai date +%H%M)
  [ "$((10#$H))" -ge "$((10#$HASTA))" ] && { echo "Ya pasaron las $HASTA en EAU: no se publica fuera de la franja. Avisa a Daniel."; exit 3; }
  [ "$((10#$H))" -ge "$((10#$DESDE))" ] && break
  echo "esperando las $DESDE de EAU (ahora $H)"; sleep 60
done
[ -d $S/cola ] || git clone -q --depth 1 -b youtube-cola https://github.com/aiacciones-tech/aiacciones-web-Chile.git $S/cola; cd $S/cola; git pull -q origin youtube-cola 2>/dev/null
git config user.name "aiacciones-bot"; git config user.email "aiacciones-bot@users.noreply.github.com"
python3 - <<PY
import json,glob,datetime as dt
now=dt.datetime.now(dt.timezone.utc); n=0
for p in glob.glob('cola-eau/*/resultado.json'):
    try: s=dt.datetime.fromisoformat(json.load(open(p))['subido'].replace('Z','+00:00'))
    except Exception: continue
    if now-s<dt.timedelta(hours=24): n+=1
print('subidas a YouTube EAU en 24 h:',n); assert n<=8, 'límite de YouTube (~10/24 h, compartido): espera antes de encolar'
PY
C=cola-eau/dividendos-$F
[ -f $C/resultado.json ] && { echo "ya subido: $C"; exit 1; }
mkdir -p $C
cp $B/short-dividendos-$F-UAE.mp4 $C/video.mp4; cp $B/meta-short-$F-UAE.json $C/meta.json
git add cola-eau; git commit -qm "Cola EAU: توزيعات الأسبوع $F (Short)"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
# Los posts van en un segundo push, cuando el video ya está en la rama (Buffer toma el video desde GitHub).
for r in x linkedin tiktok instagram telegram threads; do cp $B/post-$r-$F-UAE.txt $C/post-$r.txt; done
echo '{"omitido": "Facebook de EAU desactivado por Daniel el 27-nov-2026"}' > $C/buffer-facebook.json
git add cola-eau; git diff --cached --quiet || git commit -qm "Cola EAU: posts de توزيعات الأسبوع $F"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
for i in $(seq 60); do git pull -q origin youtube-cola 2>/dev/null; [ -f $C/resultado.json ] && break; sleep 15; done
V=$(python3 -c "import json;print(json.load(open('$C/resultado.json'))['videoId'])"); echo "dividendos EAU $F: Short https://youtube.com/shorts/$V" | tee -a $B/ids.txt
