#!/bin/bash
# bash dividendos-cl/encolar.sh <carpeta de la semana>: publica el Short «Dividendos de la semana». Franja en hora de Chile con
# DESDE y HASTA (HHMM, p. ej. DESDE=1802 HASTA=2000): antes de DESDE espera; desde HASTA no publica. Daniel (13-dic-2026): domingos, DESDE=1202 HASTA=1400.
# Encola en cola/dividendos-<lunes>-short/ de la rama youtube-cola: youtube.yml sube el Short (público); buffer.yml publica TikTok,
# Instagram (Reel) y Threads; telegram-chile.yml, Telegram (con el enlace del Short).
set -e
: "${DESDE:?falta DESDE (HHMM, hora de Chile)}" "${HASTA:?falta HASTA (HHMM, hora de Chile)}"
B=$(cd "$1" && pwd); L=$(basename "$B"); S=${SCRATCH:-/tmp/cl-scratch}; mkdir -p $S
for f in dividendos-semana-$L.mp4 meta-short.json post-instagram.txt post-threads.txt post-telegram.txt; do [ -f "$B/$f" ] || { echo "falta $f"; exit 1; }; done
python3 - "$B" <<'PY'
import json,sys,os
b=sys.argv[1]; m=json.load(open(f"{b}/meta-short.json"))
assert len(m["title"])<=100 and m["privacy"]=="public" and "<" not in m["description"] and ">" not in m["description"] and len(m["description"].encode())<5000
assert m["description"].rstrip().endswith("Contenido informativo, no es recomendación de inversión."), "aviso al final de la descripción"
assert len(open(f"{b}/post-threads.txt").read())<=500 and len(open(f"{b}/post-instagram.txt").read())<=2200 and (not os.path.exists(f"{b}/post-tiktok.txt") or len(open(f"{b}/post-tiktok.txt").read())<=2200)
PY
while :; do
  H=$(TZ=America/Santiago date +%H%M)
  [ "$((10#$H))" -ge "$((10#$HASTA))" ] && { echo "Ya pasaron las $HASTA en Chile: no se publica fuera de la franja. Avisa a Daniel."; exit 3; }
  [ "$((10#$H))" -ge "$((10#$DESDE))" ] && break
  echo "esperando las $DESDE de Chile (ahora $H)"; sleep 60
done
[ -d $S/cola ] || git clone -q --depth 1 -b youtube-cola https://github.com/aiacciones-tech/aiacciones-web-Chile.git $S/cola; cd $S/cola; git pull -q origin youtube-cola 2>/dev/null
python3 - <<PY
import json,glob,datetime as dt
now=dt.datetime.now(dt.timezone.utc); n=0
for p in glob.glob('cola/*/resultado.json'):
    try: s=dt.datetime.fromisoformat(json.load(open(p))['subido'])
    except Exception: continue
    if now-s<dt.timedelta(hours=24): n+=1
print('subidas a YouTube Chile en 24 h:',n); assert n<=9, 'límite de YouTube (~10/24 h): espera antes de encolar'
PY
C=cola/dividendos-$L-short
[ -f $C/resultado.json ] && { echo "ya subido: $C"; exit 1; }
mkdir -p $C
cp $B/dividendos-semana-$L.mp4 $C/video.mp4; cp $B/meta-short.json $C/meta.json
for f in post-instagram.txt post-threads.txt post-telegram.txt; do cp $B/$f $C/$f; done
# TikTok en pausa (Daniel, 18-dic-2026): post-tiktok.txt solo se encola si existe y TIKTOK=1
[ "${TIKTOK:-0}" = 1 ] && [ -f $B/post-tiktok.txt ] && cp $B/post-tiktok.txt $C/
git add $C; git commit -qm "Cola Chile: dividendos de la semana $L (Short y posts)"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin youtube-cola 2>/dev/null && break; sleep $((2**i)); done
for i in $(seq 80); do git pull -q origin youtube-cola 2>/dev/null; [ -f $C/resultado.json ] && break; sleep 15; done
SH=$(python3 -c "import json;print(json.load(open('$C/resultado.json'))['videoId'])")
echo "dividendos $L: Short https://youtube.com/shorts/$SH" | tee -a $B/ids.txt
