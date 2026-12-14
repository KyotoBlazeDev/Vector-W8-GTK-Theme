#!/usr/bin/env python3
"""Compile the Vector W8 X11 cursor theme from 24-unit vector paths."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf

THEME = Path(__file__).resolve().parent / "Vector-W8-Cursors"
SIZES = (24, 32, 48, 64)
# Names, hotspot, ivory silhouette, amber detail.
POINTERS = [
    ("left_ptr default arrow top_left_arrow", (3, 2),
     "M3 2L19 14H12L16 21L12 23L8 15L3 20Z", "M6 8L11 12H6Z"),
    ("hand2 pointer hand1", (8, 3),
     "M6 12V4L7 3H9L10 4V9H13V10H16V11H19L20 13V18L17 22H9L2 14L3 12L6 14Z",
     "M9 17H17V20H10Z"),
    ("xterm text", (12, 12),
     "M7 2H17V5H14V19H17V22H7V19H10V5H7Z", "M11 9H13V15H11Z"),
    ("crosshair cross", (12, 12),
     "M11 2H13V8H11Z M11 16H13V22H11Z M2 11H8V13H2Z M16 11H22V13H16Z",
     "M11 11H13V13H11Z"),
    ("fleur move all-scroll", (12, 12),
     "M12 1L17 6H14V10H18V7L23 12L18 17V14H14V18H17L12 23L7 18H10V14H6V17L1 12L6 7V10H10V6H7Z",
     "M10 10H14V14H10Z"),
]
RESIZE = [
    ("ew-resize e-resize w-resize sb_h_double_arrow left_side right_side col-resize", 0),
    ("ns-resize n-resize s-resize sb_v_double_arrow top_side bottom_side row-resize", 90),
    ("nwse-resize nw-resize se-resize top_left_corner bottom_right_corner", 45),
    ("nesw-resize ne-resize sw-resize top_right_corner bottom_left_corner", -45),
]


def compile_cursor(tmp, names, hot, shape, accent, angle=0):
    name, *aliases = names.split()
    dest = THEME / "cursors" / name
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">
      <g transform="rotate({angle} 12 12)">
        <path d="{shape}" fill="#fff6e6" stroke="#100c08" stroke-width="1.6" stroke-linejoin="round"/>
        <path d="{accent}" fill="#ffad55"/>
      </g>
    </svg>"""
    source = tmp / "cursor.svg"
    source.write_text(svg)
    config = []
    for size in SIZES:
        image = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(source), size, size, True)
        image.savev(str(tmp / f"{size}.png"), "png", [], [])
        x, y = (round(coord * size / 24) for coord in hot)
        config.append(f"{size} {x} {y} {size}.png")
    (tmp / "config").write_text("\n".join(config) + "\n")
    run(["xcursorgen", "config", str(dest)], cwd=tmp, check=True)
    for alias in aliases:
        link = dest.with_name(alias)
        if not link.is_symlink() or link.readlink() != Path(name):
            link.symlink_to(name)


if __name__ == "__main__":
    (THEME / "cursors").mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as directory:
        for pointer in POINTERS:
            compile_cursor(Path(directory), *pointer)
        for names, angle in RESIZE:
            compile_cursor(Path(directory), names, (12, 12),
                           "M1 12L7 6V10H17V6L23 12L17 18V14H7V18Z",
                           "M9 11H15V13H9Z", angle)
