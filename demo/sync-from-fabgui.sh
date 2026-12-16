#!/usr/bin/env bash
# Refresh the upstream renderer, shader cores and game file. The Chapter I
# mineral.glsl adapter includes KDE's crystal-plates.glsl; merge it manually.
set -euo pipefail
fabgui="${1:?usage: sync-from-fabgui.sh /path/to/FabGUI}/static"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cp "$fabgui/liquidGL/fabgui-glass.js" "$here/liquidGL/"
cp "$fabgui/opalGL/opal.glsl" "$here/opalGL/"
for file in profiles.js slime-eyes.js riptide-settings.js retro-settings.js retro-games.js \
    mineral-detail-settings.js \
    slime.glsl riptide.glsl retro.glsl; do
    cp "$fabgui/mineralGL/$file" "$here/mineralGL/"
done
