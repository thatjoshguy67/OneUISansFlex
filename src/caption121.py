"""Give condensed caption counters more room in the heavier weights."""
from math import radians, tan

from fontTools.ttLib.tables.TupleVariation import TupleVariation

from compact119 import pack_rows


# Contours are numbered from zero. Expand each counter about its own
# centre so that the stems on either side lose the same amount of ink.
# The top bowl of 8 is smaller and needs slightly more width than the base.
BOWLS = {
    'g': ((1, 12, 8),),
    'six': ((0, 14, 10),),
    'nine': ((0, 14, 10),),
    'eight': ((1, 14, 8), (2, 10, 8)),
    # Old-style 6, 8, 9 have independent drawings and smaller counters.
    'glyph03280': ((0, 16, 12),),
    'glyph03282': ((1, 16, 10), (2, 12, 10)),
    'glyph03283': ((0, 16, 12),),
}


def correction(name, glyph):
    row = [(0, 0)] * len(glyph.coordinates)
    for contour, dx, dy in BOWLS.get(name, ()):
        first = glyph.endPtsOfContours[contour - 1] + 1 if contour else 0
        last = glyph.endPtsOfContours[contour]
        points = glyph.coordinates[first:last + 1]
        xs, ys = zip(*points)
        def offset(x, low, high, amount):
            return round(amount * ((2*x - low - high) / (high - low)))
        row[first:last + 1] = [(offset(x, min(xs), max(xs), dx),
                                offset(y, min(ys), max(ys), dy)) for x,y in points]

    # The open shapes need independent adjustments. Carry both tangent
    # handles with each terminal, including its coincident rounded points.
    def shift(start, end, x, y):
        row[start:end+1] = [(x,y)] * (end-start+1)

    if name == 'a':
        shift(1, 1, 0, 5)
        shift(2, 5, 0, 11)
        shift(6, 15, 0, 18)
        shift(40, 43, 0, 7)
        shift(44, 44, -6, 7)
        shift(45, 48, -16, 0)
        shift(49, 49, -7, -12)
        shift(50, 52, 0, -12)
        shift(53, 53, 0, -6)
    elif name == 'e':
        shift(23, 30, 8, 0)
        shift(31, 31, 8, 4)
        shift(32, 32, 5, 8)
        shift(33, 36, 0, 12)
        shift(37, 37, -5, 8)
        shift(38, 41, -8, 0)
        shift(42, 45, 0, -6)
        shift(46, 55, 0, -12)
    elif name == 'g':
        shift(48, 57, 0, -14)
        shift(58, 61, 0, -7)
    return row


def apply(font):
    # Measure once on the upright Black caption master. Applying these
    # same deltas at every grade keeps the grade contrast intact.
    gs = font.getGlyphSet(location=dict(wdth=60, wght=900, opsz=8))
    for name in ('a', 'e', *BOWLS):
        glyph, _ = gs[name]._getGlyphAndOffset()
        row = correction(name, glyph)
        axes = dict(wdth=(-1,-1,0), wght=(0,1,1), opsz=(-1,-1,0))
        shear = [(round(y * tan(radians(11))), 0) for x,y in row]
        variations = font['gvar'].variations[name]
        for support, moves in ((axes, row), (dict(axes, ital=(0,1,1)), shear)):
            variations.append(TupleVariation(support, moves + [(0,0)]*4))
        font['gvar'].variations[name] = pack_rows(variations)
