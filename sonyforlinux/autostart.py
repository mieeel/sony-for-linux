"""Starts the app with the session, hidden, so photos can arrive at any time."""
import shutil
from pathlib import Path

# the XDG autostart folder: honored by Omarchy (through uwsm), GNOME and KDE
ENTRY = Path.home() / ".config/autostart/io.github.sonyforlinux.desktop"


def command():
    return shutil.which("sony-for-linux") or str(Path.home() / ".local/bin/sony-for-linux")


def set_enabled(on):
    if not on:
        ENTRY.unlink(missing_ok=True)
        return
    ENTRY.parent.mkdir(parents=True, exist_ok=True)
    ENTRY.write_text("[Desktop Entry]\nType=Application\nName=Sony for Linux\n"
                     f'Exec="{command()}" --background\nIcon=io.github.sonyforlinux\n')
