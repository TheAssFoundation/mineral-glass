# File tree

```text
mineralGL/
├── validation/
│   ├── CMakeLists.txt       Build the standalone Qt fixture
│   ├── main.cpp             Exercise KCM navigation, profiles, packing and grid panes
│   ├── inspect              Run the staged KCM with a temporary home and session bus
│   ├── preview              Capture private Wayland KWin and Qt Quick comparisons
│   ├── Widget.qml           Textured wallpaper and glass text fixture
│   ├── probe.py             Check the current Liquid shader against Qt-packed values
│   └── cosmic/
│       ├── theme-test.sh    Private nested COSMIC (and nested Plasma) run of an extracted package, overlaid on /usr
│       └── eiclick.c        libei pointer, button and wheel for a nested cosmic-comp on a private bus
├── themes/                  Mineral Glass Dark and Light: data built by tools/import.py, installed by CMakeLists.txt
│   ├── CMakeLists.txt       Install rules (GTK, icons, Plasma, Kvantum, wallpaper, COSMIC bundles, tools)
│   ├── import-report.json   File counts of the last import
│   ├── gtk/                 Mineral-Glass-Dark/-Light GTK 2/3/4 themes and MODIFICATIONS.md
│   ├── icons/               Mineral-Glass-Icons-Dark/-Light and their hidden base sets
│   ├── plasma/              Global themes org.mineralglass.dark/.light and Plasma styles
│   ├── color-schemes/       MineralGlassDark/Light.colors
│   ├── Kvantum/             MineralGlass and MineralGlassDark Kvantum themes
│   ├── wallpapers/          Mineral-Glass-Exuma (NASA, public domain), day and night
│   ├── cosmic/              spec-dark/light.json and the baked COSMIC theme bundles
│   ├── mineral-glass-plasma-follow.desktop.in  Plasma autostart for the follower
│   ├── mineral-glass-transparency.desktop      App menu entry for the transparency window
│   └── tools/
│       ├── import.py        One-time maintainer import from the owner's MacTahoe copies (renames, strips, redraws)
│       ├── glass_icons.py   Glass tile app icons with Lucide glyphs
│       ├── trace_mask.py    Trace the Assle mark into a symbolic SVG
│       ├── titlebuttons.py  GTK title bar buttons matching Mineral Glass Centered
│       ├── plasma-follow.py Keep Kvantum and GTK on the matching Mineral Glass theme in Plasma
│       └── transparency.py  mineral-glass-transparency: GTK3 window glass per mode
├── docs/kite-mouse.png       Mouse tab with rotation disabled
├── docs/kite-hold.png        Private KWin settling and holding comparison
├── decoration/metadata.json     Optional KWin decoration identity
├── decoration/contents/ui/main.qml  Native controls and centered title
├── docs/frame-comparison.png    Private KWin shadow and rounding comparison
├── docs/labradorite-offset.png  Four desktop spectral offsets at one angle
├── README.md                Materials, install and update, credits, contributing
├── NOTICE.md                Upstream sources and revisions
├── KEYS.asc                 Public OpenPGP certificate for signed release tags
├── LICENSE                  GNU GPL v3
├── licenses/                GPL-2.0 (imported KWin code), AGPL-3.0, MIT (MacTahoe GTK), ISC (Lucide), MacTahoe Liquid KDE notice
├── SESSION.md               Development and validation notes
├── FILETREE.md              This file
├── build/0.4.3-1/preflight/ Archive-based build checks (ignored by Git)
│   ├── preview.py           Isolated smooth-return preview launcher
│   ├── mineralkite.so       Timed steering and return test plugin
│   ├── liquidglass.so       Matched sweep and glass effect
│   ├── libmineralglwidgets.so  Matched Qt Quick widgets
│   ├── receipt.json         Plugin hashes and motion test results
│   └── preflight.log        makepkg build and checks
├── build/kite-test/         Local KWin 6.8.4 comparison (ignored by Git)
│   ├── preview.py           Interactive nested Wayland preview with private sweep settings
│   ├── review.html          Embedded sweep, cursor motion, refraction and timing evidence
│   ├── receipt.json         Binary hashes and compositor paint timestamps
│   ├── liquidglass.so       Desktop sweep test plugin
│   ├── libmineralglwidgets.so  Qt Quick sweep test module
│   └── mineralkite.so       Live refracting cursor test plugin
├── build/0.4.2-1/           Local release output (ignored by Git)
│   ├── mineral-glass-0.4.2-1-x86_64.pkg.tar.zst  Arch build from the signed tag
│   └── receipt.json         Source, package, signature, Vulkan and publication checks
├── install.sh               Installer and updater (curl one-liner, daily timer off by default, tray shortcut)
├── package-mesh.sh          Export this commit and build the Arch test package
├── packaging/               PKGBUILD template, widget and cursor checks (check-mesh.py, check-cursor-edges.py)
├── cursor/                  MineralCursorGL (MineralKiteMesh on disk)
│   ├── CMakeLists.txt       Build cursors; separately install KiteEffect and KiteSync
│   ├── main.cpp             KWin direction, bank, idle glint, heading retention and Shake Cursor
│   ├── lens.h               Cursor-sized GPU backdrop copy, rotated gem, refraction and glint
│   ├── motion.h             Optional steering, facet rocking and stable heading
│   ├── motion_test.cpp      Direction, stop, reset and idle checks for both modes
│   ├── metadata.json        Mineral Kite Tilt desktop effect metadata
│   ├── bake.py              Bottom-pivot projection, EGL mesh shading and multisize Xcursor encoder
│   ├── shapes.py            Rock and legacy poses, gem solids, frame sequences, click points and aliases
│   ├── Texture.qml          Mineral Glass widget on a fixed studio backdrop
│   ├── material.py          Offscreen Qt Quick Vulkan texture sampler
│   ├── sync.py              Follow Apply, publish complete themes and refresh legacy shake caches
│   └── mineral-kite.service.in  Optional graphical-session listener
├── CMakeLists.txt           Plasma build and install entry point
├── docs/                    Test renders, showcase art and release signing guide
│   ├── showcase.webp        Clickable GitHub preview: a LiquidGL lens and the Assle logo
│   └── demo.jpg             Original fifteen-material grid still
├── demo/                    Live desktop and material showcase (GitHub Pages)
│   ├── index.html           Page and layout
│   ├── demo.css             Responsive desktop, gallery, chapter and motion styles
│   ├── demo.js              Tiles, backdrop art, Labradorite sweep controls and the frame loop
│   ├── clock.js             Local day/time mask, signed distance field and mesh desktop
│   ├── twilight.webp        Original alpine citadel wallpaper for the clock and preview
│   ├── cursors.js           Interactive spring, KWin replay, dock and 47-shape gallery
│   ├── kwin-trace.json      Sampled time, horizontal position, tilt, magnification and press
│   ├── export-cursors.py    Build the eight showcase sheets with the desktop cursor baker
│   ├── cursors/             Lossless sprites, loaded one finish at a time
│   │   ├── layout.json      Frame ranges, sizes, animation delays and hotspots
│   │   ├── liquid.webp      LiquidGL cursors
│   │   ├── black-opal.webp  Black Opal cursors
│   │   ├── sapphire.webp    Packaged Sapphire cursors
│   │   ├── patina.webp      Patina cursors
│   │   ├── amethyst.webp    Amethyst cursors
│   │   ├── amber.webp       Amber cursors
│   │   ├── emerald.webp     Emerald cursors
│   │   └── ruby.webp        Ruby cursors
│   ├── sync-from-fabgui.sh  Refreshes the FabGUI files except the local mineral shader adapter
│   ├── liquidGL/fabgui-glass.js  FabGUI's WebGL renderer
│   ├── mineralGL/           Profiles, settings, games and shader cores
│   │   ├── mineral.glsl     Chapter I mineral optics with the shared Labradorite include
│   │   └── shared-glass.js  WebGL 2 adapter and shader include resolver
│   └── opalGL/opal.glsl     Opal shader core
├── effect/                  KWin effect
│   ├── effect.{cpp,h}       Backdrop capture, pane and frame clipping, button positions, materials and animation
│   ├── materialmodels.h     Material keys, parameters, presets and uniform packing
│   ├── materialclock.h      Animation phases, Labradorite sweep, lightning and eye poses
│   ├── componentmaterials.h Shared profile, migration and surface classification
│   ├── materialfinish.h, wallpaperoptics.h, surfaceoptics.h, blursettings.h
│   ├── presets.json, glass.kcfg, glassconfig.kcfgc, metadata.json, liquidglass.qrc
│   ├── kcm/                 Settings module
│   │   ├── materialpicker.h  Paged categories over stable shader rows
│   └── shaders/             Blur, optics and material GLSL
│       ├── mineral-material.glsl  Optical response of the original mineral profiles
│       ├── crystal-plates.glsl    Shared crystal cells and Labradorite directional flash
│       ├── geological-material.glsl  Gemstones, natural glasses and polished rocks
│       ├── slime.glsl, riptide.glsl, retro.glsl  Animated cores shared with FabGUI
│       └── animated-material.glsl  Host for the animated cores
├── shared/
│   ├── wallpapersettings.{cpp,h}  Live settings, clock and arcade for the QML module
│   ├── retro-games.js       RetroGL games, shared with FabGUI
│   ├── retrogames.h.in      Embeds the games in the binaries
│   ├── retroarcade.h        Runs the games in QJSEngine and returns the frame
│   ├── contrastpreset.h     Menu contrast profile reader
│   └── glassink.h           Backdrop sample processing
└── widgets/
    ├── build_widget_shaders.py  Bakes the shared GLSL for Qt Quick
    ├── wallpaper-material.glsl  Qt Quick sampling and material pass
    ├── common/              LiquidGlass, TextGlass, MaterialEffect, MeshSlider, WidgetColors, shaders
    ├── applets/             Calendar, clocks, music, photos, timer, weather
    │   ├── com.jaxparrow07.macoswidgets.clock-glass-text/  Mineral Glass day and time
    │   └── TahoeLauncher/   EliverLara's Plasma application launcher
    │       ├── LICENSE      Upstream GPL-2.0 text
    │       ├── metadata.json  Upstream identity and Assle widget icon
    │       └── contents/    Launcher QML, configuration, translations and icons
    │           └── ui/icons/assle.png  Default panel and widget-list icon
    ├── local.liquidsystemload/  CPU, GPU and RAM widget
    └── org.mineralgl.settings/  Tray shortcut to the settings module
```
