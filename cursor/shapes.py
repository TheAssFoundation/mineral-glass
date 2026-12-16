# SPDX-License-Identifier: GPL-3.0-or-later
"""Mineral Kite's companion cuts. Design space is 32 units, Y down, Z toward the eye."""
from dataclasses import dataclass, field
from math import cos, hypot, pi, sin, tau


SIZES = (24, 32, 40, 48, 64, 72, 96, 128)
CENTRE = (16, 16)
HEADING = .605


def polar(centre, radius, angle):
    return centre[0] + radius * cos(angle), centre[1] + radius * sin(angle)


def rotate(p, angle):
    x, y = p[0] - 16, p[1] - 16
    return 16 + x*cos(angle) - y*sin(angle), 16 + x*sin(angle) + y*cos(angle)


@dataclass
class Frame:
    hot: tuple = CENTRE
    # Optional original Kite: tip, length, heading and roll. A zero length
    # requests the original size-specific projection about the click point.
    kite: tuple | None = None
    delay: int = 0
    triangles: list = field(default_factory=list)
    rock: bool = False

    def turn(self, angle):
        self.hot = rotate(self.hot, angle)
        self.triangles = [(tuple((*rotate(v, angle), v[2]) for v in tri), grade)
                          for tri, grade in self.triangles]
        return self

    def gem(self, outline, height=1.6, z=0, grade=1, table=.56):
        """Cut a convex girdle, a raised table, a crown and a pointed pavilion."""
        count = len(outline)
        cx, cy = (sum(axis) / count for axis in zip(*outline))
        rim = [(x, y, z) for x, y in outline]
        top = [(cx+(x-cx)*table, cy+(y-cy)*table, z+height) for x, y in outline]
        base = (cx, cy, z-height*1.5)
        # A clockwise screen contour becomes clockwise viewed from +Z.
        reverse = sum(x*v-y*u for (x, y), (u, v) in zip(outline, outline[1:]+outline[:1])) > 0

        def face(a, b, c):
            self.triangles.append(((a, c, b) if reverse else (a, b, c), grade))

        for i in range(count):
            face(rim[i-1], rim[i], top[i])
            face(top[i], top[i-1], rim[i-1])
            face(rim[i], rim[i-1], base)
        for i in range(2, count):
            face(top[0], top[i-1], top[i])

    def jewel(self, centre, radius, sides=8, phase=0, **cut):
        self.gem([polar(centre, radius, phase + i*tau/sides) for i in range(sides)], **cut)

    def bar(self, a, b, width, **cut):
        """Elongated emerald cut with clipped ends, e.g. a finger or a stem."""
        length = hypot(b[0]-a[0], b[1]-a[1])
        x, y = (b[0]-a[0])/length, (b[1]-a[1])/length
        r = width/2
        c = min(r*.56, length*.26)
        points = [(0, c-r), (c, -r), (length-c, -r), (length, c-r),
                  (length, r-c), (length-c, r), (c, r), (0, r-c)]
        cut.setdefault('height', r*.58)
        self.gem([(a[0]+u*x-v*y, a[1]+u*y+v*x) for u, v in points], **cut)

    def ring(self, centre, outer, inner, z=0, grade=1, sides=12):
        # Join baguettes along radial edges; the aperture stays transparent.
        for i in range(sides):
            a, b = tau*i/sides, tau*(i+1)/sides
            self.gem([polar(centre, outer, a), polar(centre, outer, b),
                      polar(centre, inner, b), polar(centre, inner, a)],
                     height=(outer-inner)*.31, z=z, grade=grade, table=.62)

    def head(self, tip, angle, length, half_width, **cut):
        base = polar(tip, -length, angle)
        self.gem([tip, polar(base, half_width, angle+pi/2),
                  polar(base, half_width, angle-pi/2)], **cut)


def hand(pose):
    f = Frame()
    # The long index is the hotspot on links. A splayed palm and a tucked
    # thumb distinguish drag-ready from dragging at the smallest size.
    if pose == 'pointer':
        f.hot = (12, 2)
        fingers = [((12, 19), (12, 2)), ((17, 19), (17, 10)),
                   ((22, 19), (22, 12)), ((26.5, 20), (26.5, 15))]
        f.bar((13, 24), (3, 14), 5.4, z=1)
    elif pose == 'openhand':
        fingers = [((10, 19), (7, 5)), ((15, 18), (14, 2)),
                   ((20, 18), (21.5, 3.5)), ((24.5, 20), (29, 9))]
        f.bar((12, 24), (2.5, 14), 5.1)
    else:
        fingers = [((8, 17), (8, 8)), ((14, 16), (14, 5.5)),
                   ((20, 16), (20, 7)), ((25.5, 17), (25.5, 10))]
    f.gem([(7, 16), (24, 15), (28, 19), (24, 28), (12, 28), (6, 21)],
          height=3, table=.58)
    f.bar((12, 28), (24, 28), 3.6, z=2, grade=1.32)
    for i, (a, b) in enumerate(fingers):
        f.bar(a, b, 5.65 if pose == 'dnd-move' else 4.7, z=2.2+i*.08)
    if pose == 'dnd-move':
        f.bar((5, 17), (19, 21), 6, z=5, grade=1.15)
    return f


def spinner(step, small=False):
    f = Frame(delay=70)
    centre, radius = CENTRE, 10.5
    if small:
        f.hot, f.kite = (2, 2), (2, 2, 22, .605, .04)
        centre, radius = (23, 23), 5.6
        f.jewel(centre, 8, sides=12, z=8, grade=0)
    for i in range(12):
        angle = i*tau/12 - pi/2
        lag = (step-i) % 12
        scale = (.73 + .27*(1-lag/11)) if lag else 1.18
        c = polar(centre, radius, angle)
        f.gem([polar(c, radius*scale*r, angle+k*pi/2)
               for k, r in enumerate([.36, .245, .36, .245])],
              height=radius*.13, z=11, grade=(1.92 if not lag else 1.28-.076*lag))
    return f


def stop(f, centre, size, z=0):
    x, y = centre
    d = size*.59
    f.ring(centre, size, .63*size, z, grade=1.15)
    f.bar((x-d, y-d), (x+d, y+d), size*.34, z=z+2, grade=1.4)


def badge(name):
    f = hand('dnd-move') if name == 'dnd-no-drop' else Frame((2, 2), (2, 2, 22, .605, .04))
    f.jewel((22, 22), 9, sides=8, z=9, grade=0)
    if name in ('no-drop', 'dnd-no-drop'):
        stop(f, (22, 22), 7.8, 12)
    elif name == 'copy':
        f.bar((15, 22), (29, 22), 4, z=12, grade=1.5)
        f.bar((22, 15), (22, 29), 4, z=13, grade=1.5)
    elif name == 'alias':
        f.bar((17, 27), (17, 20), 3.8, z=12, grade=1.5)
        f.bar((17, 20), (24, 20), 3.8, z=13, grade=1.5)
        f.head((29.5, 20), 0, 7, 5.6, z=14, grade=1.5)
    elif name == 'help':
        for a, b in [((17, 20), (19, 17)), ((19, 17), (25, 17)),
                     ((25, 17), (26, 20)), ((26, 20), (21, 24))]:
            f.bar(a, b, 3.5, z=12, grade=1.65)
        f.jewel((21, 27.5), 2.2, sides=4, z=12, grade=1.65)
    elif name == 'context-menu':
        for y in (17.5, 22, 26.5):
            f.bar((16, y), (28, y), 2.75, z=12, grade=1.5)
    return f


def instrument(name):
    f = Frame((2, 30))
    if name == 'pencil':
        f.gem([(2, 30), (5, 20), (12, 27)], grade=1.45)
        f.bar((8, 24), (24, 8), 9, table=.68)
        f.bar((21, 4), (28, 11), 3, z=3, grade=1.45)
        f.bar((25, 7), (28, 4), 7.4, z=1)
    elif name == 'draft':
        f.gem([(2, 30), (6, 14), (16, 8), (24, 16), (18, 26)], height=3)
        f.bar((14, 7), (25, 18), 4.5, z=4, grade=1.32)
        f.bar((22, 10), (28, 4), 9, z=1)
        f.bar((3, 29), (13, 19), 1.6, z=5, grade=0)
        f.jewel((13, 19), 2.6, z=5, grade=0)
    else:
        f.bar((2, 30), (19, 13), 3.4, grade=1.42)
        f.bar((7, 25), (20, 12), 7.4, z=1)
        f.bar((18, 14), (27, 5), 10, z=2, table=.49)
        f.bar((12, 8), (24, 20), 3.8, z=5, grade=1.42)
    return f


def shapes():
    """Yield canonical Xcursor names and their frames, in playback order."""
    for tilt in range(-6, 7):
        name = 'left_ptr' if not tilt else f'kite-{tilt+6}'
        roll = .04 + tilt*.05
        # The original plugin has no button reset. Keep its tip on the
        # hotspot, with less room to turn towards the left edge of the tile.
        lean = tilt * (.011 if tilt < 0 else .026)
        yield name, [Frame(kite=(0, 0, 0, HEADING+lean, roll))]
        if tilt:
            # The button-aware plugin can let the tip trail the moving base.
            yield f'rock-{tilt+6}', [Frame(kite=(0, 0, 0, HEADING+tilt*pi/120, roll), rock=True)]
    yield 'right_ptr', [Frame((30, 2), (30, 2, 30, -.605, -.04))]
    yield 'center_ptr', [Frame((16, 2), (16, 2, 28, 0, .04))]
    for name in ('pointer', 'openhand', 'dnd-move'):
        yield name, [hand(name)]
    for name in ('alias', 'copy', 'help', 'context-menu', 'no-drop', 'dnd-no-drop'):
        yield name, [badge(name)]
    for name in ('color-picker', 'draft', 'pencil'):
        yield name, [instrument(name)]
    yield 'wait', [spinner(i) for i in range(12)]
    yield 'progress', [spinner(i, True) for i in range(12)]
    f = Frame()
    stop(f, CENTRE, 13)
    yield 'not-allowed', [f]

    for name, angle in [('text', 0), ('vertical-text', pi/2)]:
        f = Frame()
        f.bar((16, 3), (16, 29), 2.8)
        for y, s in [(3.3, 1), (28.7, -1)]:
            for x in (8, 24):
                f.bar((16, y+s*1.8), (x, y), 3.1, z=2, grade=1.2)
        yield name, [f.turn(angle)]
    for name in ('crosshair', 'cell', 'all-scroll', 'fleur'):
        f = Frame()
        for i in range(4):
            a = i*pi/2
            arrow = name in ('all-scroll', 'fleur')
            gap = {'cell': 0, 'crosshair': 3.4, 'all-scroll': 5.5, 'fleur': 0}[name]
            if arrow:
                f.head(polar(CENTRE, 14.7, a), a, 7.5, 5, z=2)
            f.bar(polar(CENTRE, gap, a), polar(CENTRE, 9 if arrow else 13, a),
                  2.35 if name == 'crosshair' else 4)
        if name != 'crosshair':
            f.jewel(CENTRE, 4.4, sides=4, z=2, grade=1.24)
        yield name, [f]

    for name, a in [('size_hor', 0), ('size_ver', pi/2), ('size_fdiag', pi/4),
                    ('size_bdiag', -pi/4), ('col-resize', 0), ('row-resize', pi/2)]:
        f = Frame()
        split = name in ('col-resize', 'row-resize')
        f.bar((6, 16), (26, 16), 3.8)
        for x, direction in [(1.5, pi), (30.5, 0)]:
            f.head((x, 16), direction, 8.6, 6.5, z=2)
        if split:
            for x in (13.5, 18.5):
                f.bar((x, 5), (x, 27), 2.6, z=4, grade=1.35)
        yield name, [f.turn(a)]
    for i, (side, corner) in enumerate(zip(('top', 'right', 'bottom', 'left'),
                                           ('top_left', 'top_right', 'bottom_right', 'bottom_left'))):
        a = i*pi/2
        f = Frame((16, 3))
        f.bar((4, 3), (28, 3), 2.8, grade=1.35)
        f.head((16, 6), -pi/2, 10, 7.5)
        f.bar((16, 15), (16, 25), 4.1)
        yield side+'_side', [f.turn(a)]
        f = Frame((3, 3))
        f.bar((2, 3), (20, 3), 2.8, grade=1.35)
        f.bar((3, 2), (3, 20), 2.8, grade=1.35)
        f.head((7, 7), -3*pi/4, 10.5, 7.5)
        f.bar((14, 14), (24, 24), 4.5)
        yield corner+'_corner', [f.turn(a)]
        f = Frame((16, 2))
        f.head((16, 2), -pi/2, 14, 10, z=2)
        f.bar((16, 14), (16, 29), 6.2)
        yield ('up', 'right', 'down', 'left')[i]+'-arrow', [f.turn(a)]
    for name in ('zoom-in', 'zoom-out'):
        f = Frame((12.5, 12.5))
        f.bar((19, 19), (29, 29), 5.3)
        f.ring(f.hot, 11, 7.5, z=3)
        f.bar((7, 12.5), (18, 12.5), 2.7, grade=1.37)
        if name == 'zoom-in':
            f.bar((12.5, 7), (12.5, 18), 2.7, z=1, grade=1.37)
        yield name, [f]

    f = Frame()
    f.bar((5, 5), (27, 27), 7)
    f.bar((5, 27), (27, 5), 7, z=1)
    f.jewel(CENTRE, 6, sides=4, z=4)
    yield 'x-cursor', [f]
    f = Frame()
    f.jewel(CENTRE, 14, sides=10, height=3)
    for a, b in zip([(7, 10), (12, 22), (16, 14), (20, 22)],
                    [(12, 22), (16, 14), (20, 22), (25, 10)]):
        f.bar(a, b, 3.4, z=4, grade=1.7)
    yield 'wayland-cursor', [f]
    f = Frame()
    for x in (5, 27):
        f.bar((x, 19), (32-x, 28), 3.2)
    f.gem([(6, 9), (11, 3), (21, 3), (26, 9), (25, 16), (20, 20),
           (12, 20), (7, 16)], height=3, z=3)
    for x in (11.5, 20.5):
        f.jewel((x, 12), 3.8, sides=6, z=7, grade=0)
    for x in (12, 16, 20):
        f.bar((x, 17), (x, 22), 3, z=6, grade=1.4)
    yield 'pirate', [f]


# X11 cursor-font, Qt, GTK, CSS and Wayland cursor-shape protocol spellings.
# Resolve every alias directly, including legacy Xcursor image hashes.
ALIASES = {
    'left_ptr': 'default arrow top_left_arrow op_left_arrow',
    'center_ptr': 'centre_ptr',
    'pointer': 'hand hand1 hand2 pointing_hand e29285e634086352946a0e7090d73106 9d800788f1b08800ae810202380a0822',
    'openhand': 'grab open_hand 9141b49c8149039304290b508d208c40',
    'dnd-move': 'grabbing closedhand closed_hand dnd-none 05e88622050804100c20044008402080 '
                '4498f0e0c1937ffe01fd06f973665830 9081237383d90e509aa00f00170e968f fcf21c00b30f7e3f83fe0dfd12e71cff',
    'fleur': 'move size_all size-all all-resize',
    'all-scroll': 'all_scroll',
    'crosshair': 'cross tcross diamond_cross diamond-cross cross_reverse cross-reverse',
    'cell': 'plus',
    'text': 'xterm ibeam i-beam',
    'vertical-text': 'vertical_text',
    'progress': 'left_ptr_watch half-busy 00000000000000020006000e7e9ffc3f '
                '08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599',
    'wait': 'watch clock busy',
    'size_hor': 'size-hor ew-resize e-resize w-resize h_double_arrow sb_h_double_arrow 028006030e0e7ebffc7f7070c0600140',
    'size_ver': 'size-ver ns-resize n-resize s-resize v_double_arrow sb_v_double_arrow 00008160000006810000408080010102',
    'size_bdiag': 'size-bdiag nesw-resize ne-resize sw-resize fd_double_arrow fcf1c3c7cd4491d801f1e1c78f100000',
    'size_fdiag': 'size-fdiag nwse-resize nw-resize se-resize bd_double_arrow c7088f0f3e6c8088236ef8e1e3e70000',
    'col-resize': 'split_h 14fef782d02440884392942c11205230',
    'row-resize': 'split_v 2870a09082c103050810ffdffffe0204',
    'copy': 'dnd-copy 1081e37283d90000800003c07f3ef6bf 6407b0e94181790501fd1e167b474872 b66166c04f8c3109214a4fbd64a50fc8',
    'alias': 'link dnd-link 3085a0e285430894940527032f8b26df 640fb0e74195791501fd1ed57b41487f a2a266d0498c3104214a47bd64ab0fc8',
    'help': 'whats_this left_ptr_help question_arrow dnd-ask 5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b',
    'not-allowed': 'circle crossed_circle forbidden 03b6e0fcb3499374a867c041f52298f0',
    'no-drop': 'no_drop',
    'color-picker': 'color_picker eyedropper',
    'x-cursor': 'X_cursor x_cursor',
    'up-arrow': 'up_arrow sb_up_arrow based_arrow_up base_arrow_up',
    'down-arrow': 'down_arrow sb_down_arrow based_arrow_down base_arrow_down',
    'right-arrow': 'right_arrow sb_right_arrow',
    'left-arrow': 'left_arrow sb_left_arrow',
}


if __name__ == '__main__':
    print(';'.join([name for name, _ in shapes()] +
                   [alias for group in ALIASES.values() for alias in group.split()]))
