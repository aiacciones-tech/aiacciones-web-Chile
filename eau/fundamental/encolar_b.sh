#!/bin/bash
# bash encolar_b.sh <carpeta del capítulo> [hora UTC ISO]: deja el segundo Short del capítulo (short-b-<base>-UAE.mp4) en
# espera-eau/<base>-b-short/ de la rama youtube-cola con publicar.txt. liberar-EAU.yml lo pasa a cola-eau/ a su hora y lo sube a YouTube;
# buffer.yml manda TikTok e Instagram (carpeta *-short). Sin LinkedIn ni Telegram: esos van con el Short del sábado.
# Hora por defecto: el martes siguiente a la fecha «publicar» del capítulo, 14:00 UTC (18:00 EAU). Daniel, 6-dic-2026 (más Shorts por empresa).
set -e
B=$(cd "$1" && pwd); BASE=$(python3 -c "import json;print(json.load(open('$B/video.json'))['base'])"); S=${SCRATCH:-/tmp/eau-scratch}; mkdir -p $S
for f in short-b-$BASE-UAE.mp4 meta-short-b-$BASE-UAE.json post-tiktok-b-$BASE-UAE.txt post-instagram-b-$BASE-UAE.txt; do
  test -s "$B/$f" || { echo "falta $B/$f"; exit 1; }
done
grep -q "{video:$BASE}" $B/meta-short-b-$BASE-UAE.json || { echo "el Short B no enlaza a su vídeo largo"; exit 1; }
H=${2:-$(python3 -c "
import json,datetime as dt
p=dt.date.fromisoformat(json.load(open('$B/video.json'))['publicar']); d=p+dt.timedelta(days=(1-p.weekday())%7 or 7)
print(dt.datetime(d.year,d.month,d.day,14,0,tzinfo=dt.timezone.utc).isoformat())")}
if [ ! -d $S/colab ]; then
  git clone -q --depth 1 --filter=blob:none --sparse -b youtube-cola https://github.com/aiacciones-tech/aiacciones-web-Chile.git $S/colab
  (cd $S/colab && git sparse-checkout set cola-eau espera-eau)
fi
cd $S/colab; git pull -q origin youtube-cola 2>/dev/null || true
git config user.name "aiacciones-bot"; git config user.email "aiacciones-bot@users.noreply.github.com"
E=espera-eau/$BASE-b-short
[ -e $E ] || [ -e cola-eau/$BASE-b-short ] && { echo "ya encolado: $BASE-b-short"; exit 1; }
[ -e cola-eau/$BASE ] || echo "aviso: el vídeo largo $BASE aún no está en cola-eau (el enlace {video:$BASE} quedaría vacío si sale antes)"
mkdir -p $E
cp $B/short-b-$BASE-UAE.mp4 $E/video.mp4; cp $B/meta-short-b-$BASE-UAE.json $E/meta.json
cp $B/post-tiktok-b-$BASE-UAE.txt $E/post-tiktok.txt; cp $B/post-instagram-b-$BASE-UAE.txt $E/post-instagram.txt
echo '{"omitido": "Facebook deshabilitado (Daniel, 2026-11-27)"}' > $E/buffer-facebook.json
echo "$H" > $E/publicar.txt
git add espera-eau; git commit -qm "Espera EAU: segundo Short de la serie fundamental, $BASE ($H)"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
echo "Short B de $BASE en espera hasta $H UTC"
