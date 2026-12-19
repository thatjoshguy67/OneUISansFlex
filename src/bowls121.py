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


def apply(font):
    for name, ids, sign in [('six', range(68), 1), ('nine', NINE, -1)]:
        vs = font['gvar'].variations[name]
        for italic in (False, True):
            for weight in (0, -1, 1):
                support = dict(wdth=(-1, -1, 0))
                row = moves(weight, name)
                if italic:
                    support['ital'] = (0, 1, 1)
                    row = [(round(y*tan(radians(11))), 0) for x,y in row]
                if weight:
                    support['wght'] = (min(weight,0), weight, max(weight,0))
                    row = [(x-u,y-v) for (x,y),(u,v) in zip(row,base,strict=True)]
                else:
                    base = row
                delta = [(0, 0)] * 72
                for i,(x,y) in zip(ids,row,strict=True):
                    delta[i] = (sign*x, sign*y)
                vs.append(TupleVariation(support,delta))
        font['gvar'].variations[name] = pack_rows(vs)
