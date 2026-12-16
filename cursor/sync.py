#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Follow the Mineral Glass KCM's Apply signal. Never bake inside KWin."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from PyQt6.QtCore import QCoreApplication, QObject, QStandardPaths, QTimer, pyqtSlot
from PyQt6.QtDBus import QDBusConnection, QDBusMessage


THEME = 'MineralKiteMesh'
SOURCE = Path(__file__).resolve().parent
DATA = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.GenericDataLocation))
STORE = DATA / 'mineral-glass/kite-themes'
LINK = DATA / 'icons' / THEME
PICKER = Path.home() / '.icons' / THEME
MOUSE = ['--file', 'kcminputrc', '--group', 'Mouse', '--key']
NOTIFY = ('/KGlobalSettings', 'org.kde.KGlobalSettings', 'notifyChange')


def read(*args):
    return subprocess.check_output(['kreadconfig6', *args], text=True, timeout=5).rstrip('\n')


def profile():
    if read(*MOUSE, 'cursorTheme') != THEME:
        return None
    digest = hashlib.sha256()
    for key in ('UnifiedMaterial', 'DynamicTinting', 'MaterialPreset', 'BackingTint'):
        value = read('--file', 'kwinrc', '--group', 'Effect-liquidglass', '--key', key)
        digest.update(value.encode() + b'\0')
    digest.update(read('--file', 'kdeglobals', '--group', 'General', '--key', 'ColorScheme').encode())
    for filename in ('bake.py', 'shapes.py', 'material.py', 'Texture.qml'):
        digest.update((SOURCE / filename).read_bytes())
    return digest.hexdigest()


def call_kwin(bus, path, interface, method, *args):
    message = QDBusMessage.createMethodCall('org.kde.KWin', path, interface, method)
    message.setArguments(list(args))
    return bus.call(message, timeout=3000)


def refresh_legacy_shake(bus):
    """KWin 6.8 keeps a second theme cache even after CursorChanged."""
    interface = 'org.kde.kwin.Effects'

    def effect(method):
        if method == 'activeEffects':
            reply = call_kwin(bus, '/Effects', 'org.freedesktop.DBus.Properties',
                              'Get', interface, method)
        else:
            reply = call_kwin(bus, '/Effects', interface, method, 'shakecursor')
        if reply.type() == QDBusMessage.MessageType.ErrorMessage:
            raise RuntimeError(reply.errorMessage())
        return reply.arguments()[0] if reply.arguments() else None

    try:
        # Reconfigure only rereads sensitivity. Reload the built-in effect
        # after it shrinks; never enable a disabled accessibility feature.
        if not effect('isEffectLoaded') or read(*MOUSE, 'cursorTheme') != THEME:
            return
        if 'shakecursor' in effect('activeEffects'):
            QTimer.singleShot(500, lambda: refresh_legacy_shake(bus))
            return
        if effect('isEffectSupported'):
            try:
                effect('unloadEffect')
            finally:
                if not effect('loadEffect') and not effect('isEffectLoaded'):
                    raise RuntimeError('KWin could not reload Shake Cursor')
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        print(f'Mineral Kite: Shake Cursor refresh failed: {error}', file=sys.stderr)


def refresh(bus):
    reply = call_kwin(bus, '/org/mineralgl/Kite', 'org.mineralgl.Kite', 'refreshTheme')
    if reply.type() == QDBusMessage.MessageType.ErrorMessage:
        if reply.errorName().split('.')[-1] not in ('UnknownObject', 'UnknownMethod', 'UnknownInterface'):
            raise RuntimeError(reply.errorMessage())
        # The original 6a9188a tilt plug-in (or tilt disabled) has no refresh
        # slot. KWin ignores CursorChanged for an unchanged name AND size.
        # Send a one-unit pulse to KWin alone. Its reply is the ordering
        # barrier; restore the user's key, including an absent default.
        size = read(*MOUSE, 'cursorSize')
        pulse = str(int(size or 24) + 1)
        if read(*MOUSE, 'cursorTheme') != THEME:
            return
        key = ['kwriteconfig6', *MOUSE, 'cursorSize']
        try:
            subprocess.run([*key, pulse], check=True, timeout=5)
            signal = QDBusMessage.createTargetedSignal('org.kde.KWin', *NOTIFY)
            signal.setArguments([5, 0])  # KGlobalSettings::CursorChanged
            if not bus.send(signal):
                raise RuntimeError('Could not notify KWin')
            ping = call_kwin(bus, '/KWin', 'org.freedesktop.DBus.Peer', 'Ping')
            if ping.type() == QDBusMessage.MessageType.ErrorMessage:
                raise RuntimeError(ping.errorMessage())
        finally:
            if read(*MOUSE, 'cursorSize') == pulse:
                subprocess.run([*key, size or '--delete'], check=True, timeout=5)
    # Clients that cache Xcursors get the regular KDE theme notification.
    signal = QDBusMessage.createSignal(*NOTIFY)
    signal.setArguments([5, 0])
    if not bus.send(signal):
        raise RuntimeError('Could not announce Mineral Kite')
    if reply.type() == QDBusMessage.MessageType.ErrorMessage:
        refresh_legacy_shake(bus)


def current():
    if (PICKER.parent.resolve() != LINK.parent.resolve() and os.path.lexists(PICKER)
            and not (PICKER.is_symlink() and PICKER.readlink() == LINK)):
        raise RuntimeError(f'{PICKER} already overrides Mineral Kite; refusing to replace it')
    if not os.path.lexists(LINK):
        return None
    if LINK.is_symlink():
        path = LINK.readlink()
        if path.parent.parent == STORE and path.name == THEME and (path / '.kite-profile').is_file():
            return path
    raise RuntimeError(f'{LINK} is not managed by Mineral Kite; refusing to replace it')


def expose_to_picker():
    # Plasma's cursor KCM defaults to ~/.icons, whereas libXcursor searches
    # ~/.local/share/icons first. Keep one atomic publication for both.
    if not os.path.lexists(PICKER):
        PICKER.parent.mkdir(exist_ok=True)
        PICKER.symlink_to(LINK)


def apply(bus):
    stamp = profile()
    if not stamp:
        return
    old = current()
    if old and (old / '.kite-profile').read_text() == stamp:
        expose_to_picker()
        return
    STORE.mkdir(parents=True, exist_ok=True)
    LINK.parent.mkdir(parents=True, exist_ok=True)
    # Each publication is a complete theme. A failed or superseded child
    # cannot leave KWin looking at a mixture of old and new poses.
    with tempfile.TemporaryDirectory(dir=STORE) as tmp:
        subprocess.run([sys.executable, '-B', SOURCE / 'bake.py', tmp, '--material'],
                       check=True, timeout=45)
        if profile() != stamp or current() != old:
            return
        staged = Path(tmp) / THEME
        (staged / '.kite-profile').write_text(stamp)
        new = Path(tempfile.mkdtemp(prefix='bake-', dir=STORE)) / THEME
        staged.rename(new)
        pending = Path(tmp) / 'next'
        pending.symlink_to(new)
        pending.replace(LINK)
        try:
            expose_to_picker()
            refresh(bus)
        except Exception:
            if current() == new:
                if old:
                    pending.symlink_to(old)
                    pending.replace(LINK)
                else:
                    LINK.unlink()
            raise
    print(f'Applied {THEME} {stamp[:12]}')
    # Keep the previous successful bake for rollback. Only generated
    # directories marked by this service participate in rotation.
    for folder in STORE.glob('bake-*'):
        path = folder / THEME
        if path not in (old, new) and not folder.is_symlink() and (path / '.kite-profile').is_file():
            shutil.rmtree(folder)


class Watcher(QObject):
    def __init__(self, bus):
        super().__init__()
        self.bus = bus
        self.timer = QTimer(self, singleShot=True, interval=350)
        self.timer.timeout.connect(self.update)
        if not bus.connect('', '/org/mineralgl/Settings', 'org.mineralgl.Settings', 'changed', self.queue):
            raise RuntimeError(bus.lastError().message())
        if not bus.connect('', *NOTIFY, self.cursor_changed):
            raise RuntimeError(bus.lastError().message())
        self.queue()

    @pyqtSlot()
    def queue(self):
        self.timer.start()

    @pyqtSlot(int, int)
    def cursor_changed(self, kind, arg):
        if kind == 5:
            self.queue()

    def update(self):
        try:
            apply(self.bus)
        except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
            print(f'Mineral Kite: {error}', file=sys.stderr)


if __name__ == '__main__':
    app = QCoreApplication(sys.argv)
    bus = QDBusConnection.sessionBus()
    if not bus.registerService('org.mineralgl.KiteSync'):
        sys.exit('Mineral Kite sync already active or no session bus')
    watcher = Watcher(bus)
    sys.exit(app.exec())
