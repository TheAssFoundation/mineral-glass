#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# Mineral Glass installer and updater. Install or update with one line:
#
#   curl -fsSL https://raw.githubusercontent.com/TheAssFoundation/mineral-glass/main/install.sh | bash
#
# It keeps a checkout under ~/.local/share/mineralGL/src, builds it as you,
# and installs to /usr, which asks for your password once. It sets up a daily
# update check (a systemd user timer) but leaves it OFF: turn it on under
# System Settings -> Desktop Effects -> Mineral Glass -> Automatic updates,
# or install with MINERALGL_AUTO_UPDATE=1. Updating keeps the user's choice.
# A first install also adds the Mineral Glass Settings shortcut to the system
# tray (once; if you remove it, it stays removed).
#
# Only signed releases are installed. The script picks the newest release tag
# (vX.Y.Z), checks that the tag is signed by the Mineral Glass release key
# pinned below, and builds that tag. A tag that is unsigned, signed by any
# other key, or older than the installed release is refused, and nothing is
# built or installed.
#
# Options (environment):
#   MINERALGL_AUTO_UPDATE=1   turn the daily update check on
#   MINERALGL_AUTO_UPDATE=0   turn it off (also on an existing install)
#   MINERALGL_TRAY=0          do not add the settings shortcut to the tray
#   MINERALGL_VERSION=vX.Y.Z  install this signed release instead of the newest
#   MINERALGL_PREFIX=/usr     install prefix
#   MINERALGL_DRY_RUN=1       fetch and build only; install nothing, enable nothing
#
# Arguments:
#   --auto     run by the timer: stay quiet when up to date, notify on results
#   --check    only report whether an update is available
set -euo pipefail

repo="${MINERALGL_REPO:-https://github.com/TheAssFoundation/mineral-glass.git}"
# Older timer units persisted the previous GitHub URL as an override.
case "${repo,,}" in
    https://github.com/lucipurrsdad/mineral-glass|https://github.com/lucipurrsdad/mineral-glass.git)
        repo="https://github.com/TheAssFoundation/mineral-glass.git"
        ;;
esac
# Full fingerprint of the Mineral Glass release signing key. KEYS.asc in the
# repository holds the public key; only a signature by this exact key passes.
release_key="4432F6A5D9B5FB41D61706F957510BE6600288FE"
prefix="${MINERALGL_PREFIX:-/usr}"
data="${XDG_DATA_HOME:-$HOME/.local/share}/mineralGL"
state="${XDG_STATE_HOME:-$HOME/.local/state}/mineralGL"
units="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
src="$data/src"
mode="${1:-install}"
dry="${MINERALGL_DRY_RUN:-0}"

say() { printf '==> %s\n' "$*"; }
notify() {
    # Desktop notification for the unattended run; harmless when unavailable.
    if [[ "$mode" == "--auto" ]] && command -v notify-send >/dev/null 2>&1; then
        notify-send --app-name="Mineral Glass" --icon=preferences-desktop-theme "Mineral Glass" "$1" || true
    fi
    say "$1"
}
fail() {
    notify "$1"
    exit 1
}

if [[ -f "$prefix/share/mineral-glass/package-managed" ]]; then
    fail "This copy of Mineral Glass is package-managed. Update it with your package manager."
fi

missing=()
for tool in git gpg cmake python3 c++; do
    command -v "$tool" >/dev/null 2>&1 || missing+=("$tool")
done
if ((${#missing[@]})); then
    echo "Missing build tools: ${missing[*]}" >&2
    echo "Install them and the KDE/Qt development packages first. For example:" >&2
    echo "  Arch/CachyOS: sudo pacman -S --needed base-devel git gnupg cmake extra-cmake-modules qt6-base qt6-declarative qt6-shadertools qt6-tools kwin kdecoration libepoxy libxcb python" >&2
    echo "  Fedora:       sudo dnf install git gnupg2 cmake gcc-c++ extra-cmake-modules qt6-qtbase-devel qt6-qtdeclarative-devel qt6-qtshadertools-devel qt6-qttools-devel kwin-devel kdecoration-devel libepoxy-devel libxcb-devel python3 'cmake(KF6Config)' 'cmake(KF6CoreAddons)' 'cmake(KF6I18n)' 'cmake(KF6KCMUtils)' 'cmake(KF6WindowSystem)'" >&2
    exit 1
fi

mkdir -p "$data" "$state"

# One run at a time: the timer and a manual update must not build together.
exec 9>"$state/lock"
if ! flock -n 9; then
    say "Another Mineral Glass install or update is running."
    exit 0
fi

if [[ ! "$release_key" =~ ^[0-9A-F]{40}$ ]]; then
    fail "This copy of the installer has no release key pinned, so it cannot check releases. Mineral Glass was not updated."
fi
if [[ -n "${MINERALGL_BRANCH:-}" ]]; then
    say "MINERALGL_BRANCH is no longer used: only signed releases are installed."
fi

if [[ ! -d "$src/.git" ]]; then
    say "Downloading Mineral Glass"
    rm -rf "$src"
    git init --quiet "$src"
    git -C "$src" remote add origin "$repo"
fi
git -C "$src" remote set-url origin "$repo"

# Pick the release: the newest vX.Y.Z tag, or the one asked for.
if [[ -n "${MINERALGL_VERSION:-}" ]]; then
    tag="$MINERALGL_VERSION"
else
    tags="$(git -C "$src" -c http.followRedirects=false ls-remote --tags --refs origin 'refs/tags/v*')" \
        || fail "Could not reach $repo; Mineral Glass was not updated."
    tag="$(printf '%s\n' "$tags" | sed -n 's|^[0-9a-f]*[[:space:]]*refs/tags/||p' \
        | grep -E '^v[0-9]+(\.[0-9]+)*$' | sort -V | tail -n 1 || true)"
    [[ -n "$tag" ]] || fail "No release of Mineral Glass was found at $repo; nothing was updated."
fi
[[ "$tag" =~ ^v[0-9]+(\.[0-9]+)*$ ]] || fail "\"$tag\" is not a release name (vX.Y.Z); nothing was updated."
git -C "$src" -c http.followRedirects=false fetch --quiet --depth 1 --no-tags origin "+refs/tags/$tag:refs/tags/$tag" \
    || fail "Could not download Mineral Glass $tag; nothing was updated."

# Check the signature in a keyring of its own, holding only the release key.
gnupg="$data/gnupg"
mkdir -p "$gnupg" && chmod 700 "$gnupg"
export GNUPGHOME="$gnupg"
git -C "$src" show "refs/tags/$tag:KEYS.asc" 2>/dev/null | gpg --batch --quiet --import 2>/dev/null || true
status="$(git -C "$src" -c gpg.program=gpg -c gpg.format=openpgp verify-tag --raw "refs/tags/$tag" 2>&1 >/dev/null || true)"
signer="$(awk '$1 == "[GNUPG:]" && $2 == "VALIDSIG" { print $12; exit }' <<<"$status")"
if ! grep -q '^\[GNUPG:\] GOODSIG ' <<<"$status" \
    || grep -Eq '^\[GNUPG:\] (BADSIG|ERRSIG|EXPKEYSIG|REVKEYSIG) ' <<<"$status" \
    || [[ "$signer" != "$release_key" ]]; then
    fail "Mineral Glass $tag is not signed by the Mineral Glass release key. It was not built or installed."
fi
# A signed tag must also carry its own name, so an old release cannot be offered under a new one.
[[ "$(git -C "$src" cat-file tag "refs/tags/$tag" | awk '$1 == "tag" { print $2; exit }')" == "$tag" ]] \
    || fail "The signed tag $tag names a different release. Mineral Glass was not updated."

latest="$(git -C "$src" rev-parse "refs/tags/$tag^{commit}")"
installed="$(cat "$state/installed-commit" 2>/dev/null || true)"
installed_tag="$(cat "$state/installed-tag" 2>/dev/null || true)"
if [[ -n "$installed_tag" && "$tag" != "$installed_tag" && -z "${MINERALGL_VERSION:-}" ]] \
    && [[ "$(printf '%s\n%s\n' "$tag" "$installed_tag" | sort -V | tail -n 1)" == "$installed_tag" ]]; then
    fail "The newest release offered ($tag) is older than the installed $installed_tag. Nothing was changed."
fi

if [[ "$mode" == "--check" ]]; then
    if [[ "$latest" == "$installed" ]]; then say "Mineral Glass is up to date ($tag)."; else say "Update available: ${installed_tag:-${installed:0:9}} -> $tag (signed)"; fi
    exit 0
fi
if [[ "$mode" == "--auto" && "$latest" == "$installed" ]]; then
    exit 0
fi

# The checkout is managed by this script, so it always matches the verified tag.
git -C "$src" checkout --quiet --force --detach "$latest"
git -C "$src" clean --quiet -fdx -e build

say "Building Mineral Glass $tag (${latest:0:9}, signature checked)"
log="$state/build.log"
if ! { cmake -S "$src" -B "$src/build" -DCMAKE_INSTALL_PREFIX="$prefix" -DCMAKE_BUILD_TYPE=Release \
        && cmake --build "$src/build" --parallel; } >"$log" 2>&1; then
    tail -n 25 "$log" >&2
    fail "Mineral Glass $tag did not build; the installed version is unchanged. Log: $log"
fi

if [[ "$dry" == "1" ]]; then
    say "Dry run: built $src/build, installed nothing."
    exit 0
fi

say "Installing to $prefix"
if [[ -w "$prefix" ]]; then
    cmake --install "$src/build" >>"$log" 2>&1 || fail "Install failed. Log: $log"
elif sudo -n true 2>/dev/null; then
    sudo cmake --install "$src/build" >>"$log" 2>&1 || fail "Install failed. Log: $log"
elif [[ "$mode" != "--auto" && -t 0 ]] || [[ "$mode" != "--auto" && -e /dev/tty ]]; then
    # Piped from curl, stdin is the script; ask for the password on the terminal.
    sudo cmake --install "$src/build" </dev/tty >>"$log" 2>&1 || fail "Install failed. Log: $log"
elif command -v pkexec >/dev/null 2>&1 && [[ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]]; then
    # Unattended run in a desktop session: one authentication prompt.
    pkexec "$(command -v cmake)" --install "$src/build" >>"$log" 2>&1 \
        || fail "Mineral Glass $tag is built but was not installed (authentication was cancelled). It will ask again tomorrow."
else
    fail "Mineral Glass $tag is built but needs: sudo cmake --install $src/build"
fi
printf '%s\n' "$latest" >"$state/installed-commit"
printf '%s\n' "$tag" >"$state/installed-tag"

# Keep a copy of this script outside the checkout for the timer to run.
if [[ -f "$src/install.sh" ]]; then
    install -m 755 "$src/install.sh" "$data/update.sh"
fi

# The update timer is always set up and starts OFF: the user decides, in the
# settings module (Automatic updates) or with MINERALGL_AUTO_UPDATE. An update
# run never changes the choice.
if command -v systemctl >/dev/null 2>&1 && [[ -f "$data/update.sh" ]]; then
    mkdir -p "$units"
    cat >"$units/mineralgl-update.service" <<EOF
[Unit]
Description=Check for a Mineral Glass update

[Service]
Type=oneshot
Nice=15
Environment=MINERALGL_PREFIX=$prefix MINERALGL_REPO=$repo
ExecStart=$data/update.sh --auto
EOF
    cat >"$units/mineralgl-update.timer" <<'EOF'
[Unit]
Description=Daily Mineral Glass update check

[Timer]
OnCalendar=daily
RandomizedDelaySec=2h
Persistent=true

[Install]
WantedBy=timers.target
EOF
    systemctl --user daemon-reload 2>/dev/null || true
    case "${MINERALGL_AUTO_UPDATE:-}" in
        1) systemctl --user enable --now mineralgl-update.timer >/dev/null 2>&1 \
               && say "Automatic updates are on (daily check)." ;;
        0) systemctl --user disable --now mineralgl-update.timer >/dev/null 2>&1 || true
           say "Automatic updates are off." ;;
        *) if [[ "$mode" != "--auto" ]] && ! systemctl --user is-enabled --quiet mineralgl-update.timer 2>/dev/null; then
               say "Automatic updates are off. Turn them on under System Settings -> Desktop Effects -> Mineral Glass."
           fi ;;
    esac
fi

# First install only: put the settings shortcut in the system tray. Never in
# an unattended update, never twice, and not if the user turned it off in the
# tray before (it is then listed as known but not shown).
if [[ "$mode" != "--auto" && "${MINERALGL_TRAY:-1}" != "0" && ! -e "$state/tray-offered" ]]; then
    qdbus_cmd="$(command -v qdbus6 || command -v qdbus || true)"
    if [[ -n "$qdbus_cmd" ]] && "$qdbus_cmd" org.kde.plasmashell /PlasmaShell >/dev/null 2>&1; then
        tray_result="$("$qdbus_cmd" org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '
var id = "org.mineralgl.settings", result = "no system tray found";
function list(w, key) { var v = w.readConfig(key, []); return typeof v === "string" ? (v ? v.split(",") : []) : v; }
panels().forEach(function (panel) {
    panel.widgets().forEach(function (w) {
        if (w.type !== "org.kde.plasma.systemtray" || result === "added") return;
        w.currentConfigGroup = ["General"];
        var extra = list(w, "extraItems"), known = list(w, "knownItems");
        if (extra.indexOf(id) >= 0) { result = "already there"; return; }
        if (known.indexOf(id) >= 0) { result = "removed by the user earlier, left alone"; return; }
        extra.push(id);
        w.writeConfig("extraItems", extra);
        w.reloadConfig();
        result = "added";
    });
});
print(result);' 2>/dev/null || true)"
        case "$tray_result" in
            *added*) say "Added Mineral Glass Settings to the system tray." ;;
            *) say "System tray: ${tray_result:-could not reach Plasma}." ;;
        esac
        : >"$state/tray-offered"
    fi
fi

notify "Mineral Glass $tag is installed. Log out and back in to load it."
