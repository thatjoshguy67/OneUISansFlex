"""Regression checks for the condensed caption drawings in 1.121."""
from itertools import product
from math import radians, tan


def check(font):
    # Horizontal span of each counter after undoing italic shear. Measure
    # the top and bottom counters of 8 separately in both sets of figures.
    counters = (
        ('g', 82, 71, 175),
        ('six', 1, 9, 170), ('nine', 0, 9, 169),
        ('eight', 59, 50, 167), ('eight', 75, 82, 177),
        ('glyph03280', 0, 7, 143), ('glyph03283', 0, 6, 142),
        ('glyph03282', 50, 44, 143), ('glyph03282', 63, 69, 154),
    )
    for grade, rounding, italic in product((-75, 0, 75), (0, 50, 100), (0, 1)):
        loc = dict(wght=900, wdth=60, opsz=8, GRAD=grade, ROND=rounding, ital=italic)
        gs = font.getGlyphSet(location=loc)
        for name, right, left, minimum in counters:
            p = gs[name]._getGlyphAndOffset()[0].coordinates
            x, y = p[right]
            u, v = p[left]
            span = (x - u) - (y - v) * italic * tan(radians(11))
            assert span >= minimum - 2, (name, loc, span)
        for name, upper, lower, minimum in (
            ('a', (7, 15), (30, 38), 53),
            ('e', (11, 23), (47, 55), 86),
            ('g', (10, 14), (49, 57), 63),
        ):
            p = gs[name]._getGlyphAndOffset()[0].coordinates
            gap = min(y for x, y in p[slice(*upper)]) - max(y for x, y in p[slice(*lower)])
            assert gap >= minimum - 1, (name, loc, gap)
            if name == 'a':
                assert p[43][1] - p[50][1] >= 130, loc
            elif name == 'e':
                assert p[34][1] - p[22][1] >= 127, loc

    # Check a point inside the correction and the unchanged edges of
    # its region. Use the old 1.120 measurements outside that region.
    for weight, width, size, grade, italic, rounding, expected in (
        (650, 70, 12, 0, .5, 50, 129.65),
        (200, 60, 8, 0, 0, 0, 185.82),
        (400, 60, 8, 0, 0, 0, 154),
        (900, 60, 18, 75, 1, 100, 99),
        (900, 100, 8, 75, 1, 100, 79),
        (900, 125, 8, 75, 1, 100, 79),
    ):
        loc = dict(wght=weight, wdth=width, opsz=size, GRAD=grade, ROND=rounding, ital=italic)
        p = font.getGlyphSet(location=loc)['e']._getGlyphAndOffset()[0].coordinates
        assert abs(p[34][1] - p[22][1] - expected) < .1, loc
