"""Check the shipped fonts and the embedded playground without the source."""
import base64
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

root=Path(__file__).resolve().parent
stem=root/'fonts/OneUISansFlex-VF'
ttf=TTFont(stem.with_suffix('.ttf'))
web=TTFont(stem.with_suffix('.woff2'))
archive=stem.parent/'OneUISansFlex-VF-desktop.zip'
with ZipFile(archive) as package:
    assert package.read(stem.with_suffix('.ttf').name) == stem.with_suffix('.ttf').read_bytes()
axes={'wght':(100,400,900),'wdth':(80,100,125),'GRAD':(-75,0,75),
      'ital':(0,0,1),'ROND':(0,0,100),'opsz':(8,18,144)}
for font in (ttf,web):
    assert font['name'].getDebugName(1)=='One UI Sans Flex'
    assert font['name'].getDebugName(5)=='Version 1.114'
    assert round(font['head'].fontRevision, 3) == 1.114
    for index in (1, 4, 16):
        assert font['name'].getDebugName(index) == 'One UI Sans Flex'
    assert font['name'].getDebugName(9) == 'Josh Skinner'
    assert 'Dalton Maag' in font['name'].getDebugName(10)
    assert 'Samsung' in font['name'].getDebugName(0)
    assert font['name'].getDebugName(12) is None
    assert font['name'].getDebugName(6)=='OneUISansFlex-Regular'
    assert len(font.getGlyphOrder())==3454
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
for values in [(400,100,0,0,0,18),(900,114,15,0,58,144),(900,80,75,1,100,8),(100,125,-75,1,100,144),(700,125,37.5,1,75,32)]:
    for font in (desktop,browser):font.set_variations(dict(zip(axes,values)))
    for gid in range(len(ttf.getGlyphOrder())):
        assert outline(desktop,gid)==outline(browser,gid),(gid,values)
# Full-size and fraction digits have separate outlines. At full roundness
# both sides meet at one point. Curved strokes finish in a semicircle.
curves = {37:[14],38:[21,56],40:[55],41:[49],44:[18],
          57:[14],58:[21,54],60:[53],61:[49],64:[44]}
straight = {36:[8,24],37:[45],38:[4],39:[16,40],40:[18],42:[12,28],
            56:[8,24],57:[44],58:[4],59:[16,40],60:[18],62:[12,28]}
for w,d,g,it,op in product(axes['wght'],axes['wdth'],axes['GRAD'],(0,1),axes['opsz']):
    loc=dict(wght=w,wdth=d,GRAD=g,ital=it,opsz=op,ROND=100)
    gs=ttf.getGlyphSet(location=loc)
    for gid in curves.keys() | straight.keys():
        name=ttf.getGlyphName(gid)
        points=gs[name]._getGlyphAndOffset()[0].coordinates
        for j in curves.get(gid,[]) + straight.get(gid,[]):
            start,tip,end_tip,end=[complex(x-it*tan(radians(11))*y,y)
                                   for x,y in (points[k%len(points)] for k in (j,j+3,j+4,j+7))]
            assert tip==end_tip,(name,j,loc)
            if j in curves.get(gid,[]):
                assert abs(tip-((start+end)/2-0.5j*(start-end)))<1.5,(name,j,loc)
# The two arcs must enter and leave the remaining diagonal face smoothly
# as the cut closes. Check intermediate values away from master locations.
for width in (80,114,125):
    for r in (58,85):
        loc=dict(wght=900,wdth=width,GRAD=15,ital=0,opsz=144,ROND=r)
        gs=ttf.getGlyphSet(location=loc)
        for gid in (37,38,40,41,44):
            name=ttf.getGlyphName(gid)
            points=gs[name]._getGlyphAndOffset()[0].coordinates
            for j in curves[gid]:
                a,b,c,d=[complex(*points[k]) for k in range(j+2,j+6)]
                for tangent in (b-a,d-c):
                    assert abs(phase(tangent/(c-b))) < radians(4), (name,j,loc)
# The joins on K and k stay inside the other strokes. Each pair of
# quadratics around a visible terminal must meet at the same point.
def coords(gs, gid):
    return gs[ttf.getGlyphName(gid)]._getGlyphAndOffset()[0].coordinates

caps = {151:(4,16,24,40), 177:(4,24,32,40), 13:(0,8), 130:(4,14), 131:(6,22), 132:(5,22,54), 133:(28,45,62),
        193:(8,20,28,32,64), 206:(43,62), 207:(36,83)}
for w,d,g,it,op in product(axes['wght'],axes['wdth'],axes['GRAD'],(0,1),axes['opsz']):
    loc = dict(wght=w, wdth=d, GRAD=g, ital=it, opsz=op)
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
    font.set_variations(dict(wght=400,wdth=100,GRAD=0,ital=0,ROND=0,opsz=18))
    plain = shape(font, marks)
    raised = shape(font, marks, case=True)
    assert [p[:2] for p in plain] == [p[:2] for p in raised]
    assert all(y == 0 for _,_,y in plain)
    for gid,_,y in raised:
        gl = ttf['glyf'][ttf.getGlyphName(gid)]
        assert y > 0 and abs(gl.yMin+gl.yMax+2*y-711) <= 1
    for it in (0, .5, 1):
        font.set_variations(dict(ital=it))
        for pair, expected in [('fî',16), ('fï',16), ('fì',16), ('fí',7), ("'î",12),
                               ('f"',10), ('f]',10), ('f)',10), ('VA',6), ('AV',-2)]:
            def kern():
                return shape(font,pair)[0][1]-shape(font,pair,kern=False)[0][1]
            actual = kern()
            font.set_variations(dict(ital=0))
            upright = kern()
            font.set_variations(dict(ital=it))
            assert abs(actual-upright-it*expected) <= .5, (it,pair,actual,upright)
    for grade in (-75,0,75):
        font.set_variations(dict(wght=900,wdth=80,GRAD=grade,ital=1,ROND=100,opsz=8))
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
    desktop.set_variations(dict(zip(axes, values)))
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


html=(root/'One UI Sans Flex.html').read_text()
embedded=re.findall(r'data:font/woff2;base64,([A-Za-z0-9+/=]+)',html)
assert len(embedded)==4
current=stem.with_suffix('.woff2').read_bytes()
proof=(root/'Private specimen.html').read_text()
reviewed=re.findall(r'data:font/woff2;base64,([A-Za-z0-9+/=]+)',proof)
assert len(reviewed)==1 and base64.b64decode(reviewed[0])==current
previous = TTFont(BytesIO(base64.b64decode(embedded[1])))
assert previous['name'].getDebugName(5).startswith('Version 1.111')
# Keep the condensed relief local to the intended corner. Check each
# counter independently, including the shared percent ring.
for wdth in (80,100,125):
    loc = dict(wght=900,wdth=wdth,GRAD=75,ROND=100)
    old,new = [font.getGlyphSet(location=loc) for font in (previous,ttf)]
    for gid,start,stop in [(108,79,93),(221,85,101)]:
        def span(gs):
            x,y = zip(*coords(gs,gid)[start:stop])
            return max(x)-min(x),max(y)-min(y)
        for before,after in zip(span(old),span(new)):
            assert after == before, (gid,loc)
assert len(previous.getGlyphOrder()) == 3442
for name in previous.getGlyphOrder():
    assert previous['hmtx'][name] == ttf['hmtx'][name]
    if name in ('glyph00048','glyph00049','glyph03287','glyph03288'):
        continue
    assert previous['HVAR'].table.AdvWidthMap.mapping[name] == ttf['HVAR'].table.AdvWidthMap.mapping[name]
def expanded(font, name):
    points, controls = font['glyf']._getCoordinatesAndControls(name, font['hmtx'].metrics)
    return [(v.axes, iup_delta(v.coordinates,points,controls.endPts))
            for v in font['gvar'].variations[name]]


for gid in (139,81,142,153,167):
    name = ttf.getGlyphName(gid)
    assert expanded(previous,name) == expanded(ttf,name)
for name in ('f','i','l','O','U','n','uniAB44'):
    assert expanded(previous,name) == expanded(ttf,name)

# The 1.112 spacing pass changes GPOS, never the glyph advances.
# Test intermediate light weights where endpoint-only proofs miss contact.
for values in [(400,100,0,0,0,18),(200,100,75,0,0,60),(200,125,75,1,0,144),
               (700,90,30,.5,60,14),(900,80,75,1,0,144),(900,125,75,1,100,144),
               (900,80,75,1,100,8),(400,80,-75,.25,50,12)]:
    desktop.set_variations(dict(zip(axes, values)))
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
        desktop.set_variations(dict(zip(axes, values)) | {'GRAD':grade})
        grade_proof = [shape(desktop, 'ffȉ ffḯ QX QA f» ЕЛ ДЛ ΐϋ'),
                 shape(desktop, 'xx kx ax xa її ел', smcp=True)]
        if grade == -75:
            ref = grade_proof
        assert grade_proof == ref

# No design changes to the original default outlines. At caption sizes
# compare with the 1.111 reference and check the terminal and counters.
old = hbfont(previous)
desktop.set_variations(dict(zip(axes, (400,100,0,0,0,18))))
for gid in range(len(previous.getGlyphOrder())):
    assert outline(old, gid) == outline(desktop, gid), gid
for size in (8, 12, 16, 18, 144):
    loc = dict(wght=900,wdth=80,GRAD=75,opsz=size)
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
    loc = dict(wght=900,wdth=wdth,GRAD=75,ital=1,opsz=18,ROND=100)
    gs = ttf.getGlyphSet(location=loc)
    for gid, j in [(2848,51),(1041,20),(3019,41),(1848,27)]:
        p = coords(gs,gid)
        a,b,c = [complex(x-y*tan(radians(11)),y) for x,y in p[j-1:j+2]]
        assert abs(phase((c-b)/(b-a))) < radians(22), (gid,wdth)

# Revisit the four most acute italic turns found in the 1.113 sweep.
for gid, knot, grade, size in [(2045,20,-75,18), (994,14,75,18),
                               (2804,12,0,18), (1277,27,0,144)]:
    loc = dict(wght=900,GRAD=grade,ital=1,ROND=100,opsz=size)
    pts = coords(ttf.getGlyphSet(location=loc),gid)
    a,b,c = [complex(x-y*tan(radians(11)),y) for x,y in pts[knot-1:knot+2]]
    assert abs(phase((c-b)/(b-a))) < radians(8), gid

# 1.114, including the optional Latin export. Subsetting renumbers glyphs,
# so compare positioned outlines, not glyph IDs, between builds.
latin_path = root/'fonts/OneUISansFlex-Latin.woff2'
latin = TTFont(latin_path)
assert latin_path.stat().st_size < stem.with_suffix('.woff2').stat().st_size / 2
assert latin['name'].getDebugName(9) == 'Josh Skinner'
assert latin['name'].getDebugName(5) == 'Version 1.114'
assert latin.getBestCmap().keys() < ttf.getBestCmap().keys()
assert latin.getTableData('fvar') == ttf.getTableData('fvar')
small = hbfont(latin)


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

locations = [(400,100,0,0,0,18), (700,100,0,0,0,18), (900,80,75,1,0,144),
             (675,96.5,28,.6,37,11.3), (900,80,75,1,100,8), (100,125,-75,1,100,144),
             (900,125,75,1,0,144), (900,100,75,0,0,18)]
for values in locations:
    loc = dict(zip(axes, values))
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
                           ('Office oﬃce 3/16',dict(smcp=True,frac=True))]:
        assert positioned(small,text,**features) == positioned(desktop,text,**features), (text,values)
    for text in ('Ελληνικά ΐϋ ΰλ', 'Перевірка системи', 'Съешь ещё этих мягких булок'):
        assert positioned(browser,text) == positioned(desktop,text)
    for grade in (-75,0,75):
        desktop.set_variations(dict(loc,GRAD=grade))
        widths = [adv for _,adv,_ in shape(desktop,'Il1 0 «loď» “idő” puffy [Î]',ss01=True,zero=True)]
        if grade == -75:
            baseline = widths
        assert widths == baseline

for size in (10,12,14,16,18):
    loc = dict(opsz=size,wght=550)
    glyphsets = [font.getGlyphSet(location=loc) for font in (previous,ttf)]
    for name,start,end in [('o',18,36),('g',58,74),('six',0,13),('nine',0,13),
                           *((n,45,61) for n in 'bdpq')]:
        spans = []
        for gs in glyphsets:
            points = gs[name]._getGlyphAndOffset()[0].coordinates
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
print('Verified desktop and full web fonts, Latin subset, mark stacks, alternates, all 3,454 glyphs at five settings, six axes, K joins, rounded tips, counters, overlap flags, ligature parity, grade, kerning, case, embedded WOFF2 and review records.')
