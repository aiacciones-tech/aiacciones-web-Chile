#!/bin/bash
# bash uaeen/dividendos/encolar-UAEEN.sh <carpeta de la semana>: publica el Short «UAE Dividends This Week» de @UAEDividends.
# Franja en hora de EAU con DESDE y HASTA (HHMM): antes de DESDE espera; desde HASTA no publica. Daniel (13-dic-2026): domingos, DESDE=1202 HASTA=1400.
# Encola en cola-uaeen/dividends-<lunes>-short/ de la rama youtube-cola: youtube-UAEEN.yml lo sube (público) y telegram-UAEEN.yml lo anuncia.
# No toca cola-eau/ ni nada del canal árabe.
set -e
: "${DESDE:?falta DESDE (HHMM, hora de EAU)}" "${HASTA:?falta HASTA (HHMM, hora de EAU)}"
B=$(cd "$1" && pwd); L=$(basename "$B"); S=${SCRATCH:-/tmp/uaeen-scratch}; mkdir -p $S
for f in dividends-week-$L.mp4 meta-short.json; do [ -f "$B/$f" ] || { echo "falta $f"; exit 1; }; done
python3 - "$B" <<'PY'
import json,sys
b=sys.argv[1]; m=json.load(open(f"{b}/meta-short.json"))
assert len(m["title"])<=100 and m["privacy"]=="public" and "<" not in m["description"] and ">" not in m["description"] and len(m["description"].encode())<5000
assert "https://aiacciones.es/uaedividends/?utm_source=youtube&utm_medium=descripcion&utm_campaign=herramientas" in m["description"], "falta el enlace de herramientas"
assert "affiliate" in m["description"].lower(), "falta el aviso de enlace de afiliado"
assert "not investment advice" in m["description"].lower(), "falta 'not investment advice'"
PY
while :; do
  H=$(TZ=Asia/Dubai date +%H%M)
  [ "$((10#$H))" -ge "$((10#$HASTA))" ] && { echo "Ya pasaron las $HASTA en EAU: no se publica fuera de la franja. Avisa a Daniel."; exit 3; }
  [ "$((10#$H))" -ge "$((10#$DESDE))" ] && break
  echo "esperando las $DESDE de EAU (ahora $H)"; sleep 60
done
[ -d $S/cola ] || git clone -q --depth 1 --filter=blob:none --sparse -b youtube-cola https://github.com/aiacciones-tech/aiacciones-web-chile.git $S/cola
cd $S/cola; git sparse-checkout set cola-uaeen 2>/dev/null; git pull -q origin youtube-cola 2>/dev/null || true
python3 - <<PY
import json,glob,datetime as dt
now=dt.datetime.now(dt.timezone.utc); n=0
for p in glob.glob('cola-uaeen/*/resultado.json'):
    try: s=dt.datetime.fromisoformat(json.load(open(p))['subido'])
    except Exception: continue
    if now-s<dt.timedelta(hours=24): n+=1
print('subidas a YouTube UAEEN en 24 h:',n); assert n<=9, 'límite de YouTube (~10/24 h): espera antes de encolar'
PY
C=cola-uaeen/dividends-$L-short
[ -f $C/resultado.json ] && { echo "ya subido: $C"; exit 1; }
mkdir -p $C
cp $B/dividends-week-$L.mp4 $C/video.mp4; cp $B/meta-short.json $C/meta.json
[ -f $B/post-telegram.txt ] && cp $B/post-telegram.txt $C/post-telegram.txt
git add $C; git -c user.name="aiacciones-bot" -c user.email="aiacciones-bot@users.noreply.github.com" commit -qm "Cola UAEEN: dividends this week $L (Short)"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin youtube-cola 2>/dev/null && break; sleep $((2**i)); done
for i in $(seq 80); do git pull -q origin youtube-cola 2>/dev/null; [ -f $C/resultado.json ] && break; sleep 15; done
[ -f $C/resultado.json ] || { echo "Sin resultado.json en 20 min: revisa Actions > youtube-UAEEN."; exit 4; }
SH=$(python3 -c "import json;print(json.load(open('$C/resultado.json'))['videoId'])")
echo "dividends $L: Short https://youtube.com/shorts/$SH" | tee -a $B/ids.txt
