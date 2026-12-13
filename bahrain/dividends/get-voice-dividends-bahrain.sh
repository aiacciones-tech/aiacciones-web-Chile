#!/bin/bash
# bash get-voice-dividends-bahrain.sh <week> <dir>   e.g. 2026-12-20 /tmp/voz
# After pushing bahrain/dividends/<week>-bahrain/short-<week>-bahrain.json to a claude/** branch, voz-dividends-bahrain.yml makes
# the Azure wavs. This waits (up to 10 min) until every voice line has its wav on branch voz-dividends-bahrain and copies them to
# <dir>/<week>-bahrain/. Then render with VOZ_DIR=<dir>/<week>-bahrain. Exit 2 = no Azure voice: render everything with --piper.
set -e
WK=${1:?week}; D=${2:?dir}; HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../.." && pwd)
for i in $(seq 40); do
  if git -C "$REPO" fetch -q --depth 1 origin voz-dividends-bahrain 2>/dev/null; then
    rm -rf "$D/$WK-bahrain"; mkdir -p "$D"
    git -C "$REPO" archive FETCH_HEAD "$WK-bahrain" 2>/dev/null | tar -x -C "$D" 2>/dev/null || true
    F=$(cd "$HERE/../calendar" && python3 -c "
import json,os; from voz_calendar_bahrain import clave
s=json.load(open('$HERE/$WK-bahrain/short-$WK-bahrain.json',encoding='utf-8'))
print(sum(not os.path.isfile(os.path.join('$D/$WK-bahrain',clave(x['voice'])+'.wav')) for x in s['slides']))")
    [ "$F" = 0 ] && { echo "Azure voice ready in $D/$WK-bahrain"; exit 0; }
    echo "missing $F wav(s), waiting..."
  fi
  sleep 15
done
echo "No complete Azure voice after 10 min: check the 'Voz Azure de dividendos de la semana (Baréin)' run, or render with --piper."; exit 2
