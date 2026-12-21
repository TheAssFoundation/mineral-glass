#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace the bright, opaque part of a PNG into a filled SVG path (outer contours only, small specks dropped).
Used to make the symbolic Assle mark from the launcher artwork.

    trace_mask.py IN.png OUT.svg --crop L,T,R,B [--scale 4] [--lum 200] [--size 16]"""
import argparse
from PIL import Image

def contours(mask, w, h):
    """Moore-neighbour boundary tracing of every 8-connected component's outer edge."""
    seen = set(); out = []
    inside = lambda x, y: 0 <= x < w and 0 <= y < h and mask[y * w + x]
    dirs = [(-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1)]
    for y in range(h):
        for x in range(w):
            if not inside(x, y) or inside(x - 1, y) or (x, y) in seen:
                continue
            # only start on components not traced yet: flood-mark the component
            stack = [(x, y)]; comp = 0
            if (x, y) in seen:
                continue
            seen.add((x, y))
            while stack:
                cx, cy = stack.pop(); comp += 1
                for dx, dy in dirs:
                    n = (cx + dx, cy + dy)
                    if inside(*n) and n not in seen:
                        seen.add(n); stack.append(n)
            pts = [(x, y)]; cur = (x, y); back = 0
            for _ in range(w * h * 2):
                for i in range(8):
                    d = (back + 1 + i) % 8
                    n = (cur[0] + dirs[d][0], cur[1] + dirs[d][1])
                    if inside(*n):
                        back = (d + 4) % 8; cur = n; break
                else:
                    break
                if cur == (x, y):
                    break
                pts.append(cur)
            out.append((comp, pts))
    return out

def rdp(pts, eps):
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    dx, dy = x2 - x1, y2 - y1; norm = (dx * dx + dy * dy) ** 0.5 or 1.0
    far, idx = 0.0, 0
    for i, (x, y) in enumerate(pts[1:-1], 1):
        d = abs(dy * x - dx * y + x2 * y1 - y2 * x1) / norm
        if d > far:
            far, idx = d, i
    if far <= eps:
        return [pts[0], pts[-1]]
    return rdp(pts[:idx + 1], eps)[:-1] + rdp(pts[idx:], eps)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--crop', required=True); ap.add_argument('--scale', type=int, default=4)
    ap.add_argument('--lum', type=int, default=200); ap.add_argument('--size', type=float, default=16)
    a = ap.parse_args()
    box = tuple(int(v) for v in a.crop.split(','))
    im = Image.open(a.src).convert('RGBA').crop(box)
    im = im.resize((im.width * a.scale, im.height * a.scale), Image.LANCZOS)
    w, h = im.size
    mask = [1 if p[3] > 160 and (p[0] + p[1] + p[2]) / 3 > a.lum else 0 for p in im.get_flattened_data()]
    side = max(w, h); k = a.size / side; ox, oy = (side - w) / 2, (side - h) / 2
    paths = []
    for comp, pts in contours(mask, w, h):
        if comp < w * h * 0.002:
            continue
        # Split the closed ring at the point farthest from its start, simplify both halves.
        far = max(range(len(pts)), key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)
        eps = 0.35 * a.scale
        ring = rdp(pts[:far + 1], eps)[:-1] + rdp(pts[far:] + [pts[0]], eps)[:-1]
        paths.append('M' + ' L'.join(f'{(x + ox) * k:.3f},{(y + oy) * k:.3f}' for x, y in ring) + ' Z')
    with open(a.out, 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{a.size:g}" height="{a.size:g}" viewBox="0 0 {a.size:g} {a.size:g}">\n'
                f'  <!-- Assle mark (The Ass Foundation), traced from the launcher artwork. -->\n'
                f'  <path fill="#bebebe" d="{" ".join(paths)}"/>\n</svg>\n')
    print(len(paths), 'contours')

if __name__ == '__main__':
    main()
