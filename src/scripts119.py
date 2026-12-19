"""Condensed Greek and Cyrillic bowls, using original 1.118 point indices."""
from math import radians, tan

from fontTools.ttLib.tables.TupleVariation import TupleVariation

if __package__:
    from .widths import add_knots
else:
    from widths import add_knots


# Half-lengths of the two sides, in design units at width 60. Each entry
# pairs the outside with its counter. The narrowest strokes retain the
# most travel. The two smaller eyes of в need much shorter sides than ю.
_CAP = {0: 95, 8: 95, 22: 100, 30: 100}
_LOWER = {0: 73, 8: 73, 16: 69, 24: 69}
_PHI = {0: 51, 9: 51, 18: 46, 25: 46}
TARGETS = {
    'alpha': {0: 69, 57: 65, 65: 42},
    'rho': {16: 72, 31: 43, 39: 67},
    'sigma': {0: 66, 16: 61},
    'theta': {0: 125, 8: 125, 22: 128, 30: 128},
    'Theta': _CAP, 'phi': _PHI,
    'uni0424': {0: 54, 9: 54, 18: 50, 27: 50}, 'uni0444': _PHI,  # Ф ф
    'uni042E': {0: 101, 8: 101, 55: 95, 63: 95},                 # Ю
    'uni044E': {0: 75, 8: 75, 55: 70, 63: 70},                    # ю
    'uni0431': {32: 60, 40: 33, 48: 55},                         # б
    'uni0432': {7: 23, 20: 25, 28: 19, 43: 17},                  # в
    'uni0411': {17: 38, 32: 43}, 'uni042C': {12: 37, 27: 42},    # Б Ь
    'uni042A': {17: 37, 32: 42}, 'uni044A': {17: 21, 32: 26},    # Ъ ъ
    'uni044B': {12: 21, 27: 26}, 'uni044C': {12: 21, 27: 26},    # ы ь
    'uni042D': {0: 95, 21: 100}, 'uni0404': {16: 100, 37: 95},   # Э Є
    'uni04D8': {28: 95, 49: 100},                                # Ә
    'uni04E8': _CAP, 'uni04E9': _LOWER,                          # Ө ө
    'uni0472': _CAP, 'uni0473': _LOWER,                          # Ѳ ѳ
}


def runs(gl, recipe):
    """Walk from each end of a new straight side to its horizontal tangent."""
    xy = gl.coordinates
    for extra, (index, travel) in enumerate(sorted(recipe.items())):
        i = index + extra
        lo = max((e+1 for e in gl.endPtsOfContours if e < i), default=0)
        hi = next(e for e in gl.endPtsOfContours if e >= i)
        for step, start in ((-1, i), (1, i+1)):
            run = [start]
            while True:
                k = lo + (run[-1]-lo+step) % (hi-lo+1)
                if gl.flags[k] & 1:
                    break
                run.append(k)
            assert len(run) >= 3 and xy[start][0] == xy[run[1]][0]
            assert xy[run[-1]][1] == xy[k][1]
            yield run, k, travel


def apply(font):
    locations = {w: font.getGlyphSet(location=dict(wdth=-1,wght=w), normalized=True)
                 for w in (0, -1, 1)}
    for name, recipe in TARGETS.items():
        gl = font['glyf'][name]
        variations = font['gvar'].variations[name]
        add_knots(gl, variations, [(i, 1, False, t) for i, t in recipe.items()])
        arcs = list(runs(gl, recipe))
        for weight, gs in locations.items():
            points = gs[name]._getGlyphAndOffset()[0].coordinates
            shifts = [0] * (len(points)+4)
            for run, end, travel in arcs:
                # Scale toward the fixed crown or baseline. Respect the
                # shorter arcs inside heavy counters and keep tangent handles
                # level at both ends of the turn.
                y = points[end][1]
                span = abs(points[run[0]][1]-y)
                scale = min(.44, travel*(.6 if weight == 1 else 1)/span)
                for k in run:
                    shifts[k] = round((y-points[k][1])*scale)
            upright = [(0, dy) for dy in shifts]
            italic = [(round(dy*tan(radians(11))), 0) for dy in shifts]
            if not weight:
                regular = upright, italic
            for shear, row in enumerate((upright, italic)):
                axes = {'wdth': (-1,-1,0)}
                if weight:
                    axes['wght'] = (min(0, weight), weight, max(0, weight))
                    row = [(x-u,y-v) for (x,y),(u,v) in zip(row, regular[shear])]
                if shear:
                    axes['ital'] = (0,1,1)
                if any(x or y for x,y in row):
                    variations.append(TupleVariation(axes,row))
