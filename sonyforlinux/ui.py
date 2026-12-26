"""The window."""
import contextlib, datetime, queue, threading, time
from pathlib import Path

import gphoto2 as gp
from gi.repository import Adw, Gdk, Gio, GLib, Gtk

from . import autostart, cache, journal, theme
from .camera import (RETRIES, connect, estimate, first_day, list_files, with_retries, orientation, progress_context, recent, save, shots,
                     target, thumbnail)
from .config import config, save_config
from .errors import Cancelled, explain, explain_pairing
from .i18n import LANGUAGES, _
from .images import to_texture
from .network import listen
from .pairing import pair
from .widgets import button, column, day_name, label

SEARCH_SECONDS = 90  # then show troubleshooting tips
CHOOSE, TODAY, ALL, NEW = range(4)
MODES = {CHOOSE: "Choose", NEW: "New only", TODAY: "Today only", ALL: "All"}  # in screen order
STEPS = (("Pair once", "Connect the camera with a USB cable and click Pair camera."),
         ("Same Wi-Fi", "Camera and computer on the same network you trust."),
         ("Send", "On the camera, choose MENU → Network → Send to Computer."),
         ("Pick", "Mark the photos you want, or use “New only” to get everything you do not have yet."))
PERIODS = {7: "Last 7 days", 30: "Last 30 days", 0: "All time"}  # days; 0 = no limit


class Window(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Sony for Linux", default_width=900, default_height=680)
        keys = Gtk.EventControllerKey(propagation_phase=Gtk.PropagationPhase.CAPTURE)
        keys.connect("key-pressed", self.key_pressed)
        self.add_controller(keys)
        self.dest = Path(config.get("folder") or Path.home() / "Pictures/Sony")
        self.mode = config.get("mode") if config.get("mode") in MODES else CHOOSE
        self.marked = set()  # survives a dropped connection while choosing
        self.picks = queue.Queue()  # UI selection -> camera thread
        self.pending = []  # still to download if the connection drops
        self.tiles, self.textures = [], {}

        settings = Gtk.Settings.get_default()
        settings.set_property("gtk-xft-hinting", 0)  # hinting shaves glyphs on fractional scales
        settings.set_property("gtk-xft-hintstyle", "hintnone")
        self.css = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), self.css,
                                                  Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.apply_theme()
        self.watch_theme()
        self.sizes = {}

        self.working = False
        self.animation, self.indeterminate = None, False
        self.cancelled = threading.Event()
        self.search_timer = None
        self.build()
        if not config.get("guide_seen"):
            self.stack.set_visible_child_name("guide")
        self.connect("close-request", self.close_request)
        GLib.timeout_add(90, self.pulse)
        threading.Thread(target=self.run_listener, daemon=True).start()

    # ---------- colors ----------

    def apply_theme(self):
        """The app's own light look, or the Omarchy theme if it was turned on."""
        current = theme.colors() if config.get("omarchy_theme") else None
        dark, names = current or (False, {})
        Adw.StyleManager.get_default().set_color_scheme(
            Adw.ColorScheme.FORCE_DARK if dark else Adw.ColorScheme.FORCE_LIGHT)
        css = Path(__file__).with_name("style.css").read_text()
        self.css.load_from_string(theme.stylesheet(css, names))
        return False

    def set_omarchy_theme(self, on):
        save_config(omarchy_theme=on)
        self.apply_theme()

    def watch_theme(self):
        """Follows theme changes while the app is open."""
        self.monitors, self.theme_timer = [], None

        def changed(*_args):
            if self.theme_timer:
                GLib.source_remove(self.theme_timer)
            self.theme_timer = GLib.timeout_add(600, later)  # a switch touches several files

        def later():
            self.theme_timer = None
            return self.apply_theme()

        for folder in theme.FOLDERS:
            if folder.is_dir():
                monitor = Gio.File.new_for_path(str(folder)).monitor_directory(Gio.FileMonitorFlags.WATCH_MOVES)
                monitor.connect("changed", changed)
                self.monitors.append(monitor)

    # ---------- screens ----------

    def build(self):
        """(Re)creates the interface in the current language."""
        header = Adw.HeaderBar(title_widget=Gtk.Label(label="SONY FOR LINUX", css_classes=["brand"]))
        folder = Gtk.Button(icon_name="folder-open-symbolic", tooltip_text=_("Open photo folder"))
        folder.connect("clicked", lambda _widget: self.open_folder())
        header.pack_start(folder)
        header.pack_end(self.settings_button())
        self.set_titlebar(header)

        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.SLIDE_LEFT_RIGHT,
                               transition_duration=340)
        self.stack.add_named(self.home_page(), "home")
        self.stack.add_named(self.choose_page(), "choose")
        self.stack.add_named(self.progress_page(), "progress")
        self.stack.add_named(self.result_page(), "result")
        self.stack.add_named(self.guide_page(), "guide")
        self.set_child(self.stack)
        self.start_search()

    def change_language(self, dropdown):
        code = list(LANGUAGES)[dropdown.get_selected()]
        if code != config.get("language", "en") and not self.working:
            save_config(language=code)
            self.menu.popdown()
            GLib.idle_add(self.build)

    def page(self, *children):
        box = column(*children, spacing=18, valign=Gtk.Align.CENTER, margin_top=32, margin_bottom=48,
                     margin_start=32, margin_end=32, css_classes=["rise"])
        return Gtk.ScrolledWindow(child=Adw.Clamp(child=box, maximum_size=540),
                                  hscrollbar_policy=Gtk.PolicyType.NEVER)

    def home_page(self):
        if "guid" not in config:
            return self.page(label(_("Pair your camera first"), "display"),
                             label(_("Only once, with a USB cable"), "body-serif"),
                             button(_("Pair camera"), self.ask_pair, "primary"))
        modes = Gtk.Box(halign=Gtk.Align.CENTER, margin_top=14, css_classes=["segmented"])
        periods = Gtk.Box(halign=Gtk.Align.CENTER, css_classes=["segmented", "small"])
        reveal = Gtk.Revealer(child=periods, reveal_child=self.mode in (CHOOSE, NEW), transition_duration=260,
                              transition_type=Gtk.RevealerTransitionType.SLIDE_DOWN)
        previous = None
        for days, name in PERIODS.items():
            toggle = Gtk.ToggleButton(label=_(name), group=previous,
                                      active=days == config.get("days", 30))
            toggle.connect("toggled", lambda t, d=days: t.get_active() and save_config(days=d))
            previous = previous or toggle
            periods.append(toggle)

        first = None
        for i, name in MODES.items():
            toggle = Gtk.ToggleButton(label=_(name), group=first, active=i == self.mode)
            toggle.connect("toggled", lambda t, i=i: t.get_active() and (
                setattr(self, "mode", i), save_config(mode=i), reveal.set_reveal_child(i in (CHOOSE, NEW))))
            first = first or toggle
            modes.append(toggle)

        waiting = Gtk.Box(spacing=8, halign=Gtk.Align.CENTER, margin_top=14)
        waiting.append(Gtk.Box(valign=Gtk.Align.CENTER, css_classes=["dot"]))
        waiting.append(Gtk.Label(label=_("Looking for the camera…").upper(), css_classes=["meta"]))
        card = column(label(_("Still no camera?"), "heading-serif"), spacing=4,
                      css_classes=["help"])
        for tip in (_("Camera and computer on the same Wi-Fi (guest networks often block it)"),
                    _("“Send to Computer” is running on the camera"),
                    _("The firewall allows UDP port 1900"),
                    _("Paired with another computer since? Pair again")):
            card.append(label(f"• {tip}", "body-serif", "small-text"))
        card.append(button(_("Pair again"), self.ask_pair, "outline"))
        self.help = Gtk.Revealer(child=card, transition_duration=420,
                                 transition_type=Gtk.RevealerTransitionType.SLIDE_DOWN)
        self.hints = [label(_("On the camera, choose MENU → Network → Send to Computer."), "body-serif"),
                      label(_("Both on the same trusted Wi-Fi.").upper(), "meta")]
        return self.page(label(_("Ready to import"), "display"), self.hints[0],
                         modes, reveal, waiting,
                         self.hints[1], self.help)

    def choose_page(self):
        self.days = column(spacing=28, margin_top=8, margin_bottom=96, margin_start=28, margin_end=28)
        bar = Gtk.Box(spacing=4, halign=Gtk.Align.CENTER, valign=Gtk.Align.END,
                      margin_bottom=20, css_classes=["floating"])
        bar.append(button(_("Cancel"), self.cancel_choice, "quiet"))
        bar.append(button(_("Select all"), lambda: self.toggle(self.tiles), "quiet"))
        self.download_button = button(_("Download"), self.pick, "cta")
        self.download_reveal = Gtk.Revealer(child=self.download_button, transition_duration=240,
                                            transition_type=Gtk.RevealerTransitionType.SLIDE_LEFT)
        bar.append(self.download_reveal)
        scroll = Gtk.ScrolledWindow(child=Adw.Clamp(child=self.days, maximum_size=1200),
                                    hscrollbar_policy=Gtk.PolicyType.NEVER)
        self.add_quick_selection(scroll)
        overlay = Gtk.Overlay(child=scroll)
        overlay.add_overlay(bar)
        return overlay

    def progress_page(self):
        self.preview = Gtk.Picture(can_shrink=True, width_request=420, height_request=280,
                                   halign=Gtk.Align.CENTER, css_classes=["preview"],
                                   overflow=Gtk.Overflow.HIDDEN)
        self.progress_title = label("", "heading-serif")
        self.bar = Gtk.ProgressBar()
        self.progress_detail = label("", "meta", "numeric")
        self.cancel_button = button(_("Cancel"), self.cancel_download, "outline")
        return self.page(self.preview, self.progress_title, self.bar, self.progress_detail,
                         self.cancel_button)

    def result_page(self):
        self.result_title = label("", "display")
        self.result_text = label("", "body-serif")
        self.result_detail = label("", "meta")
        self.result_detail.set_selectable(True)
        buttons = Gtk.Box(spacing=10, halign=Gtk.Align.CENTER, margin_top=14)
        buttons.append(button(_("Back"), self.ready, "outline"))
        buttons.append(button(_("Open folder"), self.open_folder, "primary"))
        self.result_photos = Gtk.Box(spacing=8, halign=Gtk.Align.CENTER)
        return self.page(self.result_title, self.result_text, self.result_photos, buttons,
                         self.result_detail)

    def guide_page(self):
        steps = column(spacing=14)
        for number, (title, text) in enumerate(STEPS, 1):
            steps.append(column(label(f"{number}. {_(title)}", "heading-serif"),
                                label(_(text), "body-serif"), spacing=2))
        return self.page(label(_("How it works"), "display"), steps,
                         button(_("Get started"), self.close_guide, "primary"))

    def show_guide(self):
        self.menu.popdown()
        self.stack.set_visible_child_name("guide")

    def close_guide(self):
        save_config(guide_seen=True)
        self.ready()

    def settings_button(self):
        group = Adw.PreferencesGroup(width_request=340, margin_top=6, margin_bottom=6,
                                     margin_start=6, margin_end=6)
        self.folder = Adw.ActionRow(title=_("Save to"), subtitle=GLib.markup_escape_text(str(self.dest)))
        self.folder.add_suffix(button(_("Change"), self.choose_folder))
        group.add(self.folder)
        row = Adw.ActionRow(title=_("Pair camera"), subtitle=_("Only once, with a USB cable"))
        self.pair_button = button(_("Pair"), self.ask_pair)
        row.add_suffix(self.pair_button)
        group.add(row)
        row = Adw.ActionRow(title=_("Language"))
        self.language = Gtk.DropDown.new_from_strings(list(LANGUAGES.values()))
        self.language.set_valign(Gtk.Align.CENTER)
        self.language.set_selected(list(LANGUAGES).index(config.get("language", "en")))
        self.language.set_sensitive(not self.working)
        self.language.connect("notify::selected", lambda d, _param: self.change_language(d))
        row.add_suffix(self.language)
        group.add(row)
        if theme.colors():  # only offered on Omarchy
            row = Adw.ActionRow(title=_("Omarchy theme"), subtitle=_("Use the colors of your desktop"))
            switch = Gtk.Switch(active=config.get("omarchy_theme", False), valign=Gtk.Align.CENTER)
            switch.connect("notify::active", lambda w, _param: self.set_omarchy_theme(w.get_active()))
            row.add_suffix(switch)
            row.set_activatable_widget(switch)
            group.add(row)
        row = Adw.ActionRow(title=_("Run in background"),
                            subtitle=_("Starts with the computer; with “New only”, no click needed"))
        switch = Gtk.Switch(active=config.get("background", False), valign=Gtk.Align.CENTER)
        switch.connect("notify::active", lambda w, _param: self.set_background(w.get_active()))
        row.add_suffix(switch)
        row.set_activatable_widget(switch)
        group.add(row)
        row = Adw.ActionRow(title=_("How it works"))
        row.add_suffix(button(_("Show"), self.show_guide))
        group.add(row)
        self.menu = Gtk.Popover(child=group)
        return Gtk.MenuButton(icon_name="emblem-system-symbolic", tooltip_text=_("Settings"), popover=self.menu)

    def set_background(self, on):
        save_config(background=on)
        autostart.set_enabled(on)

    def close_request(self, _window):
        if config.get("background"):
            self.set_visible(False)  # keeps listening
            return True
        return False

    def notify_person(self, text):
        """A desktop notification, unless the window is being looked at."""
        if not self.is_active():
            note = Gio.Notification.new("Sony for Linux")
            note.set_body(text)
            self.get_application().send_notification(None, note)

    def message(self, title, text, detail=""):
        while photo := self.result_photos.get_first_child():
            self.result_photos.remove(photo)
        self.result_title.set_label(title)
        self.result_text.set_label(text)
        self.result_detail.set_label(detail)
        self.result_detail.set_visible(bool(detail))
        self.stack.set_visible_child_name("result")

    def ready(self):
        self.stack.set_visible_child_name("home")
        self.start_search()

    def start_search(self):
        """Shows troubleshooting tips if no camera appears in SEARCH_SECONDS."""
        self.stop_search()
        if "guid" in config:
            self.show_tips(False)
            self.search_timer = GLib.timeout_add_seconds(SEARCH_SECONDS, self.show_help)

    def stop_search(self):
        if self.search_timer:
            GLib.source_remove(self.search_timer)
            self.search_timer = None

    def show_tips(self, visible):
        self.help.set_reveal_child(visible)
        for hint in self.hints:
            hint.set_visible(not visible)  # the tips repeat them

    def show_help(self):
        self.show_tips(True)
        self.search_timer = None
        return False

    def cancel_download(self):
        self.cancelled.set()
        self.cancel_button.set_sensitive(False)
        self.progress_title.set_label(_("Cancelling…"))

    def busy(self, title, detail="", fraction=None, texture=None):
        if self.cancelled.is_set() and self.working:
            return  # late progress from the download being cancelled
        self.cancel_button.set_visible(self.working)
        self.progress_title.set_label(title)
        self.progress_detail.set_label(detail)
        self.preview.set_paintable(texture)
        self.preview.set_visible(texture is not None)
        self.indeterminate = fraction is None
        if self.animation:
            self.animation.pause()
        if fraction is not None:
            self.animation = Adw.TimedAnimation.new(self.bar, self.bar.get_fraction(), fraction, 250,
                                                    Adw.PropertyAnimationTarget.new(self.bar, "fraction"))
            self.animation.play()
        self.stack.set_visible_child_name("progress")

    def pulse(self):
        if self.indeterminate and self.stack.get_visible_child_name() == "progress":
            self.bar.pulse()
        return True

    # ---------- camera (network thread) ----------

    def run_listener(self):
        try:
            listen(self.receive)
        except OSError as e:
            GLib.idle_add(self.message, _("Network error"),
                          _("Could not listen for the camera. Is Sony for Linux already open?"), str(e))

    def receive(self, ip):
        # all camera I/O happens on this thread
        dest, mode = self.dest, self.mode
        self.textures = {}
        self.saved, self.saved_bytes, self.saved_shots = 0, 0, {}
        self.cancelled.clear()
        self.set_working(True)
        GLib.idle_add(self.stop_search)
        GLib.idle_add(self.cancel_button.set_sensitive, True)
        GLib.idle_add(self.busy, _("Camera found"), _("Reading the card…"))
        connected = False

        def attempt():
            nonlocal connected
            camera, connected = None, False
            try:
                self.check_cancel()
                journal.log("connecting")
                camera = connect(ip)
                connected = True
                journal.log("connected; reading the card")
                self.transfer(camera, dest, mode)
            finally:
                if camera:
                    with contextlib.suppress(gp.GPhoto2Error):
                        camera.exit()

        def notify(retry, error):
            if not self.cancelled.is_set():
                journal.log(f"dropped: {error}; retry {retry}")
                GLib.idle_add(self.busy, _("Connection lost"),
                              _("Trying again… {} of {}").format(retry, RETRIES))

        try:
            journal.start()
            journal.log(f"camera announced, mode {mode}")
            with_retries(attempt, lambda: self.cancelled.wait(3), notify)
        except Exception as e:  # data from the network must never kill the listener
            if self.cancelled.is_set():
                self.pending = []
                GLib.idle_add(self.message, _("Download cancelled"), _("New files: {}").format(self.saved))
            else:
                journal.log(f"FAILED: {type(e).__name__}: {e}")
                title, text = explain(e, connecting=not connected)
                if self.pending:
                    text += "\n" + _("The remaining photos will continue automatically.")
                GLib.idle_add(self.message, title, text, f"{e} · {journal.PATH}")
                GLib.idle_add(self.notify_person, title)
        finally:
            self.set_working(False)

    def check_cancel(self):
        if self.cancelled.is_set():
            raise Cancelled

    def set_working(self, working):
        """The language cannot change while the camera is connected."""
        self.working = working
        GLib.idle_add(lambda: self.language.set_sensitive(not working) and False)

    def transfer(self, camera, dest, mode):
        # only ask the camera about the dates that were chosen
        if self.pending:
            since = min(f[2] for f in self.pending)
        elif mode == TODAY:
            since = datetime.date.today()
        elif mode == ALL:
            since = None
        else:  # choosing, or only new photos: within the chosen period
            since = first_day(config.get("days", 30))
        files = []
        self.sizes = {}
        for f in list_files(camera, since, self.check_cancel, self.sizes):
            files.append(f)
            if len(files) % 5 == 0:
                GLib.idle_add(self.busy, _("Camera found"), _("Reading the card… {}").format(len(files)))
        journal.log(f"card read: {len(files)} files, {sum(f[2] == datetime.date.today() for f in files)} from today")
        if self.pending:
            wanted = [f for f in files if f in self.pending]
        elif mode == TODAY:
            wanted = [f for f in files if f[2] == datetime.date.today()]
        elif mode == ALL:
            wanted = files
        elif mode == NEW:
            wanted = [f for f in files if not target(dest, f).exists()]
        else:
            groups = shots(recent(files, config.get("days", 30)))
            if not groups:
                GLib.idle_add(self.message, _("No photos in this period"), "")
                return
            wanted = self.ask_user(camera, dest, groups)
            if not wanted:
                GLib.idle_add(self.ready)
                return
        self.pending = list(wanted)
        started, received = time.monotonic(), 0
        for i, f in enumerate(wanted):
            self.check_cancel()
            stem = (f[0], Path(f[1]).stem)
            journal.log(f"preview of {f[1]}")
            if stem not in self.textures:
                self.load_thumb(camera, stem, f)

            def report(part, i=i, name=f[1], texture=self.textures.get(stem), last=[0]):
                if part < 1 and time.monotonic() - last[0] < 0.1:
                    return
                last[0] = time.monotonic()
                speed = f" · {received / 1e6 / (last[0] - started):.1f} MB/s" if received else ""
                GLib.idle_add(self.busy, _("{} of {}").format(i + 1, len(wanted)), name + speed,
                              (i + part) / len(wanted), texture)

            report(0)
            journal.log(f"downloading {f[0]}/{f[1]}")
            if save(camera, dest, f, progress_context(report, self.cancelled.is_set)):
                journal.log(f"saved, {target(dest, f).stat().st_size / 1e6:.1f} MB")
                size = target(dest, f).stat().st_size
                self.saved += 1
                self.saved_bytes += size
                self.saved_shots[stem] = self.textures.get(stem)
                received += size
            self.pending.remove(f)
        if received > 5e6:
            save_config(speed=round(received / (time.monotonic() - started)))
        GLib.idle_add(self.finished, self.saved)

    def load_thumb(self, camera, key, f):
        try:
            info = camera.file_get_info(f[0], f[1]).file
            name = cache.key(f, info.mtime, info.size)
        except gp.GPhoto2Error:
            name = None
        saved = name and cache.get(name)
        if saved:
            try:
                self.textures[key] = to_texture(*saved)
                return self.textures[key]
            except GLib.Error:
                cache.drop(name)  # damaged: ask the camera again
        try:
            data = thumbnail(camera, f)
        except gp.GPhoto2Error:
            return None  # no thumbnail: keep the icon
        try:
            turn = orientation(camera, f)
        except gp.GPhoto2Error as e:
            turn = 1
            if e.code != gp.GP_ERROR_NOT_SUPPORTED:
                name = None  # a passing failure: do not remember a possibly wrong rotation
        try:
            self.textures[key] = to_texture(data, turn)
        except GLib.Error:
            return None
        if name:
            cache.put(name, data, turn)
        return self.textures[key]

    def ask_user(self, camera, dest, groups):
        """Shows the thumbnails and waits for the Download click."""
        if not groups:
            return []
        while not self.picks.empty():
            self.picks.get()
        GLib.idle_add(self.fill_grid, dest, groups)
        GLib.idle_add(lambda: self.get_visible() or self.present())  # hidden: someone has to choose
        todo = list(enumerate(groups))
        cache.prune()
        while True:
            try:
                # nothing left to load: wait and keep the connection alive
                chosen = self.picks.get(block=not todo, timeout=None if todo else 3)
                return [f for i in chosen for f in groups[i]]
            except queue.Empty:
                pass
            if not todo:
                camera.wait_for_event(100)
                continue
            i, group = todo.pop(0)
            jpg = min(group, key=lambda f: not f[1].upper().endswith(".JPG"))
            texture = self.load_thumb(camera, (jpg[0], Path(jpg[1]).stem), jpg)
            if texture:
                GLib.idle_add(self.set_thumb, i, texture)

    # ---------- selection ----------

    def fill_grid(self, dest, groups):
        self.groups = groups
        while child := self.days.get_first_child():
            self.days.remove(child)
        self.tiles = []
        self.anchor = self.drag = None
        self.days.append(Gtk.Label(label=_("Drag or Shift+click to select several · Ctrl+A selects all").upper(),
                                   css_classes=["meta"], xalign=0, wrap=True))
        day, flow, tiles = None, None, []
        for group in groups:
            if group[0][2] != day:
                day, tiles = group[0][2], []
                head = Gtk.Box(spacing=12)
                head.append(Gtk.Label(label=day_name(day), css_classes=["heading-serif"]))
                head.append(Gtk.Label(label=f"{sum(g[0][2] == day for g in groups):02}", css_classes=["meta"],
                                      hexpand=True, xalign=0))
                head.append(button(_("Select day"), lambda t=tiles: self.toggle(t), "quiet"))
                flow = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, homogeneous=True,
                                   min_children_per_line=2, max_children_per_line=20,
                                   row_spacing=6, column_spacing=6)
                self.days.append(column(head, flow, spacing=8))
            tile = self.tile(dest, group)
            tiles.append(tile)
            self.tiles.append(tile)
            flow.append(tile)
            tile.key = (group[0][0], Path(group[0][1]).stem)
            if tile.key in self.marked and tile.get_sensitive():
                tile.set_active(True)
        self.count_selected()
        self.stack.set_visible_child_name("choose")

    def tile(self, dest, group):
        done = all(target(dest, f).exists() for f in group)
        kinds = sorted(Path(f[1]).suffix[1:].upper() for f in group)
        picture = Gtk.Picture(can_shrink=True, width_request=180, height_request=120)
        placeholder = Gtk.Image(icon_name="image-x-generic-symbolic", pixel_size=32, opacity=0.4)
        overlay = Gtk.Overlay(child=placeholder, css_classes=["thumb"], overflow=Gtk.Overflow.HIDDEN,
                              width_request=180, height_request=120)
        overlay.add_overlay(picture)
        check = Gtk.Image(icon_name="object-select-symbolic", halign=Gtk.Align.END,
                          valign=Gtk.Align.START, css_classes=["check"], visible=False)
        overlay.add_overlay(check)
        badge = _("Already saved") if done else " + ".join(k for k in kinds if k != "JPG")
        if badge:
            overlay.add_overlay(Gtk.Label(label=badge, halign=Gtk.Align.START,
                                          valign=Gtk.Align.END, css_classes=["badge"]))
        tile = Gtk.ToggleButton(child=overlay, sensitive=not done, halign=Gtk.Align.CENTER,
                                valign=Gtk.Align.START, css_classes=["tile"],
                                tooltip_text=f"{Path(group[0][1]).stem} · {' + '.join(kinds)}")
        def toggled(t):
            check.set_visible(t.get_active())
            (self.marked.add if t.get_active() else self.marked.discard)(t.key)
            self.count_selected()

        tile.connect("toggled", toggled)
        tile.picture, tile.placeholder = picture, placeholder
        tile.connect("clicked", lambda t: setattr(self, "anchor", self.tiles.index(t)))
        return tile

    def set_thumb(self, i, texture):
        self.tiles[i].picture.set_paintable(texture)
        self.tiles[i].picture.add_css_class("appear")
        self.tiles[i].placeholder.set_visible(False)

    def selected(self):
        return [i for i, t in enumerate(self.tiles) if t.get_active()]

    def count_selected(self):
        if not self.tiles:
            return
        n = len(self.selected())
        size = sum(self.sizes.get((f[0], f[1]), 0) for i in self.selected() for f in self.groups[i]
                   if not target(self.dest, f).exists())
        label = _("Download ({})").format(n) if n else _("Download")
        cost = estimate(size, config.get("speed"))
        self.download_button.set_label(f"{label} · {cost}" if n and cost else label)
        self.download_reveal.set_reveal_child(n > 0)
        self.download_button.set_sensitive(n > 0)

    def toggle(self, tiles):
        free = [t for t in tiles if t.get_sensitive()]
        state = not all(t.get_active() for t in free)
        for t in free:
            t.set_active(state)

    # ---------- quick selection: drag, Shift+click, Ctrl+A, Esc ----------

    def add_quick_selection(self, scroll):
        click = Gtk.GestureClick(propagation_phase=Gtk.PropagationPhase.CAPTURE)
        click.connect("pressed", self.shift_click, scroll)
        scroll.add_controller(click)
        drag = Gtk.GestureDrag(propagation_phase=Gtk.PropagationPhase.CAPTURE)
        drag.connect("drag-begin", self.drag_begin, scroll)
        drag.connect("drag-update", self.drag_update, scroll)
        drag.connect("drag-end", self.drag_end)
        scroll.add_controller(drag)

    def tile_at(self, scroll, x, y):
        widget = scroll.pick(x, y, Gtk.PickFlags.INSENSITIVE)
        while widget and widget not in self.tiles:
            widget = widget.get_parent()
        return self.tiles.index(widget) if widget else None

    def select_range(self, first, last, state, before=None):
        """Sets every photo between two tiles; the others go back to `before`."""
        low, high = sorted((first, last))
        for i, tile in enumerate(self.tiles):
            if not tile.get_sensitive():
                continue
            if low <= i <= high:
                tile.set_active(state)
            elif before:
                tile.set_active(before[i])

    def shift_click(self, gesture, _presses, x, y, scroll):
        i = self.tile_at(scroll, x, y)
        shift = gesture.get_current_event_state() & Gdk.ModifierType.SHIFT_MASK
        if shift and i is not None and self.anchor is not None:
            gesture.set_state(Gtk.EventSequenceState.CLAIMED)
            self.select_range(self.anchor, i, True)

    def drag_begin(self, gesture, x, y, scroll):
        start = self.tile_at(scroll, x, y)
        shift = gesture.get_current_event_state() & Gdk.ModifierType.SHIFT_MASK
        self.drag = None
        if start is not None and not shift:
            self.drag = {"start": start, "last": start, "x": x, "y": y, "moving": False,
                         "state": not self.tiles[start].get_active(),
                         "before": [t.get_active() for t in self.tiles]}

    def drag_update(self, gesture, dx, dy, scroll):
        if not self.drag or (not self.drag["moving"] and max(abs(dx), abs(dy)) < 10):
            return
        _ok, x, y = gesture.get_start_point()
        self.drag.update(x=x + dx, y=y + dy)
        if not self.drag["moving"]:
            self.drag["moving"] = True
            gesture.set_state(Gtk.EventSequenceState.CLAIMED)  # so it is not also a click
            scroll.add_tick_callback(self.drag_scroll, self.drag)  # once per monitor frame
        self.drag_to(scroll)

    def drag_to(self, scroll):
        d = self.drag
        # past the top or bottom edge, keep selecting along that edge
        i = self.tile_at(scroll, d["x"], min(max(d["y"], 2), scroll.get_height() - 2))
        if i is not None:
            d["last"] = i
        self.select_range(d["start"], d["last"], d["state"], d["before"])

    def drag_scroll(self, scroll, clock, drag):
        """Scrolls while the pointer is held near the top or bottom edge."""
        if self.drag is not drag:
            return False
        now = clock.get_frame_time()  # microseconds
        elapsed = min(now - drag.get("time", now), 50_000) / 1_000_000
        drag["time"] = now
        edge = 60
        step = drag["y"] - edge if drag["y"] < edge else max(0, drag["y"] - (scroll.get_height() - edge))
        if step:
            adjustment = scroll.get_vadjustment()
            # by elapsed time: the same speed on 60 Hz and 144 Hz screens
            adjustment.set_value(adjustment.get_value() + step * 11 * elapsed)
            self.drag_to(scroll)
        return True

    def drag_end(self, *_args):
        if self.drag and self.drag["moving"]:
            self.anchor = self.drag["last"]
        self.drag = None

    def key_pressed(self, _controller, key, _code, state):
        if self.stack.get_visible_child_name() != "choose":
            return False
        if key in (Gdk.KEY_a, Gdk.KEY_A) and state & Gdk.ModifierType.CONTROL_MASK:
            if self.tiles:
                self.select_range(0, len(self.tiles) - 1, True)
            return True
        if key == Gdk.KEY_Escape:
            if self.tiles:
                self.select_range(0, len(self.tiles) - 1, False)
            return True
        return False

    def cancel_choice(self):
        self.marked.clear()
        self.picks.put([])

    def pick(self):
        self.picks.put(self.selected())
        self.marked.clear()
        self.busy(_("Preparing…"))

    def finished(self, count):
        if count:
            title = _("Download complete")
            text = f"{_('New files: {}').format(count)} · {estimate(self.saved_bytes, None)}\n{self.dest}"
        else:
            title, text = _("Nothing new"), _("Everything here is already on your computer.")
        self.message(title, text)
        for texture in [t for t in self.saved_shots.values() if t][:5]:
            self.result_photos.append(Gtk.Picture(paintable=texture, can_shrink=True, width_request=90,
                                                  height_request=60, css_classes=["thumb"],
                                                  overflow=Gtk.Overflow.HIDDEN))
        self.notify_person(f"{title} · {_('New files: {}').format(count)}")

    # ---------- settings ----------

    def choose_folder(self):
        def chosen(dialog, result):
            try:
                self.dest = Path(dialog.select_folder_finish(result).get_path())
            except GLib.Error:
                return  # cancelled
            save_config(folder=str(self.dest))
            self.folder.set_subtitle(GLib.markup_escape_text(str(self.dest)))
        self.menu.popdown()
        Gtk.FileDialog().select_folder(self, None, chosen)

    def open_folder(self):
        self.dest.mkdir(parents=True, exist_ok=True)
        Gtk.FileLauncher.new(Gio.File.new_for_path(str(self.dest))).launch(self, None, None)

    def ask_pair(self):
        self.menu.popdown()
        dialog = Adw.MessageDialog.new(self, _("Pair camera"), _(
            "1. On the camera: MENU → Setup → USB Connection → Mass Storage\n"
            "2. Plug in the USB cable and turn the camera on\n"
            "3. Click Pair"))
        dialog.add_response("cancel", _("Cancel"))
        dialog.add_response("pair", _("Pair"))
        dialog.connect("response", lambda _dialog, r: r == "pair" and self.start_pair())
        dialog.present()

    def start_pair(self):
        def work():
            try:
                pair()
            except Exception as e:
                GLib.idle_add(self.message, _("Could not pair"), explain_pairing(e), str(e))
            else:
                GLib.idle_add(self.paired)
            GLib.idle_add(lambda: self.pair_button.set_sensitive(True) and False)
        self.pair_button.set_sensitive(False)
        self.busy(_("Pairing"), _("Please wait…"))
        threading.Thread(target=work, daemon=True).start()

    def paired(self):
        self.build()
        self.message(_("Camera paired"), _("Unplug the cable, then use Send to Computer on the camera."))
