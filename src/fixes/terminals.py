"""Fit rounded stroke ends in upright coordinates at every master."""
from cmath import phase
from math import atan2, cos, sin, sqrt, tan
from fontTools.ttLib.tables.TupleVariation import TupleVariation

# Contour order from the outer crown, around the terminal, to the inner
# crown. The second contour of six wraps just after the inner shoulder.
TAILS = {'six': [[*range(46, 57), 13, 14, 15]], 'nine': [range(15, 29)]}


# A reversed contour reflects a top-left end into the same frame as
# six. A bottom-left end rotates by 180 degrees. Fraction digits have
# independent drawings, shared by superscripts and subscripts.
CURVES = {
    'two': [range(24, 10, -1)],
    'three': [range(31, 17, -1), range(52, 67)],
    'five': [range(52, 66)],
    'glyph00057': [range(24, 10, -1)],
    'glyph00058': [range(31, 17, -1), range(51, 65)],
    'glyph00060': [range(50, 64)],
    'glyph00061': [[*range(46, 57), 12, 13, 14]],
    'glyph00064': [range(41, 55)],
}

# Start of each pair of expanded corners on a straight stroke.
STRAIGHT = {
    'one': [8, 24], 'two': [45], 'three': [4], 'four': [16, 40],
    'five': [18], 'seven': [12, 28],
    'glyph00056': [8, 24], 'glyph00057': [44], 'glyph00058': [4],
    'glyph00059': [16, 40], 'glyph00060': [18], 'glyph00062': [12, 28],
}


def terminal(coords, indices, shear, amount, align_two=False):
    # Orient the crown above the inner bowl and the cut to its right.
    sy = 1 if coords[indices[0]][1] > coords[indices[-1]][1] else -1
    sx = sy if indices[1] > indices[0] else -sy

    def upright(j):
        x, y = coords[indices[j]]
        return complex(sx*(x - shear*y), sy*y)

    outer, inner = upright(0), upright(-1)
    crown = (outer + inner) / 2
    cut = (upright(-11) + upright(-4)) / 2
    run, drop = (cut - crown).real, (crown - cut).imag
    # Follow the centreline from its horizontal tangent to the old cut,
    # backing up by one cap radius along the arc to leave the mouth open.
    radius = (outer.imag - inner.imag) / 2
    # Keep the leading edge of 2 optically aligned with its foot. The
    # original diagonal cut otherwise recedes as its corners are trimmed.
    def geometry(run):
        bend = (run*run + drop*drop) / (2*drop)
        return bend, 2*atan2(drop, run) - radius/bend
    bend, angle = geometry(run)
    if align_two:
        x, y = coords[0]
        foot = sx*(x - shear*y)
        for _ in range(3):
            run += foot - (crown.real + bend*sin(angle) + radius)
            bend, angle = geometry(run)
    assert 0 < radius < bend and 0 < angle < 1.57
    tangent = complex(cos(angle), -sin(angle))
    normal = 1j * tangent
    center = crown + bend*(normal - 1j)
    a, b = center + radius*normal, center - radius*normal
    tip = center + radius*tangent

    # Two quadratics per shoulder and four around the half-circle. The
    # doubled on-curve tip opens into the source's cut at lower roundness.
    h = tan(angle/4)
    ho, hi = h*(bend + radius), h*(bend - radius)
    k = (sqrt(2) - 1)*radius
    curve = [outer + ho, a - ho*tangent, a,
             a + k*tangent, tip + k*normal, tip, tip,
             tip - k*normal, b + k*tangent, b, b - hi*tangent, inner + hi]
    # The lower bowl of the full-size 3 has one extra off-curve point.
    # Use three equal arcs on its outside and two on its inside.
    extra = len(indices) - 14
    if extra:
        ho = tan(angle/6)*(bend + radius)
        mid = complex(sin(angle/2), cos(angle/2))
        curve[:2] = [outer + ho, crown - 1j*bend + mid*(bend + radius)/cos(angle/6),
                     a - ho*tangent]
    if amount < 1:
        # As the original cut shortens, its angle differs from that of
        # the final cap. Fit a common tangent between the two corner arcs.
        curve = [upright(j)*(1-amount) + p*amount for j, p in enumerate(curve, 1)]
        def unit(z):
            return z/abs(z)
        a, b = curve[2+extra], curve[9+extra]
        ta, tb = unit(a - curve[1+extra]), unit(b - curve[10+extra])
        r = radius*amount
        ca, cb = a - 1j*ta*r, b + 1j*tb*r
        # Turn the shrinking straight face towards the final tangent.
        # Translating each corner with its shoulder keeps the join smooth
        # even in the condensed black, where the two sides taper sharply.
        t = min(1, amount/.75)
        cut_dir = unit((1-t)*unit(upright(-4) - upright(-11)) - t*normal)
        offset = ((cb - ca) - abs(cb - ca)*cut_dir)/2
        ca += offset
        cb -= offset
        a += offset
        b -= offset
        for j in (1+extra, 2+extra):
            curve[j] += offset
        for j in (9+extra, 10+extra):
            curve[j] -= offset
        pa, pb = ca + 1j*cut_dir*r, cb + 1j*cut_dir*r
        ka = r*tan(abs(phase(cut_dir/ta))/4)
        kb = r*tan(abs(phase(-tb/cut_dir))/4)
        curve[3+extra:9+extra] = [a + ka*ta, pa - ka*cut_dir, pa, pb, pb + kb*cut_dir, b + kb*tb]
    return {j: (sx*p.real + shear*sy*p.imag, sy*p.imag)
            for j, p in zip(indices[1:-1], curve)}


def straight(coords, j, shear):
    """Fit one circle tangent to both sides and the original end cut."""
    def point(k):
        x, y = coords[k % len(coords)]
        return complex(x - shear*y, y)

    a, b = point(j), point(j+7)
    left, right = point(j-1) - a, point(j+8) - b
    u, v = left/abs(left), right/abs(right)
    edge = (b-a)/abs(b-a)
    # A sloping cut (notably the foot of 7) takes unequal distances
    # along the sides. Both arcs meet at a single point on the cut.
    alpha, beta = abs(phase(-u/edge)), abs(phase(v/edge))
    ca, cb = tan(alpha/2), tan(beta/2)
    radius = abs(b-a)/(ca+cb)
    assert radius*ca <= abs(left) and radius*cb <= abs(right)
    start, end = a + u*ca*radius, b + v*cb*radius
    tip = a + edge*ca*radius
    ka, kb = radius*tan(alpha/4), radius*tan(beta/4)
    arc = [start, start - ka*u, tip - ka*edge, tip,
           tip, tip + kb*edge, end - kb*v, end]
    return {(j+k) % len(coords): (p.real + shear*p.imag, p.imag)
            for k, p in enumerate(arc)}


def five_join(coords, shear):
    """Keep the top of the bowl tangent to the lower corner of the stem."""
    def point(j):
        x, y = coords[j]
        return complex(x - shear*y, y)

    top, join = point(3), point(6)
    # The generic corner trim can consume the bowl's last handle. Redistribute
    # the two handles along a circular arc, keeping the existing endpoints.
    angle = 2*phase(top - join)
    direction = complex(cos(angle), sin(angle))
    length = abs(top - join)/(4*cos(angle/4)**2)
    left, right = point(9), point(10)
    if left.real <= right.real + 2:
        left = right = (left + right)/2
    edge = (point(11) - point(8))/abs(point(11) - point(8))
    reach = abs(join - left)/4
    points = [top - length, join + length*direction, join,
              join - reach*direction, left - reach*edge, left, right]
    return {j: (p.real + shear*p.imag, p.imag) for j,p in enumerate(points, 4)}


def apply_terminals(font, build, curves, straight_ends, *, extra=None):
    for name in sorted(curves.keys() | straight_ends.keys()):
        glyph = font['glyf'][name]
        spans = curves.get(name, [])
        cuts = straight_ends.get(name, [])
        for span in spans:
            assert [glyph.flags[j] & 1 for j in span] == (
                [1] + [0]*(len(span)-12) + [1,0,0,1,1,0,0,1,0,0,1])
        # A terminal may wrap at the end of an individual contour.
        sections = []
        start = 0
        for end in glyph.endPtsOfContours:
            stop = end+1
            for j in cuts:
                if start <= j < stop:
                    flags = glyph.flags[start:stop]
                    assert [flags[(j-start+k) % len(flags)] & 1 for k in range(8)] == [1,0,0,1]*2
                    sections.append((start, stop, j-start))
            start = stop
        assert len(sections) == len(cuts)
        partial = (.25, .5, .625, .75) if spans else ()
        knots = (0, *partial, 1)
        rows = {r: {} for r in (1, *partial)}
        indices = {}
        for loc in build.grid(build.both, build.both, build.both, (0, 1), build.both):
            w, d, g, italic, op = loc
            axis = dict(wght=w, wdth=d, GRAD=g, ital=italic, opsz=op)
            def coords(r):
                gs = font.getGlyphSet(location=dict(axis, ROND=r), normalized=True)
                return gs[name]._getGlyphAndOffset()[0].coordinates
            source, old = coords(0), coords(1)
            shear = italic*build.slope
            align_two = name in ('two', 'glyph00057')
            full = {}
            for span in spans:
                full.update(terminal(source, span, shear, 1, align_two))
            if name in ('five', 'glyph00060'):
                full.update(five_join(old, shear))
            for start, stop, j in sections:
                cap = straight(source[start:stop], j, shear)
                full.update({start+i: xy for i, xy in cap.items()})
            if extra:
                full.update(extra(name, source, shear))
            indices[1] = tuple(full)
            rows[1][loc] = [round(full[j][k]) - round(old[j][k])
                            for j in full for k in (0, 1)]
            for r in partial:
                target = {}
                for span in spans:
                    target.update(terminal(source, span, shear, r, align_two))
                indices[r] = tuple(target)
                rows[r][loc] = [round(target[j][k] - (1-r)*source[j][k] - r*round(full[j][k]))
                                for j in target for k in (0, 1)]
        for r, grid in rows.items():
            build.split_differences(grid, 5)
            for (w, d, g, italic, op), values in grid.items():
                if not any(values):
                    continue
                region = build.region((w, d, g, italic, 1, op))
                if r < 1:
                    index = knots.index(r)
                    region['ROND'] = knots[index-1:index+2]
                delta = [(0, 0)] * (len(glyph.coordinates) + 4)
                for j, pair in zip(indices[r], zip(values[::2], values[1::2])):
                    delta[j] = pair
                font['gvar'].variations[name].append(TupleVariation(region, delta))
