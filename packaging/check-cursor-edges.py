#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Check a baked Xcursor theme: every image of every cursor file at a nominal size above 24 px must keep its ink
(alpha > 0) off the canvas edge, so nothing is clipped. Prints one line per failure; exit 1 if any.

    check-cursor-edges.py THEME_DIR [--min 25]"""
import argparse, pathlib, struct, sys

def images(path: pathlib.Path):
    data = path.read_bytes()
    if data[:4] != b'Xcur':
        raise ValueError('not an Xcursor file')
    header, _, ntoc = struct.unpack_from('<III', data, 4)
    for i in range(ntoc):
        typ, nominal, pos = struct.unpack_from('<III', data, header + i * 12)
        if typ != 0xfffd0002:
            continue
        _, _, _, _, w, h, xhot, yhot, _ = struct.unpack_from('<IIIIIIIII', data, pos)
        pixels = struct.unpack_from(f'<{w * h}I', data, pos + 36)
        yield nominal, w, h, pixels

def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument('theme', type=pathlib.Path); ap.add_argument('--min', type=int, default=25)
    a = ap.parse_args()
    files = [p for p in sorted((a.theme / 'cursors').iterdir()) if p.is_file() and not p.is_symlink()]
    bad = checked = 0; sizes = set()
    for f in files:
        for nominal, w, h, px in images(f):
            sizes.add(nominal)
            if nominal < a.min:
                continue
            checked += 1
            alpha = lambda x, y: px[y * w + x] >> 24
            edge = any(alpha(x, 0) or alpha(x, h - 1) for x in range(w)) or any(alpha(0, y) or alpha(w - 1, y) for y in range(h))
            if edge:
                bad += 1; print(f'{f.name}: {nominal} px image {w}x{h} has ink on the canvas edge')
    print(f'{len(files)} cursor files, sizes {sorted(sizes)}, {checked} images at >= {a.min} px checked, {bad} touch the edge')
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main())
