#!/usr/bin/python3
"""Keep Vector W8 Xfwm frames in sync with the Xfce session scale."""
import os
import sys
from gi.repository import Gio, GLib

SCALE = ("xsettings", "/Gdk/WindowScalingFactor")
THEME = ("xfwm4", "/general/theme")
FRAMES = {1: "Vector-W8", 2: "Vector-W8-xhdpi"}


def apply_scale(proxy):
    scale = proxy.GetProperty("(ss)", *SCALE) if proxy.PropertyExists("(ss)", *SCALE) else 1
    target = FRAMES.get(scale)
    if target and proxy.PropertyExists("(ss)", *THEME):
        current = proxy.GetProperty("(ss)", *THEME)
        if current in FRAMES.values() and current != target:
            proxy.SetProperty("(ssv)", *THEME, GLib.Variant("s", target))


def sync(proxy):
    try:
        apply_scale(proxy)
    except GLib.Error as error:
        print(f"Vector W8: cannot synchronize frames: {error}", file=sys.stderr)
        return 1
    return 0


def owner_changed(proxy, prop):
    # Xfconf can reload settings without emitting individual property changes.
    if proxy.get_name_owner():
        sync(proxy)


def changed(proxy, sender, signal, parameters):
    if tuple(parameters.unpack()[:2]) in (SCALE, THEME):
        sync(proxy)


def command(app, invocation):
    if "--stop" in invocation.get_arguments():
        app.quit()
    else:
        if not hasattr(app, "xfconf"):
            app.xfconf = Gio.DBusProxy.new_for_bus_sync(
                Gio.BusType.SESSION, Gio.DBusProxyFlags.DO_NOT_LOAD_PROPERTIES,
                None, "org.xfce.Xfconf", "/org/xfce/Xfconf", "org.xfce.Xfconf", None)
            app.xfconf.connect("g-signal", changed)
            app.xfconf.connect("notify::g-name-owner", owner_changed)
            app.hold()
        return sync(app.xfconf)
    return 0


if __name__ == "__main__":
    # A Wayland compositor owns its decorations. Leave the X11 profile alone.
    session = os.environ.get("XDG_SESSION_TYPE")
    wayland = session == "wayland" or (not session and os.environ.get("WAYLAND_DISPLAY"))
    if wayland and "--stop" not in sys.argv:
        sys.exit(0)
    app = Gio.Application(application_id="org.vectorw8.AutoHiDPI",
                          flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
    app.connect("command-line", command)
    sys.exit(app.run(sys.argv))
