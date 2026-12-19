// SPDX-License-Identifier: GPL-2.0-or-later
// Uses KDE Aurorae's native groups and actions, following Plastik by Martin Gräßlin.
import QtQuick
import org.kde.kwin.decoration

Decoration {
    id: root
    DecorationOptions { id: options; deco: decoration }
    readonly property real barHeight: Math.max(32, caption.implicitHeight + 12)
    component Control: DecorationButton {
        required property string glyph
        width: root.barHeight - 4
        height: root.barHeight
        Rectangle {
            anchors.centerIn: parent
            width: parent.width - 2
            height: width
            radius: width / 2
            color: parent.buttonType === DecorationOptions.DecorationButtonClose ? "#e44254" : options.fontColor
            opacity: parent.pressed ? 0.62 : parent.hovered ? 0.30 : parent.toggled ? 0.17 : 0
        }
        Text {
            anchors.centerIn: parent
            text: parent.glyph
            color: options.fontColor
            opacity: parent.enabled ? 1 : 0.38
            font.pixelSize: 18
        }
    }
    component Controls: ButtonGroup {
        spacing: 2
        explicitSpacer: root.barHeight / 2
        menuButton: Component { MenuButton { width: root.barHeight; height: width } }
        appMenuButton: Component { Control { buttonType: DecorationOptions.DecorationButtonApplicationMenu; glyph: "≡" } }
        closeButton: Component { Control { buttonType: DecorationOptions.DecorationButtonClose; glyph: "×" } }
        minimizeButton: Component { Control { buttonType: DecorationOptions.DecorationButtonMinimize; glyph: "−" } }
        maximizeButton: Component { Control { objectName: "maximizeButton"; buttonType: DecorationOptions.DecorationButtonMaximizeRestore; glyph: decoration.client.maximized ? "❐" : "□" } }
        keepAboveButton: Component { Control { buttonType: DecorationOptions.DecorationButtonKeepAbove; glyph: "↑" } }
        keepBelowButton: Component { Control { buttonType: DecorationOptions.DecorationButtonKeepBelow; glyph: "↓" } }
        allDesktopsButton: Component { Control { buttonType: DecorationOptions.DecorationButtonOnAllDesktops; glyph: "●" } }
        shadeButton: Component { Control { buttonType: DecorationOptions.DecorationButtonShade; glyph: "⌃" } }
        helpButton: Component { Control { buttonType: DecorationOptions.DecorationButtonQuickHelp; glyph: "?" } }
    }
    Rectangle {
        id: bar
        width: parent.width
        height: root.barHeight
        color: Qt.alpha(options.titleBarColor, decoration.client.active ? 0.84 : 0.94)
        Controls { id: leading; anchors.left: parent.left; anchors.leftMargin: 8; buttons: options.titleButtonsLeft }
        Controls { id: trailing; anchors.right: parent.right; anchors.rightMargin: 8; buttons: options.titleButtonsRight }
        Text {
            id: caption
            anchors.centerIn: parent
            width: Math.max(0, parent.width - 2 * (Math.max(leading.width, trailing.width) + 16))
            visible: width > 0
            horizontalAlignment: Text.AlignHCenter
            textFormat: Text.PlainText
            text: decoration.client.caption
            color: options.fontColor
            font: options.titleFont
            elide: Text.ElideMiddle
        }
        Component.onCompleted: decoration.installTitleItem(bar)
    }
    function updateHeight() {
        borders.setTitle(barHeight)
        maximizedBorders.setTitle(barHeight)
    }
    onBarHeightChanged: if (borders && maximizedBorders) updateHeight()
    Component.onCompleted: {
        extendedBorders.setAllBorders(6)
        updateHeight()
    }
}
