<img width="1312" height="1199" alt="Glossy Peach Icon and Assle™ Logo" src="https://github.com/user-attachments/assets/203e987f-dd53-44a1-8b54-3d8dac9344ff" />
# Mineral Glass

A glass and mineral desktop theme for KDE Plasma 6. One KWin effect draws the
material behind translucent windows, panels, menus and popups; a matching Qt
Quick module draws the same material on desktop widgets. Pick a material once
and every surface follows it.

[![Fifteen Mineral Glass materials refracting the same moving backdrop](docs/demo.jpg)](https://theassfoundation.github.io/mineral-glass/demo/)

**[Open the live demo ↗](https://theassfoundation.github.io/mineral-glass/demo/)** · every material rendered in your browser by the
same shader code the desktop uses. Click one for a close-up. It needs WebGL 2.

## MineralCursorGL, Glass Text Clock and Tahoe Launcher

The `mineral-glass` Arch package includes all three from 0.4.1. Log out and
back in after installing, then choose the parts you want:

- **MineralCursorGL**: select it under **System Settings → Cursors**. Enable
  **Mineral Kite Tilt** in Desktop Effects for motion. To follow your Mineral
  Glass material, run `systemctl --user enable --now mineral-kite.service`.
  Pick a material in Mineral Glass Settings and click **Apply**.
- **Glass Text Clock**: choose **Add Widgets → Glass Text Clock**. The day
  and time use the live material. Existing clocks keep their settings.
- **Tahoe Launcher**: choose **Add Widgets → Tahoe Launcher**. The default
  button is the Assle™ logo. If you already chose a custom image, use
  **Clear Icon** in the launcher's settings to return to the default.

The cursor tip trails fast movements by up to 9°, springs back and centers
on press for accurate clicks and drags. KDE's **Shake Cursor** controls
enlargement and shrinking. The enlarged arrow keeps its material and motion.
Applications that draw their own pointers control their own motion.

The optional user service samples the same `LiquidGlass` shader as the
widgets, using Qt Quick Vulkan on a fixed backdrop. It takes one frame per
Apply, even for animated materials. Mesa EGL maps the texture onto 47 cursor
shapes at eight sizes, including animated wait and progress rings. The theme
keeps its `MineralKiteMesh` ID. Unknown shapes fall back to Breeze.

To stop following Apply, run `systemctl --user disable --now mineral-kite.service`.
The last material stays in use. To restore the packaged Sapphire cursors,
move the generated `MineralKiteMesh` symlinks out of `~/.local/share/icons`
and `~/.icons`, then reselect the theme.

### Testing a checkout on Arch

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

Open a glass widget's Appearance page (Glass on Liquid System Load). Try
**Mesh depth 55%** and **Tessellation 4**. Drag a corner, then compare levels
1 and 8. The higher levels add smaller triangles. Depth zero restores the
flat two-triangle surface. These settings are per instance and independent
of the global Gem cut. All 15 glass widgets are included.

The widget shader builds relief on a resizable grid, capped at 128 cells
per axis, and lights the triangle normals. Text masks and click targets stay
in the original plane. Static materials need no animation timer for this.

To change the fallback gem, use `KITE_GEM=amethyst ./package-mesh.sh --install`.
The other options are `sapphire` (default), `tourmaline` and `sunstone`.

To update, run `git pull --ff-only && ./package-mesh.sh --install` from
this checkout. Rebuild after KWin ABI changes. To go back, disable the tilt
effect, select Breeze cursors, reinstall `mineral-glass` from the AUR with
`paru -S mineral-glass`, and log out and back in.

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
| LabradoriteGL | Directional spectral flash in dark slate |
| ObsidianGL | Dark volcanic glass with a polished rim |
| FluoriteGL | Lavender, mint and blue strata |
| AgateGL | Curved ivory and honey bands |
| SlimeGL (animated) | Swirling ectoplasm with drips, bubbles and a pair of eyes that wander along the dock |
| RiptideGL (animated) | Ocean surface with waves, caustics, foam, wildlife and weather |
| RetroGL (animated) | Eight miniature games that play themselves, with 1-bit or 2-bit palettes and CRT effects |
| DiamondGL, EmeraldGL, AmethystGL, AquamarineGL, TopazGL, GarnetGL, TourmalineGL, AlexandriteGL, CitrineGL, QuartzGL, Rose QuartzGL, Smoky QuartzGL | Gemstones with their own refractive index, dispersion, colour zoning and inclusions; alexandrite shifts colour with the backdrop |
| Snowflake ObsidianGL, Rainbow ObsidianGL, MoldaviteGL, TektiteGL, Libyan Desert GlassGL, PumiceGL | Natural glasses: flakes, iridescent sheen, bubbles, sculpted surfaces and frothy vesicles |
| GraniteGL, MarbleGL, BasaltGL, SlateGL, SandstoneGL, TravertineGL, OnyxGL, MalachiteGL, Lapis LazuliGL, Tiger EyeGL, JasperGL, GeodeGL, PyriteGL, BismuthGL | Rocks and minerals built from grains, veins, bands, cleavage, crystals and metallic lustre |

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
- **Live demo** (`demo/`): a static page that renders every material with
  WebGL 2.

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
  for SlimeGL, RiptideGL and RetroGL.
- **Apply** updates KWin surfaces and every desktop widget.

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
