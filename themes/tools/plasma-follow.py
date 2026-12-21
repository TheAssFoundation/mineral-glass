#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Plasma only: keep Kvantum and GTK on the Mineral Glass theme that matches the global theme.

A Plasma global theme cannot choose a Kvantum theme or a GTK theme, so picking Mineral Glass Dark/Light (by hand
or by Plasma's automatic light/dark switch) would leave both on the old one. This waits for ~/.config/kdeglobals
to change (inotify, no polling) and, while the global theme is org.mineralglass.dark or .light:
  - sets ~/.config/Kvantum/kvantum.kvconfig to MineralGlassDark or MineralGlass;
  - sets the GTK theme to Mineral-Glass-Dark or -Light where Plasma's own GTK settings page writes it
    (gsettings org.gnome.desktop.interface gtk-theme, gtk-3.0 and gtk-4.0 settings.ini).
The GTK theme it set is remembered ($XDG_STATE_HOME/mineral-glass/gtk-followed): after switching to another
global theme, a GTK theme it set goes back to Breeze (when installed). Other global themes and GTK themes the
user chose are left alone. On COSMIC the settings daemon does the same for GTK.

    mineral-glass-plasma-follow [--once]"""
import configparser, ctypes, os, pathlib, shutil, struct, subprocess, sys

CONFIG = pathlib.Path(os.environ.get('XDG_CONFIG_HOME') or pathlib.Path.home() / '.config')
STATE = pathlib.Path(os.environ.get('XDG_STATE_HOME') or pathlib.Path.home() / '.local/state') / 'mineral-glass'
KVANTUM = {'org.mineralglass.dark': 'MineralGlassDark', 'org.mineralglass.light': 'MineralGlass'}
GTK = {'org.mineralglass.dark': 'Mineral-Glass-Dark', 'org.mineralglass.light': 'Mineral-Glass-Light'}
GTK_FALLBACK = 'Breeze'


def global_theme() -> str:
    p = configparser.ConfigParser(interpolation=None, strict=False)
    try:
        p.read(CONFIG / 'kdeglobals', encoding='utf-8')
    except (configparser.Error, OSError):
        return ''
    return p.get('KDE', 'LookAndFeelPackage', fallback='')


def set_key(path: pathlib.Path, group: str, key: str, value: str) -> bool:
    """Set key=value in [group] of an INI-style file, keeping every other line as it is."""
    lines = path.read_text(encoding='utf-8').splitlines() if path.exists() else []
    out, section, done = [], None, False
    for line in lines:
        s = line.strip()
        if s.startswith('[') and s.endswith(']'):
            if section == group and not done:
                out.append(f'{key}={value}'); done = True
            section = s[1:-1]
        elif section == group and s.split('=', 1)[0].strip() == key:
            if s.split('=', 1)[1].strip() == value:
                return False
            line, done = f'{key}={value}', True
        out.append(line)
    if not done:
        if section == group:
            out.append(f'{key}={value}')
        else:
            out = [f'[{group}]', f'{key}={value}', ''] + out
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.mineral-glass.tmp')
    tmp.write_text('\n'.join(out).rstrip('\n') + '\n', encoding='utf-8')
    os.replace(tmp, path)
    return True


def get_key(path: pathlib.Path, group: str, key: str) -> str:
    p = configparser.ConfigParser(interpolation=None, strict=False)
    try:
        p.read(path, encoding='utf-8')
    except (configparser.Error, OSError):
        return ''
    return p.get(group, key, fallback='')


def gtk_installed(name: str) -> bool:
    dirs = [pathlib.Path.home() / '.themes',
            pathlib.Path(os.environ.get('XDG_DATA_HOME') or pathlib.Path.home() / '.local/share') / 'themes']
    dirs += [pathlib.Path(d) / 'themes' for d in os.environ.get('XDG_DATA_DIRS', '/usr/local/share:/usr/share').split(':') if d]
    return '/' not in name and any((d / name).is_dir() for d in dirs)


def gtk_current() -> str:
    return get_key(CONFIG / 'gtk-3.0/settings.ini', 'Settings', 'gtk-theme-name')


def set_gtk(name: str) -> bool:
    changed = False
    for version in ('gtk-3.0', 'gtk-4.0'):
        changed |= set_key(CONFIG / version / 'settings.ini', 'Settings', 'gtk-theme-name', name)
    if shutil.which('gsettings'):
        subprocess.run(['gsettings', 'set', 'org.gnome.desktop.interface', 'gtk-theme', name],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    return changed


def sync() -> None:
    lnf = global_theme()
    theme = KVANTUM.get(lnf)
    if theme and set_key(CONFIG / 'Kvantum/kvantum.kvconfig', 'General', 'theme', theme):
        print(f'Kvantum theme set to {theme}', flush=True)
    marker = STATE / 'gtk-followed'
    followed = marker.read_text().strip() if marker.exists() else ''
    want = GTK.get(lnf)
    if want and gtk_installed(want):
        if set_gtk(want):
            print(f'GTK theme set to {want}', flush=True)
        STATE.mkdir(parents=True, exist_ok=True)
        marker.write_text(want)
    elif followed and followed == gtk_current():
        if gtk_installed(GTK_FALLBACK) and set_gtk(GTK_FALLBACK):
            print(f'GTK theme set back to {GTK_FALLBACK}', flush=True)
        marker.unlink(missing_ok=True)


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
