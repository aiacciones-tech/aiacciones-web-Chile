#!/bin/bash
# bash encolar.sh <carpeta de la semana>: encola el Short «Dividenden der Woche» en cola-ge/dividenden-<fecha>/ de la rama youtube-cola.
# youtube-GE.yml lo sube como Short (público); telegram-GE.yml publica post-telegram.txt con miniatura.png y el enlace;
# buffer-GE.yml manda post-tiktok.txt (vídeo), post-instagram.txt (Reel) y post-threads.txt (con miniatura.png; espera sin error si Threads
# no está conectado en Buffer). Se encola los domingos entre las 12:00 y las 14:00 de Berlín, sin revisión (Daniel, 13-dic-2026): antes de las 12:00 espera; desde las 14:00 no publica.
set -e
# franja de Berlín (DESDE/HASTA en HHMM): antes de DESDE espera; desde HASTA no publica
DESDE=${DESDE:-1200}; HASTA=${HASTA:-1400}
while [ "$(TZ=Europe/Berlin date +%H%M)" -lt "$DESDE" ]; do echo "esperando a las $DESDE de Berlín..."; sleep 60; done
[ "$(TZ=Europe/Berlin date +%H%M)" -ge "$HASTA" ] && { echo "pasadas las $HASTA de Berlín: hoy no se publica (avisar a Daniel)"; exit 1; }
CUPO=$(cd "$(dirname "$0")/.." && pwd)/cupo.py   # cupo de subidas a YouTube (regla de Daniel, 24-nov-2026: nunca pasar el límite)
B=$(cd "$1" && pwd); F=$(python3 -c "import json;print(json.load(open('$B/dividendos.json'))['fecha'])"); S=${SCRATCH:-/tmp/ge-scratch}; mkdir -p $S
for f in dividenden-$F-GE.mp4 miniatura-dividenden-$F-GE.png meta-youtube-dividenden-$F-GE.json; do test -s "$B/$f" || { echo "falta $B/$f"; exit 1; }; done
grep -q UC23KiHTq_lULliZwAM3dEpA $B/meta-youtube-dividenden-$F-GE.json || { echo "falta el enlace del canal"; exit 1; }
[ -d $S/cola ] || git clone -q --depth 1 -b youtube-cola https://github.com/aiacciones-tech/aiacciones-web-Chile.git $S/cola; cd $S/cola; git pull -q origin youtube-cola 2>/dev/null
git config user.name "aiacciones-bot"; git config user.email "aiacciones-bot@users.noreply.github.com"
# prioridad media: si no cabe sin pasar el límite diario (ge/cupo.py), hoy no se publica
python3 $CUPO media 1 || { echo "sin cupo de YouTube (prioridad media): hoy no se publica"; exit 1; }
C=cola-ge/dividenden-$F
[ -f $C/resultado.json ] && { echo "ya subido: $C"; exit 1; }
mkdir -p $C
cp $B/dividenden-$F-GE.mp4 $C/video.mp4; cp $B/meta-youtube-dividenden-$F-GE.json $C/meta.json; cp $B/miniatura-dividenden-$F-GE.png $C/miniatura.png
for r in telegram tiktok instagram threads; do [ -s $B/post-$r-dividenden-$F-GE.txt ] && cp $B/post-$r-dividenden-$F-GE.txt $C/post-$r.txt; done
date -u +%Y-%m-%dT%H:%M:%SZ > $C/encolado.txt
git add cola-ge; git commit -qm "Cola GE: dividendos de la semana $F (Short)"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
for i in $(seq 80); do git pull -q origin youtube-cola 2>/dev/null; [ -f $C/resultado.json ] && break; sleep 15; done
V=$(python3 -c "import json;print(json.load(open('$C/resultado.json'))['videoId'])")
echo "dividendos GE $F: Short https://www.youtube.com/shorts/$V" | tee -a $B/ids.txt
