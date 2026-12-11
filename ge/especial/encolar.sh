#!/bin/bash
# bash encolar.sh <carpeta del especial>: encola un vídeo exprés/especial de Wall Street auf Deutsch en cola-ge/especial-<carpeta>/ de youtube-cola.
# youtube-GE.yml lo sube; telegram-GE.yml publica post-telegram.txt y buffer-GE.yml manda post-x.txt a X. Solo con el visto bueno de Daniel.
set -e
CUPO=$(cd "$(dirname "$0")/.." && pwd)/cupo.py   # nunca pasar el límite diario de YouTube (regla de Daniel)
B=$(cd "$1" && pwd); N=$(basename $B); F=$(python3 -c "import json;print(json.load(open('$B/video.json'))['fecha'])")
OUTV=$(python3 -c "import json;print(json.load(open('$B/video.json'))['out'])")
S=${SCRATCH:-/tmp/ge-scratch}; mkdir -p $S
MI=$(ls $B/miniatura-*-GE.png | head -1); ME=$(ls $B/meta-youtube-*-GE.json | head -1)
for f in $B/$OUTV $MI $ME; do test -s "$f" || { echo "falta $f"; exit 1; }; done
grep -q UC23KiHTq_lULliZwAM3dEpA $ME || { echo "falta el enlace del canal"; exit 1; }
grep -q "aiacciones.es/wallstreet" $ME || { echo "falta el enlace de herramientas"; exit 1; }
if [ ! -d $S/cola ]; then
  git clone -q --depth 1 --filter=blob:none --sparse -b youtube-cola https://github.com/aiacciones-tech/aiacciones-web-Chile.git $S/cola
  (cd $S/cola && git sparse-checkout set cola-ge)
fi
cd $S/cola; git pull -q origin youtube-cola 2>/dev/null || true
git config user.name "aiacciones-bot"; git config user.email "aiacciones-bot@users.noreply.github.com"
for i in $(seq 18); do git pull -q origin youtube-cola 2>/dev/null; python3 $CUPO alta 1 && break; [ $i = 18 ] && { echo "sin cupo de YouTube tras 3 h: no se encola"; exit 1; }; sleep 600; done
C=cola-ge/especial-$N
[ -e $C ] && { echo "ya encolado: $C"; exit 1; }
mkdir -p $C
cp $B/$OUTV $C/video.mp4; cp $ME $C/meta.json; cp $MI $C/miniatura.png
for p in telegram x; do P=$(ls $B/post-$p-*-GE.txt 2>/dev/null | head -1); [ -s "$P" ] && cp $P $C/post-$p.txt; done
TZ=Europe/Berlin date +%F' '%H:%M > $C/encolado.txt
git add $C; git commit -qm "Cola GE: especial $N"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
for i in $(seq 60); do git pull -q origin youtube-cola 2>/dev/null; [ -f $C/resultado.json ] && break; sleep 15; done
V=$(python3 -c "import json;print(json.load(open('$C/resultado.json'))['url'])")
echo "especial $N: $V" | tee -a $B/ids.txt
