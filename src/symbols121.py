"""Variable UI symbols. Share advance regions with the existing letters."""
from copy import deepcopy
from itertools import product
from math import cos, pi, sin, tan, radians

from compact119 import pack_rows
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables.O_S_2f_2 import intersectUnicodeRanges
from fontTools.ttLib.tables.TupleVariation import TupleVariation

METRICS = dict(zip('←→↔✓✗★☆♥⋯', ['M']*3 + ['H']*2 + ['O']*3 + ['ellipsis']))
AXES = dict(wght=(0,-1,1), wdth=(0,-1,.5,1), GRAD=(0,-1,1), ROND=(0,1), ital=(0,1))


def polygon(pen, points, trim, hole=False):
    # Replace each vertex with tangent points and a quadratic handle. Cap
    # both trims on each edge to avoid crossing even at full roundness.
    area = sum((a.conjugate()*b).imag for a,b in zip(points[-1:]+points,points))
    if (area > 0) != hole:
        points = points[::-1]
    for i,p in enumerate(points):
        a,b = points[i-1]-p,points[(i+1)%len(points)]-p
        cut = min(trim,.48*abs(a),.48*abs(b))
        (pen.lineTo if i else pen.moveTo)(p+cut*a/abs(a))
        pen.qCurveTo(p,p+cut*b/abs(b))
    pen.closePath()


def arrow(pen, char, x, stroke, rounding):
    # Single outline through each shoulder. The shorter double-ended
    # shaft needs a smaller head, especially in Black Condensed.
    length = min(x*.63, 315)
    if char == '↔':
        length = min(length, x*.56)
    rise = 181+.52*stroke+.25*max(0,length-240)
    leg = complex(length,rise)
    offset = leg*1j/abs(leg)*min(stroke*.91,length*.55)
    h = stroke/2
    inside = x-(length*h+abs(leg)*abs(offset))/rise
    top = [complex(inside,h),x-leg.conjugate()+offset.conjugate(),x-leg.conjugate()]
    head = top+[complex(x,0)]+[p.conjugate() for p in reversed(top)]
    tail = [-p for p in head] if char=='↔' else [-x-h*1j,-x+h*1j]
    polygon(pen,[(p if char!='←' else -p) for p in head+tail],h*rounding)


def tick(pen, char, x, stroke, rounding):
    h = stroke/2
    if char=='✗':
        leg = complex(x-h*.77,235)
        offset = leg*1j*h/abs(leg)
        top = [leg+offset,complex(0,h*abs(leg)/leg.real),-(leg+offset).conjugate(),
               -(leg-offset).conjugate(),complex(-h*abs(leg)/leg.imag,0)]
        side = [leg-offset]+top
        polygon(pen,side+[-p for p in side],h*rounding)
    else:
        # Intersect parallel offsets at the knee to maintain an even stroke.
        knee = complex(-x*.24,-232+h*.3)
        a = complex(-x+h*.78,13)-knee
        b = complex(x-h*.86,252)-knee
        left,right = a/abs(a),b/abs(b)
        miter = (left+right)*h/(left.conjugate()*right).imag
        points = [a-left*1j*h,-miter,b+right*1j*h,b-right*1j*h,miter,a+left*1j*h]
        polygon(pen,[knee+p for p in points],h*rounding)


def star(pen, char, x, stroke, rounding):
    # Keep both stars on the same silhouette and centre. Move the valleys
    # outward as weight increases and keep the counter clear in Black.
    ratio = .404+.0008*stroke
    points = []
    for i in range(10):
        r = ratio if i%2 else 1
        points.append(complex(x*r*sin(pi*i/5)/sin(2*pi/5),352*r*cos(pi*i/5)))
    trim = 6+rounding*min(stroke*.66,74)
    for hole in range(1+(char=='☆')):
        k = max(.41,1-stroke*.78/(ratio*min(x,352))) if hole else 1
        polygon(pen,[p*k-31j for p in points],trim*k,hole)


def heart(pen, x, stroke, rounding):
    notch = 129+.41*stroke
    top = 254+.31*stroke
    tip = -280-.27*stroke
    a = .03+.13*rounding
    b = .018+.13*rounding
    pen.moveTo(complex(-x*a,notch+260*a))
    pen.qCurveTo(complex(0,notch),complex(x*a,notch+260*a))
    pen.qCurveTo(complex(x*.33,top),complex(x*.53,top))
    pen.qCurveTo(complex(x,top),complex(x,86))
    pen.qCurveTo(complex(x,-68),complex(x*b,tip+236*b))
    pen.qCurveTo(complex(0,tip),complex(-x*b,tip+236*b))
    pen.qCurveTo(complex(-x,-68),complex(-x,86))
    pen.qCurveTo(complex(-x,top),complex(-x*.53,top))
    pen.qCurveTo(complex(-x*.33,top),complex(-x*a,notch+260*a))
    pen.closePath()


def draw(char, advance, stroke, rounding, italic):
    builder = TTGlyphPen(None, outputImpliedClosingLine=True)
    # Preserve the endpoints of coincident corner points at roundness 0.
    class Pen:
        def point(self,p):
            return (round(advance/2 + p.real + italic*tan(radians(11))*(p.imag+93)),
                    round(360+p.imag))
        def moveTo(self,p):
            builder.moveTo(self.point(p))
        def lineTo(self,p):
            builder.lineTo(self.point(p))
        def qCurveTo(self,p,q):
            builder.qCurveTo(self.point(p),self.point(q))
        def closePath(self):
            builder.closePath()
    pen = Pen()
    x = advance/2 - 80 + stroke*.26
    if char in '←→↔':
        arrow(pen,char,x,stroke,rounding)
    elif char in '✓✗':
        tick(pen,char,x-.32*max(0,x-306),stroke,rounding)
    elif char in '★☆':
        star(pen,char,x+15-.23*max(0,x-338),stroke,rounding)
    else:
        heart(pen,x-.18*max(0,x-338),stroke,rounding)
    return builder.glyph()


def outlines(char, spaces):
    rows = {}
    for loc in product(*AXES.values()):
        w,d,g,r,i = loc
        space = spaces[w,d,g]
        advance = round(space[METRICS[char]].width)
        # Use the actual mathematical minus as the stroke reference.
        minus = space['minus']._getGlyphAndOffset()[0]
        stroke = max(y for x,y in minus.coordinates)-min(y for x,y in minus.coordinates)
        gl = draw(char,advance,stroke,r,i)
        if not any(loc):
            base = gl
        assert gl.flags == base.flags
        rows[loc] = list(gl.coordinates)+[(0,0),(advance,0),(0,0),(0,0)]
    for axis in range(len(AXES)):
        for loc,row in rows.items():
            if loc[axis]:
                default = rows[loc[:axis]+(0,)+loc[axis+1:]]
                rows[loc] = [(x-u,y-v) for (x,y),(u,v) in zip(row,default,strict=True)]
    variations = []
    for loc,row in rows.items():
        if any(loc) and any(x or y for x,y in row):
            support = {tag:((.5,1,1) if tag=='wdth' and v==1 else (min(0,v),v,max(0,v)))
                       for tag,v in zip(AXES,loc) if v}
            if loc[1]==.5:
                support['wdth'] = (0,.5,1)
            variations.append(TupleVariation(support,row))
    return base,variations


def centered_dots(font):
    # Reuse the ellipsis's dot rhythm and the middle dot's optical
    # centring, including the horizontal movement up the italic slope.
    dots = deepcopy(font['glyf']['ellipsis'])
    middle, = font['glyf']['periodcentered'].components
    for component in dots.components:
        component.y += middle.y
    rows = deepcopy(font['gvar'].variations['ellipsis'])
    for v in font['gvar'].variations['periodcentered']:
        shift = v.coordinates[0]
        if shift != (0,0):
            rows.append(TupleVariation(v.axes.copy(),[shift]*3+[(0,0)]*4))
    return dots,rows


def apply(font):
    advances = font['HVAR'].table.AdvWidthMap.mapping
    spaces = {(w,d,g):font.getGlyphSet(normalized=True,location=dict(wght=w,wdth=d,GRAD=g))
              for w,d,g in product(AXES['wght'],AXES['wdth'],AXES['GRAD'])}
    for char,source in METRICS.items():
        name = 'uni%04X' % ord(char)
        if char=='⋯':
            gl,rows = centered_dots(font)
        else:
            gl,rows = outlines(char,spaces)
            for v in font['gvar'].variations[source]:
                if 'opsz' in v.axes:
                    dx = v.coordinates[-3][0]-v.coordinates[-4][0]
                    if dx:
                        row = [(round(dx/2),0)]*len(gl.coordinates)+[(0,0),(dx,0),(0,0),(0,0)]
                        rows.append(TupleVariation(v.axes.copy(),row))
        gl.recalcBounds(font['glyf'])
        font['glyf'][name] = gl
        font['hmtx'][name] = font['hmtx'][source][0],gl.xMin
        font['gvar'].variations[name] = pack_rows(rows)
        advances[name] = advances[source]
        for table in font['cmap'].tables:
            if table.isUnicode():
                table.cmap[ord(char)] = name
    font.setGlyphOrder(font.getGlyphOrder())
    os2 = font['OS/2']
    os2.setUnicodeRanges(os2.getUnicodeRanges() | intersectUnicodeRanges(map(ord,METRICS)))
