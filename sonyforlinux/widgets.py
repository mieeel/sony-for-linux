"""Small interface helpers."""
import datetime

from gi.repository import Gtk

from .config import config
from .i18n import MONTHS, _


def label(text="", *classes):
    return Gtk.Label(label=text, wrap=True, justify=Gtk.Justification.CENTER, css_classes=list(classes))


def column(*children, **props):
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, **props)
    for child in children:
        box.append(child)
    return box


def button(text, action, *classes):
    b = Gtk.Button(label=text, halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER, css_classes=list(classes))
    b.connect("clicked", lambda _widget: action())
    return b


def day_name(day):
    ago = (datetime.date.today() - day).days
    month = MONTHS.get(config.get("language"), MONTHS["en"])[day.month - 1]
    return {0: _("Today"), 1: _("Yesterday")}.get(ago, f"{day.day} {month} {day.year}")
