[![Mineral Glass — a moving LiquidGL lens carries the Assle logo over a mountain lake. Open the live showcase.](docs/showcase.webp)](https://theassfoundation.github.io/mineral-glass/demo/)

# Mineral Glass

**Version 0.5.0** · Arch package `mineral-glass 0.5.0-1` (AUR)

**An all-in-one theme for KDE Plasma 6 and COSMIC.** The `mineral-glass` AUR package
brings together the KWin effect, Mineral Glass Settings, **15 glass widgets**
including Glass Text Clock, **MineralCursorGL** and EliverLara's **Tahoe
Launcher** with the Assle™ icon.

Choose a material and press **Apply**. Translucent windows, panels, menus
and widgets share the same optics. Enable cursor sync to carry that material
onto the pointer, too.

**[Open the live showcase ↗](https://theassfoundation.github.io/mineral-glass/demo/)**
· [Install and update](#install-and-update)
· [Find the widgets](#where-are-the-mesh-widgets)
· [Dark and Light themes](#mineral-glass-dark-and-light)
· [AUR package](https://aur.archlinux.org/packages/mineral-glass)

See your local time through glass. Change the mesh, try all 47 cursor
shapes, or replay a real KWin wiggle to see the kite rock, grow and settle.
Scroll down for 47 materials and 16 gem cuts. The live shaders need WebGL 2.

## Where are the mesh widgets?

They're part of the regular package. **Mesh** is a setting on each glass
widget. Plasma lists the widgets under their own names.

1. Right-click the Plasma desktop, choose **Add Widgets** and search for
   **Glass Text Clock**. Drag it onto the desktop.
2. Right-click the clock and choose **Configure → Appearance**. Raise
   **Mesh depth** from its default of **0%** to **55%** to reveal the facets.
3. Try **Tessellation 4**, then compare **1** and **8**. Higher levels make
   smaller triangles. Return depth to **0%** for smooth glass.

| Search in Add Widgets | Mesh controls |
| --- | --- |
| Glass Text Clock, Digital Clock, Analog Clock, Analog Clock II, Analog Clock III | Appearance |
| World Clock, World Clock II, World Clock III, Digital World Clock | Appearance |
| Calendar, Now Playing, Photos, Timer, Weather | Appearance |
| Liquid System Load | Glass |

Each instance keeps its own depth and tessellation. The mesh resizes with
the widget, independently of the global **Gem cut**. The shader lights the
triangle faces while the text outline and click targets stay in place.

## Mineral Glass Dark and Light

From **0.5.0** the package includes two complete desktop looks, each with its own GTK theme, icon set, colours,
Plasma style, Kvantum style and the NASA Exuma wallpaper (day and night). The cursor is MineralKiteMesh in both.

- **COSMIC**: open **Settings → Desktop → Appearance** and pick the Mineral Glass card under **Dark theme** and
  under **Light theme**. Colours, icons, cursor and wallpaper change at once. GTK apps follow with
  `mesmerize-cosmic-settings-daemon`, which sets the GTK theme named like the COSMIC theme and switches it with
  the light/dark mode. With the stock daemon, set the GTK theme to Mineral-Glass-Dark or -Light yourself.
- **Plasma**: choose **System Settings → Colors & Themes → Global Theme → Mineral Glass Dark** (or Light). That
  sets the Mineral Glass Centered window decoration, the Kvantum widget style (install `kvantum`), the icons,
  the cursor, the Plasma style and the wallpaper. The **Mineral Glass Plasma follower** (started at login)
  keeps Kvantum and the GTK theme on the matching Dark or Light theme.
- **See-through GTK windows**: GTK3 app windows are glass, 100% see-through in Dark and 25% in Light by default.
  Change it with **Mineral Glass Transparency** in the app menu, or `mineral-glass-transparency --dark 80
  --light 10` (0 is solid, 100 is clear; `--reset` restores the defaults). Apps opened afterwards use the new
  values.

The icon sets cover the standard icon names plus redrawn app icons (Lucide glyphs on glass tiles), with the Assle
shape as the start button. Apps without a Mineral Glass icon fall back to the base set, then to hicolor and Breeze.

## Set up the cursor and launcher

On Arch or CachyOS, [import the release key](#verifying-releases), then run
`paru -S aur/mineral-glass`. Log out and back in once. From **0.4.1** the
package includes both components alongside the clock and other widgets.

- **MineralCursorGL**: select it under **System Settings → Cursors**. Enable
  **Mineral Kite Tilt** in Desktop Effects for motion. To follow your Mineral
  Glass material, run `systemctl --user enable --now mineral-kite.service`.
  Pick a material in Mineral Glass Settings and click **Apply**.
- **Tahoe Launcher**: choose **Add Widgets → Tahoe Launcher**. The default
  button is the Assle™ logo. If you already chose a custom image, use
  **Clear Icon** in the launcher's settings to return to the default.

The arrow keeps its original orientation by default. The facets still rock,
refract the desktop and glint while idle. In **Mineral Glass Settings → Mouse**,
enable **Rotate Mineral Kite with pointer movement** for directional steering.
The pointer holds its last heading when stopped, including through idle glints.
KDE Shake Cursor uses the same orientation and click point at both sizes.
Applications that draw their own pointers control their own motion.

![Mouse settings with rotation unchecked](docs/kite-mouse.png)

![Two fixed and two directional frames taken after rightward motion](docs/kite-hold.png)

The first pair shows rotation off. The second shows rotation on. Each pair
shows the same cursor immediately after settling and 1.6 seconds later.

The optional user service samples the same `LiquidGlass` shader as the
widgets, using Qt Quick Vulkan on a fixed backdrop. It takes one frame per
Apply, even for animated materials. Mesa EGL maps the texture onto 47 cursor
shapes at eight sizes, including animated wait and progress rings. The theme
keeps its `MineralKiteMesh` ID. Unknown shapes fall back to Breeze.

To stop following Apply, run `systemctl --user disable --now mineral-kite.service`.
The last material stays in use. To restore the packaged Sapphire cursors,
move the generated `MineralKiteMesh` symlinks out of `~/.local/share/icons`
and `~/.icons`, then reselect the theme.

<details>
<summary>For developers: test a separate Arch build from a checkout</summary>

To build the separate test package on Arch or CachyOS x86-64 with Plasma
Wayland and KWin 6.8+, use a clean checkout with Git and base-devel installed:

```bash
git clone --single-branch https://github.com/TheAssFoundation/mineral-glass.git mineral-glass-mesh
cd mineral-glass-mesh
./package-mesh.sh --install
```

The script packages the checked-out commit. It skips uncommitted edits and
prints the cache directory containing the archive, checksum in the PKGBUILD
and finished package. Run `./package-mesh.sh` for a build without installing
the result. Both modes let makepkg prompt for missing dependencies.
`./package-mesh.sh --prepare` exports just the sources and recipe.
The standalone `install.sh` only accepts signed releases.

**The test package replaces the AUR mineral-glass package.** Review the
pacman conflict prompt. If you have the older standalone install, disable
its updater as described under [Install and update](#install-and-update)
and resolve any unowned file conflicts before switching. Your layout,
plasmoid IDs and personal configuration stay in place. The script warns
about user-local widget copies that could take precedence.

To change the fallback gem, use `KITE_GEM=amethyst ./package-mesh.sh --install`.
The other options are `sapphire` (default), `tourmaline` and `sunstone`.

To update, run `git pull --ff-only && ./package-mesh.sh --install` from
this checkout. Rebuild after KWin ABI changes. To go back, disable the tilt
effect, select Breeze cursors, reinstall `mineral-glass` from the AUR with
`paru -S mineral-glass`, and log out and back in.

</details>

## Materials

| Material | Look |
| --- | --- |
| Classic glass | Blur, bevel lens and rim highlight |
| LiquidGL | Thick liquid lens with specular light |
| Milky OpalGL, Black OpalGL | Play-of-colour flecks over a light or dark body |
| JadeGL | Celadon translucency and cloudy fibres |
| PatinaGL | Copper under blue-green verdigris |
| SapphireGL, RubyGL | Crystal zoning, facets, iridescence and inclusions |
| AmberGL | Honey resin with twigs, insects and bubbles at two depths |
| LabradoriteGL | Blue and cyan plates, fine parallel bands and occasional gold flashes in smoky graphite. Tilt by hand or loop the sweep. |
| ObsidianGL | Dark volcanic glass with a polished rim |
| FluoriteGL | Lavender, mint and blue strata |
| AgateGL | Curved ivory and honey bands |
| SlimeGL (animated) | Swirling ectoplasm with drips, bubbles and a pair of eyes that wander along the dock |
| RiptideGL (animated) | Ocean surface with waves, caustics, foam, wildlife and weather |
| RetroGL (animated) | Eight miniature games that play themselves, with 1-bit or 2-bit palettes and CRT effects |
| DiamondGL, EmeraldGL, AmethystGL, AquamarineGL, TopazGL, GarnetGL, TourmalineGL, AlexandriteGL, CitrineGL, QuartzGL, Rose QuartzGL, Smoky QuartzGL | Gemstones with their own refractive index, dispersion, colour zoning and inclusions; alexandrite shifts colour with the backdrop |
| Snowflake ObsidianGL, Rainbow ObsidianGL, MoldaviteGL, TektiteGL, Libyan Desert GlassGL, PumiceGL | Natural glasses: flakes, iridescent sheen, bubbles, sculpted surfaces and frothy vesicles |
| GraniteGL, MarbleGL, BasaltGL, SlateGL, SandstoneGL, TravertineGL, OnyxGL, MalachiteGL, Lapis LazuliGL, Tiger EyeGL, JasperGL, GeodeGL, PyriteGL, BismuthGL | Rocks and minerals built from grains, veins, bands, cleavage, crystals and metallic lustre |

Try **LabradoriteGL** in [Chapter I of the showcase](https://theassfoundation.github.io/mineral-glass/demo/#elder).
Open the tile and turn on **Play sweep** to move the light across the stone.
**Sweep speed** runs from 0.25× to 4×. At 1× a full trip there and back
takes nine seconds. Turn it off to return to your **View angle**.

SlimeGL has four presets, RiptideGL five (Tropical Lagoon, Open Ocean,
Midnight Ocean, Raging Riptide, Glassy Sea) and RetroGL four. RetroGL's games
(space shooter, platformer, racing, dungeon crawler, pong, survivors-like, city
builder, artillery) are simulations run at 15 steps per second, not recordings. Animated materials repaint the
surfaces they cover at their update rate, 30 per second by default, and stop
when animation is switched off.

Any material except classic glass can be cut like a gemstone: the **Gem cut**
group on the Glass tab offers round brilliant, princess, emerald, Asscher,
cushion, radiant, oval, pear, marquise, heart, rose, trillion, baguette,
hexagonal, raw crystals and irregular facets. A cut either fits one stone to
the surface or repeats stones at a chosen size. Each facet refracts, reflects
and disperses light on its own, with total internal reflection inside the
stone. Granite, marble, slate, topaz, quartz, sandstone, onyx, tiger eye,
jasper, geode and tourmaline have several varieties, picked under **Material
detail**, where every geological material also has pattern scale, structure,
translucency and polish.

## What is in the box

- **KWin effect** (`liquidglass`, listed as *Mineral Glass* in Desktop Effects):
  backdrop capture, Dual Kawase blur, rounded and squircle masks, and the
  material shaders.
- **Settings module**: material, blur, refraction, highlight, colour and tint,
  per-surface calibration, and the controls of the selected material.
- **Widget module** (`org.mineralgl`): `LiquidGlass`, `TextGlass`,
  `WidgetColors` and friends, for widgets that refract the wallpaper, including
  video wallpapers.
- **Desktop widgets**: Glass Text Clock, calendar, analog and digital clocks,
  world clocks, now playing, photos, timer, weather and system load.
- **Tahoe Launcher**, with the Assle™ logo as its default icon.
- **MineralCursorGL**, with optional motion and material sync on KWin 6.8+
  Wayland (included in the Arch build).
- **Tray shortcut** that opens the settings module.
- **[Live showcase](https://theassfoundation.github.io/mineral-glass/demo/)**:
  a browser desktop, the cursor collection, the One Pane and four material chapters.

## Requirements

- KDE Plasma 6 with KWin 6.6 or newer. The mineral, liquid and animated
  materials need the KWin 6.8 Wayland colour pipeline; older versions and X11
  draw Classic glass.
- To build: CMake, a C++20 compiler, KDE Frameworks 6 with ECM, Qt 6 with
  ShaderTools, KDecoration3, libepoxy, XCB/X11 development files, Python 3.
- For a manual build with MineralCursorGL, add `-DMINERALGL_MESH_CURSOR=ON`
  to CMake. It needs KWin 6.8+ Wayland, PyQt6, Pillow and Mesa. Material
  sync also requires a working Vulkan driver.

Developed on CachyOS with Plasma 6.8 and an AMD Radeon RX 9070 XT.

## Install and update

Arch and CachyOS: [import the release key](#verifying-releases) before your
first signed build, then install [`mineral-glass`](https://aur.archlinux.org/packages/mineral-glass)
from the AUR and update it through the same package workflow. The AUR build
targets Plasma Wayland and its settings panel omits the automatic updater.
Before migrating from the standalone
installer, disable its old timer with
`systemctl --user disable --now mineralgl-update.timer`. If pacman reports
existing files from the old manual installation, resolve those files before
installing the package.

For a standalone install on a system without the AUR package:

```sh
curl -fsSL https://raw.githubusercontent.com/TheAssFoundation/mineral-glass/main/install.sh | bash
```

The same line installs and updates. It installs only signed releases: it picks
the newest `vX.Y.Z` tag, checks that the tag is signed by the release key
pinned in the script (see [Verifying releases](#verifying-releases)), and
refuses anything unsigned, signed by another key, or older than what you have.
To review the script before running it, download it from a release tag instead
of `main` and read it first. It keeps a checkout under
`~/.local/share/mineralGL/src`, builds it as your user, and installs to `/usr`,
which asks for your password once. Log out and back in so KWin and Plasma load
the new modules, then open **System Settings → Desktop Effects → Mineral Glass**.

### Automatic updates

Automatic updates are **off** until you turn them on. Open **System Settings →
Desktop Effects → Mineral Glass** and tick **Automatic updates** (on the Glass
tab, under Material), then Apply. The installer sets up the daily check, a
systemd user timer, and leaves it switched off.

When it is on and a new signed release is out, the update is built in the
background and then installed. A release whose signature does not check out is
not built; you get a notification saying so, and the installed version stays. Because the install writes to `/usr`, you get one
authentication prompt; if you cancel it, the installed version stays and it asks
again the next day. A build that fails changes nothing. An update takes effect
at your next login. Updating never changes your choice.

If you installed before the GitHub account rename, stop the old timer and run
the [current installer](#install-and-update) once from `TheAssFoundation`. This replaces the
updater and the URL stored in its service unit. Then re-enable the timer if you
previously used automatic updates.

From a terminal:

```sh
systemctl --user enable --now mineralgl-update.timer    # turn on
systemctl --user disable --now mineralgl-update.timer   # turn off
systemctl --user list-timers mineralgl-update.timer     # see the next check
~/.local/share/mineralGL/update.sh --check              # is there an update?
```

To turn them on while installing, run the installer with `MINERALGL_AUTO_UPDATE=1`
(`=0` turns them off on an existing install):

```sh
curl -fsSL https://raw.githubusercontent.com/TheAssFoundation/mineral-glass/main/install.sh | MINERALGL_AUTO_UPDATE=1 bash
```

Automatic updates install signed releases only, never untagged commits on
`main`. Leave them off if you would rather read a release before installing it.

The checkbox is greyed out if Mineral Glass was built and installed by hand
(below): there is no update timer then.

### System tray shortcut

The first install adds **Mineral Glass Settings** to your system tray, a
one-click shortcut to the settings module. It is added once: if you remove it
from the tray, later updates leave it out. Install with `MINERALGL_TRAY=0` to
skip it. To add it yourself: right-click the tray → **Configure System Tray** →
Entries → Mineral Glass Settings.

### Build it yourself

```sh
git clone https://github.com/TheAssFoundation/mineral-glass.git
cd mineral-glass
cmake -S . -B build -DCMAKE_INSTALL_PREFIX=/usr
cmake --build build
sudo cmake --install build
```

Plasma prefers widgets under `~/.local/share/plasma/plasmoids` to system
copies. If you have older copies with the same package IDs, move them out of
that directory first.


## Verifying releases

Starting with `v0.4.1`, releases use signed Git tags. The earlier `v0.4.0`
tag predates the cursor update and Tahoe Launcher. It is unsigned.

Download the [public key](https://raw.githubusercontent.com/TheAssFoundation/mineral-glass/main/KEYS.asc)
as `KEYS.asc` or use the copy at the root of this checkout. Check its fingerprint
against `validpgpkeys` in the [AUR recipe](https://aur.archlinux.org/cgit/aur.git/tree/PKGBUILD?h=mineral-glass)
before importing it into your user keyring:

```sh
gpg --show-keys --fingerprint KEYS.asc
# 4432 F6A5 D9B5 FB41 D617  06F9 5751 0BE6 6002 88FE
gpg --import KEYS.asc
```

The AUR build and standalone updater check the tag against this fingerprint.
To verify it yourself in a Git checkout, run `git verify-tag v0.4.1`.

## Use

- **Glass** tab: material, blur, refraction, highlight.
- **Color & tint** tab: gradient, tone, grain.
- **Material detail** tab: the controls of the selected material, and presets
  for SlimeGL, RiptideGL and RetroGL. With LabradoriteGL selected, set
  **Play sweep** (off by default), **Sweep speed** and **Spectral offset** here.
  The same angular sweep runs through blue (0), green (0.50), orange (0.85)
  and red (1) variants. Offset changes the color ramp without changing timing.
- **Apply** updates KWin surfaces and every desktop widget.

### Window frames on KWin 6.8 Wayland

While the effect is active, normal windows and dialogs lose their KWin drop
shadow. Window Corners controls the glass, outer frame and lower pane corners.
Above 30 pixels, native KDecoration button groups move inward with the arc.
Very large radii can crop application content. Client-drawn buttons keep their own layout. Maximized windows
follow the existing rounding preference. Menus and panels keep their own rules.
The effect cannot fill transparent areas already cut out by an application or
another decoration. Transformed windows skip the extra decoration clip during
animations. Unload the effect to restore KWin's own frame styling.

For a title centered across the full window, choose **Mineral Glass Centered**
in System Settings → Window Decorations. It reserves the larger button group’s
width on both sides. Installing the package leaves your decoration selection alone.

![KWin shadow with the effect unloaded and the same window with Mineral Glass active](docs/frame-comparison.png)

![LabradoriteGL blue, green, orange and red at a fixed angle](docs/labradorite-offset.png)

KWin can only style surfaces that are translucent. An application with an
opaque background keeps its own look. The install does not select a global
Qt or GTK theme.

## Settings

- **Black OpalGL** is the material of a fresh install. Settings saved before
  the materials existed keep the classic glass they had.
- **Each material keeps its own tuning.** Switching material stores the glass
  values, geometry and parameters of the one you leave and brings back those of
  the one you pick. A material you have not tuned yet starts from what is on
  screen.
- **Reset to Default** restores the selected material only. The other
  materials, window rules, corner radii and calibration multipliers stay.

## Known limits

- The glass cannot recolour text drawn by panels and applications; that text
  belongs to the colour scheme. With **Match the color scheme to the material**
  on (the default), applying a light material such as Milky OpalGL switches the
  desktop to a light scheme, and a dark material switches it back to the scheme
  you had. It acts only when you press Apply. Desktop widgets always pick dark
  or light text from the material.
- Animated materials cost a repaint of each covered surface per update.

## Credits

Mineral Glass stands on other people's work. Thank you to:

- **Lester Cordero Murillo** for
  [macos-tahoe-liquid-kde](https://github.com/lestercorderomurillo/macos-tahoe-liquid-kde),
  the Plasma shell this effect and its settings module grew out of.
- **Jack Faith (jaxparrow07)** for
  [liquidglass-kde-widgets](https://github.com/jaxparrow07/liquidglass-kde-widgets),
  the source of Glass Text Clock and the other glass widgets. The Photos widget includes work by
  **RoxasYTB**.
- **vinceliuice** and the WhiteSur developers for
  [MacTahoe-gtk-theme](https://github.com/vinceliuice/MacTahoe-gtk-theme) (MIT) and
  [MacTahoe-icon-theme](https://github.com/vinceliuice/MacTahoe-icon-theme) (GPL-3.0), which the Mineral Glass Dark
  and Light GTK themes and icon sets are built from, by way of Lester Cordero Murillo's Liquid KDE edition.
- **Lucide** contributors for the [Lucide](https://lucide.dev) glyphs (ISC) on the new Mineral Glass app icons.
- **NASA Johnson Space Center** (Earth Science and Remote Sensing Unit) for the Great Exuma photograph used as the
  Mineral Glass wallpaper (public domain).
- **EliverLara** for [Tahoe Launcher](https://github.com/EliverLara/TahoeLauncher).
  The only customization is the Assle™ default icon. The launcher keeps its
  original authors, translations and licenses.
- **taj-ny** for
  [kwin-effects-forceblur](https://github.com/taj-ny/kwin-effects-forceblur)
  and **4v3ngR** for
  [kwin-effects-glass](https://github.com/4v3ngR/kwin-effects-glass), the
  forks of the Plasma blur effect that the compositor code builds on.
- **The KDE community** for KWin and its Blur effect. The original copyright
  headers (Fredrik Höglund, Cédric Borgese, Philipp Knechtges, Alex Nemeth,
  Vlad Zahorodnii and others) are kept in the source.
- **NaughtyDuk** for [liquidGL](https://github.com/naughtyduk/liquidGL), the
  basis of the LiquidGL material (MIT; terms are in
  `effect/shaders/liquid-material.glsl`).
- [FabGUI](https://github.com/TheAssFoundation/FabGUI) and
  [opalGL](https://github.com/TheAssFoundation/opalGL), where the opal, mineral,
  SlimeGL, RiptideGL and RetroGL shaders are developed and previewed in a browser.

See [NOTICE.md](NOTICE.md) for the exact upstream revisions.

## Contributing

Issues and pull requests are welcome.

- Say which Plasma, KWin and Qt versions, GPU and driver you tested on, and
  whether the session is Wayland or X11.
- A new material appends its key to `effect/materialmodels.h`; saved settings
  store keys, so existing entries keep their order. Shader code shared by KWin
  and the widgets must compile as GLSL 1.40, GLSL ES 3.00 and Vulkan-style
  GLSL 4.40.
- The SlimeGL, RiptideGL and RetroGL shader cores and `shared/retro-games.js`
  are shared with FabGUI. Change them there and copy the file, so both stay
  identical. `demo/sync-from-fabgui.sh` refreshes the demo's copies.
- The showcase loads the widget mesh, pane and text shaders directly from
  this tree. To refresh its cursor images, run `python -B demo/export-cursors.py`
  with the matching widget module installed. The exporter uses an isolated
  configuration for each sample. The seven-second KWin replay lives in
  `demo/kwin-trace.json`.
- LabradoriteGL uses `effect/shaders/crystal-plates.glsl` in KWin, widgets
  and both showcase renderers. Chapter I's `demo/mineralGL/mineral.glsl`
  includes that file, so merge upstream changes to this adapter manually.
- Keep upstream copyright headers and add yours to files you change.

## License

The project as a whole is GPL-3.0: the effect, settings module and widgets are
built on GPL code from KDE and the projects credited above, and stay under it.

The parts written for Mineral Glass alone are AGPL-3.0-or-later, as marked in
their headers: the SlimeGL, RiptideGL and RetroGL shader cores and their host
(`effect/shaders/slime.glsl`, `riptide.glsl`, `retro.glsl`,
`animated-material.glsl`), `effect/materialclock.h`, the RetroGL games and
runner under `shared/`, `install.sh` and the files under `demo/`. GPL-3 and
AGPL-3 are written to be combined; a build that includes these files carries
the AGPL's extra condition, that a modified version offered over a network
must offer its source. For a desktop effect that changes nothing in practice.

License texts: [LICENSE](LICENSE) (GPL-3.0), `licenses/AGPL-3.0.txt`, and
`licenses/GPL-2.0.txt` for imported KWin code under GPL-2.0-or-later. The
LiquidGL material carries NaughtyDuk's MIT notice. No Apple fonts, desktop
themes, launchers or installers are part of this project.

## GitHub metrics

[![TheAssFoundation GitHub metrics](https://raw.githubusercontent.com/TheAssFoundation/ass-reconnect/refs/heads/metrics/metrics.svg)](https://github.com/TheAssFoundation)
