# Mineral Glass for KDE: upstream credits

- Mineral Glass Centered uses KDE Aurorae’s QML decoration components and follows the Plastik button grouping by Martin Gräßlin (2012, GPL-2.0-or-later). See `licenses/GPL-2.0.txt`.

- The KWin effect and settings are derived from KDE's Blur effect, kwin-effects-forceblur, kwin-effects-glass and [macos-tahoe-liquid-kde](https://github.com/lestercorderomurillo/macos-tahoe-liquid-kde), including the local Glassworks prototype at `02084dde`. The original KDE and contributor copyright headers and shader notices are retained.
- The desktop applets are derived from [liquidglass-kde-widgets](https://github.com/jaxparrow07/liquidglass-kde-widgets) by Jack Faith (jaxparrow07), revision `0d1b9fe34ca3d21fc6f31b599990490d637ce8f8`. The Photos applet incorporates work by RoxasYTB, revision `0cf99d0da0c099f4aae21cefd0234bf76f51bbd5`. Credits remain in the applet metadata.
- [Tahoe Launcher](https://github.com/EliverLara/TahoeLauncher/tree/cd16bce908083318066b4463a15cf6a17ee316cb) by EliverLara, revision `cd16bce908083318066b4463a15cf6a17ee316cb`, is included in `widgets/applets/TahoeLauncher`. The original author metadata, copyright headers, GPL-2.0 license and the Feather (MIT) and Lucide (ISC) notices are retained. The only customization is the default icon, the Assle™ logo by TheAssFoundation.
- The LiquidGL shader is based on NaughtyDuk's liquidGL; terms are included in `effect/shaders/liquid-material.glsl`. Opal and mineral optics come from the MineralGL/OpalGL work used in FabGUI.

- The Mineral Glass Dark and Light themes in `themes/` (GTK, icons, Plasma style, global themes, colour schemes,
  Kvantum, COSMIC theme bundles) were built on 2026-12-21 by `themes/tools/import.py` from the user-installed output
  of [macos-tahoe-liquid-kde](https://github.com/lestercorderomurillo/macos-tahoe-liquid-kde) (Lester Cordero Murillo,
  GPL-3.0; its notice is kept in `licenses/NOTICE-macos-tahoe-liquid-kde.txt` and in each icon set's `NOTICE`,
  `LICENSING.md` and `THIRD_PARTY_NOTICES.md`). The GTK themes derive from
  [MacTahoe-gtk-theme](https://github.com/vinceliuice/MacTahoe-gtk-theme/tree/1e45e19f510edb8cde18fa84d6cd5319f60b086b)
  (Copyright (c) 2021 WhiteSur Developers, MIT, `licenses/MIT-MacTahoe-gtk.txt`); the icon sets derive from
  [MacTahoe-icon-theme](https://github.com/vinceliuice/MacTahoe-icon-theme/tree/839848b9a8a38a92a6936e30c4abe35cc6f2546d)
  by vinceliuice (GPL-3.0). Upstream's own provenance notes for the icon bundles are kept as they are; the changes are
  listed in each `MODIFICATIONS.md`. Apple and Microsoft logos and copies of Apple app icons were removed; the
  replacement app icons are new, drawn with [Lucide](https://lucide.dev) glyphs 1.94.0 (ISC, `licenses/ISC-Lucide.txt`).
  The Exuma wallpaper is a NASA Johnson Space Center photograph (ISS044-E-18893, public domain), with the upstream
  dark grade.

The combined KDE distribution is provided under GPL version 3. Files retain their individual license notices; the files written for Mineral Glass alone (the animated shader cores and their host, the material clock, the RetroGL games and runner, the installer and the demo) are AGPL-3.0-or-later, with the text in `licenses/AGPL-3.0.txt`. GPL-2.0-or-later source terms are included in `licenses/GPL-2.0.txt`. No Apple fonts, desktop themes, launchers or installers are part of this distribution.
