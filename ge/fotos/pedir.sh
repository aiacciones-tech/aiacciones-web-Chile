#!/bin/bash
# Wall Street auf Deutsch. Pide fotos a Wikimedia Commons por GitHub Actions (fotos-GE.yml) y espera el resultado.
# uso: [BASE=<rama con el workflow, por defecto main>] bash ge/fotos/pedir.sh <buscar|bajar> <id> <pedido.json> <dir_destino>
# Sube ge/fotos/pedidos/<id>.json a la rama ge-fotos-pedido-<id> (desde main, que ya tiene el workflow); el workflow deja <id>/ en la rama ge-fotos-res
# (sin historial) y borra la rama del pedido. Luego copia <id>/ a <dir_destino>.
set -e
MODO="$1"; ID="$2"; PED="$3"; DEST="$4"
[[ "$ID" =~ ^[a-z0-9][a-z0-9-]*$ ]] || { echo "id inválido: $ID"; exit 1; }
R="$(cd "$(dirname "$0")/../.." && pwd)"; TMP=$(mktemp -d)
python3 -c "import json,sys;p=json.load(open(sys.argv[1]));p['modo']=sys.argv[2];json.dump(p,open(sys.argv[3],'w'),ensure_ascii=False)" "$PED" "$MODO" "$TMP/$ID.json"
SHA=$(sha1sum "$TMP/$ID.json" | cut -c1-16)
git -C "$R" fetch -q --depth 1 origin "${BASE:-main}"
git -C "$R" worktree add -q --detach "$TMP/w" FETCH_HEAD
mkdir -p "$TMP/w/ge/fotos/pedidos" && cp "$TMP/$ID.json" "$TMP/w/ge/fotos/pedidos/"
git -C "$TMP/w" add ge/fotos/pedidos
git -C "$TMP/w" -c user.name="aiacciones-bot" -c user.email="aiacciones-bot@users.noreply.github.com" commit -qm "Pedido de fotos $ID"
for i in 1 2 3 4; do git -C "$TMP/w" push -qf origin "HEAD:refs/heads/ge-fotos-pedido-$ID" && break; sleep $((i*5)); done
git -C "$R" worktree remove --force "$TMP/w"
echo "esperando las fotos (fotos-GE.yml)..."
for i in $(seq 1 40); do
  sleep 15
  git -C "$R" fetch -q --depth 1 origin ge-fotos-res 2>/dev/null || continue
  if [ "$(git -C "$R" show "FETCH_HEAD:$ID/pedido.sha" 2>/dev/null)" = "$SHA" ]; then
    rm -rf "$DEST"; mkdir -p "$DEST"; git -C "$R" archive FETCH_HEAD "$ID" | tar -x -C "$TMP" && cp -r "$TMP/$ID/." "$DEST/"
    ls "$DEST"; exit 0
  fi
done
echo "Sin respuesta en 10 min."; exit 1
