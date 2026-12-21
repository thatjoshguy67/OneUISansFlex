"""Regression checks for the condensed caption drawings in 1.121."""
from itertools import product
from math import atan2, radians, tan

from src.narrow import NINE


def check_black_bowls(gs, loc):
    # Rotate 9 into the same coordinate system as 6. A counter can stay
    # open while becoming rectangular or leaving a spike on the shoulder.
    for name in ('six', 'nine'):
        p = gs[name]._getGlyphAndOffset()[0].coordinates
        if name == 'nine':
            p = [(-p[i][0], -p[i][1]) for i in NINE]
        sides = (p[1][1] - p[0][1], p[9][1] - p[10][1])
        assert all(0 <= h <= 10 for h in sides), (name, loc, sides)
        assert all(p[i][0] <= p[i+1][0] for i in range(27, 35)), (name, loc)
        # The heavy shoulder now meets the stem lower on 9 (higher on
        # 6). Keep the small return and check the arc independently of
        # the stroke measurements, which cannot detect a flat ledge.
        assert 3 <= p[34][0] - p[27][0] <= 6, (name, loc)
        assert p[27][1] - p[30][1] >= 5 and p[34][1] - p[31][1] >= 5, (name, loc)
        if loc['ROND'] == 100 and loc['GRAD'] == 75:
            assert p[30] == p[31], (name, loc, p[30], p[31])
            assert p[38][1] - p[30][1] == 75, (name, loc)
            # Midpoints of the three quadratic segments, including the
            # implied on-curve points between adjacent off-curve handles.
            for i, weights, target in ((34, (2, 5, 1), (19, -49)),
                                       (35, (1, 6, 1), (54, -19)),
                                       (36, (1, 5, 2), (99, -2))):
                for axis, origin in enumerate((p[23][0], p[38][1])):
                    mid = sum(w * p[i+j][axis] for j, w in enumerate(weights)) / 8
                    assert abs(mid - origin - target[axis]) <= 1, (name, loc, i, mid)
        angles = [atan2(p[i+1][1] - p[i][1], p[i+1][0] - p[i][0]) for i in range(34, 38)]
        assert radians(56) <= angles[0] <= radians(64), (name, loc, angles)
        assert all(a > b for a, b in zip(angles, angles[1:])), (name, loc, angles)
        for start in (18, 29):
            ys = [y for x, y in p[start:start+4]]
            assert max(ys) - min(ys) <= 1, (name, loc, ys)
        edges = [(23, 53, 0), (9, 53, 0), (43, 1, 0),
                 (56, 19, 1), (38, 4, 1), (13, 48, 1)]
        strokes = [p[i][axis] - p[j][axis] for i, j, axis in edges]
        assert max(strokes) - min(strokes) <= 3, (name, loc, strokes)
        if loc['GRAD'] == 75:
            assert all(w == 128 for w in strokes), (name, loc, strokes)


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
        loc = dict(wght=900, wdth=60, opsz=8, GRAD=grade, ROND=rounding, slnt=-11*italic)
        gs = font.getGlyphSet(location=loc)
        if not italic:
            check_black_bowls(gs, loc)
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
        loc = dict(wght=weight, wdth=width, opsz=size, GRAD=grade, ROND=rounding, slnt=-11*italic)
        p = font.getGlyphSet(location=loc)['e']._getGlyphAndOffset()[0].coordinates
        assert abs(p[34][1] - p[22][1] - expected) < .1, loc
