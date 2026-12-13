#!/bin/bash
# Pide fotos de empresas a Wikimedia Commons por GitHub Actions (fotos-eau.yml) y espera el resultado: el contenedor de Claude no llega a Wikimedia.
# uso (desde una rama claude/...): bash eau/fotos/pedir.sh <buscar|bajar> <id> <pedido.json> <dir_destino>
#   buscar: {"buscar": {"EMAAR": ["Burj Khalifa", "Emaar Properties"]}}  -> candidatos.json + miniaturas <TICKER>-<n>.jpg (solo licencias libres, ≥900 px)
#   bajar:  {"bajar": {"EMAAR": "File:Nombre.jpg"}}                        -> EMAAR.jpg (1280 px) + creditos.json
# Sube eau/fotos/pedidos/<id>.json en la rama actual (commit + push); el workflow deja <id>/ en la rama fotos-eau-res (sin historial).
# La búsqueda y la descarga las hace fotos-cl/commons.py (el de Chile: solo licencias libres, sin NC ni ND) vía eau/fotos/commons_eau.py.
set -e
MODO="$1"; ID="$2"; PED="$3"; DEST="$4"
[[ "$ID" =~ ^[a-z0-9][a-z0-9-]*$ ]] || { echo "id inválido: $ID"; exit 1; }
R="$(cd "$(dirname "$0")/../.." && pwd)"; RAMA=$(git -C "$R" rev-parse --abbrev-ref HEAD)
[[ "$RAMA" == claude/* ]] || { echo "hay que estar en una rama claude/... (ahora: $RAMA)"; exit 1; }
mkdir -p "$R/eau/fotos/pedidos"; P="$R/eau/fotos/pedidos/$ID.json"
python3 -c "import json,sys,time;p=json.load(open(sys.argv[1]));p['modo']=sys.argv[2];p['t']=int(time.time());json.dump(p,open(sys.argv[3],'w'),ensure_ascii=False)" "$PED" "$MODO" "$P"
SHA=$(sha1sum "$P" | cut -c1-16)
git -C "$R" add "$P"; git -C "$R" commit -qm "Fotos EAU: pedido $ID ($MODO)" -- "$P"
for i in 1 2 3 4; do git -C "$R" push -q -u origin "$RAMA" && break; sleep $((2**i)); done
echo "esperando las fotos (fotos-eau.yml)..."
for i in $(seq 1 40); do
  sleep 15
  git -C "$R" fetch -q --depth 1 origin fotos-eau-res 2>/dev/null || continue
  if [ "$(git -C "$R" show "FETCH_HEAD:$ID/pedido.sha" 2>/dev/null)" = "$SHA" ]; then
    TMP=$(mktemp -d); rm -rf "$DEST"; mkdir -p "$DEST"; git -C "$R" archive FETCH_HEAD "$ID" | tar -x -C "$TMP" && cp -r "$TMP/$ID/." "$DEST/"
    ls "$DEST"; exit 0
  fi
done
echo "Sin respuesta en 10 min (mira la pestaña Actions: fotos-eau.yml)."; exit 1
