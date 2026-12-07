import QtQuick 6.10
import QtQuick.Layouts 6.10
import Quickshell
import Quickshell.Services.SystemTray

RowLayout {
    id: root

    property var barWindow
    readonly property bool hasItems: SystemTray.items.values.length > 0

    spacing: 4

    function showMenu(item, anchor) {
        if (!item.hasMenu || root.barWindow === undefined) {
            return false
        }

        const point = anchor.mapToItem(null, anchor.width / 2, anchor.height)
        item.display(root.barWindow, Math.round(point.x), Math.round(point.y))
        return true
    }

    function showXEmbedMenu(item, anchor) {
        // KDE's XEmbed proxy uses the X11 window ID as the item ID.
        if (!/^\d+$/.test(item.id))
            return

        const point = anchor.mapToGlobal(anchor.width / 2, anchor.height / 2)
        const screen = anchor.Screen
        const x = screen.virtualX + (point.x - screen.virtualX) * screen.devicePixelRatio
        const y = screen.virtualY + (point.y - screen.virtualY) * screen.devicePixelRatio
        Quickshell.execDetached([
            "python3", Quickshell.shellPath("scripts/xembed-context-menu.py"),
            item.id, String(Math.round(x)), String(Math.round(y))
        ])
    }

    Repeater {
        model: SystemTray.items

        delegate: Rectangle {
            id: trayItem
            required property var modelData

            Layout.preferredWidth: 24
            Layout.preferredHeight: 24
            radius: 4
            color: "transparent"

            Behavior on color {
                ColorAnimation { duration: 120 }
            }

            Image {
                anchors.centerIn: parent
                width: 16
                height: 16
                source: trayItem.modelData.icon
                sourceSize.width: width
                sourceSize.height: height
                fillMode: Image.PreserveAspectFit
                smooth: false
                mipmap: false
                visible: status === Image.Ready
            }

            MouseArea {
                anchors.fill: parent
                cursorShape: Qt.PointingHandCursor
                acceptedButtons: Qt.LeftButton | Qt.RightButton | Qt.MiddleButton

                hoverEnabled: true
                onEntered: trayItem.color = Qt.rgba(1, 1, 1, 0.08)
                onExited: trayItem.color = "transparent"

                onClicked: mouse => {
                    const item = trayItem.modelData
                    if (mouse.button === Qt.LeftButton) {
                        if (item.onlyMenu && root.showMenu(item, trayItem)) {
                            return
                        }

                        item.activate()
                    } else if (mouse.button === Qt.RightButton) {
                        if (!root.showMenu(item, trayItem))
                            root.showXEmbedMenu(item, trayItem)
                    } else if (mouse.button === Qt.MiddleButton) {
                        item.secondaryActivate()
                    }
                }

                onWheel: wheel => {
                    const item = trayItem.modelData
                    if (Math.abs(wheel.angleDelta.x) > Math.abs(wheel.angleDelta.y)) {
                        item.scroll(wheel.angleDelta.x, true)
                    } else {
                        item.scroll(wheel.angleDelta.y, false)
                    }
                }
            }
        }
    }
}
