#!/usr/bin/python3
"""Check theme resources without installing anything in the user profile."""
from configparser import ConfigParser
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf, Gtk

root = Path(__file__).resolve().parents[1]
os.chdir(root)
# Setting this app preference inside the theme can stall Xfce Appearance.
settings = ConfigParser()
settings.read("gtk-3.0/settings.ini")
assert "gtk-application-prefer-dark-theme" not in settings["Settings"]

if Gtk.init_check()[0]:
    errors = []
    css = Gtk.CssProvider()
    css.connect("parsing-error", lambda provider, section, error: errors.append(error))
    for name in ("gtk.css", "gtk-dark.css"):
        css.load_from_path("gtk-3.0/" + name)
    assert not errors, errors
else:
    print("No display, skipping GTK CSS parsing")

with TemporaryDirectory() as tmp:
    base = Path(tmp)
    subprocess.run([sys.executable, "build-xhdpi.py", tmp], check=True)
    for asset in Path("xfwm4").glob("*.xpm"):
        one = GdkPixbuf.Pixbuf.new_from_file(str(asset))
        two = GdkPixbuf.Pixbuf.new_from_file(str(base / asset))
        assert two.get_width() == 2 * one.get_width(), asset
        assert two.get_height() == 2 * one.get_height(), asset

    shutil.copy("cursors/build.py", base)
    subprocess.run([sys.executable, base / "build.py"], check=True)
    cursors = Path("Vector-W8-Cursors/cursors")
    assert {p.name for p in (base / cursors).iterdir()} == {
        p.name for p in (Path("cursors") / cursors).iterdir()}
    for cursor in (base / cursors).iterdir():
        original = Path("cursors") / cursors / cursor.name
        assert original.read_bytes() == cursor.read_bytes(), cursor

    env = dict(os.environ, HOME=tmp, XDG_DATA_HOME=str(base / "data"),
               XDG_CONFIG_HOME=str(base / "config"), XDG_STATE_HOME=str(base / "state"))
    theme = base / "data/themes/Vector-W8"
    theme.mkdir(parents=True)
    (theme / "original").touch()
    for _ in range(2):
        subprocess.run(["./install.sh"], env=env, check=True)
        assert not (base / "data/icons").exists()
        assert (theme / "gtk-3.0/gtk.css").is_file()
        assert (theme / "gtk-3.0/gtk-dark.css").is_file()
        assert (theme / "gtk-4.0/gtk.css").is_file()
        assert (theme / "gtk-4.0/gtk-dark.css").is_file()
    (theme / "edited").touch()
    subprocess.run(["./uninstall.sh"], env=env, check=True)
    assert (theme / "original").exists()
    assert list(theme.parent.glob(".Vector-W8.w8-saved-*/edited"))
print("Theme asset and installer checks passed")
