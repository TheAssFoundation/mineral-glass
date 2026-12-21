#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Mineral Glass Dark/Light in a private, invisible COSMIC session: the live session, its displays, the real
# mouse and the user's settings are not touched.
#   kwin_wayland --virtual (private XDG_RUNTIME_DIR and D-Bus) -> Xwayland :N -> cosmic-comp (COSMIC_BACKEND=x11)
#   with a private HOME, XDG_CONFIG/STATE/CACHE, dconf and session bus, and a no-op systemctl.
#
#   theme-test.sh ROOT SHOT EICLICK STEPS OUT
# ROOT: extracted packages (mineral-glass, optionally mesmerize-cosmic-settings-daemon). ROOT/usr is laid over
#   /usr with a read-only bubblewrap overlay for this run only, so everything sees the files where pacman would
#   put them; the real /usr is not changed. "-": stock baseline, nothing added.
# SHOT: Mesmerize's tools/shot (ext-image-copy-capture). EICLICK: eiclick.c here.
# STEPS: one step per line:
#   run NAME CMD...     start a client (Wayland, private env); output in OUT/NAME.log
#   stop NAME           stop that client
#   shot NAME           capture the whole output to OUT/NAME.png (shotc: with the pointer drawn in)
#   click X Y | move X Y | scroll X Y NOTCHES | wait S
#   dump NAME           write gsettings and the COSMIC theme keys to OUT/NAME.txt
#   mode dark|light     write com.system76.CosmicTheme.Mode is_dark, as the panel/Settings toggle does
set -euo pipefail
ROOT=$1; SHOT=$(readlink -f "$2"); EICLICK=$(readlink -f "$3"); STEPS=$(readlink -f "$4"); OUT=$5
XN=${XDISPLAY_NUM:-88}; W=${WIDTH:-1920}; H=${HEIGHT:-1080}
[ ! -e "$OUT" ] || { echo "refusing: $OUT exists" >&2; exit 1; }
[ ! -e "/tmp/.X11-unix/X$XN" ] || { echo "refusing: X display :$XN in use" >&2; exit 1; }
mkdir -p "$OUT"; OUT=$(readlink -f "$OUT")
S=$(mktemp -d /dev/shm/mg-cosmic.XXXXXX)
trap 'rm -rf -- "$S"' EXIT
mkdir -m700 "$S/run"; mkdir -p "$S/bin" "$S/config" "$S/state" "$S/cache" "$S/home/Documents" "$S/home/Downloads" \
  "$S/home/Music" "$S/home/Pictures" "$S/home/Videos"
printf '#!/bin/sh\nexit 0\n' > "$S/bin/systemctl"; chmod +x "$S/bin/systemctl"
DATA=/usr/local/share:/usr/share
WRAP=()
if [ "$ROOT" != - ]; then
  ROOT=$(readlink -f "$ROOT")
  WRAP=(bwrap --dev-bind / / --overlay-src /usr --overlay-src "$ROOT/usr" --ro-overlay /usr --die-with-parent --)
fi
COMP=/usr/bin/cosmic-comp DAEMON=/usr/bin/cosmic-settings-daemon
{ echo "root: $ROOT"; "${WRAP[@]}" sha256sum "$COMP" "$DAEMON" /usr/bin/cosmic-settings /usr/bin/cosmic-bg
  date -u +%FT%TZ; } > "$OUT/run.txt"
export S OUT COMP SHOT EICLICK STEPS XN W H DATA DAEMON
# Everything, both buses and the services they start (dconf, ...) included, gets the private folders from
# the start: services activated on a bus inherit the bus's environment, not the client's.
export HOME="$S/home" XDG_CONFIG_HOME="$S/config" XDG_STATE_HOME="$S/state" XDG_CACHE_HOME="$S/cache" \
  XDG_DATA_DIRS="$DATA" GSETTINGS_BACKEND=dconf
unset XDG_DATA_HOME XCURSOR_PATH XCURSOR_THEME GTK_THEME QT_STYLE_OVERRIDE
# Real files that must not change; checked at the end.
REAL=$(getent passwd "$(id -u)" | cut -d: -f6)
guard() { for f in "$REAL/.config/dconf/user" "$REAL/.config/kwinoutputconfig.json" "$REAL/.config/cosmic" \
  "$REAL/.config/kdeglobals" "$REAL/.config/gtk-3.0" "$REAL/.config/gtk-4.0" "$REAL/.cache/kwinsession.kcache"; do
  [ -e "$f" ] && stat -c '%n %Y.%y' "$f"; done; }
guard > "$S/guard.before"
env -u WAYLAND_DISPLAY -u DISPLAY XDG_RUNTIME_DIR="$S/run" "${WRAP[@]}" timeout "${NESTED_TIMEOUT:-300}" \
  dbus-run-session -- bash -euo pipefail -c '
kwin_wayland --virtual --socket mgk --width "$W" --height "$H" > "$OUT/kwin.log" 2>&1 & k=$!
for i in $(seq 75); do [ -S "$XDG_RUNTIME_DIR/mgk" ] && break; sleep 0.2; done
WAYLAND_DISPLAY=mgk Xwayland ":$XN" -geometry "${W}x${H}" -noreset > "$OUT/xwayland.log" 2>&1 & x=$!
for i in $(seq 75); do [ -S "/tmp/.X11-unix/X$XN" ] && break; sleep 0.2; done
dbus-run-session -- bash -euo pipefail -c '"'"'
export PATH="$S/bin:$PATH" XDG_CURRENT_DESKTOP=COSMIC XDG_SESSION_TYPE=wayland
env -u WAYLAND_DISPLAY DISPLAY=":$XN" COSMIC_BACKEND=x11 RUST_LOG="${RUST_LOG:-warn}" "$COMP" > "$OUT/comp.log" 2>&1 & c=$!
sock=""
for i in $(seq 100); do
  sock=$(ss -xlHp 2>/dev/null | grep "pid=$c," | grep -o "wayland-[0-9]*" | head -1 || true)
  [ -n "$sock" ] && break; sleep 0.2
done
[ -n "$sock" ] || { echo "NO SOCKET" >> "$OUT/run.txt"; kill $c; exit 1; }
export WAYLAND_DISPLAY=$sock GDK_BACKEND=wayland QT_QPA_PLATFORM=wayland
echo "compositor pid $c socket $sock" >> "$OUT/run.txt"
"$DAEMON" > "$OUT/daemon.log" 2>&1 & d=$!
cosmic-bg > "$OUT/bg.log" 2>&1 & b=$!
sleep 3
declare -A pids
dump() {
  { for k in gtk-theme icon-theme cursor-theme color-scheme; do
      printf "%s=%s\n" "$k" "$(gsettings get org.gnome.desktop.interface $k)"; done
    for f in "$XDG_CONFIG_HOME"/cosmic/com.system76.CosmicTheme.Mode/v1/is_dark \
             "$XDG_CONFIG_HOME"/cosmic/com.system76.CosmicTheme.{Dark,Light}/v1/{name,icon_theme,cursor_theme} \
             "$XDG_CONFIG_HOME"/cosmic/com.system76.CosmicTheme.{Dark,Light}/v2/{name,icon_theme,cursor_theme} \
             "$XDG_STATE_HOME"/cosmic-settings-daemon/gtk-theme-followed; do
      [ -e "$f" ] && printf "%s=%s\n" "${f#$XDG_CONFIG_HOME/}" "$(head -c 200 "$f")"; done
    ls "$XDG_CONFIG_HOME"/cosmic 2>/dev/null | sed "s/^/config: /"
  } > "$OUT/$1.txt" 2>&1 || true
}
while read -r op a1 rest; do
  case "$op" in
    ""|"#"*) continue ;;
    run) bash -c "$rest" > "$OUT/$a1.log" 2>&1 & pids[$a1]=$! ;;
    stop) kill -TERM "${pids[$a1]}" 2>/dev/null || true; wait "${pids[$a1]}" 2>/dev/null || true ;;
    shot) timeout 10 "$SHOT" "$S/$a1.ppm" >> "$OUT/run.txt" 2>&1 && python3 -B -c "from PIL import Image; import sys; Image.open(sys.argv[1]).save(sys.argv[2])" "$S/$a1.ppm" "$OUT/$a1.png" || echo "shot $a1 failed" >> "$OUT/run.txt" ;;
    shotc) timeout 10 env SHOT_CURSOR=1 "$SHOT" "$S/$a1.ppm" >> "$OUT/run.txt" 2>&1 && python3 -B -c "from PIL import Image; import sys; Image.open(sys.argv[1]).save(sys.argv[2])" "$S/$a1.ppm" "$OUT/$a1.png" || echo "shot $a1 failed" >> "$OUT/run.txt" ;;
    click) MZ_PRIVATE_BUS=1 "$EICLICK" "move:$a1,${rest%% *}" wait:0.2 click >> "$OUT/run.txt" 2>&1 || echo "click failed" >> "$OUT/run.txt" ;;
    scroll) MZ_PRIVATE_BUS=1 "$EICLICK" "move:$a1,${rest%% *}" wait:0.2 "scroll:${rest#* }" >> "$OUT/run.txt" 2>&1 || echo "scroll failed" >> "$OUT/run.txt" ;;
    move) MZ_PRIVATE_BUS=1 "$EICLICK" "move:$a1,${rest%% *}" >> "$OUT/run.txt" 2>&1 || true ;;
    wait) sleep "$a1" ;;
    dump) dump "$a1" ;;
    mode) v=false; [ "$a1" = dark ] && v=true; mkdir -p "$XDG_CONFIG_HOME/cosmic/com.system76.CosmicTheme.Mode/v1"
          printf %s "$v" > "$XDG_CONFIG_HOME/cosmic/com.system76.CosmicTheme.Mode/v1/is_dark.tmp"
          mv "$XDG_CONFIG_HOME/cosmic/com.system76.CosmicTheme.Mode/v1/is_dark.tmp" "$XDG_CONFIG_HOME/cosmic/com.system76.CosmicTheme.Mode/v1/is_dark" ;;
    *) echo "unknown step $op" >> "$OUT/run.txt" ;;
  esac
  echo "step: $op $a1 $rest" >> "$OUT/run.txt"
done < "$STEPS"
alive=yes; kill -0 $c 2>/dev/null || alive=no; echo "compositor alive at end: $alive" >> "$OUT/run.txt"
alive=yes; kill -0 $d 2>/dev/null || alive=no; echo "daemon alive at end: $alive" >> "$OUT/run.txt"
kill -TERM ${pids[@]} $b $d $c 2>/dev/null || true; wait || true
'"'"' || echo "inner exit $?" >> "$OUT/run.txt"
kill -TERM $x $k 2>/dev/null || true; wait || true
' > "$OUT/host-stderr.log" 2>&1 || echo "stack exit $?" >> "$OUT/run.txt"
echo "compositor panics: $(grep -a -c panicked "$OUT/comp.log" || true)" >> "$OUT/run.txt"
guard > "$S/guard.after"
if cmp -s "$S/guard.before" "$S/guard.after"; then echo "real settings untouched: yes" >> "$OUT/run.txt"
else echo "REAL SETTINGS CHANGED:" >> "$OUT/run.txt"; diff "$S/guard.before" "$S/guard.after" >> "$OUT/run.txt" || true; fi
cat "$OUT/run.txt"
