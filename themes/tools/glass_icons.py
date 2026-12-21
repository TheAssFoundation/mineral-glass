#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Original Mineral Glass app icons: a glass tile (matched to the Glass-Gray icon sets) carrying a Lucide glyph
(ISC, https://lucide.dev). Replaces icons that copied Apple or other vendors' artwork.

    glass_icons.py LUCIDE_ICON_DIR MAP.json OUT_DIR {dark,light} [--size 256]

MAP.json maps an icon name to a Lucide glyph name, e.g. {"system-file-manager": "folder-open"}.
Writes OUT_DIR/<name>.svg (and .png with --png) for each entry."""
import argparse, json, pathlib, re, subprocess, sys

TILE = {  # top, bottom, rim highlight, glyph top, glyph bottom, glyph shadow opacity
    'dark': ('#232327', '#0E0E11', 0.16, '#D2D2D7', '#8E8E94', 0.55),
    'light': ('#A3A3A8', '#6F6F74', 0.30, '#FFFFFF', '#DCDCE1', 0.35),
}

def glyph_body(svg_text: str) -> str:
    """The drawing elements inside a Lucide <svg>."""
    inner = re.search(r'<svg[^>]*>(.*)</svg>', svg_text, re.S)
    if not inner:
        raise ValueError('not an svg')
    return re.sub(r'<!--.*?-->', '', inner.group(1), flags=re.S).strip()

def icon_svg(body: str, mode: str, glyph_px: float = 124.0) -> str:
    top, bottom, rim, gtop, gbottom, shadow = TILE[mode]
    scale = glyph_px / 24.0
    offset = 128 - glyph_px / 2
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <!-- Mineral Glass icon. Glyph from Lucide (ISC License, https://lucide.dev). -->
  <defs>
    <linearGradient id="tile" x1="0" y1="16" x2="0" y2="240" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>
    <linearGradient id="rim" x1="0" y1="16" x2="0" y2="128" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="{rim}"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
    <linearGradient id="ink" x1="0" y1="{offset}" x2="0" y2="{offset + glyph_px}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{gtop}"/><stop offset="1" stop-color="{gbottom}"/></linearGradient>
    <filter id="drop" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur in="SourceAlpha" stdDeviation="4"/><feOffset dy="4" result="b"/>
      <feComponentTransfer><feFuncA type="linear" slope="{shadow}"/></feComponentTransfer>
      <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  </defs>
  <rect x="16" y="16" width="224" height="224" rx="50" fill="url(#tile)"/>
  <rect x="17" y="17" width="222" height="222" rx="49" fill="none" stroke="url(#rim)" stroke-width="2"/>
  <g filter="url(#drop)">
    <g transform="translate({offset} {offset}) scale({scale})" fill="none" stroke="url(#ink)" stroke-width="2.2"
       stroke-linecap="round" stroke-linejoin="round">{body}</g>
  </g>
</svg>
'''

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('lucide'); ap.add_argument('map'); ap.add_argument('out'); ap.add_argument('mode', choices=TILE)
    ap.add_argument('--png', action='store_true', help='also render 256 px PNGs with rsvg-convert')
    a = ap.parse_args()
    mapping = json.loads(pathlib.Path(a.map).read_text())
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for name, glyph in sorted(mapping.items()):
        if not re.fullmatch(r'[A-Za-z0-9._+-]+', name) or not re.fullmatch(r'[a-z0-9-]+', glyph):
            raise SystemExit(f'bad entry {name}: {glyph}')
        body = glyph_body((pathlib.Path(a.lucide) / f'{glyph}.svg').read_text())
        svg = out / f'{name}.svg'
        svg.write_text(icon_svg(body, a.mode))
        if a.png:
            subprocess.run(['rsvg-convert', '-w', '256', '-h', '256', '-o', str(out / f'{name}.png'), str(svg)], check=True)
    print(len(mapping), 'icons', a.mode)
    return 0

if __name__ == '__main__':
    sys.exit(main())
