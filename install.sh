#!/usr/bin/env bash
# Installs the Three Kingdoms layout into a Herdr desktop home and switches to it.
# Anything it would replace is first moved to backups/three-kingdoms-<time>/.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HERDR_HOME="${HERDR_APP_HOME:-$HOME/.config/herdr-app}"
LAYOUT="three-kingdoms"
# Outside mods/ and layouts/: a backed-up mod folder left in mods/ would load as a mod of its own.
BACKUP="$HERDR_HOME/backups/$LAYOUT-$(date +%Y%m%d-%H%M%S)"
MODS=(sanguo-agents sanguo-toast sanguo-status sanguo-spaces)

fail() {
  echo "install.sh: $*" >&2
  [ ! -d "$BACKUP" ] || echo "install.sh: the files it replaced are in $BACKUP" >&2
  exit 1
}
command -v python3 >/dev/null || fail "python3 is needed."
[ -d "$HERDR_HOME" ] || fail "no Herdr home at $HERDR_HOME. Open Herdr once, or set HERDR_APP_HOME."

# $1: source in the repo, $2: destination, relative to the Herdr home.
put() {
  if [ -e "$HERDR_HOME/$2" ]; then
    mkdir -p "$(dirname "$BACKUP/$2")"
    mv "$HERDR_HOME/$2" "$BACKUP/$2"
  fi
  mkdir -p "$(dirname "$HERDR_HOME/$2")"
  cp -R "$REPO/$1" "$HERDR_HOME/$2"
}

echo "Installing into $HERDR_HOME"
for theme in sanguo-day sanguo-night; do put "themes/$theme.json" "themes/$theme.json"; done
put "backgrounds/$LAYOUT" "backgrounds/$LAYOUT"
put "layouts/$LAYOUT.png" "layouts/$LAYOUT.png"

# The layout goes in before the mods, in one move. On an upgrade the open window has the old one in
# memory, and a mod that changes the backdrop writes that back whole: new options would be lost.
NEW="$HERDR_HOME/layouts/.$LAYOUT.new"
cp "$REPO/layouts/$LAYOUT.json" "$NEW"
# Keep the skillshare panel for those who have it.
if [ -d "$HERDR_HOME/mods/skillshare" ]; then
  python3 - "$NEW" <<'PY'
import json, sys

path = sys.argv[1]
layout = json.load(open(path))
work = next(c for c in layout["children"] if c["id"] == "work")
tabs = work["children"][0]
size = tabs.pop("size")
tabs["size"] = {"weight": 1}
work["children"][0] = {"id": "tabs-row", "type": "row", "size": size, "resizable": False, "children": [
    tabs, {"id": "skillshare-toggle", "type": "block", "size": {"px": 118},
           "content": {"mod": "skillshare", "props": {"role": "toggle"}}}]}
body = next(c for c in work["children"] if c["id"] == "work-body")
body["children"].append({"id": "skillshare-panel", "type": "column", "size": {"px": 400}, "min": 380, "max": 720,
                         "hidden": True, "children": [{"id": "skillshare", "type": "block", "content": {"mod": "skillshare"}}]})
json.dump(layout, open(path, "w"), indent=2, ensure_ascii=False)
PY
  echo "  added your skillshare panel"
fi

if [ -e "$HERDR_HOME/layouts/$LAYOUT.json" ]; then
  mkdir -p "$BACKUP/layouts"
  cp "$HERDR_HOME/layouts/$LAYOUT.json" "$BACKUP/layouts/"
  mv "$NEW" "$HERDR_HOME/layouts/$LAYOUT.json"
  sleep 2 # for the open window to read it
else
  mv "$NEW" "$HERDR_HOME/layouts/$LAYOUT.json"
fi
for mod in "${MODS[@]}"; do put "mods/$mod" "mods/$mod"; done

if command -v herdr-app >/dev/null; then
  for mod in "${MODS[@]}"; do
    (cd "$HERDR_HOME" && herdr-app check "mods/$mod") || fail "mods/$mod did not load; see the message above."
  done
  herdr-app do layout.switch "{\"name\":\"$LAYOUT\"}" >/dev/null \
    || echo "Herdr isn't running: pick three-kingdoms with ctrl-shift-l when it opens."
fi
python3 - "$REPO/layouts/$LAYOUT.json" "$HERDR_HOME/layouts/$LAYOUT.json" <<'PY' || fail "the open window wrote its old layout back. Run ./install.sh again."
import json, sys
sys.exit(json.load(open(sys.argv[1]))["options"] != json.load(open(sys.argv[2]))["options"])
PY
[ ! -d "$BACKUP" ] || echo "The files it replaced are in $BACKUP"
echo "Done. ctrl-shift-l switches layouts."
