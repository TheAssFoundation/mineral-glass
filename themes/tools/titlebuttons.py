#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""GTK title bar buttons in the style of the Mineral Glass Centered window decoration: plain glyphs
(minimise -, maximise square, restore two squares, close x) in the text colour, a soft glass disc on hover and
press, and red (#e44254) behind close on hover. Original drawings, replacing the theme's coloured
"traffic light" dots.

    titlebuttons.py OUT_DIR        writes mineral-glass-{close,maximize,minimize,restore}[-STATE]-{dark,light}.svg
STATE: (none), hover, active, backdrop, backdrop-hover. "-dark" files are for dark title bars (light ink)."""
import pathlib, sys

INK = {'dark': '#dedede', 'light': '#363636'}
CLOSE, CLOSE_ACTIVE = '#e44254', '#c8364a'
GLYPH = {
    'minimize': '<path d="M4.6 8.5h6.8"/>',
    'maximize': '<rect x="4.6" y="4.6" width="6.8" height="6.8" rx="1"/>',
    'restore': '<rect x="4.2" y="6.2" width="5.6" height="5.6" rx=".9"/><path d="M6.4 6.2V5.1a.9.9 0 0 1 .9-.9h3.6a.9.9 0 0 1 .9.9v3.6a.9.9 0 0 1-.9.9H9.8"/>',
    'close': '<path d="M5 5l6 6M11 5l-6 6"/>',
}
STATES = ('', 'hover', 'active', 'backdrop', 'backdrop-hover')


def svg(kind: str, state: str, family: str) -> str:
    ink, disc, opacity = INK[family], '', 1.0
    if state in ('hover', 'active', 'backdrop-hover'):
        if kind == 'close':
            disc = f'<circle cx="8" cy="8" r="7" fill="{CLOSE_ACTIVE if state == "active" else CLOSE}"/>'
            ink = '#ffffff'
        else:
            alpha = .24 if state == 'active' else .14
            disc = f'<circle cx="8" cy="8" r="7" fill="{INK[family]}" fill-opacity="{alpha}"/>'
    elif state == 'backdrop':
        opacity = .45
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 16 16">'
            f'<rect width="16" height="16" fill="none"/>{disc}'
            f'<g fill="none" stroke="{ink}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round" '
            f'opacity="{opacity:g}">{GLYPH[kind]}</g></svg>\n')


def write(out: pathlib.Path) -> list:
    out.mkdir(parents=True, exist_ok=True)
    names = []
    for kind in GLYPH:
        for state in STATES:
            for family in ('dark', 'light'):
                name = f'mineral-glass-{kind}{"-" + state if state else ""}-{family}.svg'
                (out / name).write_text(svg(kind, state, family))
                names.append(name)
    return names


if __name__ == '__main__':
    print(len(write(pathlib.Path(sys.argv[1]))), 'buttons')
