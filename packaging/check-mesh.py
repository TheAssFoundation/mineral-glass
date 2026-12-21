# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the packaged widget settings and the actual generated Xcursor chunks."""
import json
from pathlib import Path
import struct
import sys
import xml.etree.ElementTree as ET


def check_widgets(root):
    widgets = root / 'widgets'
    applets = sorted((widgets / 'applets').glob('*/metadata.json'))
    applets.append(widgets / 'local.liquidsystemload/metadata.json')
    clock = 'com.jaxparrow07.macoswidgets.clock-glass-text'
    ids = set()
    for meta in applets:
        info = json.loads(meta.read_text())['KPlugin']
        plugin = info['Id']
        assert plugin == meta.parent.name and plugin not in ids, plugin
        contents = meta.parent / 'contents'
        config = ET.parse(contents / 'config/main.xml')
        main = (contents / 'ui/main.qml').read_text()
        if plugin == 'TahoeLauncher':
            assert info['Icon'] == config.findtext('.//{*}entry[@name="icon"]/{*}default') == 'assle'
            assert (contents / 'ui/icons/assle.png').is_file()
            print('Tahoe Launcher and Assle default icon checked')
            continue  # Upstream launcher, not a glass surface.
        ids.add(plugin)
        for name, limits in [('meshDepth', (0, 0, 100)), ('meshTessellation', (4, 1, 8))]:
            entries = config.findall(f'.//{{*}}entry[@name="{name}"]')
            assert len(entries) == 1 and entries[0].get('type') == 'Int', (plugin, name)
            assert tuple(int(entries[0].findtext('{*}' + tag))
                         for tag in ('default', 'min', 'max')) == limits, (plugin, name)
            assert f'{name}:' in main and f'.{name}' in main, (plugin, name)
        if plugin == clock:
            assert 'TextGlass {' in main and 'maskSource: glyphMask' in main
    assert (widgets / 'applets/TahoeLauncher/metadata.json') in applets
    assert clock in ids and len(ids) >= 15
    print(f'{len(ids)} glass widgets checked, including Glass Text Clock')


def check_cursors(root):
    cursors = root / 'MineralKiteMesh/cursors'
    assert 'Name=MineralCursorGL' in (cursors.parent/'index.theme').read_text().splitlines()
    standard = set('''default context-menu help pointer progress wait cell crosshair text
        vertical-text alias copy move no-drop not-allowed grab grabbing e-resize n-resize
        ne-resize nw-resize s-resize se-resize sw-resize w-resize ew-resize ns-resize
        nesw-resize nwse-resize col-resize row-resize all-scroll zoom-in zoom-out
        dnd-ask dnd-move dnd-copy dnd-no-drop color-picker pencil draft pirate'''.split())
    for name in standard:
        assert (cursors/name).is_file(), name
    for alias in ('default', 'arrow', 'top_left_arrow'):
        assert (cursors / alias).samefile(cursors / 'left_ptr'), alias
    sizes = [24, 32, 40, 48, 64, 72, 96, 128]
    poses = {n: set() for n in sizes}
    image_type = 0xfffd0002
    for angle in range(13):
        file = cursors / ('left_ptr' if angle == 6 else f'kite-{angle}')
        data = file.read_bytes()
        assert struct.unpack_from('<4I', data) == (0x72756358, 16, 0x10000, len(sizes)), file
        for i, n in enumerate(sizes):
            kind, size, start = struct.unpack_from('<3I', data, 16 + 12*i)
            assert kind == image_type and size == n
            hot = max(1, round(n * .026)) + 1  # one pixel past the tip for the keyline (bake.py sprite)
            m = n + 1  # the neutral arrow's canvas has one spare row and column for its keyline
            assert struct.unpack_from('<9I', data, start) == (36, kind, n, 1, m, m, hot, hot, 0), (file, n)
            pixels = data[start+36:start+36+4*m*m]
            assert len(pixels) == 4*m*m and pixels[4*hot*(m+1)+3], (file, n)
            assert not any(pixels[4*m*(m-1)+3::4]) and not any(pixels[4*m-1::4*m]), (file, n)
            poses[n].add(pixels)
    assert all(len(angles) == 13 for angles in poses.values())
    print('13 different tilt poses at each of 8 sizes, consistent hotspots')
    # Measure visible pixels relative to the live hotspot. The bottom vertex
    # must stay put while the tip travels to both sides of the neutral arrow.
    for i, n in enumerate(sizes):
        tips, footprints = [], []
        for angle in range(13):
            file = cursors / ('left_ptr' if angle == 6 else f'rock-{angle}')
            data = file.read_bytes()
            kind, size, start = struct.unpack_from('<3I', data, 16 + 12*i)
            assert (kind, size) == (image_type, n)
            width, height, x, y = struct.unpack_from('<4I', data, start+16)
            alpha = data[start+39:start+36+4*width*height:4]
            if angle != 6:
                assert not any(alpha[:width]+alpha[-width:]+alpha[::width]+alpha[width-1::width]), file
            points = {(j % width-x, j // width-y) for j, a in enumerate(alpha) if a > 96}
            footprints.append(points)
            tips.append(min(points, key=lambda p: .57*p[0]+.82*p[1])[0])
        # Include the keyline consistently: it extends beyond the click
        # point by up to two pixels on the largest neutral images.
        assert min(tips[0]-tips[6], tips[6]-tips[-1]) > n*.10, (n, tips)
        assert all(a >= b for a, b in zip(tips, tips[1:])), (n, tips)
        def extent(points):
            return max(.57*u+.82*v for u, v in points)
        assert max(map(extent, footprints)) - extent(set.intersection(*footprints)) < 1, n
    print('Rock: clear margins, moving tip and fixed base within one pixel at all sizes')
    count = 0
    for file in cursors.iterdir():
        if file.is_symlink():
            assert file.resolve().parent == cursors.resolve() and file.is_file(), file
            continue
        count += 1
        data = file.read_bytes()
        frames = 12 if file.name in ('progress', 'wait') else 1
        assert struct.unpack_from('<4I', data) == (0x72756358, 16, 0x10000, len(sizes)*frames), file
        for i, n in enumerate(sizes):
            seen, hot = set(), set()
            for frame in range(frames):
                kind, size, start = struct.unpack_from('<3I', data, 16+12*(frames*i+frame))
                assert (kind, size) == (image_type, n)
                header = struct.unpack_from('<9I', data, start)
                assert header[:4] == (36, kind, n, 1), file
                width, height = header[4:6]
                moving = file.name.startswith('rock-')
                kite = file.name == 'left_ptr' or file.name.startswith('kite-')
                assert width == height and (n < width <= n*1.25 if moving else width == n + kite), file
                x, y, delay = header[6:]
                assert x < width and y < height and delay == (70 if frames > 1 else 0), file
                pixels = data[start+36:start+36+4*width*height]
                alpha = pixels[3::4]
                assert len(alpha) == width*height and min(alpha) == 0 and max(alpha) == 255, (file, n)
                if file.name in ('crosshair', 'wait'):
                    assert (x, y) == (n//2, n//2) and not alpha[n*y+x], file
                elif not moving:
                    assert alpha[width*y+x], (file, n, x, y)
                seen.add(pixels)
                hot.add((x, y))
            assert len(hot) == 1 and len(seen) == frames, (file, n)
    print(f'{count} cursor files; standard roles, aliases, hotspots and both animated loops checked')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Python assertions are required for these checks')
    check_widgets(Path(sys.argv[1]))
    check_cursors(Path(sys.argv[2]))
