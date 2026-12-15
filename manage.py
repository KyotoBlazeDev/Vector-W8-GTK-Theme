"""Install Vector W8 per user. Keep backups on the destination filesystem."""
import argparse
from contextlib import ExitStack
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

ROOT = Path(__file__).resolve().parent


def location(variable, fallback):
    path = Path(os.environ.get(variable) or Path.home() / fallback)
    if not path.is_absolute():
        raise ValueError(f"{variable} must be absolute")
    return path


DATA = location("XDG_DATA_HOME", ".local/share")
STATE = location("XDG_STATE_HOME", ".local/state") / "vector-w8"
RECORD = STATE / "install.json"
TARGETS = {
    "theme": DATA / "themes/Vector-W8",
    "hidpi": DATA / "themes/Vector-W8-xhdpi",
    "cursors": Path.home() / ".icons/Vector-W8-Cursors",
    "autostart": location("XDG_CONFIG_HOME", ".config") / "autostart/vector-w8-hidpi.desktop",
}
# Only used when uninstalling components recorded by earlier releases.
LEGACY = {
    "icons": DATA / "icons/Vector-W8",
    "pixel": DATA / "icons/Vector-W8-Pixel",
}


def build(key, stage):
    if key == "theme":
        stage.mkdir()
        shutil.copy2(ROOT / "auto-hidpi.py", stage)
        shutil.copy2(ROOT / "index.theme", stage)
        for name in ("gtk-3.0", "gtk-4.0", "xfce-panel", "xfwm4"):
            shutil.copytree(ROOT / name, stage / name, symlinks=True)
    elif key == "autostart":
        script = str(TARGETS["theme"] / "auto-hidpi.py")
        if any(c in script for c in "\r\n"):
            raise ValueError("Invalid autostart path")
        script = "".join(("\\" if c in '\\"$`' else "") + c for c in script)
        script = script.replace("\\", "\\\\").replace("%", "%%")
        stage.write_text("[Desktop Entry]\nType=Application\nName=Vector W8 Auto HiDPI\n"
                         f'Exec=/usr/bin/python3 "{script}"\nOnlyShowIn=XFCE;\n')
    elif key == "hidpi":
        subprocess.run([sys.executable, ROOT / "build-xhdpi.py", stage], check=True)
    else:
        shutil.copytree(ROOT / key / TARGETS[key].name, stage, symlinks=True)


def fingerprint(directory):
    # Never follow aliases when deciding whether an installation was edited.
    if not directory.is_symlink() and directory.is_file():
        return hashlib.sha256(directory.read_bytes()).hexdigest()
    if directory.is_symlink() or not directory.is_dir():
        return None
    digest = hashlib.sha256()
    for path in sorted(directory.rglob("*")):
        digest.update(os.fsencode(path.relative_to(directory)) + b"\0")
        if path.is_symlink():
            digest.update(b"L" + os.fsencode(os.readlink(path)) + b"\0")
        elif path.is_dir():
            digest.update(b"D")
        elif path.is_file():
            digest.update(b"F" + hashlib.sha256(path.read_bytes()).digest())
        else:
            return None
    return digest.hexdigest()


def move(source, destination, undo):
    if os.path.lexists(destination):
        raise FileExistsError(destination)
    source.rename(destination)
    undo.callback(destination.rename, source)


SCHEME = "color-scheme"


def color_settings():
    # The theme itself needs neither PyGObject nor GNOME schemas.
    try:
        from gi.repository import Gio
    except ImportError:
        return None
    source = Gio.SettingsSchemaSource.get_default()
    schema = source and source.lookup("org.gnome.desktop.interface", True)
    if not schema or not schema.has_key(SCHEME):
        return None
    return Gio.Settings.new_full(schema, None, None)


def write_scheme(settings, value):
    if value is None:
        settings.reset(SCHEME)
    elif not settings.set_string(SCHEME, value):
        return False
    settings.sync()
    saved = settings.get_user_value(SCHEME)
    return (saved.unpack() if saved else None) == value


def update_scheme(args, record, undo):
    installing = args.action == "install"
    if not (args.prefer_dark if installing else "previous_scheme" in record):
        return
    settings = color_settings()
    if settings is None or not settings.is_writable(SCHEME):
        print("Color preference unavailable or locked. Skipping.", file=sys.stderr)
        return
    current = settings.get_string(SCHEME)
    if installing and current == "prefer-dark":
        print("Dark mode already preferred.")
        return
    if not installing and current != "prefer-dark":
        print("Keeping your changed color preference.")
        record.pop("previous_scheme")
        return
    target = "prefer-dark" if installing else record["previous_scheme"]
    print("Set desktop color preference to", target or "system default")
    if args.dry_run:
        return
    old = settings.get_user_value(SCHEME)
    previous = old.unpack() if old else None
    if not write_scheme(settings, target):
        print("Could not save desktop color preference.", file=sys.stderr)
        return
    undo.callback(write_scheme, settings, previous)
    if installing:
        record["previous_scheme"] = previous
    else:
        record.pop("previous_scheme")


def update(args):
    record = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    installing = args.action == "install"
    keys = [key for key in record if key != "previous_scheme"]
    if installing:
        keys = [k for k in TARGETS if k != "autostart" or args.auto_hidpi or k in record]
    if not keys and not record:
        print("No managed installation found.")
        return

    with ExitStack() as cleanup, ExitStack() as undo:
        pending = []
        for key in keys:
            target = LEGACY[key] if key in LEGACY else TARGETS[key]
            old = record.get(key)
            if old and old["path"] != str(target):
                raise ValueError(f"Original installation path was {old['path']}. Check XDG_DATA_HOME.")
            backup = target.with_name("." + target.name + ".w8-original")
            if key in LEGACY:
                archive = target.parent / ".vector-w8-backups"
                nested = archive / backup.name
                if archive.is_symlink() or (os.path.lexists(backup) and os.path.lexists(nested)):
                    raise ValueError(f"Check legacy backups in {archive}")
                if not os.path.lexists(backup):
                    backup = nested
            if os.path.lexists(backup) != bool(old and old["original"]):
                raise ValueError(f"Unexpected or missing backup at {backup}")
            exists = os.path.lexists(target)
            changed = exists and old and fingerprint(target) != old["hash"]
            # Xfce writes Hidden=true here when the user disables autostart.
            # Keep the original hash so uninstall still protects local edits.
            if (installing and key == "autostart" and old and not args.auto_hidpi
                    and (changed or not exists)):
                print("Preserving local autostart preference", target)
                continue
            print(args.action, target)
            if args.dry_run:
                if changed:
                    print("  Save local edits separately")
                if exists and not old:
                    print("  Back up to", backup)
                if not installing and old["original"]:
                    print("  Restore", backup)
                continue

            target.parent.mkdir(parents=True, exist_ok=True)
            if changed:
                backup.parent.mkdir(exist_ok=True)
            tmp = Path(cleanup.enter_context(TemporaryDirectory(dir=target.parent)))
            if installing:
                build(key, tmp / "new")
                record[key] = {"path": str(target), "original": old["original"] if old else exists,
                               "hash": fingerprint(tmp / "new")}
            pending.append((target, backup, tmp, exists, changed, old))

        update_scheme(args, record, undo)
        if args.dry_run:
            return
        for target, backup, tmp, exists, changed, old in pending:
            if exists:
                if changed:
                    saved = backup.parent / ("." + target.name + ".w8-saved-" + uuid4().hex)
                    print("Saving local edits to", saved)
                    move(target, saved, undo)
                else:
                    move(target, tmp / "previous" if old else backup, undo)
            if installing:
                move(tmp / "new", target, undo)
            elif old["original"]:
                move(backup, target, undo)

        if not installing:
            for key in keys:
                del record[key]
            if record:
                print("Color preference restore pending. Retry uninstall in a writable session.")
        if record:
            temp = RECORD.with_suffix(".tmp")
            temp.write_text(json.dumps(record, indent=2) + "\n")
            temp.replace(RECORD)
        else:
            RECORD.unlink()
        undo.pop_all()
        if not installing and "autostart" in keys and os.environ.get("DBUS_SESSION_BUS_ADDRESS"):
            subprocess.run(["/usr/bin/python3", ROOT / "auto-hidpi.py", "--stop"], check=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "uninstall"))
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing")
    parser.add_argument("--auto-hidpi", action="store_true", help="Start frame scaling at Xfce login")
    parser.add_argument("--prefer-dark", action="store_true",
                        help="Request dark mode for apps using the desktop color preference")
    args = parser.parse_args()
    if args.prefer_dark and args.action != "install":
        parser.error("--prefer-dark only applies to installation")
    if args.auto_hidpi and args.action != "install":
        parser.error("--auto-hidpi only applies to installation")
    if args.dry_run:
        update(args)
        return
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (STATE / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        update(args)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Vector W8: {error}")
