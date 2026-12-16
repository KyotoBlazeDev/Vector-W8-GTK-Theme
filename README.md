<img width="1200" height="166" alt="vector-w8-gtk" src="https://github.com/user-attachments/assets/b8ac51ba-1d5e-4da9-8b32-02a189a1fd53" />

# Vector-W8-GTK-Theme
A Vector W8-inspired GTK 3 and GTK 4 theme for Xfce with standard and HiDPI window frames.

<img width="2560" height="1600" alt="Cuplikan Layar_2026-12-14_21-21-25" src="https://github.com/user-attachments/assets/8d1ce020-7140-432d-855b-1a3c5c5ef6df" />

## Interface close-ups

The GTK 3 theme uses amber text on dark brown surfaces. Selected controls reverse those colors, as shown by the **Main** tab and **D** button.

![GTK 3 controls at 2× scaling with a selected tab, progress bar, gear buttons and Drive dropdown](assets/previews/gtk-controls.png)

### Xfce Power Manager

The brightness slider switches to a dark fill when the menu row is highlighted.

![Highlighted brightness slider above the presentation mode switch in Xfce Power Manager](assets/previews/power-menu.png)

### Xfce Terminal

An opaque notification keeps the exit message readable over terminal output. The **Relaunch** button is shown pressed.

![Terminal exit banner with an unchecked reminder option and the Relaunch button pressed](assets/previews/terminal-banner.png)

### GTK 4 Volume Control

![Volume Control with amber sliders and an inverted Output Devices tab](assets/previews/volume-control.png)

## Vector W8 GRUB boot menu

![GRUB menu with CIP-Core Xfce selected beneath an amber Vector W8 chassis display](grub/preview.png)

[Preview the optional boot menu in QEMU](grub/README.md) without changing your bootloader.

## Background

![Amber side profile of the Vector W8 showing its wedge-shaped nose, twin side intakes and rear spoiler](assets/vector-w8-outline.svg)

The amber outline adapts [VectorV8.png by Malyszkz](https://commons.wikimedia.org/wiki/File:VectorV8.png) under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).

Vector W8 (1989–1993) was a sports car produced by the American automotive manufacturer Vector Aeromotive Corporation from 1989 to 1993. It was one of the few independently designed and built American supercars of its era, created by Gerald Wiegert. Only a very small number of examples were made (roughly 17–22 in total). The car featured a distinctive angular, wedge-shaped body inspired by fighter-jet design, scissor doors, and a twin-turbocharged V8 engine. It remains a rare and notable example of 1980s–1990s American supercar ambition.

## Replication for GTK theme in Xfce
The amber-on-black gauges in [Road & Track’s Vector W8 dashboard photograph](https://hips.hearstapps.com/roadandtrack/assets/16/42/gallery-1463590885-vector-w8-twinturbo-3.jpg) inspired the segmented progress bars and continuous level meters in GTK 3 and 4. The surrounding controls use a darker brown palette for a fighter-jet cockpit feel.

## Install for your user

Run these commands from the project directory as your regular user. The
scripts use `/usr/bin/python3` and leave your active Xfce settings unchanged.

```sh
./install.sh --dry-run
./install.sh
```

This installs GTK 3, GTK 4, panel styling, both Xfwm4 scales and prebuilt cursors.
It uses your existing desktop icons and wallpaper. Earlier installations with
managed icon themes retain their uninstall records, but updates no longer
build or install icon packs.

### Activate the theme

1. Open **Settings → Appearance → Style** and choose **Vector W8**.
2. Open **Settings → Window Manager → Style** and choose **Vector-W8**.
3. In **Panel Preferences → Appearance**, set **Background → Style** to
   **None (use system style)** so the panel bezel is visible. The clock, power,
   and audio plugins pick up readout styling where available. If you use the
   Xfce Sensors plugin, set its displayed sensor colors to `#C97814` in the
   plugin preferences for matching amber text.

The theme supports GTK 3 and GTK 4 applications, the GTK 3 Xfce panel and Xfwm4 decorations on X11. GTK 2 is unsupported. Applications using libadwaita or custom styles may look different.

If GTK 4 apps keep another theme, check `~/.config/gtk-4.0/gtk.css` for global overrides. Back up any custom rules before changing them. Reopen the affected applications after changing the theme.

### Recommended fonts (optional)

For a compact pixel font, open [Compass 1101 UI](fonts/Compass1101UI.ttf)
in a font viewer and choose **Install**. Under **Settings → Appearance → Fonts**,
select **Compass 1101 UI** as the default font and try 10 pt. This variant
keeps digits equally wide and uses proportional spacing for text.

For terminals and other fixed-width text, use the original
[Compass 1101](fonts/Compass1101.ttf) as the default monospace font.
To rebuild the UI variant from the original, install FontTools and run
`python3 fonts/build-ui.py`.

You can also use these VGA fonts from the Chicago95 bundle.
In **Settings → Appearance → Fonts**, choose the following settings.

| Xfce setting | Font | Suggested size |
| --- | --- | --- |
| Default font | Less Perfect DOS VGA | 10 pt |
| Default monospace font | More Perfect DOS VGA | 10 pt |

Vector W8 works with your existing fonts. The installer leaves your font
settings unchanged and does not install any fonts.

### Optional dark mode for other apps

GTK 3 and GTK 4 include dark stylesheets. Selecting Vector W8 does not change
your desktop color preference. To request dark mode across compatible apps
for your account, run the installer with the optional flag.

```sh
./install.sh --prefer-dark --dry-run
./install.sh --prefer-dark
```

You can combine this with `--auto-hidpi`. The flag uses PyGObject and the
writable GSettings key `org.gnome.desktop.interface color-scheme` when
available. If support is missing, the theme still installs. Ordinary updates
leave the preference alone. Uninstall restores the prior setting, including
an unset default, if the installer changed it and it still reads
`prefer-dark`. If restoration is unavailable, the installer keeps the
record so you can retry `./uninstall.sh` in your desktop session.

Reopen affected apps after changing the preference. Results vary across
Xfce distributions and desktop portal backends.

- **libadwaita** apps may use their own dark palette without the amber styling.
- **Flatpak** apps may receive the portal preference even when the sandbox
  cannot load the host theme.
- **Electron** apps may have their own appearance setting. Select the system
  option where available.
- **Qt** apps use their own styles and palettes. Check your Qt platform
  theme or the app’s appearance settings if they stay light.

## Uninstall and restore

Switch away from Vector W8 in Xfce before removing it. Use the same account
and XDG paths you used to install it.

```sh
./uninstall.sh --dry-run
./uninstall.sh
```

The first install renames existing destinations to hidden siblings such as
`.Vector-W8.w8-original`. Updates keep those originals. Uninstall restores
them and removes components that had no previous copy. If you edit or add
files inside a managed directory, an update or uninstall saves the whole
modified directory beside it as `.Vector-W8.w8-saved-<id>` and prints its
path. Copy your edits back manually if needed.
Keep the hidden backups and the installation record in
`${XDG_STATE_HOME:-$HOME/.local/state}/vector-w8/install.json` until removal.
If an expected backup is missing, restore it at the reported path before
retrying. A dry run previews destinations without building assets.

## Dashboard references

- [Car and Driver's 1991 road test](https://www.caranddriver.com/reviews/a44174591/1991-vector-w8-twinturbo-by-the-numbers/)
  describes the illuminated square switches and four-page instrument display.
- [Road & Track's 1991 first drive](https://www.roadandtrack.com/car-culture/a29216/vector-w8-twin-turbo-first-drive/)
  describes the matte dashboard and electroluminescent display.
- [Bring a Trailer's 1993 W8 cockpit reference](https://bringatrailer.com/2014/02/16/aeromotive-engineering-2100-mile-1993-vector-w8-2/)
  documents the orange-on-black screen behind the theme's readout palette.

## GTK 3 window frames

GTK 3 applications that draw their own title bars use a square near-black frame
with an amber outline when focused and a bronze outline when inactive. With
compositing enabled, the resize area extends beyond the visible frame. Tiled,
maximized and fullscreen windows drop the outer frame when GTK reports those
states. Restart open GTK 3 applications after updating the theme.

## HiDPI window frames

To follow **Appearance → Settings → Window Scaling** automatically, run
`./install.sh --auto-hidpi`. The helper uses Python 3 with PyGObject (Gio)
and starts at Xfce login. To start it immediately, run
`gio launch "${XDG_CONFIG_HOME:-$HOME/.config}/autostart/vector-w8-hidpi.desktop"`.
It selects Vector-W8 at 1× and Vector-W8-xhdpi at 2× only while either
Vector W8 frame theme is selected. Other themes are left alone. This setting
applies to the whole session. Reinstalling with `./install.sh` preserves a disabled autostart entry.
Use `./install.sh --auto-hidpi` to enable it again. Disable it in
**Session and Startup → Application Autostart** and log out and back in,
or run `./uninstall.sh` to remove all managed components.

The helper skips Wayland sessions and leaves unsupported scale values alone.
It uses a single Xfce scale for the session and does not implement fractional
or per-monitor scaling.

### Testing HiDPI on Xfce 4.22

The [Xfce 4.22 roadmap](https://wiki.xfce.org/releng/4.22/roadmap) tracks
development. Automatic scaling of custom Xfwm4 frames is unverified. Keep
both frame sizes available when testing a new release.

Run `bash tests/hidpi-status.sh` from the checkout to inspect the session,
GTK theme, scale, fonts, Xfwm4 selection and helper status without changing
settings. On Wayland, the saved Xfwm4 selection may be unrelated to the
visible decorations.

To check for double scaling on X11, use a test login with Auto HiDPI off.

1. Select **Vector-W8** frames at 1×. Run `bash tests/hidpi-status.sh --measure`
   and click an unmaximized window with an Xfwm4 title bar. Record the
   left and right widths. This step needs `xprop`.
2. Switch to 2×, keeping **Vector-W8** selected. Reopen the same app and
   repeat the measurement. If both sides already doubled, keep the base
   theme and leave Auto HiDPI off. If they stayed the same, try
   **Vector-W8-xhdpi** and verify that the widths double only once.
3. At both scales, run `python3 tests/gauges.py`. Check GTK 3 and GTK 4
   segment spacing, text clipping, panel icons and the workspace switcher.
   Return to 1× and check that the original frame widths return with
   **Vector-W8** selected.

### Manual selection

With **Appearance → Settings → Window Scaling** set to **2×**, choose **Vector-W8-xhdpi** in **Window Manager → Style**.

The installer builds these frames automatically. For a manual build, run

```sh
python3 build-xhdpi.py "${XDG_DATA_HOME:-$HOME/.local/share}/themes/Vector-W8-xhdpi"
```

Select **Vector-W8** window frames when using 1× scaling. Xfce exposes GTK
scaling and Xfwm4 decoration size as separate settings.
[HiDPI settings in the Xubuntu guide](https://docs.xubuntu.org/user/en_GB/settings-hardware.html)

## X11 cursors

The optional Vector W8 Cursors theme includes 24, 32, 48 and 64 px pointers.
Adwaita supplies other shapes, including busy cursors. For a manual install, preserve the cursor aliases with these commands.

```sh
mkdir -p "$HOME/.icons"
cp -a cursors/Vector-W8-Cursors "$HOME/.icons/"
```

Select **Vector W8 Cursors** in **Settings → Mouse and Touchpad → Theme**.
Try 24 px at 1× or 48 px at 2×. To rebuild the included files after editing
the shapes, run `/usr/bin/python3 cursors/build.py` with PyGObject, GdkPixbuf,
SVG support and `xcursorgen` installed.

## Fonts
This included fonts are optional, it can be installed. Compass 1101 is an independent historical recreation of the bitmap typeface found in the GRiD Compass 1101. The TrueType implementation was newly generated from the original raster character patterns for digital preservation.

No original BIOS executable code is included. All trademarks belong to their respective owners. This project is unaffiliated with and is not endorsed by GRiD Systems Corporation or its successors.

## Verification

Run `/usr/bin/python3 tests/theme-assets.py` to check frame
dimensions, cursor rebuilds and installer rollback copies in a
temporary directory. GTK CSS parsing requires a graphical session. The cursor
check requires `xcursorgen`.

Run `/usr/bin/python3 tests/dark-mode.py` to check opt-in and restoration
with an isolated keyfile backend and the GNOME desktop interface schema.

Run `bash tests/auto-hidpi.sh` to exercise scale changes, theme selection,
Xfconf restarts and autostart preferences on a private session bus. This test
uses Debian's Xfconf service file and requires `desktop-file-validate`.


## Credits

The GTK 3 wordmark adapts [In Vitrio’s Vector W8 badge photograph](https://commons.wikimedia.org/wiki/File:Vector_W8_car_badge.jpg) from Wikimedia Commons. The redrawn lettering, amber palette and GTK 3 inscription are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). See [LICENSE](LICENSE) for the theme code.
