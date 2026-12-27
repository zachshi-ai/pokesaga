"""Small control marks drawn for this project. Avoid system-font lookups on Web."""
import math

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen


def build(path):
    # Coordinates follow a 20x20 screen grid. Each outline is filled clockwise.
    outlines = {
        "▾": [[(3,7),(17,7),(10,15)]],
        "ϟ": [[(10,1),(16,1),(11,8),(17,8),(6,19),(9,11),(3,11)]],
        "✦": [[(10,1),(13,7),(19,10),(13,13),(10,19),(7,13),(1,10),(7,7)]],
        "✧": [[(10,1),(13,7),(19,10),(13,13),(10,19),(7,13),(1,10),(7,7)],
              [(10,6),(8.5,8.5),(6,10),(8.5,11.5),(10,14),(11.5,11.5),(14,10),(11.5,8.5)]],
        "⚔": [[(1,1),(5,2),(15,12),(17,10),(18.5,11.5),(16.5,13.5),(19,16),(16,19),
               (13.5,16.5),(11.5,18.5),(10,17),(12,15),(2,5)],
              [(11,6),(15,2),(19,1),(18,5),(14,9)],
              [(1.5,11.5),(3,10),(5,12),(6.5,10.5),(9.5,13.5),(8,15),(10,17),
               (8.5,18.5),(6.5,16.5),(4,19),(1,16),(3.5,13.5)]],
        "⇠": [[(1,10),(8,3),(10,5),(6.5,8.5),(12,8.5),(12,11.5),(6.5,11.5),(10,15),(8,17)],
              [(14,8.5),(19,8.5),(19,11.5),(14,11.5)]],
        "₽": [[(4,2),(11,2),(14,3),(16,5),(16,9),(14,11),(11,12),(7,12),(7,13),(13,13),
               (13,15),(7,15),(7,18),(4,18),(4,15),(1,15),(1,13),(4,13),(4,12),(1,12),(1,9.5),(4,9.5)],
              [(7,4.5),(7,9.5),(11,9.5),(13,8),(13,6),(11,4.5)]]
    }

    def arc(r, degrees):
        return [(10+r*math.cos(math.radians(d)),10+r*math.sin(math.radians(d))) for d in degrees]

    turn = (arc(8.5, range(47,316,4)) + [(17,.5),(17,8),(10,8)]
            + arc(5.5, range(311,46,-4)))
    outlines["↻"] = [turn]
    outlines["↺"] = [[(20-x,y) for x,y in reversed(turn)]]

    names = {ord(c): "uni%04X" % ord(c) for c in outlines}
    widths = {}
    glyphs = {}
    for char, paths in [("",[]), *outlines.items()]:
        name = names[ord(char)] if char else ".notdef"
        pen = TTGlyphPen(None)
        start = 1000
        for row in paths:
            verts = [(round(x*48),round(850-y*48)) for x,y in row]
            start = min(start, min(x for x,y in verts))
            pen.moveTo(verts[0])
            for p in verts[1:]:
                pen.lineTo(p)
            pen.closePath()
        glyphs[name] = pen.glyph()
        widths[name] = (960,start if paths else 0)

    builder = FontBuilder(1000, isTTF=True)
    builder.setupGlyphOrder(list(glyphs))
    builder.setupCharacterMap(names)
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics(widths)
    builder.setupHorizontalHeader(ascent=880, descent=-120)
    builder.setupNameTable({"familyName":"Field Controls","styleName":"Regular",
                            "psName":"FieldControls-Regular","fullName":"Field Controls Regular"})
    builder.setupOS2(sTypoAscender=880,sTypoDescender=-120,usWinAscent=880,usWinDescent=120)
    builder.setupPost()
    builder.font.recalcTimestamp = False
    builder.font["head"].created = builder.font["head"].modified = 3786912000
    builder.save(path)
