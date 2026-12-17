#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Package precisely the checked-out commit, without pulling main or running install.sh.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
action=${1:---build}
usage() {
    echo "Usage: [KITE_GEM=sapphire|amethyst|sunstone|tourmaline] $0 [--build|--install|--prepare]"
}
if (( $# > 1 )); then usage >&2; exit 2; fi
case "$action" in
    --build|--install|--prepare) ;;
    --help|-h) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
esac
gem=${KITE_GEM:-sapphire}
case "$gem" in
    sapphire|amethyst|sunstone|tourmaline) ;;
    *) usage >&2; exit 2 ;;
esac
if (( EUID == 0 )); then
    echo "Run as your regular user. Pacman will prompt if it needs privileges." >&2
    exit 1
fi
if [[ "$action" != --prepare ]] && ! command -v makepkg >/dev/null; then
    echo "Arch/CachyOS requires makepkg and base-devel. Use --prepare to just export the recipe." >&2
    exit 1
fi
commit=$(git rev-parse --verify 'HEAD^{commit}')
if ! git diff --quiet "$commit" --; then
    echo "Warning: packaging committed files only. Local edits are excluded." >&2
fi
cache=${XDG_CACHE_HOME:-"$HOME/.cache"}/mineral-glass-mesh
mkdir -p -- "$cache"
out=$(mktemp -d -- "$cache/${commit:0:10}.$gem.XXXXXXXX")
echo "Packaging $commit ($gem) in $out"
git archive --format=tar --prefix=mineral-glass/ "$commit" > "$out/mineral-glass.tar"
checksum=$(sha256sum "$out/mineral-glass.tar")
stamp=$(git show -s --format=%ct "$commit")
git show "$commit:packaging/PKGBUILD.in" | sed \
    -e "s/@VERSION@/0.4.3.r$stamp.g${commit:0:10}.$gem/g" \
    -e "s/@SHA256@/${checksum%% *}/g" -e "s/@GEM@/$gem/g" > "$out/PKGBUILD"
bash -n "$out/PKGBUILD"
[[ "$action" == --prepare ]] && exit 0

localdata=${XDG_DATA_HOME:-"$HOME/.local/share"}
for path in widgets/applets/* widgets/local.liquidsystemload widgets/org.mineralgl.settings; do
    old="$localdata/plasma/plasmoids/${path##*/}"
    if [[ -d "$old" ]]; then
        echo "Warning: $old may override the packaged widget. It will be left alone." >&2
    fi
done
args=(--syncdeps --clean)
if [[ "$action" == --install ]]; then
    echo "This test package conflicts with mineral-glass. Review the pacman replacement prompt."
    args+=(--install)
fi
cd -- "$out"
PKGDEST="$out" SRCDEST="$out" BUILDDIR="$out" makepkg "${args[@]}"
echo "Package output: $out"
if [[ "$action" == --install ]]; then
    echo "Log out and back in. Select MineralCursorGL under Cursors and enable Mineral Kite Tilt under Desktop Effects."
    echo "To follow Mineral Glass on Apply: systemctl --user enable --now mineral-kite.service"
    echo "Glass Text Clock and the other glass widgets now have Mesh depth and Tessellation in their settings."
fi
