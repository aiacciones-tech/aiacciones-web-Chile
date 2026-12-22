#!/bin/bash
# Pide fotos a Wikimedia Commons por GitHub Actions (fotos-qatar.yml) y espera el resultado (el contenedor de Claude no llega a Wikimedia).
# uso: bash qatar/fotos/pedir.sh <buscar|bajar> <id> <pedido.json> <dir_destino>     (REF=<rama> si el workflow aún no está en main)
# Sube qatar/fotos/pedidos/<id>.json a la rama fotos-qa-pedido-<id>; el workflow deja <id>/ en la rama fotos-qa-res y borra la del pedido.
set -e
MODO="$1"; ID="$2"; PED="$3"; DEST="$4"; REF="${REF:-main}"
[[ "$ID" =~ ^[a-z0-9][a-z0-9-]*$ ]] || { echo "id inválido: $ID"; exit 1; }
R="$(cd "$(dirname "$0")/../.." && pwd)"; TMP=$(mktemp -d)
python3 -c "import json,sys;p=json.load(open(sys.argv[1]));p['modo']=sys.argv[2];json.dump(p,open(sys.argv[3],'w'),ensure_ascii=False)" "$PED" "$MODO" "$TMP/$ID.json"
SHA=$(sha1sum "$TMP/$ID.json" | cut -c1-16)
git -C "$R" fetch -q --depth 1 origin "$REF"
git -C "$R" worktree add -q --detach "$TMP/w" FETCH_HEAD
mkdir -p "$TMP/w/qatar/fotos/pedidos" && cp "$TMP/$ID.json" "$TMP/w/qatar/fotos/pedidos/"
git -C "$TMP/w" add qatar/fotos/pedidos
git -C "$TMP/w" -c user.name="aiacciones-bot" -c user.email="aiacciones-bot@users.noreply.github.com" commit -qm "Pedido de fotos Qatar $ID"
for i in 1 2 3 4; do git -C "$TMP/w" push -qf origin "HEAD:refs/heads/fotos-qa-pedido-$ID" && break; sleep $((i*5)); done
git -C "$R" worktree remove --force "$TMP/w"
echo "esperando las fotos (fotos-qatar.yml)..."
for i in $(seq 1 60); do
  sleep 15
  git -C "$R" fetch -q --depth 1 origin fotos-qa-res 2>/dev/null || continue
  if [ "$(git -C "$R" show "FETCH_HEAD:$ID/pedido.sha" 2>/dev/null)" = "$SHA" ]; then
    rm -rf "$DEST"; mkdir -p "$DEST"; git -C "$R" archive FETCH_HEAD "$ID" | tar -x -C "$TMP" && cp -r "$TMP/$ID/." "$DEST/"
    ls "$DEST"; exit 0
  fi
done
echo "Sin respuesta en 15 min (mira el workflow «Fotos de empresas (Qatar)»)."; exit 1
