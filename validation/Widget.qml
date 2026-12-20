// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import org.mineralgl
Window {
    width: 920; height: 620; visible: true
    Image { id: wall; anchors.fill: parent; fillMode: Image.PreserveAspectCrop; source: 'file:///usr/share/wallpapers/Next/contents/images/5120x2880.png' }
    LiquidGlass { id: pane; x: 70; y: 65; width: 780; height: 300; radius: 48; wallpaperSource: wall }
    Text { anchors.centerIn: pane; text: 'LiquidGL'; font.pixelSize: 45; color: 'white' }
    Text { id: mask; x: 95; y: 390; width: 730; height: 165; text: 'MINERAL'; font.bold: true; font.pixelSize: 130; color: 'white'; horizontalAlignment: Text.AlignHCenter }
    TextGlass { id: glassText; anchors.fill: mask; maskSource: mask }
    Timer { interval: 1300; running: true; onTriggered: console.info('widget-check', pane.active, glassText.active, WallpaperSettings.wallpaperOptics.model, WallpaperSettings.wallpaperOptics.refraction) }
}
