#!/bin/sh
# Export gallery models with headless Chrome. Needs serve_export.py running on port 8766.
#   sh export_tools/run_export.sh "hero=1&ids=mon_goblin"      or      sh export_tools/run_export.sh "from=0&to=100"
# Results: export/glb, export/meta, one JSON line per model in export/log.jsonl.
Q="$1"
PROF="${CHROME_PROFILE:-$TEMP/gallery-export-chrome}"
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --user-data-dir="$PROF" \
  --use-angle=swiftshader --enable-unsafe-swiftshader --window-size=800,600 \
  --virtual-time-budget="${BUDGET_MS:-600000}" --dump-dom \
  "http://127.0.0.1:8766/export_gallery.html?export=1&$Q" > /dev/null 2>"$PROF.err"
tail -n 1 "$(dirname "$0")/../export/log.jsonl"
