// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import org.mineralgl

// A fixed studio card gives transparent materials something to refract.
// This item is rendered once offscreen, never over the desktop.
Item {
    width: 192
    height: 192
    readonly property int model: WallpaperSettings.wallpaperOptics.model

    WidgetColors { id: palette }
    Rectangle {
        id: studio
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.00; color: "#293657" }
            GradientStop { position: 0.28; color: "#b5cada" }
            GradientStop { position: 0.44; color: "#526486" }
            GradientStop { position: 0.72; color: "#222339" }
            GradientStop { position: 1.00; color: "#937b6e" }
        }
        Rectangle {
            anchors.centerIn: parent
            width: 30; height: 300; rotation: 32
            color: "#68fff6db"
        }
    }
    LiquidGlass {
        anchors.fill: parent
        radius: 0
        wallpaperSource: studio
        useLightInk: !palette.glassIsLight
        realtimeRefraction: true
    }
}
