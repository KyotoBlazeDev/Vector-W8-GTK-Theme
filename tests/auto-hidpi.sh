#!/bin/bash
# All changes, including the daemon restart, run on a private session bus.
set -eu
cd "$(dirname "$0")/.."
export HOME="$(mktemp -d)"
test -n "$HOME"
trap 'rm -rf -- "$HOME"' EXIT
export XDG_DATA_HOME="$HOME/theme data" XDG_STATE_HOME="$HOME/state"
export XDG_CONFIG_HOME="$HOME/config" XDG_CACHE_HOME="$HOME/cache"
export XDG_RUNTIME_DIR="$HOME/run"
mkdir -m 700 "$XDG_RUNTIME_DIR"
unset DISPLAY WAYLAND_DISPLAY
timeout 30 dbus-run-session -- bash -eu <<'SESSION'
desktop="$XDG_CONFIG_HOME/autostart/vector-w8-hidpi.desktop"
helper="$XDG_DATA_HOME/themes/Vector-W8/auto-hidpi.py"
theme(){ xfconf-query -c xfwm4 -p /general/theme "$@"; }
scale(){ xfconf-query -c xsettings -p /Gdk/WindowScalingFactor "$@"; }
check(){
    for i in {1..40}; do
        if [[ $(theme) == "$1" ]]; then return; fi
        sleep .05
    done
    echo "Expected $1, got $(theme)" >&2
    exit 1
}
./install.sh
test ! -e "$desktop"
./install.sh --auto-hidpi
desktop-file-validate "$desktop"
daemon=$(sed -n 's/^Exec=//p' /usr/share/dbus-1/services/org.xfce.Xfconf.service)
"$daemon" &
server=$!
sleep .3
theme -n -t string -s Vector-W8
scale -n -t int -s 2
/usr/bin/python3 "$helper" &
pid=$!
check Vector-W8-xhdpi
/usr/bin/python3 "$helper"
scale -s 1
check Vector-W8
theme -s Default
scale -s 2
sleep .2
check Default
theme -s Vector-W8
check Vector-W8-xhdpi
scale -r
check Vector-W8
scale -n -t int -s 2
check Vector-W8-xhdpi
kill -TERM "$server"
wait "$server" || true
sed -i '/name="WindowScalingFactor"/s/value="2"/value="1"/' \
    "$XDG_CONFIG_HOME/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml"
test "$(scale)" = 1
check Vector-W8
echo Hidden=true >> "$desktop"
./install.sh
grep -qx Hidden=true "$desktop"
./uninstall.sh
wait "$pid"
test ! -e "$desktop"
echo "Auto HiDPI checks passed"
SESSION
