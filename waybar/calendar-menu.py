#!/usr/bin/python3
import datetime
import json
import os
import signal
import subprocess
import sys

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gdk, GLib, Gtk, GtkLayerShell

PID_FILE = f"/tmp/waybar-calendar-menu-{os.getuid()}.pid"

CSS = b"""
window {
    background-color: transparent;
}
.container {
    background-color: #1e1e2e;
    border: 1px solid #313244;
    border-radius: 8px;
    padding: 10px 12px;
}
button {
    background-image: none;
    box-shadow: none;
    text-shadow: none;
    border: none;
    outline: none;
}
.header-title {
    color: #89b4fa;
    font-family: "0xProto Nerd Font Mono", monospace;
    font-size: 12px;
    font-weight: bold;
}
.hdr-btn {
    background-color: #313244;
    color: #cdd6f4;
    border-radius: 6px;
    padding: 3px 8px;
    font-family: "0xProto Nerd Font Mono", monospace;
    font-size: 11px;
}
.hdr-btn:hover {
    background-color: #45475a;
    color: #89b4fa;
}
calendar {
    background-color: #181825;
    color: #cdd6f4;
    border: 1px solid #313244;
    border-radius: 6px;
    padding: 6px;
    font-family: "0xProto Nerd Font Mono", monospace;
    font-size: 12px;
}
calendar.header {
    background-color: #181825;
    color: #89b4fa;
    border: none;
}
calendar.button {
    color: #cdd6f4;
    background-color: transparent;
}
calendar.button:hover {
    color: #89b4fa;
    background-color: #313244;
    border-radius: 4px;
}
calendar:selected {
    background-color: #89b4fa;
    color: #11111b;
    border-radius: 4px;
    font-weight: bold;
}
calendar:indeterminate {
    color: #585b70;
}
"""


def toggle_existing_instance():
    if os.path.exists(PID_FILE):
        try:
            with open(PID_FILE) as f:
                old_pid = int(f.read().strip())
            if old_pid != os.getpid():
                os.kill(old_pid, signal.SIGTERM)
                os.remove(PID_FILE)
                return True
        except (OSError, ValueError):
            pass
    with open(PID_FILE, "w") as f:
        f.write(str(os.getpid()))
    return False


def cleanup_pid():
    try:
        if os.path.exists(PID_FILE):
            with open(PID_FILE) as f:
                if f.read().strip() == str(os.getpid()):
                    os.remove(PID_FILE)
    except OSError:
        pass


def find_gdk_monitor(output_name):
    if not output_name:
        return None
    try:
        outputs = json.loads(
            subprocess.check_output(["swaymsg", "-t", "get_outputs"], text=True)
        )
        rect = next(
            (o["rect"] for o in outputs if o.get("name") == output_name), None
        )
        if not rect:
            return None
        display = Gdk.Display.get_default()
        for i in range(display.get_n_monitors()):
            mon = display.get_monitor(i)
            geom = mon.get_geometry()
            if geom.x == rect["x"] and geom.y == rect["y"]:
                return mon
    except (subprocess.SubprocessError, OSError, KeyError, ValueError):
        pass
    return None


class CalendarMenu(Gtk.Window):
    def __init__(self, output_name=None):
        super().__init__(title="Calendário")
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_app_paintable(True)
        visual = self.get_screen().get_rgba_visual()
        if visual:
            self.set_visual(visual)

        GtkLayerShell.init_for_window(self)
        monitor = find_gdk_monitor(output_name)
        if monitor:
            GtkLayerShell.set_monitor(self, monitor)
        GtkLayerShell.set_layer(self, GtkLayerShell.Layer.TOP)
        GtkLayerShell.set_namespace(self, "waybar-calendar-menu")
        GtkLayerShell.set_keyboard_mode(self, GtkLayerShell.KeyboardMode.ON_DEMAND)
        for edge in (
            GtkLayerShell.Edge.TOP,
            GtkLayerShell.Edge.BOTTOM,
            GtkLayerShell.Edge.LEFT,
            GtkLayerShell.Edge.RIGHT,
        ):
            GtkLayerShell.set_anchor(self, edge, True)

        self.connect("key-press-event", self.on_key_press)
        self.connect("destroy", lambda *_: Gtk.main_quit())

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

        overlay = Gtk.Overlay()
        backdrop = Gtk.EventBox()
        backdrop.set_visible_window(False)
        backdrop.connect("button-press-event", lambda *_: Gtk.main_quit())
        overlay.add(backdrop)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.get_style_context().add_class("container")

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        title = Gtk.Label(label="Calendário", xalign=0)
        title.get_style_context().add_class("header-title")

        today_btn = Gtk.Button(label="Hoje")
        today_btn.get_style_context().add_class("hdr-btn")
        today_btn.connect("clicked", self.on_today)

        close_btn = Gtk.Button(label="✕")
        close_btn.get_style_context().add_class("hdr-btn")
        close_btn.connect("clicked", lambda *_: Gtk.main_quit())

        header.pack_start(title, True, True, 0)
        header.pack_end(close_btn, False, False, 0)
        header.pack_end(today_btn, False, False, 0)
        box.pack_start(header, False, False, 0)

        self.cal = Gtk.Calendar()
        self.cal.set_display_options(
            Gtk.CalendarDisplayOptions.SHOW_HEADING
            | Gtk.CalendarDisplayOptions.SHOW_DAY_NAMES
            | Gtk.CalendarDisplayOptions.SHOW_WEEK_NUMBERS
        )
        box.pack_start(self.cal, False, False, 0)

        menu_box = Gtk.EventBox()
        menu_box.set_halign(Gtk.Align.CENTER)
        menu_box.set_valign(Gtk.Align.START)
        menu_box.set_margin_top(6)
        menu_box.connect("button-press-event", lambda *_: True)
        menu_box.add(box)
        overlay.add_overlay(menu_box)

        self.add(overlay)
        self.show_all()

    def on_today(self, _btn):
        today = datetime.date.today()
        self.cal.select_month(today.month - 1, today.year)
        self.cal.select_day(today.day)

    def on_key_press(self, _widget, event):
        if event.keyval == Gdk.KEY_Escape:
            Gtk.main_quit()
            return True
        return False


if __name__ == "__main__":
    GLib.set_prgname("waybar-calendar-menu")
    if toggle_existing_instance():
        sys.exit(0)
    try:
        output_name = sys.argv[1] if len(sys.argv) > 1 else None
        CalendarMenu(output_name)
        Gtk.main()
    finally:
        cleanup_pid()
