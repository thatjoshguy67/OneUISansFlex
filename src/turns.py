"""Fit the shoulder to both ends of each variable round terminal."""
from itertools import product
from math import cos, sin, radians, tan, pi, atan, degrees, atan2
from fontTools.ttLib.tables.TupleVariation import TupleVariation

# Indices in the 1.114 outlines and the direction of the brush at the cut.
# For a narrow bowl the stroke turns down more sharply before the cap.
CUTS = {
    'c': [(7,-64,-28),(27,64,28)], 'C': [(7,-63,-27),(28,63,27)],
    'a': [(6,-122,-149)], 'g': [(45,127,150)], 'e': [(43,60,28)],
    'G': [(7,-63,-27)], 's': [(14,-62,-29),(40,118,150)],
    'S': [(14,-62,-29),(40,118,150)],
    'two': [(14,-122,-150)], 'three': [(21,-122,-150),(56,124,150)],
    'five': [(55,125,151)], 'six': [(49,-56,-30)], 'nine': [(18,124,150)]
}


def refit(points, flags, start, end, j, angle, rounded):
    # Walk back to the horizontal tangent on each side of the cut. In the
    # six this spans the end of the contour.
    def run(index, step):
        controls = []
        while True:
            index = start+(index+step-start)%(end-start+1)
            if flags[index] & 1:
                return controls, points[index]
            controls.append(index)
    left, u = run(j,-1)
    right, v = run(j+7,1)
    assert len(left) in (2,3) and len(right) in (2,3)
    tangent = complex(cos(radians(angle)),sin(radians(angle)))
    normal = tangent*1j
    a,b = points[j],points[j+7]
    center = (a+b)/2
    radius = abs(a-b)/2
    # A full round cap has to fit between the inner and outer curve.
    # Estimate its thickness along the stem instead of stretching its ends.
    if rounded:
        radius = min(radius, abs(u.imag-v.imag)*.48)
    sign = 1 if tangent.real > 0 else -1
    direction = 1 if tangent.imag > 0 else -1
    # Give both curves enough space to turn. If one reaches its cut
    # almost vertically, rotate the cut to follow that steeper approach.
    slope = abs(tangent.imag/tangent.real)
    for _ in range(4):
        theta = atan(slope)
        tangent = complex(sign*cos(theta),direction*sin(theta))
        normal = tangent*1j
        for knot, side in ((u,1),(v,-1)):
            tip = center + normal*side*radius
            dx = max(0, .37*radius - sign*(tip-knot).real)
            dy = max(0, .30*radius - direction*(tip-knot).imag)
            center += complex(sign*dx,direction*dy)
        a,b = center+radius*normal, center-radius*normal
        for span in (a-u,b-v):
            slope = max(slope, 1.42*abs(span.imag/span.real))
    if rounded:
        t = center+radius*tangent
        k = tan(pi/8)*radius
        pts = [a,a+k*tangent,t+k*normal,t,t,t-k*normal,b+k*tangent,b]
    else:
        pts = [a]*4+[b]*4
    points[j:j+8] = pts
    # Split the turn between the two tangents. The control next to a
    # horizontal flat stays on it. At the cut both outlines follow the pen.
    for controls, knot, tip, vector in ((left,u,a,tangent),(right,v,b,tangent)):
        span = tip-knot
        corner = tip-vector*(span.imag/vector.imag)
        if len(controls)==2:
            points[controls[0]] = tip + (corner-tip)*.53
            points[controls[1]] = knot + (corner-knot)*.53
        else:
            points[controls[0]] = tip + (corner-tip)*.37
            points[controls[1]] = .20*(knot+tip) + .60*corner
            points[controls[2]] = knot + (corner-knot)*.37

    return degrees(atan2(tangent.imag,tangent.real))


def quadrants(gl):
    """Identify smooth quarter turns between two axis-aligned tangents."""
    start = 0
    xy = gl.coordinates
    for end in gl.endPtsOfContours:
        knots = [i for i in range(start,end+1) if gl.flags[i]&1]
        for a,b in zip(knots,knots[1:]+knots[:1]):
            run = (list(range(a+1,b)) if b>a else
                   list(range(a+1,end+1))+list(range(start,b)))
            if len(run) not in (2,3):
                continue
            for axis in (0,1):
                if (xy[a][axis] == xy[run[0]][axis] and
                    xy[b][1-axis] == xy[run[-1]][1-axis] and
                    xy[a][0] != xy[b][0] and xy[a][1] != xy[b][1]):
                    yield a,b,run,axis
        start = end+1


def quarter(points, a, b, run, axis):
    u,v = points[a],points[b]
    corner = complex(v.real,u.imag) if axis else complex(u.real,v.imag)
    factor = tan(pi/(4*len(run)))
    points[run[0]] = u+(corner-u)*factor
    points[run[-1]] = v+(corner-v)*factor
    if len(run)==3:
        points[run[1]] = corner+factor*(u+v-2*corner)


def ends(gl):
    """Adjacent terminal corners on a straight stroke, including diagonals."""
    xy = gl.coordinates
    start = 0
    for end in gl.endPtsOfContours:
        for i in range(start,end-6):
            if (xy[i]==xy[i+1]==xy[i+2]==xy[i+3] and
                xy[i+4]==xy[i+5]==xy[i+6]==xy[i+7] and
                xy[i] != xy[i+4] and
                (xy[i][0]==xy[i+4][0] or xy[i][1]==xy[i+4][1])):
                yield i
        start = end+1


def cap(points, i):
    a,b = points[i],points[i+7]
    x,y = points[i+3],points[i+4]
    if abs(x-y) > .35*abs(a-b) or abs(a-b) < 10:
        return
    t = (x+y)/2
    if min(abs(a-t),abs(b-t)) < .32*abs(a-b):
        return
    for j,k in ((i,1),(i+7,-1)):
        p = points[j]
        # Intersect the side tangent with the tangent at the tip. A
        # reversed short segment between adjacent corners creates a cusp.
        v = points[j+k]-p
        if abs(v) < 2:
            continue
        horizontal = abs(points[j+2*k].imag-points[j+3*k].imag) < 1
        denominator = v.imag if horizontal else v.real
        if abs(denominator) < 1:
            continue
        ratio = ((t-p).imag if horizontal else (t-p).real)/denominator
        if not 1 <= ratio <= 5:
            continue
        corner = p + ratio*v
        points[j+k] = p + (corner-p)*.4142
        points[j+2*k] = t + (corner-t)*.4142
        points[j+3*k] = t


def smooth(font, splits):
    tags = ('wdth','wght','GRAD','opsz','ROND')
    locations = list(product((-1,1),(0,-1,1),(0,-1,1),(0,-1,1),(0,1)))
    spaces = {loc:font.getGlyphSet(location=dict(zip(tags,loc)),normalized=True)
              for loc in locations}
    for name in sorted(splits):
        cuts = CUTS.get(name,[])
        gl = font['glyf'][name]
        if gl.numberOfContours <= 0:
            continue
        arcs = list(quadrants(gl))
        tips = list(ends(gl))
        if not (arcs or tips or cuts):
            continue
        rows = {}
        # Both ends of the ROND interpolation must have the same pen
        # direction. Otherwise the disappearing face cuts across its arcs.
        directions = {}
        for loc,space in spaces.items():
            if not cuts:
                break
            d,w,g,o,r = loc
            points = [complex(*p) for p in space[name]._getGlyphAndOffset()[0].coordinates]
            for old,condensed,wide in cuts:
                j = old+sum(i<old for i in splits[name])
                start = max((i+1 for i in gl.endPtsOfContours if i<j), default=0)
                end = next(i for i in gl.endPtsOfContours if i>=j)
                key = (loc[:-1],old)
                angle = directions.get(key,condensed if d<0 else wide)
                directions[key] = refit(points,gl.flags,start,end,j,angle,r)
        for loc,space in spaces.items():
            d,w,g,o,r = loc
            raw = space[name]._getGlyphAndOffset()[0].coordinates
            points = [complex(*p) for p in raw]
            for arc in arcs:
                quarter(points,*arc)
            if r:
                for j in tips:
                    cap(points,j)
            if name == 'a' and d < 0:
                # Bury the rounded crossbar in the right stem, even at
                # black + positive grade. Keep the visible counter open.
                for j in range(32,40):
                    points[j+sum(i<j for i in splits[name])] += 26
            for old, condensed, wide in cuts:
                j = old+sum(i<old for i in splits[name])
                start = max((i+1 for i in gl.endPtsOfContours if i<j), default=0)
                end = next(i for i in gl.endPtsOfContours if i>=j)
                refit(points,gl.flags,start,end,j,directions[loc[:-1],old],r)
            rows[loc] = [(round(p.real-x),round(p.imag-y)) for p,(x,y) in zip(points,raw)]
        for axis in range(1,len(tags)):
            for loc in locations:
                if loc[axis]:
                    origin = rows[loc[:axis]+(0,)+loc[axis+1:]]
                    rows[loc] = [(x-a,y-b) for (x,y),(a,b) in zip(rows[loc],origin)]
        for loc,row in rows.items():
            axes = {t:(min(0,v),v,max(0,v)) for t,v in zip(tags,loc) if v}
            if any(x or y for x,y in row):
                font['gvar'].variations[name].append(TupleVariation(axes,row+[(0,0)]*4))
                italic = [(round(y*.19438),0) for x,y in row]
                if any(x for x,_ in italic):
                    font['gvar'].variations[name].append(TupleVariation(
                        dict(axes,ital=(0,1,1)),italic+[(0,0)]*4))


def close_tips(font, splits, *, trimmed=False):
    """Snap shared knots after rounding master deltas, including the shear."""
    caps = {
        13:(0,8), 130:(4,14), 131:(6,22), 132:(5,22,54), 133:(28,45,62),
        151:(4,16,24,40), 177:(4,24,32,40), 193:(8,20,28,32,64),
        194:(4,23), 196:(4,23), 199:(4,23), 201:(4,23),
        206:(43,62), 207:(36,83), 36:(8,24), 37:(45,), 38:(4,),
        39:(16,40), 40:(18,), 42:(12,28),
    }
    tags = ('wdth','wght','GRAD','opsz','ital')
    widths = (-1,) if trimmed else (-1,1)
    grid = list(product(widths,(0,-1,1),(0,-1,1),(0,-1,1),(0,1)))
    spaces = {loc:font.getGlyphSet(location=dict(zip(tags,loc),ROND=1),normalized=True)
              for loc in grid}
    names = {font.getGlyphName(gid):indices for gid,indices in caps.items()}
    curves = {name:{j for j,_,_ in cuts} for name,cuts in CUTS.items()}
    if trimmed:
        # Reclose the fraction figures as well when the new narrow
        # endpoint is sampled between the original masters.
        for gid,ends in {57:{14},58:{21,54},60:{53},61:{49},64:{44}}.items():
            curves[font.getGlyphName(gid)] = ends
    for name in sorted(names.keys() | curves.keys()):
        gl = font['glyf'][name]
        cuts = curves.get(name,set())
        joins = []
        for old in sorted(set(names.get(name,())) | cuts):
            j = old+sum(i<old for i in splits.get(name,()))
            start = max((i+1 for i in gl.endPtsOfContours if i<j),default=0)
            end = next(i for i in gl.endPtsOfContours if i>=j)
            joins.append((j,start if j+3==end else j+4,old in cuts))
        rows = {}
        for loc,space in spaces.items():
            raw = space[name]._getGlyphAndOffset()[0].coordinates
            moves = [(0,0)]*(len(raw)+4)
            shear = loc[-1]*tan(radians(11))
            for j,k,curved in joins:
                if curved:
                    a,b = (complex(x-shear*y,y) for x,y in (raw[j],raw[k+3]))
                    target = (a+b)/2 - .5j*(a-b)
                    x,y = round(target.real+shear*target.imag),round(target.imag)
                    if trimmed and loc[0] < 0:
                        # Fit the two handles to the same tangent through
                        # the rounded tip after snapping it to the grid.
                        direction = complex(b.real-a.real+shear*(b.imag-a.imag),b.imag-a.imag)
                        for i in (j+2,k+1):
                            v = complex(*raw[i])-complex(x,y)
                            delta = (v/direction).real*direction-v
                            moves[i] = round(delta.real),round(delta.imag)
                else:
                    x,y = (round((a+b)/2) for a,b in zip(raw[j+3],raw[k]))
                for i in (j+3,k):
                    moves[i] = round(x-raw[i][0]),round(y-raw[i][1])
            rows[loc] = moves
        for axis in range(1,len(tags)):
            for loc in grid:
                if loc[axis]:
                    origin = rows[loc[:axis]+(0,)+loc[axis+1:]]
                    rows[loc] = [(x-u,y-v) for (x,y),(u,v) in zip(rows[loc],origin)]
        for loc,row in rows.items():
            if any(x or y for x,y in row):
                axes = {t:(min(0,v),v,max(0,v)) for t,v in zip(tags,loc) if v}
                font['gvar'].variations[name].append(TupleVariation(dict(axes,ROND=(0,1,1)),row))


def blend_cuts(font):
    # The old intermediate ROND masters corrected the tangent of the
    # original diagonal cut. Fade those corrections out as the new
    # pen directions take over at either width extreme.
    for name in CUTS:
        result = []
        for v in font['gvar'].variations[name]:
            if 'ROND' not in v.axes or v.axes['ROND'][1] == 1:
                result.append(v)
            elif 'wdth' not in v.axes:
                result.append(v)
                for region in ((-1,-1,0),(0,1,1)):
                    reverse = [(-x,-y) for x,y in v.coordinates]
                    result.append(TupleVariation(dict(v.axes,wdth=region),reverse))
        font['gvar'].variations[name] = result
