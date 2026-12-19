"""Small-text apertures and rounded joins for One UI Sans Flex 1.113."""
from itertools import product
from math import radians, tan
from fontTools.ttLib.tables.TupleVariation import TupleVariation

SLOPE = tan(radians(11))


def add(font, name, moves, **axes):
    if not moves:
        return
    gl = font['glyf'][name]
    coords = [(0, 0)] * (len(gl.coordinates) + 4)
    for j, (x, y) in moves.items():
        coords[j] = round(x), round(y)
    if any(x or y for x, y in coords):
        support = {tag: (min(0, v), v, max(0, v)) for tag, v in axes.items() if v}
        font['gvar'].variations[name].append(TupleVariation(support, coords))


def captions(font):
    # Pull open the mouths of text glyphs below 18 pt. Move the complete
    # rounded tip as a unit, easing its shoulders into the existing bowl.
    ends = {'c': (7, 27), 'e': (None, 43), 's': (14, 40),
            'epsilon': (19, 53), 'uni0454': (7, 29),
            'glyph00698': (7, 28), 'glyph00714': (15, 41)}
    for name, (top, bottom) in ends.items():
        shifts = {}
        for start, sign in ((top, 1), (bottom, -1)):
            if start is None:
                continue
            dy = sign * (12 if name == 'e' else 9)
            dx = 4 if name == 's' and sign < 0 else -4
            for j in range(start, start+8):
                shifts[j] = dx, dy
            for j in (start-1, start+8):
                # Preserve the short tangent of c through partial rounding.
                shifts[j] = (dx, dy) if name == 'c' else (dx/2, dy/2)
        # Taper to zero at Hairline, where moving a tip risks thinning it.
        for weight, factor in ((0, 1), (-1, -1)):
            add(font, name, {j:(x*factor, y*factor) for j,(x,y) in shifts.items()},
                opsz=-1, wght=weight)
            add(font, name, {j:(SLOPE*y*factor, 0) for j,(_,y) in shifts.items()},
                opsz=-1, wght=weight, ital=1)
        yield name

    # Give small, heavy numerals and small caps extra counter area. These
    # are closed inner contours. The exterior, advance and joins stay put.
    counters = {'zero': [(0, 18)], 'eight': [(44, 56), (56, 70)],
                'glyph00063': [(38, 50), (50, 62)], 'glyph00710': [(16, 28)]}
    gs = font.getGlyphSet(location=dict(wght=900, wdth=80, GRAD=75, opsz=8))
    for name, spans in counters.items():
        pts = gs[name]._getGlyphAndOffset()[0].coordinates
        shifts = {}
        for start, end in spans:
            xs, ys = zip(*pts[start:end])
            cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
            for j in range(start, end):
                x, y = pts[j]
                shifts[j] = (x-cx)*.07, (y-cy)*.045
        add(font, name, shifts, opsz=-1, wght=1)
        add(font, name, {j:(dy*SLOPE, 0) for j,(_,dy) in shifts.items()},
            opsz=-1, wght=1, ital=1)
        yield name


# Off-curve controls beside the rounded ends. Italic optical corrections
# elsewhere on the arc can push these controls past the tangent point.
# A negative index means the preceding knot, positive the following one.
HANDLES = {
    'uni2DE5': [19], 'uni1D9D': [-15], 'uni1DE3': [11], 'uni1EFD': [26],
    'uni0363': [-23], 'uni1DD6': [-23], 'uni1DF2': [-23],
    'uni1D94': [33], 'uni025C': [19], 'uni025D': [19], 'uni046F': [26],
    'uni0505': [11], 'uni0507': [11], 'uniA685': [19], 'uni2091': [40],
    'uni2094': [40], 'uni04A9': [-47], 'uniA64D': [11, -20, 47, -56],
    'uni2E0A': [5, -14, 22, -31], 'uni2E14': [21, 39, -48],
    'uni2E15': [21, 39, -48], 'u1F16A': [88], 'uni2DFC': [-30],
    'glyph02845': [-4, 6, -35, 37], 'glyph02846': [-4, 6, -35, 37],
    'glyph02848': [-4, 6, -28, 30, -52, 54, -83, 85],
}
# Pairs of on-curve points that can cross as the last straight edge closes.
EDGES = {'uni1D7C': [16], 'uniA774': [30], 'peseta': [16, 41],
         'uniA79F': [11], 'uniA79C': [37], 'uniA79A': [77],
         'uniA79D': [20], 'uniA79B': [76], 'uniA729': [7, 52],
         'uni02A6': [5], 'uni02A4': [80], 'uni026E': [19, 65],
         'uni04A9': [10, 42], 'uni0473': [35, 54], 'uni2E0A': [9]}


def rounded(font):
    axes = {'wght': (400, 100, 900), 'wdth': (100, 80, 125),
            'GRAD': (0, -75, 75), 'ital': (0, 1), 'opsz': (18, 8, 144)}
    grid = list(product(*axes.values()))
    spaces = {loc:font.getGlyphSet(location=dict(zip(axes, loc), ROND=100)) for loc in grid}
    for name in sorted(HANDLES.keys() | EDGES.keys()):
        gl = font['glyf'][name]
        points = {loc:gs[name]._getGlyphAndOffset()[0].coordinates for loc, gs in spaces.items()}
        rows = {}
        for loc, pts in points.items():
            w, d, grade, italic, op = loc
            upright = points[w, d, grade, 0, op]
            row = {}
            for handle in HANDLES.get(name, []):
                j = abs(handle)
                k = j + (1 if handle > 0 else -1)
                assert not gl.flags[j] & 1 and gl.flags[k] & 1
                ux, uy = upright[j][0]-upright[k][0], upright[j][1]-upright[k][1]
                row[j] = (round(ux + italic*SLOPE*uy - (pts[j][0]-pts[k][0])),
                          round(uy - (pts[j][1]-pts[k][1])))
            for j in EDGES.get(name, []):
                assert gl.flags[j] & gl.flags[j+1] & 1
                x, y = gl.coordinates[j]
                dx, dy = gl.coordinates[j+1][0]-x, gl.coordinates[j+1][1]-y
                vx, vy = pts[j+1][0]-pts[j][0], pts[j+1][1]-pts[j][1]
                if (vx-italic*SLOPE*vy)*dx + vy*dy < 0:
                    row[j] = round(vx/2), round(vy/2)
                    row[j+1] = row[j][0]-vx, row[j][1]-vy
            rows[loc] = row
        for i, (default, *_) in enumerate(axes.values()):
            for loc, row in rows.items():
                if loc[i] == default:
                    continue
                for j, (x, y) in rows[loc[:i]+(default,)+loc[i+1:]].items():
                    a, b = row.get(j, (0, 0))
                    row[j] = a-x, b-y
        for loc, moves in rows.items():
            region = {tag:(v > vals[0]) - (v < vals[0])
                      for (tag, vals),v in zip(axes.items(), loc)}
            add(font, name, moves, ROND=1, **region)
        yield name


def tabular(font):
    # Display-size padding in the source was calculated separately for
    # three and four. Use tabular zero's advance for both numeral styles.
    mapping = font['HVAR'].table.AdvWidthMap.mapping
    tuples = font['gvar'].variations
    for start in (45, 3284):
        zero = font.getGlyphName(start)
        for gid in (start+3, start+4):
            name = font.getGlyphName(gid)
            assert len(font['glyf'][name].components) == 1
            mapping[name] = mapping[zero]
            for v in tuples[name]:
                if v.axes.get('opsz', (0, 0, 0))[1] != 1:
                    continue
                ref = next((t for t in tuples[zero] if t.axes == v.axes), None)
                advance = ref.coordinates[-3] if ref else (0, 0)
                dx = advance[0] - v.coordinates[-3][0]
                x, y = v.coordinates[0]
                v.coordinates[0] = x + round(dx/2), y
                v.coordinates[-3] = advance
            yield name


def caption_counters(font):
    # Keep the outside silhouette fixed. Scale the counters in upright
    # coordinates, fade out towards Hairline and shear the vertical deltas.
    spans = {'o': (18, 36), 'g': (58, 74), 'six': (0, 13), 'nine': (0, 13),
             **{letter: (45, 61) for letter in 'bdpq'}}
    for name, (start, end) in spans.items():
        gl = font['glyf'][name]
        assert end-1 in gl.endPtsOfContours and (not start or start-1 in gl.endPtsOfContours)
        pts = gl.coordinates[start:end]
        cx, cy = [(min(a)+max(a))/2 for a in zip(*pts)]
        for w, factor in ((-1,-1), (0,1), (1,0.5)):
            moves = {j: ((x-cx)*.04*factor, (y-cy)*.029*factor)
                     for j,(x,y) in enumerate(pts,start)}
            add(font, name, moves, opsz=-1, wght=w)
            add(font, name, {j:(SLOPE*dy, 0) for j,(_,dy) in moves.items()},
                opsz=-1, wght=w, ital=1)
        yield name
