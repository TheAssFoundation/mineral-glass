# Session Tracker — MineralGL

## Current build stage

**2026-12-21 — 0.5.0 candidate: Mineral Glass Dark and Light themes (Mesmerize-02), branch `mineral-glass-themes`, local only.** Imported the MacTahoe Liquid KDE look as Mineral Glass Dark/Light under `themes/` with `themes/tools/import.py`: GTK 2/3/4, Glass-Gray icon pair stripped to core contexts plus installed apps, Apple/Microsoft artwork removed, app icons redrawn as Lucide glyphs on glass tiles, Assle start button; Plasma global themes, colour schemes, Kvantum, Exuma wallpaper, COSMIC theme bundles baked by Mesmerize `mesmerize-theme bake`. Owner decisions: GTK3 window glass dark 100 / light 25 see-through (adjustable with `mineral-glass-transparency`), title buttons restyled to match Mineral Glass Centered. Fixed 4765c16's cursor regression (neutral arrow shrank ~10 % vs tilt poses; caught by check-mesh) by keeping the scale and adding a canvas pixel; `packaging/check-cursor-edges.py` now in check(): 0 of 651 images touch the edge. Plasma 6.8 writes global-theme values to `~/.config/kdedefaults` and reads title buttons only from `layoutdefaults` (moved there). `mineral-glass-plasma-follow` keeps Kvantum and GTK on the matching theme. Isolated tests: `validation/cosmic/theme-test.sh` (bubblewrap overlay of the package over /usr, private HOME/bus/dconf, libei clicks) passed COSMIC pick Dark → Light → mode flip → stock revert and Plasma stock/Dark/Light; real-settings guard untouched. Package from `packaging/PKGBUILD.in` built and checked; copy in `dist-local/`. Review `build/mg02/review.html`. Next: owner review, then signed v0.5.0 tag and AUR 0.5.0-1 (only after acceptance).

**2026-12-20 — Release 0.4.7.** Carry the reviewed LiquidGL and picker changes into the signed package. The Mesa sweep passed again. Next verify the package in private KWin and check real desktop surfaces and GPU timing separately.

**2026-12-20 — LiquidGL and the Material picker, local review.** Branch `liquid-picker` from 1c76920. Liquid strength previously applied twice and the edge fallback reversed travel. Apply strength once, soften travel within the capture, gate zero region in both hosts and default the Liquid bezel gain to 1. Existing saved gains remain active. The 16 px margin probe at 0.023 → 0.026 changed from 23.568 → 0 px to 4.459 → 4.919 px with gains 1 and 4. The eight-category picker keeps the flat 48-key model. XTest found outside cancellation broken and the offscreen test caught a two-pixel frame overflow. Both were fixed and retested. Two CTests, 71 cursor checks, the current shader sweep and the staged KCM passed. Private KWin tested 1× and 1.25×. See `build/review.html` for comparisons, recordings, commands and limits. From this checkout run `bash validation/inspect stage-521690`. No install or release. Next verify real Plasma containment, terminal, panel and menus, HDR and physical GPU timing. The text fixture injected a wallpaper source. Labradorite differed across window IDs. Preserve the existing desktop while reviewing.

**2026-12-19 — lower panes and control positions.** A four-pixel decoration inset left an abrupt transition at the bottom of GTK windows. Round the surface independently and share the outer clip with blur. Initial inward movement looked correct but Aurorae queued a layout reset. Clicking the new X minimized the test window. Block group signals during effect-owned moves to keep the hit area in place. Private Wayland KWin with Gently Blur Dark, stage-228345, radii 0/30/100, two CTests and 71 cursor checks passed. Qt fixture closed at 1251,129 with radius 100. See build/stage-228345.png and build/preview-click-stage-228345-100.log. Large radii clip app content. Next check other decorations, scaling and live performance before release.

**2026-12-19 — 0.4.5 Mineral Kite.** Removed automatic angle return. Fixed orientation by default, optional steering holds the last heading. Facet banking and idle glints remain. KCM Mouse tab loaded offscreen, default unchecked and both settings saved and reloaded. AppStream and 24-direction motion checks passed, as did 71 cursor checks. Virtual KWin initially hid its test pointer. After showing it in the private test compositor, images taken 1.6 seconds apart after rightward movement were byte-identical within each mode. No test driver ships. Next verify signed package. Physical mouse feel, drag behavior in specific apps and performance remain for live review.

**2026-12-19 — 0.4.4 frame and spectral controls.** Based on public d2bccda, separate from the diverged local main. KWin 6.8 window containers and shadows now follow the effect. Initial private preview left square decoration corners. Added cached device-region clipping for static frames. Virtual KWin loaded the staged plugin, 12 and 32 px settings produced different contours, Breeze shadow bounds shrank from 1248×886 to 1136×774 and returned on unload. Optional Mineral Glass Centered rendered the title centered with right controls. Captured static LabradoriteGL offsets 0, 0.50, 0.85 and 1. AppStream and cursor checks passed. Next verify signed release and AUR. No host changes, animation performance, fractional scaling and other decorations remain unqualified.

**2026-12-17: 0.4.3 preflight passed; waiting for maintainer signature.**
Public GitHub main is `0f2a8394e8d1cd4af28fe1b3abc4ccc4d5b20c5c`.
After 180 ms without input the Kite takes the shortest arc back at a
constant rate for 1000 ms. Steering, speed, bank and idle wiggle use shorter
time-based blends. Tested 24 directions at 30/60/120/144/240 Hz, eight
return checkpoints, interruption, angle wrap, delayed frame and idle settle.
Archive-based makepkg preflight passed CTest, 15 widgets, launcher and
71 cursor files. Local AUR commit `4dc9cb7` awaits signed `v0.4.3` on the
exact public commit. Next: verify fingerprint and commit, push tag, build
from signed source, then publish and verify AUR (SSH identity `~/.ssh/aur`).

**2026-12-17: GitHub main updated to `601b8ad`, interactive preview launched.**
Verified the remote commit and both local test plugin paths in windowed KWin.
`python3 build/kite-test/preview.py` opens a private session; Space toggles
its sweep, Esc exits. Host sweep remains off. Final translucent 4K test:
200 paints in 10 s versus 423 installed. Next: desktop feedback before
packaging. The installed and AUR release is still 0.4.2-1.

**2026-12-17: Local Labradorite sweep and live Kite test, KWin 6.8.4.**

Branch `test/labradorite-kite-20261217`, based on `8c34794`. No installation
or publication. `build/kite-test/` holds the three test plugins, `review.html`
with embedded motion clips and `receipt.json` with binary hashes and timing.

- KWin combines painted glass regions and deferred backdrop work at one
  sweep deadline. 0.25× and 0.5× use 20 Hz, faster passes use 30 Hz.
  Both KWin and Qt Quick skip missed ticks without losing the elapsed time.
  After an 825 ms stall at 0.5× the signed release clock reached 0.7163,
  this build 0.8697 (continuous target 0.8740). Qt Quick restored 0.7000
  and stopped after Play sweep was disabled.
- The arrow rotates around the native tip and banks. A cursor-sized GPU
  backdrop copy feeds the live lens. Idle motion stops between glints.
  Captured a four-direction path, settling, displaced moving stripe and
  idle burst in private virtual KWin. The static scene had 8.2 s without
  paints before the idle glint. Shake still uses KDE's magnified item.
- The first test client was opaque. Replaced it with an alpha-buffer
  client. The timer-only change still produced bursts at display rate;
  folding pending backdrop damage into the sweep stabilized the prototype
  at 199 paints in 10 s, compared with 423 for the installed release.
- Next for a desktop trial: verify long-session hitches with video wallpaper,
  hardware cursor, drag/Shake Cursor and mixed output scaling. Desktop
  stalls were not reliably reproducible in the isolated test.

**2026-12-17: LabradoriteGL blue fire and sweep shipped in [mineral-glass 0.4.2-1](https://aur.archlinux.org/packages/mineral-glass).**
The maintainer signed [v0.4.2](https://github.com/TheAssFoundation/mineral-glass/tree/v0.4.2)
on `73c05ddf063d6af62080db23fd9a4ed3dde987a6`, the current public `main`.
No additional changes were staged. The public AUR commit is `486839a`.
Git and makepkg verified the tag against the pinned certificate, and the
standalone installer's `--check` recognized the signed update. GitHub's API
reported `unknown_key`. The empty keyring, wrong pin and unsigned mirror
checks all rejected untrusted inputs.

- Rebuilt from the public tag. The 465 source files matched preflight.
  The only binary differences were Qt resource timestamps and GNU build IDs.
  The existing AutoMoc and deprecated KConfig sync warnings remain.
- AppStream, 15 glass widgets, Tahoe Launcher, eight cursor sizes, animated
  cursors and the installed-file checks passed. Upgrading from 0.4.1-1,
  removing and installing afresh in a private pacman root verified 739 paths
  with zero changes. The AUR snapshot and fresh clone matched the recipe.
- In a private Wayland session the extracted Vulkan widget rendered 120
  distinct frames in 124 samples at 55% mesh depth. At 4× the cycle took
  2.26 seconds. Disabling Play sweep restored the exact manual image.
- Local package and receipt: `build/0.4.2-1/`. Next: install with
  `paru -S aur/mineral-glass`, log out and back in to load the new plugins,
  then select **LabradoriteGL → Play sweep** in Mineral Glass Settings.

**2026-12-16: Looping LabradoriteGL sweep for the desktop and showcase.**
The owner approved the blue-fire redesign, pushed to `main` at `9b6ca6e`.
The new **Play sweep** switch is off by default. A sweep starts at the
selected view angle, loops through both extremes and returns to the saved
angle when switched off. **Sweep speed** runs from 0.25× to 4×, with a
nine-second cycle at 1×. Only the angle changes; the same stone stays put.

- Built the settings module, KWin Wayland effect and Plasma widget module.
  Checked the settings module in an isolated profile: old settings default
  to off at 1×, controls appear only for LabradoriteGL, saving and switching
  materials retain both values, and Reset restores just the selected material.
- Verified the built effect by its build ID in an isolated KWin 6.8.4
  Wayland session. With a stationary translucent window, the glass produced
  161 distinct samples in 5.36 s at 4× and a measured 2.24 s period. A
  change to 0.25× slowed the flashes. Turning the sweep off restored the
  original sample and stopped the repaint loop.
- Qt Quick Vulkan with 55% mesh depth: measured a 2.24 s cycle at 4×.
  Live speed changes kept the sweep moving. Disabling it stopped the timer
  and restored the original pixels at +0.60.
- Chapter I: the LabradoriteGL close-up uses the existing frame loop.
  At 4×, successive upward zero crossings were 2.27 s apart. Checked
  pause/resume, manual scrubbing, keyboard control, restoring the original
  angle, returning to the grid, all 47 tiles and widths from 320 to 1366 px.
- Next: the owner will package the desktop build. The current AUR package
  and signed release are still 0.4.1.

**2026-12-16: LabradoriteGL blue-fire redesign, approved and published.**
Branch `preview/labradorite-blue-fire-20261216` starts at `e012804`.
The old flash followed smooth noise and disappeared across the flat
interior at view angle +0.60. The revised shader uses the existing
geological cell search, Jade/Patina grain helpers, chipped seams, parallel
twins and a different reflection angle for each plate. KWin now sends
the stable per-window seed for Labradorite. The One Pane, the Plasma
widget and Chapter I all use the same `crystal-plates.glsl`. Open
LabradoriteGL in Chapter I to try the View angle slider.

- Built the KWin Wayland plugin and Qt Quick module. Validated the core
  fragment shader and both widget material paths, including SPIR-V.
  Rendered KWin's core vertex and fragment shaders offscreen on an RX
  9070 XT: repeated views matched; changing the seed changed the stone.
  160 draws at 900 × 540 averaged 0.087 ms before and 0.145 ms after.
  This is an isolated shader measurement, not compositor performance.
- Checked offscreen Vulkan widget renders at 1800 × 1080, straight on
  and at +0.60, using a private dark profile. The first and last of
  15 grabs matched for each view. Verified 55% mesh depth separately.
- Chromium/WebGL 2: all 47 tiles loaded. With motion paused, the
  41 angle stops from −1 to +1 produced distinct close-ups, and returning
  to zero restored the original frame. Checked the phone-width controls
  and Jade and Patina tiles against the baseline.
- The owner approved the paired widget, KWin and showcase review and
  requested a looping version of its sweep control.

**2026-12-16: All-in-one [desktop showcase](https://theassfoundation.github.io/mineral-glass/demo/)
for the signed 0.4.1 package.** Public baseline `538b9a8`. Documentation
and GitHub Pages only. The README now links one 9.92-second LiquidGL
animation to the combined desktop and lists the exact Plasma names and
mesh controls of the 15 glass widgets. Checked against the installed AUR
metadata and QML bindings.

- Fixed the WebGL compile failure from missing `meshInfo` and
  `meshPosition`. Feed the widget's mesh vertex shader a resizable grid;
  use the pane and text entry points with the same shared optics. The
  browser supplies the local clock mask, distance field and wallpaper.
- Integrated the 906-sample KWin trace and all 47 roles. The eight
  lossless sheets include every rocking pose and both 12-frame animations.
  Validated all 81 Sapphire sprites, hotspots and delays against the
  packaged Xcursors and coverage across all eight sheets.
- Tested in Chromium on Linux/Vulkan: distinct clock, pointer and dock
  output for every finish, four mesh settings, minute rollover, motion
  pause, scrub, live spring and centered press, 4× replay and shrink,
  12 progress frames, 47 material tiles and reduced motion. Checked
  widths from 320 to 1440 CSS pixels. Measured 48 cursor updates in 1.61 s
  at 1440 × 1050. With WebGL 2 deliberately unavailable the page labels
  the plain clock and keeps the cursor gallery usable.
- Next: refresh the sprite sheets when the baker or cursor geometry
  changes. For desktop verification, check the packaged KWin plugin
  after a fresh Plasma login.

**2026-12-16: [Mineral Glass 0.4.1](https://github.com/TheAssFoundation/mineral-glass/releases/tag/v0.4.1)
published on GitHub and [the AUR](https://aur.archlinux.org/packages/mineral-glass).**
Based on public `934b2e8` (the
unsigned `v0.4.0` tag). The `cursor/` tree is the tested MineralCursorGL
implementation from `c0e8ee8`: 47 roles, eight sizes, material sync on
Apply, bottom-pivot movement and native Shake Cursor support. The Glass
Text Clock on this base already matches the desktop copy. The existing
effect, settings, material shaders and widget rendering code are unchanged.

- Imported EliverLara's Tahoe Launcher at `cd16bce` with its licenses.
  Compared all 49 files with the clone. Only the four default icon references
  differ; the additional Assle PNG is a scaled, padded copy of the supplied
  logo. The launcher retains its package ID and custom icon support.
- Added the public release certificate and pinned its fingerprint in the
  installer. The separate AUR recipe builds the Wayland cursor and verifies
  the tag with `makepkg`. See [the release procedure](docs/releasing.md).
- Tested a checksummed archive of `c2a8b34` with the AUR build, check and package
  functions. AppStream, all 15 glass widgets, Tahoe Launcher, 8 cursor sizes
  and both animation loops passed. KDE found both applets in the extracted
  package. The icon matched at 1:1 and resolved at six HiDPI sizes. The
  extracted Qt Quick module rendered a Vulkan texture and the resulting
  183 cursor names matched the active theme byte-for-byte. The existing
  effect's AutoMoc and deprecated KConfig sync warnings remain. Both the
  installer and makepkg rejected unsigned `v0.4.0` as intended.
- The maintainer selected a dedicated Mineral Glass Releases key ending in
  `600288FE` before the first signed tag. Updated `KEYS.asc`, the installer,
  release instructions and the AUR recipe to use this certificate.
- The maintainer signed tag `v0.4.1` (`f23c9c8`) on tested commit `81dba91`.
  Git verified the tag against `KEYS.asc` in a fresh keyring. The standalone
  installer identified the signed update in check-only mode. `makepkg`
  accepted the signature and rejected an empty keyring, the wrong pinned
  fingerprint and the unsigned previous version.
- Published `mineral-glass 0.4.1-1` at AUR commit `cf2b7c7`. Built from the
  public signed tag, extracted the package and confirmed all 183 cursor
  names matched the desktop using the packaged Vulkan widget module.
  The AUR clone and snapshot matched the tested recipe, `.SRCINFO` and
  public key byte for byte. The package page lists the new version.
- Next: when switching from the test package, check the packaged plugin
  after a normal Plasma login with any test-only per-user overrides removed.

**2026-12-12: Mineral Glass Settings tray highlight.** The applet centers its
existing themed button background in a square sized to the shorter tray
dimension, so a tall or wide cell does not stretch the highlight past the
icon. QML lint and an isolated Plasma applet smoke test passed. Qt Quick tests
verified centered geometry in tall, wide, and square cells, and that a press
outside the highlight still activates the full button. System installation
was not changed. At the owner's request, installed the updated QML applet as
a user-local package and recreated only its live tray instance (228 → 229);
the other 16 tray entries kept their order. Remove the user override after
a later system install ships the same fix so it does not shadow future updates.

**2026-12-11: Automatic updates in the settings module, off by default; tray shortcut on install (built, not installed).**
`install.sh` always writes the `mineralgl-update` timer and service but leaves the timer off; `MINERALGL_AUTO_UPDATE=1`
turns it on, `=0` turns it off; an update run never changes the choice. The settings module has an "Automatic
updates" checkbox under Material (Glass tab): reads `systemctl --user is-enabled`, enables/disables the timer on
Apply, greyed out when there is no timer (hand-built install). First interactive install adds `org.mineralgl.settings`
to the system tray's `extraItems` through plasmashell scripting, once (`$XDG_STATE_HOME/mineralGL/tray-offered`), and
not when the tray lists it as known but not shown (removed by the user); `MINERALGL_TRAY=0` skips it.
Verified: KCM loaded headless in a harness: greyed out without a timer; with a dummy timer, tick + Apply -> enabled,
untick + Apply -> disabled, reload shows the real state; kwinrc and kdeglobals byte-identical afterwards. Tray step on
the live session: "already there" without changes; after removing the entry it re-added it live (applet created),
config restored to the exact original afterwards. Installer on/off logic checked in six cases with systemctl stubbed.
Not done: full curl install on a fresh account. Installing this build needs `sudo cmake --install build`.

**2026-12-09: Backdrop refresh limit (built, not installed).** New setting
`BackdropRefreshRate` (Settings > Glass > Surface > "Backdrop refresh", 0 =
every frame, otherwise frames per second). Between refreshes a glass surface
is redrawn from the backdrop capture and blur it already holds, so a backdrop
that changes every frame (a 4K 60 fps video wallpaper) costs one capture and
one Kawase chain per interval instead of per frame. A surface that moved,
resized or wobbles refreshes at once; damage that arrives between refreshes is
remembered and read by one trailing repaint, so a backdrop that stops changing
ends on its final picture.
- Why: on the user's desktop the video wallpaper under glass measured 65 W /
  38% GPU busy, 56 W with the video paused, 44 W with the effect unloaded
  (RX 9070 XT, 4K at 120 Hz, 7 s averages). KWin's GPU time is not readable
  by system monitors, so the load shows under no process.
- Files: `effect/glass.kcfg`, `effect/kcm/config.ui`, `effect/effect.h`
  (`BlurRenderData::captureTimer/captureRect/pendingBackdrop`,
  `BlurEffectData::backdropScheduled`, `m_backdropInterval`), `effect/effect.cpp`
  (step 4 of `blur()` and the Kawase gate).
- Checked: builds against KWin 6.8.4; private `kwin_wayland --virtual` session
  with an animated window under a translucent one stays up at 30 fps and at
  every-frame, including a live `reconfigureEffect`. Build and test script:
  `/mnt/3cf44198-70dd-40b7-9bf2-47ee244f4c4f/AgentScratch/runs/2026-12-09-mineralgl-build`
  (`smoke.py`).
- Not yet measured in the real session (needs installing to /usr), and the
  X11 branch is compiled only on X11 builds. Uncommitted.
- Next: install, set e.g. 30 fps, measure GPU power with the video playing
  (`AgentScratch/helpers/gpuwho.py`), check how the lower backdrop rate looks.

Shown to users as **Mineral Glass** (effect name, settings shortcut, installer
messages, README). Identifiers, paths and the repository URL still say
mineralGL/liquidglass so saved settings and installs keep working. Black OpalGL
is the fresh-install material; each material keeps its own tuning
(`materials` in the stored profile); Reset to Default restores the selected
material only. Checked with a settings-module test against a private config.
Not yet seen in a logged-in session. Next: per-material factory defaults pass.


JadeGL and PatinaGL use the rebuilt material block shared with FabGUI, with
their 32 parameters in the settings module (number fields) and a per-window
seed. Built; the KWin fragment validates; rendered through the widget module
(`docs/jade-patina-widget-test.jpg`). Not installed, not pushed: needs
`sudo cmake --install build` and a look on real surfaces.


Branch `kde-theme` is the new repository layout: the KDE project at the root,
a new demo under `demo/` showing all 15 materials, `install.sh` (curl
installer, updater and daily user timer) and the approved README. Not pushed.

Verified: clean-clone build through `install.sh` in dry-run mode; the demo in
Chromium with no console errors; all three animated materials in the widget
module. Not verified: the KWin path (needs install and a fresh login), the
installer's privileged install step and the timer, SlimeGL eye roaming on the
dock. Build directory is now `build/`, not `build/kde`.

Before pushing: reboot, check the KWin surfaces, then push `kde-theme` to
`main` and enable GitHub Pages for `demo/` if it is not already on.

Milky Opal text: widgets take their ink from the material regardless of
Adaptive Contrast, and the settings module has "Match the color scheme to the
material" (kwinrc `MatchColorScheme`, default on, acts only on Apply). It runs
`mac-tahoe-theme-switch light|dark` when present, otherwise
`plasma-apply-colorscheme`, and remembers the scheme it leaves
(`SchemeBeforeDark` / `SchemeBeforeLight`) to restore it later. Built, not yet
exercised.

## Earlier stage

Branch `kde-theme` (local, not pushed, not installed) adds three animated
materials to the KDE build: SlimeGL (model 13), RiptideGL (14) and RetroGL (15).
They share FabGUI's shader cores, a host clock with a capped repaint loop in
the KWin effect, and a ticking singleton in the widget module. RetroGL's games
are `shared/retro-games.js`, run by QJSEngine. The build succeeds; the KWin
fragment shader validates as GLSL 1.40; all three rendered and animated through
the built widget module (`docs/*-test.jpg`). The KWin path has not been run:
installing needs `sudo cmake --install build/kde` and a fresh login.
`README.draft.md` is the proposed repository README, awaiting approval.

Open: Milky Opal text contrast (needs a decision on switching the colour
scheme), eye position on the dock, real toggles and dropdowns in the settings
module (switches are 0/1 number fields for now).

## Previous stage

The standalone KDE build now includes RubyGL under **mineralGL Settings →
Glass → Material**. It was rebuilt and installed under `/usr` without
publishing the local `kde/` source or changing `kwinrc`. The installed settings
module contains RubyGL; the current KWin process retained its previous binary
after a normal effect reload, so a fresh Plasma login is needed before applying
the new material.

The standalone native settings module preserved a legacy Sapphire selection and
saved/reopened all five RubyGL controls. An isolated KWin 6.8.3 Wayland run
rendered RubyGL on the RX 9070 XT. The staged upgrade contains the same tray
applet ID and the matching shared widget renderer.

RubyGL is profile `8` in the shared shader, WebGL demo, and Qt Quick package.
SapphireGL and RubyGL expose independent grain size, size randomness,
view-dependent iridescence, and embedded inclusions. RubyGL adds transparency.
WebGL pixels were verified at default and extreme settings on the RX 9070 XT
through FabGUI; the Qt shader pack was rebuilt.

The standalone KDE build is installed under `/usr`. The effect, settings
module, widget renderer and applets were rebuilt against KWin 6.8.3 on CachyOS.
The desktop session needs a sign-out and sign-in to load the new modules.

Eight mineral profiles are implemented in one shader for Qt Quick and GLSL hosts.
AmberGL now uses seeded fossil inclusions and two virtual depth layers.
The WebGL demo compares all eight profiles in one interactive page.

## What was done

- Corrected the install instructions to use absolute checkout and build paths.
  Installed the build with administrator authentication, verified the effect's
  build ID against the installed module, checked all manifest files and confirmed
  Plasma can discover the `org.mineralgl.settings` tray applet.
- Archived the previous system installation files in
  `/var/tmp/mineralgl-system.aYklGO` and moved the five older user-local widget
  copies to `~/.local/state/mineralGL/widget-backup.ONmAis` so Plasma can use the
  new system packages. Existing Plasma settings and applet IDs are preserved.
- Added the native **mineralGL** Desktop Effects entry and the
  **mineralGL Settings** tray shortcut. A private Plasma session discovered and
  enabled the shortcut through the system tray. The KCM loaded via `kcmshell6`;
  its Apply/reopen probe persisted highlight width 9% and intensity 0.65.
- Moved the desktop build into `kde/` with compositor, settings, shared widget
  renderer and 16 applets. The package keeps upstream attribution, installs
  no desktop theme or edition installer, and preserves existing applet IDs
  and material settings.
- KWin and Qt Quick share the proportional rim, blur settings and optical
  finish. Qt Quick reads the same profile for gradient, grain, tint,
  refraction, color and coverage. All applets loaded in private Plasma.
  Live profile changes rendered in the widget probe. Highlight A/B captures
  changed 93,808 pixels inside the native Plasma launcher and 18,196 pixels
  inside a translucent GTK 4 popup.
- Local evidence: [widget off](build/widget-check/widget-off.png) /
  [on](build/widget-check/widget-on.png), [Plasma launcher off](build/menu-check/plasma-menu-off.png) /
  [on](build/menu-check/plasma-menu-on.png), [GTK popup off](build/menu-check/gtk-menu-off.png) /
  [on](build/menu-check/gtk-menu-on.png).
- Replaced AmberGL's specks with twigs, rare segmented insects, angular chips,
  refractive bubbles, leaves, and fibers. Added density (including Off), size,
  and depth controls to its Qt component and the FabGUI Glass pane. Adjusted
  the honey/cognac substrate and its luminance compression for white UI text.
- Rebuilt the QSB, validated SPIR-V, and checked the new Qt material with
  frozen frames, density Off, size/depth changes, refraction, and angle-dependent
  parallax that disappears at zero inclusion depth.
  The GPU measured 0.093 ms off, 0.136 ms default, and 0.163 ms at maximum
  settings for the isolated 1080p material draw on an RX 9070 XT.
- Built JadeGL, PatinaGL, SapphireGL, AmberGL, LabradoriteGL, ObsidianGL,
  FluoriteGL, and AgateGL with shared refraction and distinct optical structures.
- Added the native QML component, compiled QSB, and per-mineral demo commands.
  Captured all eight profiles and line motion in Qt Quick Vulkan; QML lint and
  SPIR-V validation passed.
- Integrated MineralGL into FabGUI's Glass picker. Chromium verified all eight
  choices, shader reuse, contrast handling, preset restoration, and persistence.
  Measured 0.078–0.102 ms per 1080p draw on an RX 9070 XT, without presentation.
- Prepared the standalone source, preview, and compiled shader pack for the
  initial GitHub repository.
- Added a README animation and a browser demo with a shared live backdrop,
  a close-up picker, and the production GLSL and profile IDs.

## Next steps

- After signing back in, verify the installed effect renders in the live KWin
  session and enable the settings shortcut in the System Tray if desired.
- Check performance and appearance on additional GPUs and Qt rendering backends.
# AUR packaging: 0.2.0

Added `MINERALGL_PACKAGE_MANAGED` for the AUR build. It removes the updater
control and its systemd calls from the settings module. Packaged installs
write a marker that blocks the standalone installer and older updater builds
from overwriting package-owned files. Checked both guards with a temporary
install prefix. The Wayland effect, settings module, Qt Quick module and
applets staged successfully; the AppStream test passed.

Published `v0.2.0` at source commit `08e7fb2` and pushed AUR package
`mineral-glass` `0.2.0-1` at AUR commit `523c771`. The final `makepkg` build
passed with dependency checks enabled. An offscreen load of its installed
settings module found all 16 materials and no automatic-update control. The
existing desktop was left installed as-is; its legacy update timer was already
disabled. Next: verify a normal Plasma sign-in after migrating to the package.

# AUR packaging: 0.3.0

Released `v0.3.0` at source commit `6ed3148` (geological materials and gem
cuts). Pushed AUR package `mineral-glass` `0.3.0-1` at AUR commit `fd688c2`;
only `PKGBUILD` and `.SRCINFO` were committed. The source tarball's sha256
matches the PKGBUILD, and `.SRCINFO` matches `makepkg --printsrcinfo`. The
build passed `check()`, and the owner installed `mineral-glass-0.3.0-1` with
pacman. Deleted the GitHub branch `release-0.3.0`, which pointed at the same
commit as `main`. Next: verify the 0.3.0 effect and the new materials in a
live Plasma Wayland session.

# Showcase: all 47 materials (uncommitted)

`demo/` rebuilt as a themed showcase ("One theme to rule them all"). Chapter I
keeps FabGUI's renderer for the original fifteen. The One Pane (cycles every
static material and every gem cut) and chapters II–IV (gemstones, natural
glasses, rocks) use `demo/mineralGL/shared-glass.js`, which compiles
`widgets/common/shaders/liquidglass.frag` with `widgets/wallpaper-material.glsl`
and `effect/shaders/*.glsl` as WebGL 2, fetched from the repository root. So the
page must be served from the root (GitHub Pages does; locally
`python -m http.server` in the checkout, then open `/demo/`). Uniform packing
mirrors `shaderSettings()` in `demo/mineralGL/shared-materials.js`.
`effect/shaders/gem-cut.glsl`: three `?:` on structs replaced by if/else
(GLSL ES rejects them); same result in KWin and Qt, needs a rebuild to ship.
Checked in headless Chrome (SwiftShader): shader compiles, all 44 shared tiles
and the cut field render, no console errors. Not checked on a real GPU.

2026-12-19 — Release 0.4.6. Staged rebuild passed. Verify signed AUR build and click target in virtual KWin before publishing the recipe.
