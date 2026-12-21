#!/bin/bash
# Pide a GitHub Actions voces de prueba (voz-italia.yml) o fotos de Wikimedia Commons (fotos-italia.yml) y espera el resultado.
#   bash italia/pedir.sh voz <id> <pedido.json> <dir_destino>          pedido {"items": [{"archivo","voz","rate","texto"}]}
#   bash italia/pedir.sh voz <id> italia/shorts/<x>/short.json <dir>    voz de cada escena del guion (0.mp3, 1.mp3...) para el render local
#   bash italia/pedir.sh fotos-buscar <id> <pedido.json> <dir>          pedido {"buscar": {"RACE": ["Ferrari Maranello", ...]}}
#   bash italia/pedir.sh fotos-bajar  <id> <pedido.json> <dir>          pedido {"bajar": {"RACE": "File:Nombre.jpg"}}
# El pedido se sube a la rama <tipo>-it-pedido-<id> partiendo de BASE (por defecto main si ya tiene los workflows; si no, la rama
# claude/italia-arranque). El workflow deja <id>/ en <tipo>-it-res-<id> y borra la rama del pedido. Luego copia <id>/ a <dir_destino>.
set -e
MODO="$1"; ID="$2"; PED="$3"; DEST="$4"
[[ "$ID" =~ ^[a-z0-9][a-z0-9-]*$ ]] || { echo "id inválido: $ID"; exit 1; }
case "$MODO" in voz) T=voz;; fotos-buscar|fotos-bajar) T=fotos;; *) echo "modo: voz, fotos-buscar o fotos-bajar"; exit 1;; esac
R="$(cd "$(dirname "$0")/.." && pwd)"; TMP=$(mktemp -d)
python3 - "$PED" "$MODO" "$TMP/$ID.json" <<'PY'
import json, sys
p = json.load(open(sys.argv[1], encoding="utf-8")); modo = sys.argv[2]
if modo == "voz" and "escenas" in p:  # guion completo: una pista por escena
    p = {"items": [{"archivo": f"{i}.mp3", "voz": p.get("voz", "it-IT-DiegoNeural"), "rate": p.get("rate", "+0%"), "texto": e["voz"]}
                   for i, e in enumerate(p["escenas"])]}
if modo.startswith("fotos-"): p["modo"] = modo.split("-")[1]
json.dump(p, open(sys.argv[3], "w"), ensure_ascii=False)
PY
SHA=$(sha1sum "$TMP/$ID.json" | cut -c1-16)
BASE="${BASE:-}"
if [ -z "$BASE" ]; then
  if git -C "$R" fetch -q --depth 1 origin main && git -C "$R" cat-file -e "FETCH_HEAD:.github/workflows/$T-italia.yml" 2>/dev/null; then BASE=main
  else BASE=claude/italia-arranque; fi
fi
git -C "$R" fetch -q --depth 1 origin "$BASE"
git -C "$R" worktree add -q --detach "$TMP/w" FETCH_HEAD
mkdir -p "$TMP/w/italia/$T/pedidos" && cp "$TMP/$ID.json" "$TMP/w/italia/$T/pedidos/"
git -C "$TMP/w" add "italia/$T/pedidos"
git -C "$TMP/w" -c user.name="aiacciones-bot" -c user.email="aiacciones-bot@users.noreply.github.com" commit -qm "Pedido de $T $ID"
for i in 1 2 3 4; do git -C "$TMP/w" -c push.negotiate=true push -qf origin "HEAD:refs/heads/$T-it-pedido-$ID" && break; sleep $((i*5)); done
git -C "$R" worktree remove --force "$TMP/w"
echo "esperando el resultado ($T-italia.yml, base $BASE)..."
for i in $(seq 1 60); do
  sleep 15
  git -C "$R" fetch -q --depth 1 origin "$T-it-res-$ID" 2>/dev/null || continue
  if [ "$(git -C "$R" show "FETCH_HEAD:$ID/pedido.sha" 2>/dev/null)" = "$SHA" ]; then
    rm -rf "$DEST"; mkdir -p "$DEST"; git -C "$R" archive FETCH_HEAD "$ID" | tar -x -C "$TMP" && cp -r "$TMP/$ID/." "$DEST/"
    ls "$DEST"; exit 0
  fi
done
echo "Sin respuesta en 15 min (mira el run de $T-italia.yml de la rama $T-it-pedido-$ID)."; exit 1
