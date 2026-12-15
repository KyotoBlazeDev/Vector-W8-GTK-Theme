#!/usr/bin/python3
"""Exercise the real installer with a private GSettings keyfile."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[1]
with TemporaryDirectory() as home:
    env = dict(os.environ, HOME=home, GSETTINGS_BACKEND="keyfile",
               XDG_CONFIG_HOME=home + "/config", XDG_STATE_HOME=home + "/state",
               XDG_DATA_HOME=home + "/data")
    record = Path(home, "state/vector-w8/install.json")

    def run(*args):
        return subprocess.check_output(args, cwd=root, env=env, text=True).strip()

    def scheme(action="get", *values):
        return run("gsettings", action, "org.gnome.desktop.interface", "color-scheme", *values)

    initial = scheme()
    run("./install.sh", "--prefer-dark", "--dry-run")
    assert not record.exists() and scheme() == initial
    run("./install.sh")
    assert scheme() == initial
    run("./install.sh", "--prefer-dark")
    assert scheme() == "'prefer-dark'"
    run("./install.sh")
    run("./install.sh", "--prefer-dark")
    run("./uninstall.sh", "--dry-run")
    assert scheme() == "'prefer-dark'"
    run("./uninstall.sh")
    assert scheme() == initial and not record.exists()
    assert "color-scheme=" not in Path(home, "config/glib-2.0/settings/keyfile").read_text()

    scheme("set", "prefer-light")
    # Force the record write to fail after both the files and preference change.
    blocker = record.with_suffix(".tmp")
    blocker.mkdir()
    failed = subprocess.run(["./install.sh", "--prefer-dark"], cwd=root, env=env,
                            capture_output=True, text=True)
    assert failed.returncode and str(blocker) in failed.stderr
    assert scheme() == "'prefer-light'" and not record.exists()
    assert not Path(home, "data/themes/Vector-W8").exists()
    blocker.rmdir()

    run("./install.sh", "--prefer-dark")
    assert scheme() == "'prefer-dark'"
    # Without PyGObject, uninstall should remove files but retain recovery state.
    run(sys.executable, "-S", "manage.py", "uninstall")
    assert record.exists() and not Path(home, "data/themes/Vector-W8").exists()
    run("./uninstall.sh")
    assert scheme() == "'prefer-light'" and not record.exists()

    run("./install.sh", "--prefer-dark")
    scheme("set", "default")
    run("./uninstall.sh")
    assert scheme() == "'default'"

    scheme("set", "prefer-dark")
    run("./install.sh", "--prefer-dark")
    run("./uninstall.sh")
    assert scheme() == "'prefer-dark'"
    run(sys.executable, "-S", "manage.py", "install", "--prefer-dark")
    assert Path(home, "data/themes/Vector-W8/gtk-3.0/gtk-dark.css").exists()
print("Dark preference checks passed")
