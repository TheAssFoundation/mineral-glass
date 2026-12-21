#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the Mineral Glass Dark and Light themes in themes/ from the owner's user-installed MacTahoe Liquid copies.

This is a one-time maintainer step (the results are committed); the package only installs themes/. It renames
everything to Mineral Glass, strips what this desktop does not use, removes artwork that copies Apple or Microsoft
logos and app icons (replaced by original glass icons, see glass_icons.py) and puts the Assle mark where a
start-here/distributor logo goes. Upstream notices are kept; MODIFICATIONS.md records the changes (GPL-3.0 s.5).

    import.py --lucide DIR --apps APPS.json [--home DIR] [--out themes]

APPS.json is the list of icon names used by installed applications (desktop files' Icon= and ids); app icons outside
it are left out, so they fall back to the inherited themes."""
import argparse, json, os, pathlib, re, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
TODAY = '2026-12-21'
APPS_CONTEXT = re.compile(r'^apps')

# Icon sets: source dir -> (new name, inherits, hidden, comment)
ICON_SETS = {
    'MacTahoeLiquidKde-Icons': ('Mineral-Glass-Icons-Base', 'hicolor,breeze', True, 'Base glyphs for Mineral Glass (light)'),
    'MacTahoeLiquidKde-Icons-dark': ('Mineral-Glass-Icons-Base-Dark', 'Mineral-Glass-Icons-Base,hicolor,breeze', True,
                                     'Base glyphs for Mineral Glass (dark)'),
    'MacTahoeLiquidKde-Icons-Glass-Gray-Dark': ('Mineral-Glass-Icons-Dark', 'Mineral-Glass-Icons-Base-Dark,hicolor,breeze',
                                                False, 'Mineral Glass icons for dark themes'),
    'MacTahoeLiquidKde-Icons-Glass-Gray-Light': ('Mineral-Glass-Icons-Light', 'Mineral-Glass-Icons-Base,hicolor,breeze',
                                                 False, 'Mineral Glass icons for light themes'),
}
OVERLAY = {'Mineral-Glass-Icons-Dark': 'dark', 'Mineral-Glass-Icons-Light': 'light'}

# Logos: replaced by the Assle mark.
LOGO = re.compile(r'^(start-here|distributor-logo)([-.].*)?$')
# Apple/Microsoft artwork that is dropped everywhere (any context); originals come from REPLACE below.
DROP = re.compile(r'(apple(?!t)|iphone|ipad|ipod|macos|safari|finder(?<!appfinder)|launchpad|app-?store|'
                  r'^folder-mac|^application-msword|^application-vnd\.ms-|^application-vnd\.openxmlformats)', re.I)
KEEP_DESPITE = re.compile(r'(pineapple|kappfinder|xfce4-appfinder|org\.xfce\.appfinder|codes\.merritt\.FeelingFinder|'
                          r'feeling_finder)')
# Office documents: point at the set's own generic office icons instead of the vendor logos.
OFFICE = [(re.compile(r'wordprocessingml|msword|ms-word'), 'x-office-document'),
          (re.compile(r'spreadsheetml|ms-excel'), 'x-office-spreadsheet'),
          (re.compile(r'presentationml|ms-powerpoint'), 'x-office-presentation')]
# Windows logos on file, folder and share icons: point at the set's own generic icons (same folder).
VENDOR_GENERIC = [(re.compile(r'^folder-windows'), 'folder'),
                  (re.compile(r'^application-(x-ms-dos-executable|x-msdownload|x-ms-wim|x-msi|'
                              r'vnd\.microsoft\.portable-executable)$'), 'application-x-executable'),
                  (re.compile(r'^preferences-system-network-server-share-windows$'), 'preferences-system-network-server-share'),
                  (re.compile(r'^preferences-system-network-share-windows$'), 'preferences-system-network-share')]
# Vendor brand marks of apps that are not shipped here.
VENDOR_DROP = re.compile(r'^(microsoft-edge|im-skype|skype)')

def strip_vendor(theme: pathlib.Path) -> int:
    """Replace Windows-logo icons by links to generic ones and drop Microsoft/Skype brand marks."""
    changed = 0
    for dirpath, _, files in os.walk(theme):
        d = pathlib.Path(dirpath)
        for f in sorted(files):
            p = d / f
            s, ext = stem(f), f[len(stem(f)):]
            base = s.removesuffix('-symbolic')
            target = next((t for rx, t in VENDOR_GENERIC if rx.search(base)), None)
            if VENDOR_DROP.search(base):
                p.unlink(); changed += 1
            elif target:
                link = target + ('-symbolic' if s.endswith('-symbolic') else '') + ext
                p.unlink(); changed += 1
                if (d / link).exists():
                    os.symlink(link, p)
    prune_dangling(theme)
    return changed

# Apple devices: point at generic device icons.
DEVICES = {'phone-apple-iphone': 'phone', 'computer-apple-ipad': 'computer', 'multimedia-player-apple-ipod-touch':
           'multimedia-player'}

# Original glass icons (Lucide glyph) for app icons that copied Apple/1Password artwork.
REPLACE = {
    'org.kde.dolphin': 'folder-open', 'system-file-manager': 'folder-open', 'com.system76.CosmicFiles': 'folder-open',
    'org.gnome.Nautilus': 'folder-open', 'nautilus': 'folder-open', 'thunar': 'folder-open',
    'org.xfce.thunar': 'folder-open', 'nemo': 'folder-open', 'io.elementary.files': 'folder-open',
    'systemsettings': 'settings', 'preferences-system': 'settings', 'com.system76.CosmicSettings': 'settings',
    'gnome-control-center': 'settings', 'org.gnome.Settings': 'settings', 'system-run': 'cog',
    'preferences-desktop-default-applications': 'app-window', 'preferences-desktop-filetype-association': 'file-cog',
    'kmenuedit': 'square-menu', 'org.kde.kmenuedit': 'square-menu',
    'knetattach': 'network', 'org.kde.knetattach': 'network', 'preferences-system-network': 'network',
    'preferences-system-network-proxy': 'waypoints',
    'gwenview': 'image', 'org.kde.gwenview': 'image', 'org.gnome.Photos': 'image', 'multimedia-photo-viewer': 'image',
    'org.gnome.Geary': 'mail', 'internet-mail': 'mail', 'mail-client': 'mail', 'thunderbird': 'mail',
    'org.gnome.Calendar': 'calendar', 'calendar': 'calendar',
    'org.gnome.Calculator': 'calculator', 'accessories-calculator': 'calculator', 'kcalc': 'calculator',
    'org.kde.kcalc': 'calculator',
    'org.gnome.TextEditor': 'file-pen-line', 'accessories-text-editor': 'file-pen-line', 'kwrite': 'file-pen-line',
    'org.kde.kwrite': 'file-pen-line', 'kate': 'file-code', 'org.kde.kate': 'file-code',
    'com.system76.CosmicEdit': 'file-pen-line',
    'org.gnome.Weather': 'cloud-sun', 'org.gnome.clocks': 'clock', 'preferences-system-time': 'clock',
    'org.gnome.Evolution-alarm-notify': 'alarm-clock',
    'org.gnome.SystemMonitor': 'activity', 'org.gnome.Usage': 'activity', 'utilities-system-monitor': 'activity',
    'kfontview': 'type', 'preferences-desktop-font': 'type', 'preferences-desktop-font-installer': 'type',
    'spectacle': 'scan', 'org.kde.spectacle': 'scan',
    'dialog-password': 'key-round', 'pinentry': 'key-round', 'preferences-desktop-user-password': 'key-round',
    'security-medium': 'lock', 'map-globe': 'map', 'preferences-web-browser-shortcuts': 'globe',
    'org.gnome.DiskUtility': 'hard-drive', 'partitionmanager': 'hard-drive', 'org.kde.partitionmanager': 'hard-drive',
    'preferences-desktop-keyboard': 'keyboard', 'preferences-desktop-keyboard-shortcut': 'keyboard',
    'preferences-desktop-icons': 'shapes', 'preferences-desktop-gaming': 'gamepad-2',
    'org.pulseaudio.pavucontrol': 'audio-lines', 'preferences-desktop-sound': 'volume-2', 'preferences-sound': 'volume-2',
    'preferences-online-accounts': 'cloud', 'preferences-system-users': 'users', 'system-switch-user': 'user-round',
    'com.system76.CosmicLauncher': 'search', 'com.system76.CosmicAppLibrary': 'layout-grid',
    'com.system76.CosmicStore': 'shopping-bag', 'edit-paste': 'clipboard-paste', 'klipper': 'clipboard-list',
    'org.kde.klipper': 'clipboard-list',
}

def run(*cmd):
    subprocess.run(cmd, check=True)

def stem(name: str) -> str:
    return re.sub(r'\.(svg|png|xpm)$', '', name)

def copy_tree(src: pathlib.Path, dst: pathlib.Path, keep=lambda rel: True):
    """Copy files and relative symlinks (never following links)."""
    for dirpath, dirs, files in os.walk(src):
        rel_dir = pathlib.Path(dirpath).relative_to(src)
        for name in files + [d for d in dirs if (pathlib.Path(dirpath) / d).is_symlink()]:
            rel = rel_dir / name
            if not keep(rel):
                continue
            s, d = src / rel, dst / rel
            d.parent.mkdir(parents=True, exist_ok=True)
            if s.is_symlink():
                target = os.readlink(s)
                if os.path.isabs(target):
                    raise SystemExit(f'absolute symlink {s} -> {target}')
                os.symlink(target, d)
            else:
                shutil.copy2(s, d)

def prune_dangling(root: pathlib.Path) -> int:
    removed, again = 0, True
    while again:
        again = False
        for dirpath, dirs, files in os.walk(root):
            for name in files + dirs:
                p = pathlib.Path(dirpath) / name
                if p.is_symlink() and not p.exists():
                    p.unlink(); removed += 1; again = True
    for dirpath, dirs, files in sorted(os.walk(root), reverse=True):
        if not os.listdir(dirpath):
            os.rmdir(dirpath)
    return removed

def rewrite_index(path: pathlib.Path, name: str, inherits: str, hidden: bool, comment: str):
    lines = path.read_text().splitlines()
    out = []
    for line in lines:
        if re.match(r'^(Name|Inherits|Comment|Hidden|Example)=', line):
            continue
        out.append(line)
        if line.strip() == '[Icon Theme]':
            out += [f'Name={name}', f'Comment={comment}', f'Inherits={inherits}'] + (['Hidden=true'] if hidden else [])
    # Directories listed in index.theme must exist; drop the ones the strip emptied.
    root = path.parent
    text = '\n'.join(out) + '\n'
    m = re.search(r'^Directories=(.*)$', text, re.M)
    if m:
        dirs = [d for d in m.group(1).split(',') if d and (root / d).is_dir()]
        text = text.replace(m.group(0), 'Directories=' + ','.join(dirs))
        for section in re.findall(r'^\[([^\]]+)\]$', text, re.M):
            if section != 'Icon Theme' and section not in dirs:
                text = re.sub(r'^\[' + re.escape(section) + r'\]\n(?:(?!\[).*\n?)*', '', text, flags=re.M)
    path.write_text(text)

def icons(home, out, apps, lucide, report):
    srcroot = home / '.local/share/icons'
    dest = out / 'icons'
    shutil.rmtree(dest, ignore_errors=True)
    assle_png = HERE.parent.parent / 'widgets/applets/TahoeLauncher/contents/ui/icons/assle.png'
    for src_name, (name, inherits, hidden, comment) in ICON_SETS.items():
        src, dst = srcroot / src_name, dest / name
        dropped = {'apps': 0, 'brand': 0, 'logo': 0, 'replaced': 0}

        def keep(rel):
            s = stem(rel.name)
            if rel.name in ('icon-theme.cache',):
                return False
            if rel.parts and APPS_CONTEXT.match(rel.parts[0]) and s.removesuffix('-symbolic') not in apps:
                dropped['apps'] += 1; return False
            if LOGO.match(s):
                dropped['logo'] += 1; return False
            if DROP.search(s) and not KEEP_DESPITE.search(s):
                dropped['brand'] += 1; return False
            if s.removesuffix('-symbolic') in REPLACE and rel.parts and APPS_CONTEXT.match(rel.parts[0]):
                dropped['replaced'] += 1; return False
            return True

        copy_tree(src, dst, keep)
        # Generic office and device icons instead of vendor logos (same context, relative links).
        for dirpath, _, files in os.walk(src):
            rel_dir = pathlib.Path(dirpath).relative_to(src)
            for f in files + [x for x in os.listdir(dirpath) if os.path.islink(os.path.join(dirpath, x))]:
                s, ext = stem(f), f[len(stem(f)):]
                target = None
                if re.match(r'^application-(msword|vnd\.ms-|vnd\.openxmlformats)', s):
                    target = next((t for rx, t in OFFICE if rx.search(s)), 'x-office-document')
                elif s.removesuffix('-symbolic') in DEVICES:
                    target = DEVICES[s.removesuffix('-symbolic')] + ('-symbolic' if s.endswith('-symbolic') else '')
                if target and (dst / rel_dir / (target + ext)).exists() and not (dst / rel_dir / f).exists():
                    os.symlink(target + ext, dst / rel_dir / f)
        strip_vendor(dst)
        removed = prune_dangling(dst)
        rewrite_index(dst / 'index.theme', name, inherits, hidden, comment)
        report[name] = dict(dropped, dangling_links=removed,
                            files=sum(len(fs) for _, _, fs in os.walk(dst)))
        # Assle mark for start-here / distributor-logo: shape only (the wordmark is unreadable small).
        mode = OVERLAY.get(name)
        if mode:
            apps_dir = dst / 'apps/256'
            apps_dir.mkdir(parents=True, exist_ok=True)
            mark = apps_dir / 'start-here.png'
            assle_mark(assle_png, mark, mode)
            for alias in ('start-here-kde', 'start-here-kde-plasma', 'distributor-logo', 'start-here-cosmic',
                          'com.system76.CosmicLauncher.start-here'):
                os.symlink('start-here.png', apps_dir / f'{alias}.png')
            sym = dst / 'symbolic'
            sym.mkdir(exist_ok=True)
            run(sys.executable, str(HERE / 'trace_mask.py'), str(assle_png), str(sym / 'start-here-symbolic.svg'),
                '--crop', '30,40,236,186')
            for alias in ('start-here-kde-symbolic', 'start-here-kde-plasma-symbolic', 'distributor-logo-symbolic'):
                os.symlink('start-here-symbolic.svg', sym / f'{alias}.svg')
            # Original glass replacements, only for names installed apps use.
            wanted = {k: v for k, v in REPLACE.items() if k in apps}
            mp = out / f'tmp-replace-{mode}.json'
            mp.write_text(json.dumps(wanted))
            run(sys.executable, str(HERE / 'glass_icons.py'), str(lucide), str(mp), str(apps_dir), mode, '--png')
            for k in wanted:
                (apps_dir / f'{k}.svg').unlink()
            mp.unlink()
            report[name]['original_glass_icons'] = sorted(wanted)
        (dst / 'MODIFICATIONS.md').write_text(
            f'# {name}\n\nModified {TODAY} by The Ass Foundation for Mineral Glass, from `{src_name}` of\n'
            'https://github.com/lestercorderomurillo/macos-tahoe-liquid-kde (GPL-3.0; see NOTICE and LICENSING.md where\n'
            'present, and THIRD_PARTY_NOTICES.md for its own provenance notes).\n\n'
            '- Renamed; `index.theme` Name, Comment and Inherits rewritten.\n'
            '- Kept only app icons used by applications installed on the maintainer\'s system; other apps fall back.\n'
            '- Removed artwork copying Apple logos, Apple app icons and devices, and Microsoft Office logos.\n'
            '  Office documents and Apple device names point at the generic icons of this set.\n'
            '- Windows-logo file, folder and share icons point at the generic ones; Microsoft Edge and Skype marks removed.\n'
            '- `start-here`/`distributor-logo` show the Assle mark (The Ass Foundation).\n'
            '- Replacement app icons drawn new: Mineral Glass tile plus a Lucide glyph (ISC, https://lucide.dev).\n')

def assle_mark(src: pathlib.Path, out: pathlib.Path, mode: str):
    from PIL import Image, ImageOps
    im = Image.open(src).convert('RGBA').crop((30, 40, 236, 186))
    side = max(im.size); canvas = Image.new('RGBA', (side, side)); canvas.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    canvas = canvas.resize((224, 224), Image.LANCZOS)
    if mode == 'light':  # dark ink on light panels, same shading
        r, g, b, a = canvas.split()
        lum = ImageOps.invert(Image.merge('RGB', (r, g, b)).convert('L')).point(lambda v: 40 + v // 3)
        canvas = Image.merge('RGBA', (lum, lum, lum, a))
    full = Image.new('RGBA', (256, 256)); full.paste(canvas, (16, 16), canvas)
    full.save(out)

def gtk(home, out, report):
    dest = out / 'gtk'; shutil.rmtree(dest, ignore_errors=True)
    for mode in ('Dark', 'Light'):
        src, dst = home / f'.themes/MacTahoeLiquidKde-{mode}', dest / f'Mineral-Glass-{mode}'
        copy_tree(src, dst, lambda rel: rel.parts[0] in ('gtk-2.0', 'gtk-3.0', 'gtk-4.0'))
        (dst / 'index.theme').write_text(
            '[Desktop Entry]\nType=X-GNOME-Metatheme\n'
            f'Name=Mineral-Glass-{mode}\nComment=Mineral Glass {mode.lower()} GTK theme\nEncoding=UTF-8\n\n'
            f'[X-GNOME-Metatheme]\nGtkTheme=Mineral-Glass-{mode}\nIconTheme=Mineral-Glass-Icons-{mode}\n'
            'CursorTheme=MineralKiteMesh\nButtonLayout=close,minimize,maximize:menu\n')
        assert glass_windows(dst) >= 1, dst
        assert titlebuttons(dst) > 0, dst
        report[f'gtk/Mineral-Glass-{mode}'] = sum(len(fs) for _, _, fs in os.walk(dst))
    (dest / 'MODIFICATIONS.md').write_text(
        f'# Mineral Glass GTK themes\n\nModified {TODAY} by The Ass Foundation from the MacTahoe GTK theme as shipped by\n'
        'macos-tahoe-liquid-kde (MacTahoe-gtk-theme, Copyright (c) 2021 WhiteSur Developers, MIT; see\n'
        '`../../licenses/MIT-MacTahoe-gtk.txt`).\n\n- Renamed; only gtk-2.0, gtk-3.0 and gtk-4.0 kept (shell, dock and\n'
        '  window-manager themes for other desktops removed).\n'
        '- GTK3: the focused window background is the named colour mineral_glass_window_dark/_light, default\n'
        '  dark 100% and light 25% see-through, adjustable with mineral-glass-transparency.\n'
        '- Title bar buttons: the coloured round buttons are replaced by original glyph buttons matching the\n'
        '  Mineral Glass Centered window decoration (tools/titlebuttons.py).\n')

# GTK3 window glass: the focused CSD window background ("glass") is a named colour, so a user file
# (~/.config/gtk-3.0/gtk.css, written by mineral-glass-transparency) can override it per colour family.
# Defaults chosen by the owner, on 0 = opaque .. 100 = see-through: dark 100, light 25.
GLASS_DEFAULT = {'dark': 100, 'light': 25}
GLASS_RULE = re.compile(r'(\n\.background\.csd \{\n  border-radius: 0 0 24px 24px;\n  background-color: )'
                        r'rgba\((\d+), (\d+), (\d+), [0-9.]+\)(;\n\})')

def glass_windows(theme: pathlib.Path) -> int:
    done = 0
    for css in sorted((theme / 'gtk-3.0').glob('gtk*.css')):
        if css.is_symlink():
            continue
        text = css.read_text()
        m = GLASS_RULE.search(text)
        if not m:
            continue
        family = 'light' if int(m.group(2)) > 127 else 'dark'
        alpha = (100 - GLASS_DEFAULT[family]) / 100
        name = f'mineral_glass_window_{family}'
        text = text[:m.start()] + f'{m.group(1)}@{name}{m.group(5)}' + text[m.end():]
        text = (f'/* Mineral Glass: window glass, 0 = opaque .. 100 = see-through ({GLASS_DEFAULT[family]} here).\n'
                f'   Override with mineral-glass-transparency. */\n'
                f'@define-color {name} rgba({m.group(2)}, {m.group(3)}, {m.group(4)}, {alpha:g});\n' + text)
        css.write_text(text); done += 1
    return done

def titlebuttons(theme: pathlib.Path) -> int:
    """Replace the coloured "traffic light" title buttons with glyph buttons matching Mineral Glass Centered."""
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import titlebuttons as tb
    refs = 0
    for version in ('gtk-3.0', 'gtk-4.0'):
        assets = theme / version / 'windows-assets'
        if assets.is_dir():
            shutil.rmtree(assets)  # only the golden-gate SVGs are used; the titlebutton PNGs were unused
        tb.write(assets)
        for css in sorted((theme / version).glob('gtk*.css')):
            if css.is_symlink():
                continue
            text = css.read_text()
            new = text.replace('windows-assets/golden-gate-', 'windows-assets/mineral-glass-')
            refs += text.count('windows-assets/golden-gate-')
            css.write_text(new)
            for ref in set(re.findall(r'windows-assets/([A-Za-z0-9@._-]+)', new)):
                assert (assets / ref).is_file(), (css, ref)
    return refs

def subst_ids(text: str, mode: str) -> str:
    low = mode.lower()
    for a, b in ((f'org.kde.mac-tahoe-liquid-kde.{low}', f'org.mineralglass.{low}'),
                 (f'MacTahoeLiquidKde{mode}', f'MineralGlass{mode}'), (f'MacTahoeLiquidKde-{mode}', f'Mineral-Glass-{mode}'),
                 (f'mac-tahoe-liquid-kde{"Dark" if mode == "Dark" else ""}', f'MineralGlass{"Dark" if mode == "Dark" else ""}')):
        text = text.replace(a, b)
    return text

def kde(home, out, report):
    share = home / '.local/share'
    for sub in ('plasma', 'color-schemes', 'Kvantum', 'wallpapers'):
        shutil.rmtree(out / sub, ignore_errors=True)
    for mode in ('Dark', 'Light'):
        low = mode.lower()
        # Global theme: looks only (the upstream layout script needs upstream plasmoids, so it is not shipped).
        lnf = out / f'plasma/look-and-feel/org.mineralglass.{low}'
        (lnf / 'contents').mkdir(parents=True)
        (lnf / 'contents/defaults').write_text(
            f'[kdeglobals][General]\nColorScheme=MineralGlass{mode}\n\n'
            f'[kdeglobals][Icons]\nTheme=Mineral-Glass-Icons-{mode}\n\n'
            f'[kdeglobals][KDE]\nwidgetStyle=kvantum\nLookAndFeelPackage=org.mineralglass.{low}\n\n'
            '[kcminputrc][Mouse]\ncursorTheme=MineralKiteMesh\n\n'
            '[kwinrc][org.kde.kdecoration2]\nlibrary=org.kde.kwin.aurorae\ntheme=org.mineralglass.centered\n'
            'BorderSize=Tiny\n\n'
            f'[plasmarc][Theme]\nname=Mineral-Glass-{mode}\n\n'
            '[Wallpaper]\nImage=Mineral-Glass-Exuma\n')
        # Title bar buttons are layout, which Plasma reads from layoutdefaults (applied with "desktop and
        # window layout" in the global theme page or plasma-apply-lookandfeel --resetLayout).
        (lnf / 'contents/layoutdefaults').write_text(
            '[kwinrc][org.kde.kdecoration2]\nButtonsOnLeft=\nButtonsOnRight=IAX\n')
        json.dump({'KPackageStructure': 'Plasma/LookAndFeel', 'KPlugin': {
            'Authors': [{'Name': 'The Ass Foundation'}, {'Name': 'Lester Cordero Murillo (original MacTahoe Liquid KDE)'}],
            'Category': 'Global Themes (Plasma 6)', 'Description': f'Mineral Glass {low}: colours, Plasma style, '
            'Kvantum widgets, Mineral Glass Centered decoration, icons and MineralKiteMesh cursor',
            'EnabledByDefault': True, 'Id': f'org.mineralglass.{low}', 'License': 'GPL-3.0',
            'Name': f'Mineral Glass {mode}', 'Website': 'https://github.com/TheAssFoundation/mineral-glass'},
            'X-KDE-fallbackPackage': f'org.kde.breeze{"dark" if mode == "Dark" else ""}.desktop',
            'X-Plasma-APIVersion': '2', 'X-Plasma-MainScript': 'defaults'},
            open(lnf / 'metadata.json', 'w'), indent=4)
        # Plasma style
        src = share / f'plasma/desktoptheme/MacTahoeLiquidKde-{mode}'
        dst = out / f'plasma/desktoptheme/Mineral-Glass-{mode}'
        copy_tree(src, dst, lambda rel: rel.name != 'metadata.desktop')
        meta = json.loads((dst / 'metadata.json').read_text())
        meta['KPlugin'] = {k: v for k, v in meta['KPlugin'].items() if '[' not in k}
        meta['KPlugin'].update({'Id': f'Mineral-Glass-{mode}', 'Name': f'Mineral Glass {mode}',
                                'Description': f'Mineral Glass {low} Plasma style',
                                'Authors': [{'Name': 'The Ass Foundation'},
                                            {'Name': 'Lester Cordero Murillo (original MacTahoe Liquid KDE)'}],
                                'Website': 'https://github.com/TheAssFoundation/mineral-glass'})
        (dst / 'metadata.json').write_text(json.dumps(meta, indent=4, ensure_ascii=False) + '\n')
        for f in dst.rglob('*'):
            if f.is_file() and not f.is_symlink() and f.suffix in ('', '.desktop', '.json', '.colors', '.rc') and f.name != 'metadata.json':
                t = f.read_text(errors='surrogateescape'); n = subst_ids(t, mode)
                if n != t:
                    f.write_text(n, errors='surrogateescape')
        rc = dst / 'plasmarc'
        rc.write_text(re.sub(r'^defaultWallpaperTheme=.*$', 'defaultWallpaperTheme=Mineral-Glass-Exuma', rc.read_text(), flags=re.M)
                      .replace('defaultFileSuffix=.jpeg', 'defaultFileSuffix=.jpg').replace('defaultWidth=3840', 'defaultWidth=4928')
                      .replace('defaultHeight=2160', 'defaultHeight=3280'))
        # Colour scheme
        cs = out / 'color-schemes'; cs.mkdir(exist_ok=True)
        text = (share / f'color-schemes/MacTahoeLiquidKde{mode}.colors').read_text()
        text = re.sub(r'^Name=.*$', f'Name=Mineral Glass {mode}', text, flags=re.M)
        text = re.sub(r'^Name\[[^\]]*\]=.*\n', '', text, flags=re.M)
        (cs / f'MineralGlass{mode}.colors').write_text(subst_ids(text, mode))
        # Kvantum
        kv_src = home / f'.config/Kvantum/mac-tahoe-liquid-kde{"Dark" if mode == "Dark" else ""}'
        kv_name = f'MineralGlass{"Dark" if mode == "Dark" else ""}'
        kv = out / f'Kvantum/{kv_name}'; kv.mkdir(parents=True)
        for f in kv_src.iterdir():
            target = kv / (f'{kv_name}{f.suffix}' if f.stem.startswith('mac-tahoe-liquid-kde') else f.name)
            text = f.read_text(errors='surrogateescape')
            text = re.sub(r'^author=.*$', 'author=The Ass Foundation; original by Lester Cordero Murillo', text, flags=re.M)
            text = re.sub(r'^comment=.*$', f'comment=Mineral Glass {low} Kvantum theme with translucency', text, flags=re.M)
            text = re.sub(r'docname="[^"]*"', f'docname="{kv_name}.svg"', text)
            target.write_text(text, errors='surrogateescape')
    # Wallpaper (NASA public domain, with the upstream dark grade)
    wp_src, wp = share / 'wallpapers/MacExuma', out / 'wallpapers/Mineral-Glass-Exuma'
    copy_tree(wp_src, wp, lambda rel: rel.name != 'metadata.json')
    json.dump({'KPlugin': {'Id': 'Mineral-Glass-Exuma', 'Name': 'Exuma (Mineral Glass)',
                           'Description': 'Tidal channels of Great Exuma photographed from the International Space Station',
                           'Authors': [{'Name': 'Earth Science and Remote Sensing Unit, NASA Johnson Space Center'}],
                           'License': 'Public Domain',
                           'Website': 'https://eol.jsc.nasa.gov/Collections/EarthObservatory/articles/GreatExuma.htm'}},
              open(wp / 'metadata.json', 'w'), indent=4)
    report['kde'] = sorted(str(p.relative_to(out)) for p in (out / 'plasma').glob('*/*')) + \
        sorted(str(p.relative_to(out)) for p in (out / 'Kvantum').iterdir())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lucide', required=True)
    ap.add_argument('--apps', required=True, help='JSON list of icon names of installed apps (kept out of git)')
    ap.add_argument('--home', default=os.path.expanduser('~')); ap.add_argument('--out', default=str(HERE.parent))
    a = ap.parse_args()
    home, out = pathlib.Path(a.home), pathlib.Path(a.out)
    apps = set(json.loads(pathlib.Path(a.apps).read_text()))
    report = {}
    gtk(home, out, report)
    icons(home, out, apps, pathlib.Path(a.lucide), report)
    kde(home, out, report)
    (out / 'import-report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
