#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""mineral-glass-transparency: how see-through GTK3 windows are in Mineral Glass Dark and Light.

0 = opaque .. 100 = fully see-through (the window glass of a focused GTK3 window; unfocused windows stay solid).
The themes ship dark 100 and light 25. This writes a marked block to $XDG_CONFIG_HOME/gtk-3.0/gtk.css that
redefines the themes' named colours, and leaves everything else in that file alone. GTK3 apps opened afterwards
use it.

    mineral-glass-transparency                 window with two sliders
    mineral-glass-transparency --show
    mineral-glass-transparency --dark 80 --light 10
    mineral-glass-transparency --reset         back to the theme defaults (removes the block)
"""
import argparse, os, pathlib, re, sys, tempfile

DEFAULT = {'dark': 100, 'light': 25}
RGB = {'dark': (42, 42, 42), 'light': (255, 255, 255)}
BEGIN = '/* BEGIN mineral-glass-transparency (managed block; change it with mineral-glass-transparency) */'
END = '/* END mineral-glass-transparency */'
BLOCK = re.compile(re.escape(BEGIN) + r'.*?' + re.escape(END) + r'\n?', re.S)
VALUE = re.compile(r'@define-color mineral_glass_window_(dark|light) rgba\(\d+, \d+, \d+, ([0-9.]+)\);')


def css_path() -> pathlib.Path:
    base = os.environ.get('XDG_CONFIG_HOME') or os.path.join(os.path.expanduser('~'), '.config')
    return pathlib.Path(base) / 'gtk-3.0' / 'gtk.css'


def current(path: pathlib.Path) -> dict:
    values = dict(DEFAULT)
    try:
        text = path.read_text()
    except FileNotFoundError:
        return values
    block = BLOCK.search(text)
    for family, alpha in VALUE.findall(block.group(0) if block else ''):
        values[family] = round(100 - float(alpha) * 100)
    return values


def block(values: dict) -> str:
    lines = [BEGIN]
    for family in ('dark', 'light'):
        r, g, b = RGB[family]
        lines.append(f'@define-color mineral_glass_window_{family} rgba({r}, {g}, {b}, {(100 - values[family]) / 100:g});')
    return '\n'.join(lines + [END]) + '\n'


def write(path: pathlib.Path, values: dict | None) -> None:
    """values None removes the block. Writes atomically next to the real file (a symlinked gtk.css is followed)."""
    real = path.resolve() if path.is_symlink() else path
    try:
        text = real.read_text()
    except FileNotFoundError:
        text = ''
    rest = BLOCK.sub('', text)
    new = rest if values is None else block(values) + rest
    if new == text:
        return
    real.parent.mkdir(parents=True, exist_ok=True)
    if not new.strip() and not rest.strip() and values is None:
        real.unlink(missing_ok=True)  # the file held only our block
        return
    fd, tmp = tempfile.mkstemp(dir=real.parent, prefix='.gtk.css.')
    try:
        with os.fdopen(fd, 'w') as f:
            f.write(new)
        if real.exists():
            os.chmod(tmp, real.stat().st_mode & 0o777)
        os.replace(tmp, real)
    except BaseException:
        os.unlink(tmp)
        raise


def percent(text: str) -> int:
    value = int(text)
    if not 0 <= value <= 100:
        raise argparse.ArgumentTypeError('use 0 (opaque) to 100 (see-through)')
    return value


def window(path: pathlib.Path) -> int:
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QLabel,
                                 QSlider, QVBoxLayout, QWidget)
    app = QApplication(sys.argv)
    app.setApplicationName('mineral-glass-transparency')
    app.setDesktopFileName('mineral-glass-transparency')
    dialog = QDialog(); dialog.setWindowTitle('Mineral Glass transparency')
    layout = QVBoxLayout(dialog)
    note = QLabel('How see-through GTK3 app windows are, from 0 (solid) to 100 (clear glass).\n'
                  'Apps opened after Apply use the new value.')
    note.setWordWrap(True); layout.addWidget(note)
    form = QFormLayout(); layout.addLayout(form)
    sliders = {}
    values = current(path)
    for family, label in (('dark', 'Mineral Glass Dark'), ('light', 'Mineral Glass Light')):
        row = QWidget(); h = QHBoxLayout(row); h.setContentsMargins(0, 0, 0, 0)
        slider = QSlider(Qt.Orientation.Horizontal); slider.setRange(0, 100); slider.setValue(values[family])
        slider.setObjectName(family); slider.setAccessibleName(f'{label} transparency')
        readout = QLabel(f'{values[family]}'); readout.setMinimumWidth(32)
        slider.valueChanged.connect(lambda v, r=readout: r.setText(str(v)))
        h.addWidget(slider, 1); h.addWidget(readout); form.addRow(label, row); sliders[family] = slider
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Apply | QDialogButtonBox.StandardButton.RestoreDefaults
                               | QDialogButtonBox.StandardButton.Close)
    layout.addWidget(buttons)
    status = QLabel(''); layout.addWidget(status)

    def apply():
        write(path, {f: s.value() for f, s in sliders.items()})
        status.setText(f'Saved to {path}')

    def defaults():
        write(path, None)
        for family, slider in sliders.items():
            slider.setValue(DEFAULT[family])
        status.setText('Back to the theme defaults')

    buttons.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(apply)
    buttons.button(QDialogButtonBox.StandardButton.RestoreDefaults).clicked.connect(defaults)
    buttons.rejected.connect(dialog.reject)
    dialog.resize(460, 0)
    dialog.show()
    return app.exec()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--dark', type=percent); ap.add_argument('--light', type=percent)
    ap.add_argument('--show', action='store_true'); ap.add_argument('--reset', action='store_true')
    a = ap.parse_args()
    path = css_path()
    if a.reset:
        write(path, None)
    elif a.dark is not None or a.light is not None:
        values = current(path)
        values.update({k: v for k, v in (('dark', a.dark), ('light', a.light)) if v is not None})
        write(path, values)
    elif not a.show:
        return window(path)
    values = current(path)
    print(f"dark {values['dark']}  light {values['light']}  ({path})")
    return 0


if __name__ == '__main__':
    sys.exit(main())
