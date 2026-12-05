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
# Hora de publicación (Daniel, 5-dic-2026): por defecto NO se sube al momento. Deja el video y el Short en espera-nabd/ de youtube-cola
# y liberar-Nabd.yml los pasa a cola-nabd/ y los sube: el video a las 7:30 de Riad (04:00 UTC) y el Short a las 13:00 (09:45 UTC);
# Telegram, X, LinkedIn, TikTok e Instagram salen a esas horas. NABD_INMEDIATO=1 bash encolar.sh ... sube al momento como antes.
set -e
B=$(cd "$1" && pwd); F=$(python3 -c "import json;print(json.load(open('$B/info.json'))['fecha'])"); S=${SCRATCH:-/tmp/nabd-scratch}; mkdir -p $S
for f in video-bolsa-$F-Nabd.mp4 short-bolsa-$F-Nabd.mp4 meta-youtube-$F-Nabd.json meta-short-$F-Nabd.json miniatura-$F-Nabd.png; do
  test -s "$B/$f" || { echo "falta $B/$f"; exit 1; }
done
ID=UCRU3n034y5dJBEGnhAKjhfQ
grep -q "$ID" $B/meta-youtube-$F-Nabd.json && grep -q "$ID" $B/meta-short-$F-Nabd.json || { echo "falta el enlace del canal en los metadatos"; exit 1; }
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
mkdir -p $C $CS
cp $B/video-bolsa-$F-Nabd.mp4 $C/video.mp4; cp $B/meta-youtube-$F-Nabd.json $C/meta.json; cp $B/miniatura-$F-Nabd.png $C/miniatura.png
[ -s $B/post-telegram-$F-Nabd.txt ] && cp $B/post-telegram-$F-Nabd.txt $C/post-telegram.txt
[ -s $B/post-x-$F-Nabd.txt ] && cp $B/post-x-$F-Nabd.txt $C/post-x.txt
cp $B/short-bolsa-$F-Nabd.mp4 $CS/video.mp4; cp $B/meta-short-$F-Nabd.json $CS/meta.json
[ -s $B/post-linkedin-$F-Nabd.txt ] && cp $B/post-linkedin-$F-Nabd.txt $CS/post-linkedin.txt
[ -s $B/post-tiktok-$F-Nabd.txt ] && cp $B/post-tiktok-$F-Nabd.txt $CS/post-tiktok.txt
[ -s $B/post-instagram-$F-Nabd.txt ] && cp $B/post-instagram-$F-Nabd.txt $CS/post-instagram.txt
git add $Q; git commit -qm "Cola Nabd: video diario de Wall Street $F (video y Short)"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
if [ "$Q" = espera-nabd ]; then
  echo "diario Nabd $F: programado (video 7:30 y Short 13:00 de Riad, liberar-Nabd.yml)" | tee -a $B/ids.txt; exit 0
fi
for i in $(seq 80); do git pull -q origin youtube-cola 2>/dev/null; [ -f $C/resultado.json ] && [ -f $CS/resultado.json ] && break; sleep 15; done
V=$(python3 -c "import json;print(json.load(open('$C/resultado.json'))['videoId'])"); SH=$(python3 -c "import json;print(json.load(open('$CS/resultado.json'))['videoId'])")
echo "diario Nabd $F: YouTube $V, Short $SH" | tee -a $B/ids.txt
