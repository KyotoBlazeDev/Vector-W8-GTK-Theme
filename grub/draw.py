"""Render the Vector W8 GRUB instrument panel from the project SVGs."""
from pathlib import Path
import cairo
from xml.etree import ElementTree as ET

import gi
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf

out = Path(__file__).resolve().parent / "vector-w8"
black, amber, gold, dim, line = "#100801", "#ffab32", "#ffcc69", "#9c5215", "#62310b"


def color(value):
    c.set_source_rgb(*(int(value[i:i+2], 16)/255 for i in (1, 3, 5)))


def rect(x, y, w, h, ink):
    color(ink)
    c.rectangle(x, y, w, h)
    c.fill()


def path(points, ink, width):
    color(ink)
    c.new_path()
    for x, y in points:
        c.line_to(x, y)
    c.set_line_width(width)
    c.stroke()


def label(x, y, text, size=18, ink=amber, spacing=2):
    c.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    color(ink)
    for ch in text:
        c.move_to(x, y)
        c.show_text(ch)
        x += round(size*.602) + spacing


def frame(x, y, w, h, cut, ink, weight):
    path([(x+cut,y),(x+w-cut,y),(x+w,y+cut),(x+w,y+h-cut),
          (x+w-cut,y+h),(x+cut,y+h),(x,y+h-cut),(x,y+cut),(x+cut,y)], ink, weight)


def coupe():
    source = out.parents[1] / "assets/vector-w8-outline.svg"
    car = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(source), 782, 204, True)
    c.save()
    Gdk.cairo_set_source_pixbuf(c, car, 299, 106)
    c.paint()
    c.restore()


def wordmark():
    # Use the two badge layers without the GTK-specific inscription.
    source = ET.parse(out.parents[1] / "assets/vector-w8-gtk.svg")
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                     width="300", height="40", viewBox="45 26 892 119")
    for name in ("vector", "w8"):
        layer = source.find(f"*[@id='{name}']")
        if layer is None:
            raise ValueError(f"Missing badge layer {name}")
        svg.append(layer)
    loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
    loader.write(ET.tostring(svg))
    loader.close()
    c.save()
    Gdk.cairo_set_source_pixbuf(c, loader.get_pixbuf(), 170, 47)
    c.paint()
    c.restore()


surface = cairo.ImageSurface(cairo.FORMAT_RGB24,1280,720)
c = cairo.Context(surface)
rect(0,0,1280,720,black)
# The parked gear indicator belongs to the illustration, not the boot list.
frame(24,20,1232,680,14,dim,2)
rect(144,40,2,551,amber)
for i,gear in enumerate("PRND21"):
    y = 45 + i*96
    if i == 0:
        rect(51,y,66,64,amber)
    label(70,y+50,gear,48,black if i == 0 else amber,0)
wordmark()
rect(172,96,1036,2,dim)
coupe()
label(172,326,"BOOT SELECTION",18,gold,2)
rect(387,318,821,2,dim)
label(1081,76,"GNU GRUB",18,gold,4)
rect(44,598,1192,2,amber)
# The original screen's page strip doubles as a keyboard legend in GRUB.
for x,w,key,action in [(46,277,"↑ ↓","SELECT"),(344,278,"ENTER","BOOT"),
                       (643,222,"E","EDIT"),(886,348,"C","COMMAND LINE")]:
    frame(x,620,w,58,0,amber,2)
    kw = len(key)*14+36
    rect(x,620,kw,58,amber)
    label(x+18,657,key,22,black,1)
    label(x+kw+(w-kw-len(action)*14)//2,657,action,22,amber,1)
surface.write_to_png(str(out/"cockpit.png"))
for name,ink in [("select",amber),("track","#3b1a04"),("thumb",amber)]:
    tile = cairo.ImageSurface(cairo.FORMAT_RGB24,8,8)
    c = cairo.Context(tile)
    rect(0,0,8,8,ink)
    tile.write_to_png(str(out/(name+"_c.png")))
