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


def show_menu(window_id, x, y):
    items = get_property(WATCHER, "/StatusNotifierWatcher", WATCHER,
                         "RegisteredStatusNotifierItems") or []

    for item in items:
        service, _, path = item.partition("/")
        path = "/" + path
        if get_property(service, path, ITEM, "WindowId") != window_id:
            continue

        subprocess.run([*BUSCTL, "call", service, path, ITEM, "ContextMenu", "ii", x, y],
                       check=True)
        return


if __name__ == "__main__":
    show_menu(int(sys.argv[1]), sys.argv[2], sys.argv[3])
