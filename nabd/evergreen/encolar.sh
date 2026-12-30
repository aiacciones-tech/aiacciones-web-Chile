#!/bin/bash
# bash encolar.sh <carpeta de la guía>: encola un vídeo evergreen «دليل المستثمر الخليجي في الأسهم الأمريكية» de Nabd Wall Street (vídeo y Short)
# en cola-nabd/<base>[-short]/ de la rama youtube-cola. Después, sin pasos a mano: youtube-Nabd.yml sube a YouTube; telegram-Nabd.yml publica
# post-telegram.txt (carpeta del vídeo) y buffer-Nabd.yml manda post-x.txt (vídeo) a X y, con el Short, post-linkedin.txt a LinkedIn,
# post-tiktok.txt a TikTok y post-instagram.txt a Instagram (Reel). Igual que nabd/diario/encolar.sh.
set -e
B=$(cd "$1" && pwd); BASE=$(python3 -c "import json;print(json.load(open('$B/video.json'))['base'])"); S=${SCRATCH:-/tmp/nabd-scratch}; mkdir -p $S
for f in $BASE-Nabd.mp4 short-$BASE-Nabd.mp4 meta-youtube-$BASE-Nabd.json meta-short-$BASE-Nabd.json miniatura-$BASE-Nabd.png post-x-$BASE-Nabd.txt \
         post-telegram-$BASE-Nabd.txt post-linkedin-$BASE-Nabd.txt post-tiktok-$BASE-Nabd.txt post-instagram-$BASE-Nabd.txt; do
  test -s "$B/$f" || { echo "falta $B/$f"; exit 1; }
done
ID=UCRU3n034y5dJBEGnhAKjhfQ
grep -q "$ID" $B/meta-youtube-$BASE-Nabd.json && grep -q "$ID" $B/meta-short-$BASE-Nabd.json || { echo "falta el enlace del canal"; exit 1; }
if [ ! -d $S/cola ]; then
  git clone -q --depth 1 --filter=blob:none --sparse -b youtube-cola https://github.com/aiacciones-tech/aiacciones-web-Chile.git $S/cola
  (cd $S/cola && git sparse-checkout set cola-nabd espera-nabd)
fi
cd $S/cola; git pull -q origin youtube-cola 2>/dev/null || true
git config user.name "aiacciones-bot"; git config user.email "aiacciones-bot@users.noreply.github.com"
python3 - <<PY
import json,glob,datetime as dt
now=dt.datetime.now(dt.timezone.utc); n=0
for p in glob.glob('cola-nabd/*/resultado.json'):
    try: s=dt.datetime.fromisoformat(json.load(open(p))['subido'].replace('Z','+00:00'))
    except Exception: continue
    if now-s<dt.timedelta(hours=24): n+=1
print('subidas a YouTube (Nabd) en 24 h:',n); assert n<=7, 'límite de YouTube (~10/24 h por canal): espera antes de encolar'
PY
# Sale a su hora (Daniel, 5-dic-2026: martes y viernes 19:00 Riad; el Short a las 10:00 de Riad del día siguiente): todo queda en
# espera-nabd/ con publicar.txt y liberar-Nabd.yml lo sube y después lanza Telegram y Buffer. HORA=HH:MM (Riad) cambia la hora del vídeo y DIA=AAAA-MM-DD el día.
[ -e cola-nabd/$BASE ] && { echo "ya publicado: cola-nabd/$BASE"; exit 1; }
C=espera-nabd/$BASE; CS=espera-nabd/$BASE-short
[ -e $C ] && { echo "ya en espera: $C"; exit 1; }
mkdir -p $C $CS
cp $B/$BASE-Nabd.mp4 $C/video.mp4; cp $B/meta-youtube-$BASE-Nabd.json $C/meta.json; cp $B/miniatura-$BASE-Nabd.png $C/miniatura.png
cp $B/short-$BASE-Nabd.mp4 $CS/video.mp4; cp $B/meta-short-$BASE-Nabd.json $CS/meta.json
cp $B/post-x-$BASE-Nabd.txt $C/post-x.txt; cp $B/post-telegram-$BASE-Nabd.txt $C/post-telegram.txt
cp $B/post-linkedin-$BASE-Nabd.txt $CS/post-linkedin.txt; cp $B/post-tiktok-$BASE-Nabd.txt $CS/post-tiktok.txt; cp $B/post-instagram-$BASE-Nabd.txt $CS/post-instagram.txt
python3 - "$C/publicar.txt" "$CS/publicar.txt" "${HORA:-19:00}" "${DIA:-}" <<'PY'
import sys, datetime as d
r = d.timezone(d.timedelta(hours=3)); h, m = map(int, sys.argv[3].split(':'))
dia = d.date.fromisoformat(sys.argv[4]) if sys.argv[4] else d.datetime.now(r).date()   # DIA=AAAA-MM-DD (Riad) cambia el día del vídeo
v = d.datetime.combine(dia, d.time(h, m), r)
s = d.datetime.combine(v.date() + d.timedelta(days=1), d.time(10, 0), r)
for p, t in ((sys.argv[1], v), (sys.argv[2], s)): open(p, 'w').write(t.astimezone(d.timezone.utc).isoformat(timespec='minutes'))
print('vídeo', v, '· Short', s, '(hora de Riad)')
PY
git add $C $CS; git commit -qm "Cola Nabd: guía evergreen $BASE (en espera de su hora)"
for i in 1 2 3 4; do git pull -q --rebase origin youtube-cola 2>/dev/null; git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); done
# Arranca la cadena de liberar-Nabd.yml (duerme hasta la hora de cada pieza): el cron de GitHub se retrasa horas en este repo.
(command -v gh >/dev/null && gh api -X POST repos/aiacciones-tech/aiacciones-web-Chile/actions/workflows/liberar-Nabd.yml/dispatches -f ref=main >/dev/null 2>&1 && echo "liberar-Nabd.yml lanzado") || echo "aviso: no pude lanzar liberar-Nabd.yml (lo hará su cron)"
echo "guía Nabd $BASE: programada (vídeo $(cat $C/publicar.txt) UTC, Short $(cat $CS/publicar.txt) UTC)" | tee -a $B/ids.txt
