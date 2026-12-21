"""Check the shipped fonts and the embedded playground without the source."""
import base64
import json
from hashlib import sha256
from src.turns import quadrants, CUTS
from src.widths import shoulders, ROUND
import csv
from io import BytesIO
from unicodedata import normalize
from fontTools.varLib.iup import iup_delta
from itertools import product
from cmath import phase
from math import ceil, radians, tan
from fontTools.pens.basePen import BasePen
from pathlib import Path
from zipfile import ZipFile
import re

from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
import uharfbuzz as hb
from review import figures119, optical119, scripts119, caption121, metrics121, symbols121

root=Path(__file__).resolve().parent
stem=root/'fonts/OneUISansFlex-VF'
ttf=TTFont(stem.with_suffix('.ttf'))
web=TTFont(stem.with_suffix('.woff2'))
archive=stem.parent/'OneUISansFlex-VF-desktop.zip'
with ZipFile(archive) as package:
    assert package.read(stem.with_suffix('.ttf').name) == stem.with_suffix('.ttf').read_bytes()
axes={'wght':(100,400,900),'wdth':(60,100,151),'GRAD':(-75,0,75),
      'slnt':(-11,0,0),'ROND':(0,0,100),'opsz':(8,18,144)}
def location(values):
    # Historical proof vectors store the lean as a fraction.
    loc = dict(zip(axes, values, strict=True))
    loc['slnt'] *= -11
    return loc


for font in (ttf,web):
    assert font['name'].getDebugName(1)=='One UI Sans Flex'
    assert font['name'].getDebugName(5)=='Version 1.122'
    assert round(font['head'].fontRevision, 3) == 1.122
    for index in (1, 4, 16):
        assert font['name'].getDebugName(index) == 'One UI Sans Flex'
    assert font['name'].getDebugName(9) == 'Josh Skinner'
    assert 'Dalton Maag' in font['name'].getDebugName(10)
    assert 'Samsung' in font['name'].getDebugName(0)
    assert font['name'].getDebugName(12) is None
    assert font['name'].getDebugName(6)=='OneUISansFlex-Regular'
    assert len(font.getGlyphOrder())==3463
    for name in font.getGlyphOrder():
        gl = font['glyf'][name]
        if gl.numberOfContours > 0:
            assert not any(flag & 0x40 for flag in gl.flags[1:]), name
    assert {a.axisTag:(a.minValue,a.defaultValue,a.maxValue) for a in font['fvar'].axes}==axes
assert ttf.getGlyphOrder()==web.getGlyphOrder()
assert ttf.getBestCmap()==web.getBestCmap()
for tag in ('gvar','fvar','avar','hmtx','HVAR','GPOS','GSUB','GDEF','STAT','name'):
    assert ttf.getTableData(tag)==web.getTableData(tag),tag
def hbfont(font):
    font.recalcBBoxes = False
    font.flavor=None
    data=BytesIO()
    font.save(data)
    return hb.Font(hb.Face(data.getvalue()))
def outline(font,gid):
    pen=RecordingPen()
    font.draw_glyph_with_pen(gid,pen)
    return font.get_glyph_h_advance(gid),pen.value
desktop,browser=map(hbfont,(ttf,web))
for values in [(900,60,75,1,100,8),(100,151,-75,1,100,144),(400,100,0,0,0,18),(900,114,15,0,58,144),(900,80,75,1,100,8),(100,125,-75,1,100,144),(700,125,37.5,1,75,32)]:
    for font in (desktop,browser):font.set_variations(location(values))
    for gid in range(len(ttf.getGlyphOrder())):
        assert outline(desktop,gid)==outline(browser,gid),(gid,values)
# Identify the original knots by removing just the extra coincident
# on-curve points introduced at smooth extrema. The historical checks use
# the 1.111 point numbers, including at non-default axis locations.
html=(root/'One UI Sans Flex.html').read_text()
embedded=re.findall(r'data:font/woff2;base64,([A-Za-z0-9+/=]+)',html)
assert len(embedded)==4
previous = TTFont(BytesIO(base64.b64decode(embedded[1])))
legacy_indices = {}
for name in ROUND:
    gl = previous['glyf'][name]
    extra = {j for j,_,double,_ in shoulders(gl,name) if not double}
    if extra:
        indices = [i+sum(j<i for j in extra) for i in range(len(gl.coordinates))]
        new = ttf['glyf'][name]
        assert len(new.coordinates) == len(indices)+len(extra), name
        for j in extra:
            assert new.coordinates[indices[j]] == new.coordinates[indices[j]+1]
        legacy_indices[name] = indices


def coords(gs, gid):
    name = ttf.getGlyphName(gid)
    pts = gs[name]._getGlyphAndOffset()[0].coordinates
    if name in legacy_indices and len(pts) > len(legacy_indices[name]):
        return [pts[i] for i in legacy_indices[name]]
    return pts


# Full-size and fraction digits have separate outlines. At full roundness
# both sides meet at one point. Curved strokes finish in a semicircle.
curves = {37:[14],38:[21,56],40:[55],41:[49],44:[18],
          57:[14],58:[21,54],60:[53],61:[49],64:[44]}
straight = {36:[8,24],37:[45],38:[4],39:[16,40],40:[18],42:[12,28],
            56:[8,24],57:[44],58:[4],59:[16,40],60:[18],62:[12,28]}
for w,d,g,it,op in product(axes['wght'],axes['wdth'],axes['GRAD'],(0,1),axes['opsz']):
    loc=dict(wght=w,wdth=d,GRAD=g,slnt=-11*it,opsz=op,ROND=100)
    gs=ttf.getGlyphSet(location=loc)
    for gid in curves.keys() | straight.keys():
        name=ttf.getGlyphName(gid)
        points=coords(gs,gid)
        for j in curves.get(gid,[]) + straight.get(gid,[]):
            start,tip,end_tip,end=[complex(x-it*tan(radians(11))*y,y)
                                   for x,y in (points[k%len(points)] for k in (j,j+3,j+4,j+7))]
            assert tip==end_tip,(name,j,loc)
            if j in curves.get(gid,[]):
                assert abs(tip-((start+end)/2-0.5j*(start-end)))<1.5,(name,j,loc)
# The two arcs must enter and leave the remaining diagonal face smoothly
# as the cut closes. Check intermediate values away from master locations.
for width in (60,62.5,80,114,125,151):
    for r in (58,85):
        loc=dict(wght=900,wdth=width,GRAD=15,slnt=0,opsz=144,ROND=r)
        gs=ttf.getGlyphSet(location=loc)
        for gid in (37,38,40,41,44):
            name=ttf.getGlyphName(gid)
            points=coords(gs,gid)
            for j in curves[gid]:
                a,b,c,d=[complex(*points[k]) for k in range(j+2,j+6)]
                for tangent in (b-a,d-c):
                    assert abs(phase(tangent/(c-b))) < radians(4), (name,j,loc)
# The joins on K and k stay inside the other strokes. Each pair of
# quadratics around a visible terminal must meet at the same point.

caps = {151:(4,16,24,40), 177:(4,24,32,40), 13:(0,8), 130:(4,14), 131:(6,22), 132:(5,22,54), 133:(28,45,62),
        193:(8,20,28,32,64), 206:(43,62), 207:(36,83)}
for w,d,g,it,op in product(axes['wght'],axes['wdth'],axes['GRAD'],(0,1),axes['opsz']):
    loc = dict(wght=w, wdth=d, GRAD=g, slnt=-11*it, opsz=op)
    square = ttf.getGlyphSet(location=loc)
    rounded = ttf.getGlyphSet(location=dict(loc, ROND=100))
    for gid, leg in [(151, 32), (177, 16)]:
        flat, soft = coords(square, gid), coords(rounded, gid)
        for i in (*range(4), *range(12,16), *range(leg,leg+8)):
            assert flat[i] == soft[i], (gid, i, loc)
        assert flat[7] != soft[7] and soft[7] == soft[8]
    for gid, ends in caps.items():
        points = coords(rounded, gid)
        for j in ends:
            ends_of_contours = ttf['glyf'][ttf.getGlyphName(gid)].endPtsOfContours
            start = max((i+1 for i in ends_of_contours if i < j), default=0)
            end = start if j+3 in ends_of_contours else j+4
            assert points[j+3] == points[end], (gid, j, loc)
    for gid in (194,196,199,201):
        for gs in (square,rounded):
            points = coords(gs,gid)
            def x(i):
                px,py = points[i]
                return px-it*tan(radians(11))*py
            # Last two contours are the stem (16 points) and dot (12).
            assert abs(x(-28)+x(-21)-x(-12)-x(-6)) <= 2, (gid,loc)
            if gs is rounded:
                assert points[7] == points[8] and points[26] == points[27]

def shape(font, text, **features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font,buf,features)
    return [(i.codepoint, p.x_advance, p.y_offset)
            for i,p in zip(buf.glyph_infos,buf.glyph_positions)]

marks = '()[]{}-–—«»‹›'
for font in (desktop,browser):
    font.set_variations(dict(wght=400,wdth=100,GRAD=0,slnt=0,ROND=0,opsz=18))
    plain = shape(font, marks)
    raised = shape(font, marks, case=True)
    assert [p[:2] for p in plain] == [p[:2] for p in raised]
    assert all(y == 0 for _,_,y in plain)
    for gid,_,y in raised:
        gl = ttf['glyf'][ttf.getGlyphName(gid)]
        assert y > 0 and abs(gl.yMin+gl.yMax+2*y-711) <= 1
    for it in (0, .5, 1):
        font.set_variations(dict(slnt=-11*it))
        for pair, expected in [('fî',16), ('fï',16), ('fì',16), ('fí',7), ("'î",12),
                               ('f"',10), ('f]',10), ('f)',10), ('VA',6), ('AV',-2)]:
            def kern():
                return shape(font,pair)[0][1]-shape(font,pair,kern=False)[0][1]
            actual = kern()
            font.set_variations(dict(slnt=0))
            upright = kern()
            font.set_variations(dict(slnt=-11*it))
            assert abs(actual-upright-it*expected) <= .5, (it,pair,actual,upright)
    for grade in (-75,0,75):
        font.set_variations(dict(wght=900,wdth=80,GRAD=grade,slnt=-11,ROND=100,opsz=8))
        for text,gid in zip(('fi','fl','ffi','ffl','ff'),range(199,204)):
            assert [v[0] for v in shape(font,text)] == [gid]
        line = shape(font, 'Kk fi fl ff ffi ffl @% aegs8BM fì fï l’île VA AV ffï ffì ffî “île” §₩#&ÆŒ')
        if grade == -75:
            reference = line
        assert line == reference

# Check the shaped outlines at matching heights. Bounding boxes on
# their own overstate collisions between accents and slanted strokes.
class Profile(BasePen):
    def __init__(self):
        super().__init__(None)
        self.rows = {}

    def _moveTo(self, point):
        self.first = self.last = point

    def _closePath(self):
        self._lineTo(self.first)

    def _lineTo(self, point):
        (x,y),(u,v) = sorted((self.last, point), key=lambda p:p[1])
        for row in range(ceil(y), ceil(v)):
            self.rows.setdefault(row, []).append(x+(u-x)*(row-y)/(v-y))
        self.last = point

    def _qCurveToOne(self, control, end):
        start = self.last
        for i in range(1, 17):
            t = i/16
            self._lineTo(tuple((1-t)**2*a+2*t*(1-t)*b+t*t*c
                               for a,b,c in zip(start,control,end)))


def clearance(font, text, **features):
    (left,advance,dy), (right,_,other) = shape(font,text,**features)
    assert dy == other == 0
    a,b = Profile(),Profile()
    font.draw_glyph_with_pen(left,a)
    font.draw_glyph_with_pen(right,b)
    return min(advance + min(b.rows[h]) - max(a.rows[h])
               for h in a.rows.keys() & b.rows.keys())


for values in [(400,100,0,0,0,18),(400,100,0,1,0,18),(850,90,15,0,100,18),
               (900,80,75,1,100,8),(900,80,75,1,0,144),(400,125,75,1,0,144),
               (200,80,75,.5,0,144)]:
    desktop.set_variations(location(values))
    for text in ['ffï','ffì','ffî','ff”','ff)','ff]','ff}', '“î','‘î','"î','“ï','“ì']:
        assert clearance(desktop,text) > 4, (text,values)
    for text, char in zip(('fi','fl','ffi','ffl','ff'), 'ﬁﬂﬃﬄﬀ'):
        assert shape(desktop,text+'ï') == shape(desktop,char+'ï'), (text,values)
        gid = shape(desktop,text)[0][0]
        assert outline(desktop,gid) == outline(desktop,desktop.get_nominal_glyph(ord(char)))
    buf = hb.Buffer()
    buf.add_str(marks)
    buf.guess_segment_properties()
    hb.shape(desktop,buf,{'case':True})
    for pos in buf.glyph_positions:
        assert abs(pos.x_offset-pos.y_offset*tan(radians(11))*values[3]) <= 1
    assert shape(desktop,'10:20')[2][0] == desktop.get_nominal_glyph(0x2236)


current=stem.with_suffix('.woff2').read_bytes()
proof=(root/'Private specimen.html').read_text()
reviewed=re.findall(r'data:font/woff2;base64,([A-Za-z0-9+/=]+)',proof)
assert len(reviewed)==1 and base64.b64decode(reviewed[0])==current
assert previous['name'].getDebugName(5).startswith('Version 1.111')
# Keep the condensed relief local to the intended corner. Check each
# counter independently. Width 60 sits 40/75 of the way from the
# default to the original 80 master. Each edge rounds to a font unit.
for wdth,prior in ((60,100-20*40/75),(100,100),(125,125)):
    loc = dict(wght=900,wdth=wdth,GRAD=75,ROND=100)
    old = previous.getGlyphSet(location=dict(loc,wdth=prior))
    # Hit the exact middle peak even in floating-point implementations
    # of avar, where 25/51 differs slightly from the stored F2Dot14 knot.
    new = ttf.getGlyphSet(location=dict(wght=1,wdth={60:-1,100:0,125:.5}[wdth],
                                        GRAD=1,ROND=1), normalized=True)
    for gid,start,stop in [(108,79,93),(221,85,101)]:
        def span(gs):
            x,y = zip(*coords(gs,gid)[start:stop])
            return max(x)-min(x),max(y)-min(y)
        for before,after in zip(span(old),span(new)):
            assert abs(after-before) <= (1 if wdth==60 else 0), (gid,loc)
assert len(previous.getGlyphOrder()) == 3442
for name in previous.getGlyphOrder():
    if name != 'uni202F':  # The narrow no-break space now takes 2/3 of a space.
        assert previous['hmtx'][name] == ttf['hmtx'][name]
# The variable advance index may be shared by different glyphs in the
# two builds. Compare actual coefficients on the entire normal-width plane.
def normal_metrics(font, name):
    table = font['HVAR'].table
    index = table.AdvWidthMap.mapping[name]
    block = table.VarStore.VarData[index >> 16]
    regions = table.VarStore.VarRegionList.Region
    return {col:value for col,value in zip(block.VarRegionIndex,block.Item[index&65535])
            if value and not regions[col].VarRegionAxis[1].PeakCoord}


for name in previous.getGlyphOrder():
    if name not in ('glyph00048','glyph00049','glyph03287','glyph03288','uni00A0','uni202F'):
        assert normal_metrics(previous,name) == normal_metrics(ttf,name), name


def expanded(font, name):
    points, controls = font['glyf']._getCoordinatesAndControls(name, font['hmtx'].metrics)
    # Several corrections may share a region before export. Compare their
    # combined effect at each point, independent of tuple order and packing.
    result = {}
    for v in font['gvar'].variations[name]:
        if 'wdth' in v.axes:
            continue
        row = iup_delta(v.coordinates,points,controls.endPts)
        if font is ttf and name in legacy_indices:
            row = [row[i] for i in legacy_indices[name]] + list(row[-4:])
        support = v.axes.copy()
        if 'ital' in support:
            support['slnt'] = tuple(-x for x in reversed(support.pop('ital')))
        key = frozenset(support.items())
        if key in result:
            row = [(x+u,y+v) for (x,y),(u,v) in zip(result[key],row,strict=True)]
        result[key] = list(row)
    return {k:r for k,r in result.items() if any(x or y for x,y in r)}


for name in ('at','glyph00081','B','M','a','f','i','l','O','U','n','uniAB44'):
    assert expanded(previous,name) == expanded(ttf,name), name

# The 1.112 spacing pass changes GPOS, never the glyph advances.
# Test intermediate light weights where endpoint-only proofs miss contact.
for values in [(400,100,0,0,0,18),(200,100,75,0,0,60),(200,125,75,1,0,144),
               (700,90,30,.5,60,14),(900,80,75,1,0,144),(900,125,75,1,100,144),
               (900,80,75,1,100,8),(400,80,-75,.25,50,12)]:
    desktop.set_variations(location(values))
    for text in 'ffȉ ffǐ ffĭ ffĩ ffī ffḯ “ĭ Tȉ QX QA Q/ f» ЕЛ ДЛ ґї ΰλ ΐϋ'.split():
        assert clearance(desktop, text) > 2, (text, values)
        if text.startswith('ff'):
            assert shape(desktop, text) == shape(desktop, 'ﬀ'+text[2:])
    for text in 'xx kx ax xa qx ел дл її αλ'.split():
        assert clearance(desktop, text, smcp=True) > 2, (text, values)
    digits = '0123456789'
    for old_style in (False, True):
        assert len({v[1] for v in shape(desktop, digits, tnum=True, onum=old_style)}) == 1
    assert shape(desktop, digits, onum=True) != shape(desktop, digits, lnum=True)
    assert shape(desktop, '1/2', frac=True) != shape(desktop, '1/2')
    assert len(shape(desktop, 'ffi', liga=False)) == 3
    for grade in (-75, 0, 75):
        desktop.set_variations(location(values) | {'GRAD':grade})
        grade_proof = [shape(desktop, 'ffȉ ffḯ QX QA f» ЕЛ ДЛ ΐϋ'),
                 shape(desktop, 'xx kx ax xa її ел', smcp=True)]
        if grade == -75:
            ref = grade_proof
        assert grade_proof == ref

# No design changes to the original default outlines. At caption sizes
# compare with the 1.111 reference and check the terminal and counters.
old = hbfont(previous)
desktop.set_variations(location((400,100,0,0,0,18)))
def geometry(font, gid):
    advance, commands = outline(font,gid)
    result = []
    for op,args in commands:
        if op == 'lineTo' and result and result[-1][1][-1] == args[-1]:
            continue
        result.append((op,args))
    return advance,result


for gid in range(len(previous.getGlyphOrder())):
    if gid == ttf.getGlyphID('uni202F'):
        assert geometry(old,gid)[1] == geometry(desktop,gid)[1] == []
    else:
        assert geometry(old,gid) == geometry(desktop,gid), gid
# Compare all glyphs with the shipped 1.114 normal and wide drawings
# and 1.121 condensed drawings. Keep the old
# space advances in the digest so historical ink hashes remain comparable.
# The actual advances are tested independently in metrics121.
reference_geometry = {
    (400,100,0,0,0,18): '25bb1cd4df1948f2ac94286e3345dbabd17d5a1873f1e1a3ccc19d1a6f031ca4',
    (900,100,75,1,100,8): '20ca86fbe3eefc95b005eb00a74d3af8c8554fb00f8e63092b63f388e36ee571',
    (100,100,-75,1,100,144): 'd63a56f9eb68c0eb351e8b8d4336d9477ae6d106e3ec197579d509a61e3ed8a4',
    (900,100,75,0,0,144): 'bdb3f8075a1413b2c6f3dc5ae55bd4e59fe6504482418ec7ddf95e7d0f293b9e',
    (400,112.5,0,0,0,18): 'c5c70cc7cc09da28a7f4e26ffddee45c85c72d2c8eb291eb7770116dd7ef1dff',
    (400,125,0,0,0,18): 'ae340f44e58f4b6ca966d690887f793ae38af998a4b3cea36d7257dfb4acdaa6',
    (900,125,75,1,100,8): '59878379acaac169bdf15d3883bdaec05edaf167a5a493aca029769e7923c8b1',
    (100,125,-75,1,100,144): 'a5d08951ae70f4469663a9542b408af60892909aae24b9f6b9255c8ade3b4195',
    (400,60,0,0,0,18): 'aaeaf0be34abf9c381efaa79ac25738260f77de1e3ec96317202547adb366f29',
    (900,60,75,1,100,8): '6b1fa3b8a58bd2d65c15f5bf8aeaf6de867437b34352cbb79929b88b509df69e',
    (100,80,-75,1,100,144): '6ff90272c89a9fd889e17106e25de85df55a61cacd06b302c6c9c1dfa08fce2c',
}
legacy_spaces = [(255,255),(266,266),(256,256),(236,236),(266,275),
                 (276,294),(284,302),(277,295),(226,238),(240,252),(242,248)]
for (values, expected), spaces in zip(reference_geometry.items(), legacy_spaces, strict=True):
    reference_spaces = dict(zip((ttf.getGlyphID('uni00A0'),ttf.getGlyphID('uni202F')),spaces))
    desktop.set_variations(location(values))
    digest = sha256()
    for gid in range(3454):
        advance, commands = geometry(desktop,gid)
        digest.update(str(reference_spaces.get(gid,advance)).encode())
        for op,args in commands:
            digest.update(op.encode())
            for x,y in args:
                digest.update(f'{x:g},{y:g}|'.encode())
    assert digest.hexdigest() == expected, values

# The Regular study keeps a short straight section on either side of o.
# The heavier crown and stem start only beyond the Classic wide master.
for d,side,inside,crown,stem_width in [
        (60,60,59,78,76), (62.5,59.875,58.8125,78.125,76.6875),
        (80,32,31.4,79,81.5), (100,0,0,80,87), (112.5,0,0,80,89),
        (125,0,0,80,91), (138,0,0,82.5,95), (151,0,0,85,99)]:
    gs = ttf.getGlyphSet(location=dict(wdth=d))
    o = gs['o']._getGlyphAndOffset()[0].coordinates
    for actual,expected in [(o[1][1]-o[0][1],side), (o[20][1]-o[21][1],inside),
                            (o[5][1]-o[35][1],crown), (o[20][0]-o[1][0],stem_width)]:
        assert abs(actual-expected) < .1, (d,actual,expected)

# Keep kerning and advances of the original wide specimen, too.
desktop.set_variations(location((400,125,0,0,0,18)))
for text, advances in [
    ('Open a new', [953,713,687,677,284,642,284,668,669,995]),
    ('window ·', [987,249,677,712,678,995,284,290]),
    ('1234567890', [528,718,736,742,721,722,654,748,753,748]),
]:
    assert [x for _,x,_ in shape(desktop,text)] == advances, text

# At each transition between a flat and a quarter curve, both handles
# must stay inside the two extrema. A reversal here creates a visible dent.
turns = {name:list(quadrants(ttf['glyf'][name])) for name in ROUND}
for w,d,r in product((100,400,900),(60,62.5,70,80,100,112,125,125.5,140,151),(0,58,100)):
    loc = dict(wght=w,wdth=d,ROND=r,GRAD=75,opsz=144)
    gs = ttf.getGlyphSet(location=loc)
    for name,arcs in turns.items():
        points = gs[name]._getGlyphAndOffset()[0].coordinates
        if d >= 100:
            # Coincident knots may open on condensed sides only. No
            # horizontal flats should appear at the top or bottom.
            offset = 0
            for j,axis,double,_ in shoulders(previous['glyf'][name],name):
                if axis == 0:
                    assert points[j+offset] == points[j+offset+1], (name,j,loc)
                offset += not double
        for a,b,run,axis in arcs:
            for k in (0,1):
                lo,hi = sorted((points[a][k],points[b][k]))
                for i in run:
                    assert lo-1 <= points[i][k] <= hi+1, (name,i,loc)
    if r == 100 and d in (60,151):
        for name,cuts in CUTS.items():
            points = coords(gs,ttf.getGlyphID(name))
            for j,_,_ in cuts:
                assert points[j+3] == points[j+4], (name,j,loc)

# Check the actual curves of the regular narrow specimen. A smooth
# tangent alone did not catch the long wedges in the old 6 and 9.
for d in (60,61,62,62.5):
    gs = ttf.getGlyphSet(location=dict(wdth=d,wght=400,ROND=0,opsz=18))
    o,six,nine,eight = [gs[name]._getGlyphAndOffset()[0].coordinates
                         for name in ('o','six','nine','eight')]
    for bowl,outer,inner in ((o,0,21),(o,1,20),(six,53,23),(nine,67,37)):
        assert abs(bowl[outer][1]-bowl[inner][1]) <= 8, (d,outer,inner)
    for depth in (six[38][1]-six[27][1],nine[41][1]-nine[52][1]):
        # Enough rise for a round shoulder without opening a long wedge.
        assert 87 <= depth <= 89, (d,depth)
    for p, sign, offset in ((six,1,0), (nine,-1,14)):
        if d == 60:
            # Upper and lower spine, opposite side, crown, and bowl.
            edges = ([(23,53,0),(9,53,0),(43,1,0),(56,19,1),(38,4,1),(13,48,1)]
                     if p is six else
                     [(67,37,0),(67,0,0),(9,57,0),(33,19,1),(12,52,1),(61,4,1)])
            assert all(p[i][axis]-p[j][axis]==76 for i,j,axis in edges)
        # Measure the curvature through the formerly flat shoulder.
        # The control polygon must progressively turn toward horizontal.
        handles = [complex(*point)*sign for point in p[34+offset:39+offset]]
        steps = [b-a for a,b in zip(handles,handles[1:])]
        assert all(z.real>0 and z.imag>=0 for z in steps)
        assert all(-1 < phase(b/a) < -.2 for a,b in zip(steps,steps[1:]))
    for bowl,right,left in ((o,31,20),(six,1,9),(nine,0,9),(eight,59,50),(eight,75,82)):
        assert bowl[right][0]-bowl[left][0] >= 190, (d,right,left)
# A changed fvar minimum alone would relabel the former width 25 as 60.
# Preserve the 1.116 width-60 sample within per-glyph grid rounding.
for w,expected in ((100,4688),(400,5016),(900,5720)):
    settings = dict(wght=w,wdth=60,GRAD=0,slnt=0,ROND=0,opsz=18)
    desktop.set_variations(settings)
    assert abs(sum(x for _,x,_ in shape(desktop,'Followers +68'))-expected) <= 4
    gs = ttf.getGlyphSet(location=settings)
    o,e,m,dot,i_stem,plus,eight = [gs[name]._getGlyphAndOffset()[0].coordinates
        for name in ('o','e','m','uni0307','dotlessi','plus','eight')]
    if w >= 400:
        # The new near-circular turns bring the crown and stem closer to
        # the same thickness. Measure both sides independently.
        assert abs((o[5][1]-o[35][1])-(o[20][0]-o[1][0])) <= 2
        assert abs((o[25][1]-o[15][1])-(o[10][0]-o[30][0])) <= 2
    if w == 900:
        assert e[34][1]-e[22][1] >= 100
        assert min(m[46][0]-m[54][0],m[63][0]-m[71][0]) >= 108
        assert dot[6][0]-dot[0][0] <= 1.10*(i_stem[0][0]-i_stem[4][0])
        assert plus[4][0]-plus[0][0] >= 400
        assert eight[59][0]-eight[50][0] >= 125
        assert eight[54][1]-eight[78][1] <= 117

# Keep accents clear of the new shoulders even at positive grade.
for w,it,op in ((400,0,18),(400,0,144),(100,1,144)):
    desktop.set_variations(dict(wght=w,wdth=60,GRAD=75,slnt=-11*it,ROND=0,opsz=op))
    for pair in ('Gî','Gĵ','Gŉ','Cŉ','ĵC','Yă','Vä'):
        assert clearance(desktop,pair) > 4, (pair,w,it,op)
    assert clearance(desktop,'Cî',smcp=True) > 4, (w,it,op)

for weight in (200,400,750,900):
    for word in ('Followers +68','acges 23569','Eight','Thousand,','Ninety','minimum wavy'):
        lengths = []
        for width in (60,62.5,65,69,75,80,100,125,151):
            desktop.set_variations(dict(wght=weight,wdth=width))
            lengths.append(sum(x for _,x,_ in shape(desktop,word)))
        assert all(a<b for a,b in zip(lengths,lengths[1:])), (weight,word,lengths)

for size in (8, 12, 16, 18, 144):
    loc = dict(wght=900,wdth=100,GRAD=75,opsz=size)
    before, after = [font.getGlyphSet(location=loc) for font in (previous,ttf)]
    for name, point in [('e',43), ('c',27), ('epsilon',53), ('uni0454',29), ('glyph00698',28)]:
        gid = ttf.getGlyphID(name)
        shift = coords(before, gid)[point][1] - coords(after, gid)[point][1]
        assert (shift > 0 if size < 18 else shift == 0), (name,size)
    for gid,start,end in [(35,0,18),(43,44,56),(63,38,50),(710,16,28)]:
        def width(gs):
            xs = [x for x,y in coords(gs,gid)[start:end]]
            return max(xs)-min(xs)
        assert (width(after)>width(before) if size<18 else width(after)==width(before))
for wdth in (80, 90, 100, 112, 125):
    loc = dict(wght=900,wdth=wdth,GRAD=75,slnt=-11,opsz=18,ROND=100)
    gs = ttf.getGlyphSet(location=loc)
    for gid, j in [(2848,51),(1041,20),(3019,41),(1848,27)]:
        p = coords(gs,gid)
        a,b,c = [complex(x-y*tan(radians(11)),y) for x,y in p[j-1:j+2]]
        assert abs(phase((c-b)/(b-a))) < radians(22), (gid,wdth)

# Revisit the four most acute italic turns found in the 1.113 sweep.
for gid, knot, grade, size in [(2045,20,-75,18), (994,14,75,18),
                               (2804,12,0,18), (1277,27,0,144)]:
    loc = dict(wght=900,GRAD=grade,slnt=-11,ROND=100,opsz=size)
    pts = coords(ttf.getGlyphSet(location=loc),gid)
    a,b,c = [complex(x-y*tan(radians(11)),y) for x,y in pts[knot-1:knot+2]]
    assert abs(phase((c-b)/(b-a))) < radians(8), gid

# Exercise every adjusted pair where its correction is largest. The stored
# grid is grade-independent, so test it with the thickest strokes.
chars = {g:chr(cp) for cp,g in ttf.getBestCmap().items()}
spacing_grid = list(product((400,100,900),(100,60,125,151),(0,1),(0,100),(18,8,144)))
spacing = json.loads((root/'src/spacing119.json').read_text())
assert len(spacing) == 456
for names, deltas in spacing.items():
    assert len(deltas) == len(spacing_grid)
    w,d,it,r,o = spacing_grid[deltas.index(max(deltas))]
    desktop.set_variations(dict(wght=w,wdth=d,slnt=-11*it,ROND=r,opsz=o,GRAD=75))
    pair = ''.join(chars[name] for name in names.split())
    assert [ttf.getGlyphName(i) for i,_,_ in shape(desktop,pair)] == names.split(), pair
    assert clearance(desktop,pair) > 4, pair

# Probe spacing between the masters as well as at extreme settings.
# In particular the thin italic macron can enter the caron at weight 250.
for values in [(250,125,75,1,50,144),(900,60,75,1,100,8),(900,100,75,1,0,144),
               (700,70,75,.5,50,14),(550,112,75,.5,0,72),(800,138,75,1,50,144),
               (900,151,75,1,0,144)]:
    pairs = 'īŤ îŦ Pï Yè дЛ ъЛ Тё Гё їТ ϊΤ σΎ (¥ 7¥ €3'.split()
    desktop.set_variations(location(values))
    for pair in pairs:
        assert clearance(desktop,pair) > 3, (pair,values)
    advances = [shape(desktop,pair) for pair in pairs]
    for grade in (-75,0):
        desktop.set_variations(location(values) | {'GRAD':grade})
        assert advances == [shape(desktop,pair) for pair in pairs], values

# Keep numerators, slash and denominators separated in dense UI text.
# Evaluate the component offsets as well as each outline at the same height.
for width, italic, size in product((60,62.5,80), (0,.5,1), (8,18,144)):
    loc = dict(wght=900, wdth=width, GRAD=75, slnt=-11*italic, opsz=size, ROND=0)
    desktop.set_variations(loc)
    gs = ttf.getGlyphSet(location=loc)
    for char in '¼½¾⅐⅑⅒⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞':
        name = ttf.getBestCmap()[ord(char)]
        gl = gs[name]._getGlyphAndOffset()[0]
        profiles = []
        for component in sorted(gl.components, key=lambda c:c.x):
            pen = Profile()
            desktop.draw_glyph_with_pen(ttf.getGlyphID(component.glyphName),pen)
            profiles.append({round(row + component.y): [x + component.x for x in xs]
                             for row,xs in pen.rows.items()})
        for a,b in zip(profiles,profiles[1:]):
            gap = min(min(b[y])-max(a[y]) for y in a.keys() & b.keys())
            assert gap > 8, (char,loc,gap)

optical119.check(ttf)
scripts119.verify(ttf)
figures119.check(ttf)

caption121.check(ttf)
metrics121.check(ttf, desktop)
symbols121.check(ttf)

# 1.121, including the optional Latin export. Subsetting renumbers glyphs,
# so compare positioned outlines, not glyph IDs, between builds.
latin_path = root/'fonts/OneUISansFlex-Latin.woff2'
latin = TTFont(latin_path)
assert latin_path.stat().st_size < stem.with_suffix('.woff2').stat().st_size / 2
assert latin['name'].getDebugName(9) == 'Josh Skinner'
assert latin['name'].getDebugName(5) == 'Version 1.122'
assert latin.getBestCmap().keys() < ttf.getBestCmap().keys()
assert latin.getTableData('fvar') == ttf.getTableData('fvar')
symbols121.check(latin)
small = hbfont(latin)

for font in (ttf, web, latin):
    styles = {font['name'].getDebugName(i.subfamilyNameID):i.coordinates
              for i in font['fvar'].instances}
    stat = font['STAT'].table
    assert styles['Italic']['slnt'] == styles['Bold Italic']['slnt'] == -11
    slant = next(i for i,a in enumerate(stat.DesignAxisRecord.Axis) if a.AxisTag=='slnt')
    assert any(v.AxisIndex == slant and v.Format == 3 and v.Value == 0 and v.LinkedValue == -11
               for v in stat.AxisValueArray.AxisValue)
    axis = next(i for i,a in enumerate(stat.DesignAxisRecord.Axis) if a.AxisTag=='wdth')
    assert {v.Value:font['name'].getDebugName(v.ValueNameID)
            for v in stat.AxisValueArray.AxisValue if v.AxisIndex==axis} == {
        60:'Narrow Text',80:'Condensed',100:'Normal',125:'Classic Wide',151:'Expanded'}
    for width, family in [(60,'Narrow Text'),(80,'Condensed'),(125,'Classic Wide'),(151,'Expanded')]:
        for bold, italic in product((0,1), repeat=2):
            name = family + ' Bold'*bold + ' Italic'*italic
            assert styles[name] == dict(wght=400+300*bold,wdth=width,slnt=-11*italic,GRAD=0,ROND=0,opsz=18)



def positioned(font, text, **features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features)
    result = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        assert info.codepoint, text
        result.append((outline(font,info.codepoint),pos.x_advance,pos.x_offset,pos.y_offset))
    return result


for font in (ttf, web, latin):
    os2 = font['OS/2']
    assert os2.fsSelection & 128
    assert (os2.usWinAscent,os2.usWinDescent) == (1248,488)
    assert (font['head'].yMax,font['head'].yMin) == (1101,-333)
    assert (os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap) == (1024,-312,0)
    assert (font['hhea'].ascent,font['hhea'].descent,font['hhea'].lineGap) == (1024,-312,0)

# Check the published axis, including out-of-range requests from old CSS.
for font in (desktop,browser,small):
    for w in (100,400,900):
        for boundary,outside in ((60,25),(151,175)):
            font.set_variations(dict(wght=w,wdth=boundary))
            expected = positioned(font, 'Followers +68 acges 23569 Eight Thousand, Ninety')
            font.set_variations(dict(wght=w,wdth=outside))
            assert positioned(font,'Followers +68 acges 23569 Eight Thousand, Ninety') == expected

locations = [(900,60,75,1,100,8),(100,151,-75,1,100,144),(200,69,0,0,0,18),(400,100,0,0,0,18), (700,100,0,0,0,18), (900,80,75,1,0,144),
             (800,138,75,.5,50,12), (675,96.5,28,.6,37,11.3), (900,80,75,1,100,8), (100,125,-75,1,100,144),
             (900,125,75,1,0,144), (900,100,75,0,0,18)]
for values in locations:
    loc = location(values)
    for font in (desktop, browser, small):
        font.set_variations(loc)
        for text, pasted in [('office','oﬃce'),('file','ﬁle'),('flow','ﬂow'),
                             ('waffle','waﬄe'),('off','oﬀ')]:
            for liga in (False,True):
                a = positioned(font,text,smcp=True,liga=liga)
                assert a == positioned(font,pasted,smcp=True,liga=liga), (text,values)
                assert len(a) == len(text)
        # Compare nominal advances independently of the base one's
        # pair kerning, which is inappropriate for the wider foot.
        for style in ({}, {'onum':True}, {'smcp':True}, {'tnum':True}, {'tnum':True,'onum':True}):
            original = shape(font,'01',kern=False,**style)
            modified = shape(font,'01',kern=False,ss01=True,zero=True,**style)
            assert all(a != b and a[1:] == b[1:] for a,b in zip(original,modified))
        assert all(a != b for a,b in zip(shape(font,'Il'), shape(font,'Il',ss01=True)))
        for oldstyle in (False, True):
            widths = {sum(a for _,a,_ in shape(font, time, tnum=True, onum=oldstyle,
                      ss01=True, zero=True)) for time in ('00:00','11:11','09:41','23:58')}
            assert len(widths) == 1
        for template in ('+{}%', '{} Followers', '+{:,}'):
            lengths = {sum(v[1] for v in shape(font,template.format(n),tnum=True))
                       for n in (1001, 2345, 6789, 9999)}
            assert len(lengths)==1, (values, template, lengths)
        for pair in ('ď»','ľ»','[Î','Î]','ő”','ffy','ffv','fff','Ľv','QÆ','iï'):
            assert clearance(font,pair) > 2, (pair,values)
        assert shape(font,'H́')[-1][2] > 0
        for letter in 'ĵȷj':
            assert shape(font,letter+'̣')[-1][2] < -150
        for base, marks in product('aeiouyAEIOUYnNxXqQgGhHjJ',
                ['́','̀','̃','̂','̈','̣','̄','̌','̉','̂́','̆́','̣̂','̣́','̄́','̈̀','́̂']):
            text = base + marks
            sequence = shape(font,text)
            assert sequence == shape(font,normalize('NFC',text))
            for gid,_,dy in sequence:
                assert gid, text
                box = font.get_glyph_extents(gid)
                assert box.y_bearing+dy <= ttf['OS/2'].usWinAscent, (text,values)
                assert box.y_bearing+box.height+dy >= -ttf['OS/2'].usWinDescent, (text,values)
    for text, features in [('«loď» «cieľ» [Î] “idő” puffy taffy',{}), ('H́ ĵ̣ Ắ Ẵ Ể Ễ Ổ Ỗ',{}),
                           ('Il1 O0 01:10',dict(zero=True,ss01=True,tnum=True)),
                           ('Office oﬃce 3/16',dict(smcp=True,frac=True)),
                           ('⅐ ⅖ ⅔ ½ 3/16 x² H₂O 1/32 1/1000 11/10',dict(frac=True)),
                           ('← → ↔ ✓ ✗ ★ ☆ ♥ ⋯ Œ § 1 234 1 234',{}),
                           ('īŤ îŦ Pï Yè (¥ 7¥ €3',{})]:
        assert positioned(small,text,**features) == positioned(desktop,text,**features), (text,values)
    for text in ('Ελληνικά ΐϋ ΰλ', 'Перевірка системи', 'Съешь ещё этих мягких булок'):
        assert positioned(browser,text) == positioned(desktop,text)
    for grade in (-75,0,75):
        desktop.set_variations(dict(loc,GRAD=grade))
        widths = [adv for _,adv,_ in shape(desktop,'Il1 0 «loď» “idő” puffy [Î]',ss01=True,zero=True)]
        if grade == -75:
            baseline = widths
        assert widths == baseline

# Whole fractions keep their hand-spaced glyphs. Longer inputs must never
# substitute a fraction ligature in the middle of the number.
for font in (desktop, browser, small):
    def glyphs(text, **features):
        return [g for g,_,_ in shape(font,text,**features)]
    for char in '¼½¾⅐⅑⅒⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞':
        num, den = normalize('NFKC',char).split('⁄')
        for slash in '/⁄':
            assert glyphs(num+slash+den,frac=True) == glyphs(char)
            for a,b in [('2'+num,den), (num,den+'0'), ('1'+num,den+'5')]:
                expected = glyphs(a,numr=True)+glyphs('⁄')+glyphs(b,dnom=True)
                assert glyphs(a+slash+b,frac=True)==expected, (a,slash,b)
    assert glyphs('12/05/2026',frac=True)==glyphs('12/05/2026')

for size in (10,12,14,16,18):
    loc = dict(opsz=size,wght=550)
    glyphsets = [font.getGlyphSet(location=loc) for font in (previous,ttf)]
    for name,start,end in [('o',18,36),('g',58,74),('six',0,13),('nine',0,13),
                           *((n,45,61) for n in 'bdpq')]:
        spans = []
        for gs in glyphsets:
            points = coords(gs,ttf.getGlyphID(name))
            spans.append(max(x for x,y in points[start:end])-min(x for x,y in points[start:end]))
        assert (spans[1] > spans[0] if size < 18 else spans[1] == spans[0]), (name,size)

for page in (html, proof):
    assert '<meta name="author" content="Josh Skinner">' in page
for control in ('zero','ss01','figures','styleFigures','fractions','smallCaps','ligatures','motion','interface'):
    assert f'id="{control}"' in html
assert 'id="caps"' in html and 'Previous · 1.111' in html
assert base64.b64decode(embedded[0]) == current
assert 'download="OneUISansFlex-VF.woff2"' in html
with (root/'review/review.csv').open() as handle:
    review=list(csv.DictReader(handle))
assert len({row['ID'] for row in review})==len(review)==186
assert sum(row['Action']=='Kept' for row in review)==31
print('Verified desktop and full web fonts, Latin subset, mark stacks, alternates, all 3,463 glyphs at seven settings, six axes, K joins, rounded tips, counters, overlap flags, ligature parity, grade, kerning, caption stems, Greek and Cyrillic turns, reduced figures, case, embedded WOFF2 and review records.')
