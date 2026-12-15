# Vector W8 boot menu

![Vector W8 running in GRUB under QEMU](preview.png)

This standalone GRUB 2 concept targets **1280 × 720**. The car, lettering
and keyboard guide are drawn into the background. GRUB renders the entries,
selection, countdown and progress bar. The five example entries come from
`demo.cfg` and only print a message. The theme itself lives in
[vector-w8](vector-w8/theme.txt) and uses the entries supplied by GRUB.

## W8 display references

The layout follows the W8 chassis screen. [Road & Track’s 1991 road test](https://www.roadandtrack.com/car-culture/a29216/vector-w8-twin-turbo-first-drive/)
describes four instrument pages with a gear indicator down the left side.
The [cockpit photograph published by Monochrome](https://monochrome-watches.com/app/uploads/2024/08/1991-Vector-W8-Twin-Turbo-Gerald-Jerry-Alden-Wiegert-RM-Sothebys-Turbollection-Monterey-Car-Week-6.jpg)
shows the central car outline, upper readouts and lower page controls.

The [amber side elevation](../assets/vector-w8-outline.svg) adapts [VectorV8.png by Malyszkz](https://commons.wikimedia.org/wiki/File:VectorV8.png) under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The drawing simplifies the closed door, side intakes and wheels for the display.

The illustration stays in Park. The amber bar in the boot list shows the
actual selection. The top readout shows the GRUB timeout in place of the
car’s mileage and clock. Pressing an arrow key cancels the countdown.
The four boxes below the menu explain keyboard commands.

## Try it in a VM

From the repository root, run `bash grub/preview.sh` as a regular user.
Use the arrow keys to select an entry and cancel the timer. Close the QEMU
window to exit. The VM uses temporary firmware variables and a read-only
virtual disk. The GTK installer leaves GRUB alone.

The script uses Bash, grub-mkstandalone, grub-script-check, x86_64-efi GRUB
modules, QEMU x86 and OVMF. On Debian with grub-common, qemu-system-x86
and ovmf available, you can extract the modules without installing a new
bootloader. Run these commands from the repository root.

```sh
work=$(mktemp -d)
(cd "$work" && apt download grub-efi-amd64-bin && dpkg-deb -x ./*.deb .)
GRUB_MODULES="$work/usr/lib/grub/x86_64-efi" bash grub/preview.sh
```

Set `OVMF_DIR` if the 4M code and variable templates are outside
`/usr/share/OVMF`. The preview was tested with Debian GRUB 2.12 in QEMU
using UEFI. Other resolutions and physical firmware are untested.

## Rebuild the artwork

The header uses the Vector and W8 layers from the [local badge](../assets/vector-w8-gtk.svg). See [badge credit and license](vector-w8/BADGE-CREDIT.md).

Run `/usr/bin/python3 grub/draw.py` with Pycairo, PyGObject, GTK 3, GdkPixbuf SVG support and DejaVu Sans Mono Bold
available. The bundled PF2 is a conversion of DejaVu Sans Mono Bold under
the [font license](vector-w8/FONT-LICENSE). Regenerate it with

```sh
grub-mkfont -n Vector -s 22 -o grub/vector-w8/menu.pf2 \
  /usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf
```
