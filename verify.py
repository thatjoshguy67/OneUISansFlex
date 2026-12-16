"""Check the shipped fonts and the embedded playground without the source."""
import base64
import csv
from io import BytesIO
from itertools import product
from cmath import phase
from math import radians, tan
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
    assert font['name'].getDebugName(5)=='Version 1.110'
    assert font['name'].getDebugName(6)=='OneUISansFlex-Regular'
    assert len(font.getGlyphOrder())==3442
    assert {a.axisTag:(a.minValue,a.defaultValue,a.maxValue) for a in font['fvar'].axes}==axes
assert ttf.getGlyphOrder()==web.getGlyphOrder()
assert ttf.getBestCmap()==web.getBestCmap()
for tag in ('gvar','fvar','avar','hmtx','HVAR','GPOS','GSUB','GDEF','STAT','name'):
    assert ttf.getTableData(tag)==web.getTableData(tag),tag
def hbfont(font):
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
    for gid in range(3442):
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
        line = shape(font, 'Kk fi fl ff ffi ffl @% aegs8BM fì fï l’île VA AV')
        if grade == -75:
            reference = line
        assert line == reference

html=(root/'One UI Sans Flex.html').read_text()
embedded=re.findall(r'data:font/woff2;base64,([A-Za-z0-9+/=]+)',html)
assert len(embedded)==4
current=stem.with_suffix('.woff2').read_bytes()
proof=(root/'Private specimen.html').read_text()
reviewed=re.findall(r'data:font/woff2;base64,([A-Za-z0-9+/=]+)',proof)
assert len(reviewed)==1 and base64.b64decode(reviewed[0])==current
previous = TTFont(BytesIO(base64.b64decode(embedded[1])))
assert previous['name'].getDebugName(5).startswith('Version 1.109')
# Keep the condensed relief local to the intended corner. Check each
# counter independently, including the shared percent ring.
for wdth in (80,100,125):
    loc = dict(wght=900,wdth=wdth,GRAD=75,ROND=100)
    old,new = [font.getGlyphSet(location=loc) for font in (previous,ttf)]
    for gid,start,stop in [(139,100,114),(81,0,12),(173,58,74),(43,44,56),(43,56,70)]:
        def span(gs):
            x,y = zip(*coords(gs,gid)[start:stop])
            return max(x)-min(x),max(y)-min(y)
        for before,after in zip(span(old),span(new)):
            assert (after > before if wdth == 80 else after == before), (gid,loc)
for tag in ('HVAR','hmtx'):
    assert previous.getTableData(tag) == ttf.getTableData(tag)
for name in ('f','i','l','O','o','U','n','nine','uniAB44','glyph02848'):
    assert previous['gvar'].variations[name] == ttf['gvar'].variations[name]

assert 'id="caps"' in html and 'Previous · 1.109' in html
assert base64.b64decode(embedded[0]) == current
assert 'download="OneUISansFlex-VF.woff2"' in html
with (root/'review/review.csv').open() as handle:
    review=list(csv.DictReader(handle))
assert len({row['ID'] for row in review})==len(review)==186
assert sum(row['Action']=='Kept' for row in review)==31
print('Verified both fonts, all 3,442 glyphs at five settings, six axes, K joins, rounded tips, counters, ligatures, grade, kerning, case, embedded WOFF2 and review records.')
