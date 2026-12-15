// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.mineralgl
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    property alias cfg_meshDepth: relief.value
    property alias cfg_meshTessellation: detail.value
    property alias cfg_cornerRadius: corners.value
    property alias cfg_liveWallpaper: live.checked

    QQC2.Label {
        text: qsTr("Adjust the glass in System Settings → Desktop Effects → mineralGL.")
        wrapMode: Text.WordWrap
    }
    QQC2.SpinBox {
        id: corners
        Kirigami.FormData.label: qsTr("Corner radius:")
        from: 0
        to: 100
    }
    MeshSlider {
        id: relief
        caption: qsTr("Mesh depth")
        Kirigami.FormData.label: caption
        maximum: 100
        suffix: "%"
    }
    MeshSlider {
        id: detail
        caption: qsTr("Tessellation")
        Kirigami.FormData.label: caption
        minimum: 1
        maximum: 8
        value: 4
        enabled: relief.value > 0
    }
    QQC2.Label {
        text: relief.value > 0
            ? qsTr("Higher tessellation makes smaller facets. The grid follows the widget size.")
            : qsTr("Raise mesh depth to enable facets. Zero keeps the original glass.")
        wrapMode: Text.WordWrap
        Layout.maximumWidth: 340
    }
    QQC2.CheckBox {
        id: live
        text: qsTr("Follow animated wallpaper continuously")
    }
}
