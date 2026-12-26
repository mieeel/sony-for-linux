import os, sys

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw

from .config import config
from .ui import Window


def main():
    os.umask(0o077)  # photos and settings readable only by you
    hidden = "--background" in sys.argv[1:]
    app = Adw.Application(application_id="io.github.sonyforlinux")
    window = None

    def activate(application):
        nonlocal window
        if window:  # opened again, or a notification was clicked
            window.present()
            return
        window = Window(application)
        if not (hidden and config.get("background")):
            window.present()

    app.connect("activate", activate)
    app.run()
