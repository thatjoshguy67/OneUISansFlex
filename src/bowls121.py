"""Balance the two sides of condensed 6 and the corresponding turns on 9."""
from math import radians, tan

from fontTools.ttLib.tables.TupleVariation import TupleVariation
from compact119 import pack_rows
from narrow import NINE


def moves(weight, name):
    # Shift the upper spine, inner left and inner right edges independently.
    # These shifts keep the outer bounds and all figure advances unchanged.
    upper, left, right, depth = {
        -1: (1, -12, 0, 36),
        0: (5, -10, -2, 35),
        1: (0, -19, 0, 20),
    }[weight]
    # The rotated outer edge of 9 is one unit farther from its counter.
    if name == 'nine' and weight == 0:
        right += 1
    row = [(0, 0)] * 68
    for i in (0, 1, 2, 16):
        row[i] = (right, 0)
    for i, ratio in enumerate((.35, .78, 1, 1, 1, 1, .55), 6):
        row[i] = (round(left*ratio), 0)
    for i in (3, 4, 5, 13, 14, 15):
        row[i] = (round((left+right)/4), 0)
    row[21] = (round(upper*.5), 0)
    row[22] = row[23] = (upper, 0)
    # Extend the spine into the join and turn more of the upper-left
    # quadrant before reaching the crest. Move the return as a unit.
    for i in range(24, 35):
        row[i] = (upper, -depth)
    row[35] = (upper+2, 5-depth)
    row[36] = (upper+11, -round(depth*.37))
    row[37] = (11, 0)
    return row


def black(caption, rounded, name):
    # Offset the Black master after both the stem and caption adjustments.
    # The 8 pt cut had two separate corrections opening the same counter.
    row = [(0, 0)] * 68

    # Bring the counter back to four continuous turns. The side knots
    # nearly meet at the centre instead of tracing two long straight lines.
    normal = [
        (0, 22), (0, -25), (0, -16), (-4, 0), (-6, 0), (-6, 0),
        (-5, 0), (-1, -6), (-3, -18), (-3, -23), (-3, 21), (-3, 13),
        (-5, 0), (-6, 0), (-6, 0), (-4, 0), (0, 15),
    ]
    small = [
        (-10, 25), (-10, -27), (-10, -20), (-9, -9), (-8, -9), (-8, -9),
        (-5, -9), (2, -15), (6, -22), (6, -24), (6, 23), (6, 20),
        (-1, 6), (-7, 6), (-7, 6), (-9, 6), (-10, 22),
    ]
    row[:17] = small if caption else normal
    if name == "nine" and caption:
        for i in (0, 1, 2, 16):
            dx, dy = row[i]
            row[i] = (dx + 1, dy)
    x = -12 if caption else 0
    y = 16 if caption else 3
    for i in (18, 19, 20):
        row[i] = (-3, y)
    row[17] = (-8, 6 + round(.32*y)) if rounded else (-2, round(.55*y))
    row[21] = (x-1, y)
    row[22] = (x-1, round(y*.7))
    row[23] = (x, 0)
    # The narrow Black shoulder rises 69 units over a 117-unit run.
    # Start the curve at about 60 degrees, easing into the crest without
    # the flat step at the spine. Keep the tiny return on the same tangent.
    for i, (u, v) in enumerate([
        (0, 4), (0, 1), (0, 7), (-5, 7), (-5, 4), (-4, 2),
        (-2, 2), (-2, 2), (0, 2), (1, 4), (2, 7), (5, 8),
        (-5, -3), (-9, 1), (-1, 0), (-1, 0), (5, 0)], 24):
        row[i] = (x+u if i <= 35 else round(x*.5)+u, v)
    if name == 'six':
        # Align the shoulder handles on the two rotated outlines.
        for i in (33, 35, 36, 37):
            dx, dy = row[i]
            row[i] = (dx-1, dy)
        if rounded:
            row[32] = (x-1, 2)
    if not rounded:
        row[30] = (x-4, 2)
        row[31] = (x, 2)
    row[41] = (-2, 1)
    row[42] = (0, 3)
    row[43] = (0, -12)
    row[44] = (0, 10)
    row[50] = (2, 0)
    row[51] = (0, -20)
    row[52] = (0, -30)
    return row


def apply(font):
    for name, ids, sign in [('six', range(68), 1), ('nine', NINE, -1)]:
        vs = font['gvar'].variations[name]
        regular = moves(0, name)
        heavy = black(False, False, name)

        def add(row, base=None, **axes):
            for italic in (False, True):
                def project(points):
                    if italic:
                        return [(round(y * tan(radians(11))), 0) for x, y in points]
                    return points

                support = dict(wdth=(-1, -1, 0), **axes)
                if italic:
                    support['ital'] = (0, 1, 1)
                shifts = project(row)
                if base is not None:
                    shifts = [(x-u, y-v) for (x, y), (u, v)
                              in zip(shifts, project(base), strict=True)]
                delta = [(0, 0)] * 72
                for i, (x, y) in zip(ids, shifts, strict=True):
                    delta[i] = (sign*x, sign*y)
                if any(x or y for x, y in shifts):
                    vs.append(TupleVariation(support, delta))

        add(regular)
        add(moves(-1, name), regular, wght=(-1, -1, 0))
        add(moves(1, name), regular, wght=(0, 1, 1))
        add(heavy, wght=(0, 1, 1))
        add(black(True, False, name), heavy, wght=(0, 1, 1), opsz=(-1, -1, 0))
        add(black(False, True, name), heavy, wght=(0, 1, 1), ROND=(0, 1, 1))
        font["gvar"].variations[name] = pack_rows(vs)
