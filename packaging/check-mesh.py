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
        plugin = json.loads(meta.read_text())['KPlugin']['Id']
        assert plugin == meta.parent.name and plugin not in ids, plugin
        ids.add(plugin)
        contents = meta.parent / 'contents'
        config = ET.parse(contents / 'config/main.xml')
        main = (contents / 'ui/main.qml').read_text()
        for name, limits in [('meshDepth', (0, 0, 100)), ('meshTessellation', (4, 1, 8))]:
            entries = config.findall(f'.//{{*}}entry[@name="{name}"]')
            assert len(entries) == 1 and entries[0].get('type') == 'Int', (plugin, name)
            assert tuple(int(entries[0].findtext('{*}' + tag))
                         for tag in ('default', 'min', 'max')) == limits, (plugin, name)
            assert f'{name}:' in main and f'.{name}' in main, (plugin, name)
        if plugin == clock:
            assert 'TextGlass {' in main and 'maskSource: glyphMask' in main
    assert clock in ids and len(ids) >= 15
    print(f'{len(ids)} glass widgets checked, including Glass Text Clock')


def check_cursors(root):
    cursors = root / 'MineralKiteMesh/cursors'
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
            hot = max(1, round(n * .026))
            assert struct.unpack_from('<9I', data, start) == (36, kind, n, 1, n, n, hot, hot, 0), (file, n)
            pixels = data[start+36:start+36+4*n*n]
            assert len(pixels) == 4*n*n and pixels[4*hot*(n+1)+3], (file, n)
            assert not any(pixels[4*n*(n-1)+3::4]) and not any(pixels[4*n-1::4*n]), (file, n)
            poses[n].add(pixels)
    assert all(len(angles) == 13 for angles in poses.values())
    print('13 different tilt poses at each of 8 sizes, consistent hotspots')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Python assertions are required for these checks')
    check_widgets(Path(sys.argv[1]))
    check_cursors(Path(sys.argv[2]))
