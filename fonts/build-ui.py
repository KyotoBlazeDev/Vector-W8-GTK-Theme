"""Build Compass 1101 UI from the bundled ROM font with FontTools."""
from pathlib import Path

from fontTools.ttLib import TTFont

folder = Path(__file__).resolve().parent
font = TTFont(folder / "Compass1101.ttf", recalcTimestamp=False)
for record in font["name"].names:
    value = {
        1: "Compass 1101 UI",
        3: "Compass1101UI-Regular-1.000",
        4: "Compass 1101 UI Regular",
        5: "Version 1.000",
        6: "Compass1101UI-Regular",
    }.get(record.nameID)
    if value:
        record.string = value.encode(record.getEncoding())

font["head"].fontRevision = 1.0
font["post"].isFixedPitch = 0
cmap = font.getBestCmap()
digits = {cmap[ord(c)] for c in "0123456789"}
printable = {cmap[i] for i in range(33, 127)}
# Keep six columns for digits and ROM symbols, trim unused columns for
# narrow letters and punctuation. Preserve one blank column between letters.
step = 85
for name in font.getGlyphOrder():
    glyph = font["glyf"][name]
    if not glyph.numberOfContours:
        font["hmtx"][name] = (4 * step, 0)
        continue
    left = glyph.xMin // 100
    columns = 6
    if name in printable - digits:
        columns = min(6, max(3, (glyph.xMax - glyph.xMin) // 100 + 1))
        left = 0
    offset = left * step - glyph.xMin * step // 100
    for i, (x, y) in enumerate(glyph.coordinates):
        glyph.coordinates[i] = (x * step // 100 + offset, y)
    glyph.recalcBounds(font["glyf"])
    font["hmtx"][name] = (columns * step, glyph.xMin)

font["OS/2"].recalcAvgCharWidth(font)
font.save(folder / "Compass1101UI.ttf")
