"""Open the native menu of a KDE XEmbed tray item."""

import json
import subprocess
import sys


BUSCTL = ["busctl", "--user", "--timeout=1s"]
WATCHER = "org.kde.StatusNotifierWatcher"
ITEM = "org.kde.StatusNotifierItem"


def get_property(service, path, interface, name):
    result = subprocess.run(
        [*BUSCTL, "--json=short", "get-property", service, path, interface, name],
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        return json.loads(result.stdout)["data"]


def cursor_position(fallback_x, fallback_y):
    # Wayland layer surfaces cannot provide their global position to Qt.
    # KWin provides the cursor position and records its active XWayland scale.
    try:
        location = subprocess.check_output(
            ["kdotool", "getmouselocation", "--shell"], text=True, timeout=2,
        )
        coordinates = dict(line.split("=", 1) for line in location.splitlines() if "=" in line)
        scale = float(subprocess.check_output(
            ["kreadconfig6", "--file", "kwinrc", "--group", "Xwayland",
             "--key", "Scale", "--default", "1"], text=True, timeout=2,
        ))
        return tuple(str(round(int(coordinates[axis]) * scale)) for axis in ("X", "Y"))
    except (OSError, subprocess.SubprocessError, KeyError, ValueError):
        return fallback_x, fallback_y


def show_menu(window_id, x, y):
    items = get_property(WATCHER, "/StatusNotifierWatcher", WATCHER,
                         "RegisteredStatusNotifierItems") or []

    for item in items:
        service, _, path = item.partition("/")
        path = "/" + path
        if get_property(service, path, ITEM, "WindowId") != window_id:
            continue

        x, y = cursor_position(x, y)
        subprocess.run([*BUSCTL, "call", service, path, ITEM, "ContextMenu", "ii", x, y],
                       check=True)
        return


if __name__ == "__main__":
    show_menu(int(sys.argv[1]), sys.argv[2], sys.argv[3])
