# File tree

```text
mineralGL/
├── README.md                Materials, install and update, credits, contributing
├── NOTICE.md                Upstream sources and revisions
├── KEYS.asc                 Public OpenPGP certificate for signed release tags
├── LICENSE                  GNU GPL v3
├── licenses/                GPL-2.0 for imported KWin code, AGPL-3.0 for Mineral Glass's own files
├── SESSION.md               Development and validation notes
├── FILETREE.md              This file
├── install.sh               Installer and updater (curl one-liner, daily timer off by default, tray shortcut)
├── package-mesh.sh          Export this commit and build the Arch test package
├── packaging/               PKGBUILD template and widget and cursor checks
├── cursor/                  MineralCursorGL (MineralKiteMesh on disk)
│   ├── CMakeLists.txt       Build cursors; separately install KiteEffect and KiteSync
│   ├── main.cpp             KWin spring motion, button reset and native Shake Cursor image updates
│   ├── metadata.json        Mineral Kite Tilt desktop effect metadata
│   ├── bake.py              Bottom-pivot projection, EGL mesh shading and multisize Xcursor encoder
│   ├── shapes.py            Rock and legacy poses, gem solids, frame sequences, click points and aliases
│   ├── Texture.qml          Mineral Glass widget on a fixed studio backdrop
│   ├── material.py          Offscreen Qt Quick Vulkan texture sampler
│   ├── sync.py              Follow Apply, publish complete themes and refresh legacy shake caches
│   └── mineral-kite.service.in  Optional graphical-session listener
├── CMakeLists.txt           Plasma build and install entry point
├── docs/                    Demo screenshot, test renders and release signing guide
├── demo/                    Live WebGL demo of every material (GitHub Pages)
│   ├── index.html           Page and layout
│   ├── demo.js              Tiles, backdrop art, settings and the frame loop
│   ├── sync-from-fabgui.sh  Refreshes the files below from a FabGUI checkout
│   ├── liquidGL/fabgui-glass.js  FabGUI's WebGL renderer
│   ├── mineralGL/           Profiles, settings, games and shader cores
│   └── opalGL/opal.glsl     Opal shader core
├── effect/                  KWin effect
│   ├── effect.{cpp,h}       Backdrop capture, masks, material rendering, animation loop
│   ├── materialmodels.h     Material keys, parameters, presets and uniform packing
│   ├── materialclock.h      Phases, lightning, eye poses and eye roaming
│   ├── componentmaterials.h Shared profile, migration and surface classification
│   ├── materialfinish.h, wallpaperoptics.h, surfaceoptics.h, blursettings.h
│   ├── presets.json, glass.kcfg, glassconfig.kcfgc, metadata.json, liquidglass.qrc
│   ├── kcm/                 Settings module
│   └── shaders/             Blur, optics and material GLSL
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
