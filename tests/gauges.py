"""Preview the installed Vector-W8 theme with native GTK 3 and 4 widgets."""
import ctypes as c
import os
import subprocess
import sys


def preview(version):
    # Only the runtime libraries are needed, even without Gtk typelibs.
    modern = version == "4"
    gtk = c.CDLL("libgtk-4.so.1" if modern else "libgtk-3.so.0")

    def widget(name, *args):
        constructor = getattr(gtk, "gtk_" + name + "_new")
        constructor.restype = c.c_void_p
        return c.c_void_p(constructor(*args))

    if not (gtk.gtk_init_check() if modern else gtk.gtk_init_check(None, None)):
        sys.exit(f"GTK {version} needs a graphical desktop session.")

    window = widget("window") if modern else widget("window", 0)
    gtk.g_object_ref(window)
    gtk.gtk_window_set_title(window, f"Vector W8 · GTK {version}".encode())
    add = gtk.gtk_box_append if modern else gtk.gtk_container_add
    column = widget("box", 1, 12)
    for side in ("top", "bottom", "start", "end"):
        getattr(gtk, "gtk_widget_set_margin_" + side)(column, 18)
    if modern:
        gtk.gtk_window_set_child(window, column)
    else:
        gtk.gtk_container_add(window, column)

    row = widget("box", 0, 24)
    for kind, title, value in [("progress_bar", b"Progress", .75),
                               ("level_bar", b"Continuous level", .5)]:
        setter = (gtk.gtk_progress_bar_set_fraction if kind == "progress_bar"
                  else gtk.gtk_level_bar_set_value)
        for vertical in (0, 1):
            parent = widget("box", 1, 6) if vertical else column
            add(parent, widget("label", title))
            bar = widget(kind)
            gtk.gtk_orientable_set_orientation(bar, vertical)
            if vertical:
                gtk.gtk_widget_set_size_request(bar, 16, 160)
                gtk.gtk_widget_set_halign(bar, 3)  # GTK_ALIGN_CENTER
                add(row, parent)
            else:
                gtk.gtk_widget_set_size_request(bar, 320, 16)
            setter(bar, c.c_double(value))
            add(parent, bar)
    add(column, row)
    if not modern:
        gtk.gtk_widget_show_all(window)
    gtk.gtk_window_present(window)
    while gtk.gtk_widget_get_visible(window):
        gtk.g_main_context_iteration(None, True)


if __name__ == "__main__":
    os.environ["GTK_THEME"] = "Vector-W8"
    if sys.argv[1:] in (["3"], ["4"]):
        preview(sys.argv[1])
    elif len(sys.argv) == 1:
        # GTK major versions must run in separate processes.
        children = [subprocess.Popen([sys.executable, __file__, v]) for v in ("3", "4")]
        sys.exit(int(any([child.wait() for child in children])))
    else:
        sys.exit("Usage: python3 tests/gauges.py [3|4]")
