#!/bin/bash
# Inspect the current session without starting the helper or changing Xfconf.
set -eu
session=${XDG_SESSION_TYPE:-}
if [[ -z $session ]]; then
    if [[ -n ${WAYLAND_DISPLAY:-} ]]; then session=wayland
    elif [[ -n ${DISPLAY:-} ]]; then session=x11
    else session=unknown
    fi
fi
echo "Session: $session"
if command -v xfconf-query >/dev/null; then
    setting() { xfconf-query -c "$1" -p "$2" 2>/dev/null || echo 'unset or unavailable'; }
    echo "GTK theme: $(setting xsettings /Net/ThemeName)"
    echo "Xfce window scale: $(setting xsettings /Gdk/WindowScalingFactor)"
    echo "Interface font: $(setting xsettings /Gtk/FontName)"
    echo "Monospace font: $(setting xsettings /Gtk/MonospaceFontName)"
    echo "Xfwm4 theme: $(setting xfwm4 /general/theme)"
else
    echo "xfconf-query unavailable"
fi
if command -v gdbus >/dev/null; then
    if owner=$(gdbus call --session --dest org.freedesktop.DBus \
        --object-path /org/freedesktop/DBus --method org.freedesktop.DBus.NameHasOwner \
        org.vectorw8.AutoHiDPI 2>/dev/null); then
        if [[ $owner == '(true,)' ]]; then echo 'Auto HiDPI: running'
        else echo 'Auto HiDPI: stopped'
        fi
    fi
fi
if [[ ${1:-} != --measure ]]; then exit 0; fi
if [[ $session != x11 ]]; then
    echo 'X11 frame measurement skipped.'
elif [[ -n ${DISPLAY:-} ]] && command -v xprop >/dev/null; then
    echo 'Click a normal, unmaximized window decorated by Xfwm4 (Ctrl+C to cancel).'
    echo 'Frame extents in pixels, ordered left, right, top, bottom'
    xprop _NET_FRAME_EXTENTS
else
    echo 'Frame measurement requires xprop and an X display.'
fi
