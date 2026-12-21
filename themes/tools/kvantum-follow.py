#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Plasma only: keep Kvantum on the Mineral Glass theme that matches the global theme.

A Plasma global theme cannot choose a Kvantum theme, so picking Mineral Glass Dark/Light (by hand or by Plasma's
automatic light/dark switch) would leave Kvantum on the old one. This waits for ~/.config/kdeglobals to change
(inotify, no polling) and, while the global theme is org.mineralglass.dark or .light, sets
~/.config/Kvantum/kvantum.kvconfig to MineralGlassDark or MineralGlass. Any other global theme is left alone.

    mineral-glass-kvantum-follow [--once]"""
import configparser, ctypes, os, pathlib, struct, sys

CONFIG = pathlib.Path(os.environ.get('XDG_CONFIG_HOME') or pathlib.Path.home() / '.config')
KVANTUM = {'org.mineralglass.dark': 'MineralGlassDark', 'org.mineralglass.light': 'MineralGlass'}

def global_theme() -> str:
    p = configparser.ConfigParser(interpolation=None, strict=False)
    try:
        p.read(CONFIG / 'kdeglobals', encoding='utf-8')
    except (configparser.Error, OSError):
        return ''
    return p.get('KDE', 'LookAndFeelPackage', fallback='')

def set_kvantum(theme: str) -> bool:
    path = CONFIG / 'Kvantum/kvantum.kvconfig'
    lines = path.read_text(encoding='utf-8').splitlines() if path.exists() else []
    out, section, done = [], None, False
    for line in lines:
        s = line.strip()
        if s.startswith('[') and s.endswith(']'):
            if section == 'General' and not done:
                out.append(f'theme={theme}'); done = True
            section = s[1:-1]
        elif section == 'General' and s.split('=', 1)[0].strip() == 'theme':
            if s.split('=', 1)[1].strip() == theme:
                return False
            line, done = f'theme={theme}', True
        out.append(line)
    if not done:
        if section == 'General':
            out.append(f'theme={theme}')
        else:
            out = ['[General]', f'theme={theme}', ''] + out
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.kvconfig.tmp')
    tmp.write_text('\n'.join(out).rstrip('\n') + '\n', encoding='utf-8')
    os.replace(tmp, path)
    return True

def sync() -> None:
    theme = KVANTUM.get(global_theme())
    if theme and set_kvantum(theme):
        print(f'Kvantum theme set to {theme}', flush=True)

def watch() -> None:
    libc = ctypes.CDLL(None, use_errno=True)
    fd = libc.inotify_init1(os.O_CLOEXEC)
    if fd < 0:
        raise OSError(ctypes.get_errno(), 'inotify_init1')
    IN_CLOSE_WRITE, IN_MOVED_TO, IN_CREATE = 0x8, 0x80, 0x100
    if libc.inotify_add_watch(fd, os.fsencode(CONFIG), IN_CLOSE_WRITE | IN_MOVED_TO | IN_CREATE) < 0:
        raise OSError(ctypes.get_errno(), f'inotify_add_watch {CONFIG}')
    while True:
        data = os.read(fd, 65536)
        offset, hit = 0, False
        while offset < len(data):
            _, _, _, length = struct.unpack_from('iIII', data, offset)
            name = data[offset + 16: offset + 16 + length].split(b'\0', 1)[0]
            hit |= name == b'kdeglobals'
            offset += 16 + length
        if hit:
            sync()

def main() -> int:
    sync()
    if '--once' not in sys.argv[1:]:
        watch()
    return 0

if __name__ == '__main__':
    sys.exit(main())
