// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts

RowLayout {
    id: field
    required property string caption
    property int minimum: 0
    required property int maximum
    property int value: 0
    property string suffix: ""
    Layout.fillWidth: true

    QQC2.Slider {
        objectName: "meshSlider" + field.maximum
        Accessible.name: field.caption
        Layout.fillWidth: true
        Layout.minimumWidth: 96
        Layout.preferredWidth: 185
        from: field.minimum
        to: field.maximum
        stepSize: 1
        snapMode: QQC2.Slider.SnapAlways
        value: field.value
        onMoved: field.value = Math.round(value)
    }
    QQC2.Label {
        id: readout
        text: field.value + field.suffix
        horizontalAlignment: Text.AlignRight
        Layout.minimumWidth: widest.advanceWidth
        TextMetrics { id: widest; font: readout.font; text: "100%" }
    }
}
