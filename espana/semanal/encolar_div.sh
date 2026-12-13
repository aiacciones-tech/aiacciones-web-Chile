#!/bin/bash
# bash encolar_div.sh <carpeta de la semana>: encola la variante «Dividendos de la semana» del Short del domingo en cola-es/dividendos-<semana>-short/
# (primera edición: 6-dic-2026, semana sin resultados españoles, con el visto bueno de Daniel). Desde el 13-dic-2026 añade a la descripción
# los créditos de las fotos de las empresas (fotos-creditos.txt, lo escribe make_short_cal.py).
# (rama youtube-cola). Después: youtube-espana.yml lo sube a YouTube (público al momento: encola entre las 18:00 y las 20:00 de Madrid),
# buffer.yml lo publica en X, LinkedIn (vídeo), TikTok, Instagram (Reel) y Threads (si hay canal) y telegram-espana.yml en Telegram.
# Usa un clon parcial y ligero de youtube-cola (la rama completa pesa varios GB).
set -e
ENL="$(cd "$(dirname "$0")/.." && pwd)/enlaces_cola.py"
B=$(cd "$1" && pwd); F=$(python3 -c "import json;print(json.load(open('$B/calendario.json'))['semana'])"); S=${SCRATCH:-/tmp/es-scratch}/cola-cal; mkdir -p $(dirname $S)
if [ ! -d $S/.git ]; then
  git clone -q --depth 1 --filter=blob:none --no-checkout -b youtube-cola https://github.com/aiacciones-tech/aiacciones-web-Chile.git $S
  cd $S; git sparse-checkout set --no-cone '/cola-es/*/resultado.json' '/cola-es/calendario-*/' '/cola-es/dividendos-*/' '/cola-es/*/telegram.json'; git checkout -q youtube-cola
else cd $S; git pull -q --depth 1 --rebase origin youtube-cola 2>/dev/null || true; fi
python3 - <<PY
import json,glob,datetime as dt
now=dt.datetime.now(dt.timezone.utc); n=0
for p in glob.glob('cola-es/*/resultado.json'):
    try: s=dt.datetime.fromisoformat(json.load(open(p))['subido'])
    except Exception: continue
    if now-s<dt.timedelta(hours=24): n+=1
print('subidas a YouTube España en 24 h:',n); assert n<=9, 'límite de YouTube (~10/24 h): espera antes de encolar'
PY
CS=cola-es/dividendos-$F-short
[ -f $CS/resultado.json ] && { echo "ya subido: $CS"; exit 1; }
mkdir -p $CS
cp $B/short-dividendos-$F.mp4 $CS/video.mp4; cp $B/meta-short.json $CS/meta.json; cp $B/portada.png $CS/miniatura.png
if [ -s $B/fotos-creditos.txt ]; then  # autor y licencia de cada foto (CC BY / CC BY-SA lo exigen)
python3 - $CS/meta.json $B/fotos-creditos.txt <<'PY2'
import json, sys
m = json.load(open(sys.argv[1])); c = open(sys.argv[2]).read().strip(); d = m["description"]
if c not in d:
    i = d.rfind("\n\n#"); d = (d[:i] + "\n\n" + c + d[i:]) if i > 0 else d + "\n\n" + c
assert len(d.encode()) < 4800, "descripción demasiado larga con los créditos de las fotos: acórtala"
m["description"] = d; json.dump(m, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
PY2
fi
python3 $ENL $CS/meta.json cola-es dividendos-$F-short  # enlace a /herramientas/ (Daniel, 6-dic-2026)
for r in x linkedin tiktok instagram threads telegram; do cp $B/post-$r.txt $CS/post-$r.txt; done
git add $CS; git -c user.name=aiacciones-bot -c user.email=aiacciones-bot@users.noreply.github.com commit -qm "Cola España: dividendos de la semana $F (Short y posts)"
for i in 1 2 3 4 5; do git push -q origin HEAD:youtube-cola 2>/dev/null && break; sleep $((2**i)); git pull -q --depth 1 --rebase origin youtube-cola 2>/dev/null || true; done
git ls-remote origin youtube-cola | grep -q "$(git rev-parse HEAD)" || { echo "no se pudo subir a youtube-cola"; exit 1; }
echo "encolado $CS; esperando la subida a YouTube..."
for i in $(seq 80); do git pull -q --depth 1 --rebase origin youtube-cola 2>/dev/null || true; [ -f $CS/resultado.json ] && [ -f $CS/buffer.json ] && break; sleep 15; done
SH=$(python3 -c "import json;print(json.load(open('$CS/resultado.json'))['videoId'])")
echo "dividendos $F: Short https://youtube.com/shorts/$SH" | tee -a $B/ids.txt
ls $CS
