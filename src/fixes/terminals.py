"""Round the free ends of 6 and 9 as a single stroke in each master."""
from cmath import phase
from math import atan2, cos, sin, sqrt, tan
from fontTools.ttLib.tables.TupleVariation import TupleVariation

# Contour order from the outer crown, around the terminal, to the inner
# crown. The second contour of six wraps just after the inner shoulder.
TAILS = {'six': [*range(46, 57), 13, 14, 15], 'nine': list(range(15, 29))}


def terminal(coords, indices, direction, shear, amount):
    # Rotate nine by 180 degrees and remove the italic shear for the fit.
    def upright(j):
        x, y = coords[indices[j]]
        return direction * complex(x - shear*y, y)

    outer, inner = upright(0), upright(-1)
    crown = (outer + inner) / 2
    cut = (upright(3) + upright(10)) / 2
    run, drop = (cut - crown).real, (crown - cut).imag
    # Follow the centreline from its horizontal tangent to the old cut,
    # backing up by one cap radius along the arc to leave the mouth open.
    radius = (outer.imag - inner.imag) / 2
    bend = (run*run + drop*drop) / (2*drop)
    angle = 2*atan2(drop, run) - radius/bend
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
    if amount < 1:
        # As the original cut shortens, its angle differs from that of
        # the final cap. Fit a common tangent between the two corner arcs.
        curve = [upright(j)*(1-amount) + p*amount for j, p in enumerate(curve, 1)]
        def unit(z):
            return z/abs(z)
        a, b = curve[2], curve[9]
        ta, tb = unit(a - curve[1]), unit(b - curve[10])
        r = radius*amount
        ca, cb = a - 1j*ta*r, b + 1j*tb*r
        cut_dir = unit(cb - ca)
        pa, pb = ca + 1j*cut_dir*r, cb + 1j*cut_dir*r
        ka = r*tan(abs(phase(cut_dir/ta))/4)
        kb = r*tan(abs(phase(-tb/cut_dir))/4)
        curve[3:9] = [a + ka*ta, pa - ka*cut_dir, pa, pb, pb + kb*cut_dir, b + kb*tb]
    return {j: (direction*(p.real + shear*p.imag), direction*p.imag)
            for j, p in zip(indices[1:-1], curve)}


def apply_terminals(font, build):
    for name, indices in TAILS.items():
        glyph = font['glyf'][name]
        assert list(glyph.endPtsOfContours) == [12, 56]
        assert [glyph.flags[j] & 1 for j in indices] == [1,0,0,1,0,0,1,1,0,0,1,0,0,1]
        rows = {r: {} for r in (1, .25, .5, .75)}
        for loc in build.grid(build.both, build.both, build.both, (0, 1), build.both):
            w, d, g, italic, op = loc
            axis = dict(wght=w, wdth=d, GRAD=g, ital=italic, opsz=op)
            def coords(r):
                gs = font.getGlyphSet(location=dict(axis, ROND=r), normalized=True)
                return gs[name]._getGlyphAndOffset()[0].coordinates
            source, old = coords(0), coords(1)
            fit = (source, indices, 1 if name == 'six' else -1, italic*build.slope)
            full = terminal(*fit, 1)
            rows[1][loc] = [round(full[j][k]) - round(old[j][k])
                            for j in indices[1:-1] for k in (0, 1)]
            for r in (.25, .5, .75):
                target = terminal(*fit, r)
                rows[r][loc] = [round(target[j][k] - (1-r)*source[j][k] - r*round(full[j][k]))
                                for j in indices[1:-1] for k in (0, 1)]
        for r, grid in rows.items():
            build.split_differences(grid, 5)
            for (w, d, g, italic, op), values in grid.items():
                if not any(values):
                    continue
                region = build.region((w, d, g, italic, 1, op))
                if r < 1:
                    region['ROND'] = (r-.25, r, r+.25)
                delta = [(0, 0)] * (len(glyph.coordinates) + 4)
                for j, pair in zip(indices[1:-1], zip(values[::2], values[1::2])):
                    delta[j] = pair
                font['gvar'].variations[name].append(TupleVariation(region, delta))
