"""One UI Sans Flex 1.110. Refine the 1.109 intermediate before export."""
from collections import defaultdict
import json
from pathlib import Path
from math import acos, cos, sin, sqrt, tan
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables.TupleVariation import TupleVariation

import build_font as build
from positioning import case_feature, pair_spacing
from fixes.terminals import apply_terminals


def joins(font):
    # The inner ends of the K arms are buried in overlapping strokes.
    # Trimming those corners exposes the two caps at the junction.
    for name, leg in [('K', 32), ('k', 16)]:
        for v in font['gvar'].variations[name]:
            if 'ROND' in v.axes:
                for i in (*range(4), *range(12, 16), *range(leg, leg+8)):
                    v.coordinates[i] = (0, 0)
        yield name


def symbol_ends(name, source, shear):
    result = {}
    # Brace terminals have almost no straight run. Move the shoulders
    # back into the curve, retaining horizontal tangents on both sides.
    for j in {'braceleft': (5, 22, 54), 'braceright': (28, 45, 62)}.get(name, []):
        def point(i):
            x, y = source[i % len(source)]
            return complex(x-shear*y, y)
        a, b = point(j), point(j+7)
        tip = (a+b)/2
        edge = (b-a)/2
        reach = 1j*edge
        def put(i, z):
            result[i % len(source)] = (z.real+shear*z.imag, z.imag)

        for i, step in [(j+3, -1), (j+4, 1)]:
            # Stop each quadrant early when the spine is less than
            # one radius away. Continue on that tangent into the stem.
            h = 2 if j in (5, 45) else 3
            stem = point(i+(5+h)*step)
            room = abs((tip.real-stem.real)/reach.real)
            angle = acos(max(0, 1-.65*room))
            k = tan(angle/4)
            side = step*edge
            end = tip+(cos(angle)-1)*reach+sin(angle)*side
            tangent = -sin(angle)*reach+cos(angle)*side
            for m, z in enumerate([tip, tip+k*side, end-k*tangent, end, end]):
                put(i+m*step, z)
            pull = .47*(stem.real-end.real)/tangent.real
            put(i+5*step, end+pull*tangent)
    return result


def symbols(font):
    cuts = {'K': [4, 16, 24, 40], 'k': [4, 24, 32, 40],
            'bracketleft': [4, 14], 'bracketright': [6, 22],
            'quotesingle': [0, 8], 'trademark': [8, 20, 28, 32, 64],
            'registered': [36, 83], 'braceleft': [], 'braceright': []}
    curves = {'copyright': [range(40, 54), range(72, 58, -1)]}
    apply_terminals(font, build, curves, cuts, extra=symbol_ends)
    return cuts.keys() | curves.keys()


def counters(font):
    # Maximum displacements at Black Condensed with positive grade.
    # Each span moves the on-curve point together with its handles.
    changes = defaultdict(dict)
    def shift(name, start, end, dx=0, dy=0):
        for j in range(start, end):
            changes[name][j] = dx, dy

    def expand(name, start, end, cx, cy, fx, fy):
        gs = font.getGlyphSet(location=dict(wght=900, wdth=80, GRAD=75))
        points = gs[name]._getGlyphAndOffset()[0].coordinates
        for i in range(start, end):
            x, y = points[i]
            changes[name][i] = (x-cx)*fx, (y-cy)*fy

    expand('at', 100, 114, 400, 281, .25, .12)
    expand('at', 64, 84, 420, 276, .06, .05)
    shift('at', 61, 64, 6, -3)
    # Both percent rings and the per mille sign share this drawing.
    expand('glyph00081', 0, 12, 187, 198, .22, .08)
    expand('glyph00081', 12, 24, 187, 198, -.032, -.012)
    shift('a', 1, 6, dy=8)
    shift('a', 30, 36, dy=-4)
    expand('a', 36, 50, 239, 170, .045, .15)
    shift('e', 9, 17, dy=5)
    shift('e', 17, 25, dy=-4)
    shift('e', 31, 34, dy=8)
    shift('e', 39, 42, dy=-7)
    expand('g', 58, 74, 250, 283, .09, .09)
    shift('s', 23, 27, dy=9)
    shift('s', 28, 32, dy=-3)
    shift('s', 2, 6, dy=3)
    shift('s', 49, 53, dy=-9)
    expand('eight', 44, 56, 264, 501, .065, .10)
    expand('eight', 56, 70, 264, 217, .065, .10)
    shift('B', 32, 33, dx=6)
    shift('B', 33, 40, dy=7)
    shift('B', 40, 46, dy=-7)
    shift('B', 46, 49, dx=6)
    shift('B', 49, 52, dy=7)
    shift('B', 52, 55, dy=-7)
    shift('B', 55, 56, dx=6)
    shift('M', 8, 16, dy=-16)
    shift('M', 28, 36, dx=7)
    shift('M', 52, 60, dx=-7)
    for name, offsets in changes.items():
        for grade, factor in [(0, .65), (1, .35)]:
            for it in (0, 1):
                vec = [(0, 0)] * (len(font['glyf'][name].coordinates)+4)
                for j, (x, y) in offsets.items():
                    if it:
                        x, y = y*build.slope, 0
                    vec[j] = round(factor*x), round(factor*y)
                if any(x or y for x,y in vec):
                    support = build.region((1, -1, grade, it, 0, 0))
                    font['gvar'].variations[name].append(TupleVariation(support, vec))
    return changes.keys()


def fit_ligature(parts, loc):
    """Fit the arms to their neighbours in upright space at each master."""
    weight, width, grade, italic, rounded, _ = loc
    shear = italic*build.slope
    black = max(0, weight)
    narrow = max(0, -width)
    pressure = black*(.5+.5*narrow) + .15*italic*(1+weight)
    def x(p):
        return p[0]-shear*p[1]
    def move(coords, start, stop, dx):
        for i in range(start, stop):
            coords[i][0] += dx

    if parts[-1][0] == 'uni0307':
        stem, dot = parts[-2][1], parts[-1][1]
        center = (x(stem[0])+x(stem[7]))/2
        old = (x(dot[0])+x(dot[6]))/2
        cy = dot[0][1]
        scale = 1-.045*black*narrow
        for p in dot:
            p[0] = (p[0]-old-shear*cy)*scale + center+shear*cy
            p[1] = (p[1]-cy)*scale + cy

    for i, (name, f) in enumerate(parts[:-1]):
        if name != 'f':
            continue
        other, next_stroke = parts[i+1]
        # Keep a visible channel between consecutive f crossbars.
        gap = min(map(x, next_stroke))-x(f[7])
        trim = max(9*pressure, 34*black-gap, 0)
        move(f, 4, 12, -trim)
        trim = 10*pressure
        if other == 'dotlessi':
            gap = x(parts[-1][1][0])-x(f[26])
            trim = max(trim, 33*black-gap)
        if rounded:
            # Refit the hook to its true thickness at each optical size.
            # The two arcs must share one tip even on very short hooks.
            r = (f[23][1]-f[30][1])/2
            tip = (x(f[26])+x(f[27]))/2-trim
            shoulder = tip-r
            k = (sqrt(2)-1)*r
            mid = f[23][1]-r
            for j, (px, py) in enumerate([(shoulder, r), (shoulder+k, r),
                    (tip, k), (tip, 0), (tip, 0), (tip, -k),
                    (shoulder+k, -r), (shoulder, -r)], 23):
                f[j] = [px+shear*(mid+py), mid+py]
            for j in (20, 21, 22, 31, 32, 33):
                move(f, j, j+1, min(0, shoulder-x(f[j])))
            move(f, 34, 35, min(0, x(f[33])-x(f[34])))
            f[7] = f[8] = [(a+b)/2 for a,b in zip(f[7], f[8])]
        else:
            move(f, 21, 33, -trim)
            move(f, 33, 35, -.5*trim)


def ligatures(font):
    # Local outlines allow shorter arms without affecting standalone f,
    # dotless i, combining marks or any unrelated composite. All component
    # peaks fall on the same six-axis master grid as the parent offsets.
    glyf = font['glyf']
    variations = font['gvar'].variations
    names = font.getGlyphOrder()[194:204]
    grids = {name: {} for name in names}
    both = build.both
    for loc in build.grid(both, both, both, (0, 1), (0, 1), both):
        gs = font.getGlyphSet(location=dict(zip(build.tags, loc)), normalized=True)
        points = {n: gs[n]._getGlyphAndOffset()[0].coordinates
                  for n in ('f', 'dotlessi', 'uni0307', 'l')}
        for name in names:
            gl = gs[name]._getGlyphAndOffset()[0]
            parts = [(c.glyphName, [[x+c.x, y+c.y] for x,y in points[c.glyphName]])
                     for c in gl.components]
            fit_ligature(parts, loc)
            grids[name][loc] = [round(v) for _, coords in parts for xy in coords for v in xy]

    for name, rows in grids.items():
        gl = glyf[name]
        coords, ends, flags = gl.getCoordinates(glyf)
        gl.coordinates, gl.endPtsOfContours, gl.flags = coords, ends, flags
        gl.numberOfContours = len(ends)
        gl.program = ttProgram.Program()
        gl.program.fromBytecode(b'')
        del gl.components
        build.split_differences(rows, 6)
        # Retain any metric deltas on the four original phantom points.
        tuples = [TupleVariation(v.axes, [(0, 0)]*len(coords)+v.coordinates[-4:])
                  for v in variations[name] if any(x or y for x,y in v.coordinates[-4:])]
        for loc, row in rows.items():
            pairs = list(zip(row[::2], row[1::2]))
            if not any(loc):
                gl.coordinates[:] = pairs
            elif any(row):
                tuples.append(TupleVariation(build.region(loc), pairs+[(0, 0)]*4))
        variations[name] = tuples
    return names


if __name__ == '__main__':
    p = Path(__file__).parent/'fixes'
    font = TTFont(p/'OneUISansLab-VF.ttf', recalcTimestamp=False)
    assert font['name'].getDebugName(5).startswith('Version 1.109')
    changed = set(json.loads((p/'changed.json').read_text()))
    for stage in (joins, counters, symbols, ligatures):
        changed.update(stage(font))
    (p/'changed.json').write_text(json.dumps(sorted(changed), indent=1))
    pair_spacing(font)
    case_feature(font)
    font['head'].fontRevision = 1.110
    font['name'].setName('Version 1.110', 5, 3, 1, 0x409)
    font.save(p/'base110.ttf')
    font.flavor = 'woff2'
    font.save(p/'previous.woff2')
