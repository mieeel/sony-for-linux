import os

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw

from .ui import Window


def main():
    os.umask(0o077)  # photos and settings readable only by you
    app = Adw.Application(application_id="io.github.sonyforlinux")
    app.connect("activate", lambda a: (a.get_active_window() or Window(a)).present())
    app.run()
