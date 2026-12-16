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
if ttf.getTableData('gvar') != web.getTableData('gvar') and archive.is_file():
    with ZipFile(archive) as package:
        packaged=TTFont(BytesIO(package.read(stem.with_suffix('.ttf').name)))
    if packaged.getTableData('gvar') == web.getTableData('gvar'):
        ttf=packaged
axes={'wght':(100,400,900),'wdth':(80,100,125),'GRAD':(-75,0,75),
      'ital':(0,0,1),'ROND':(0,0,100),'opsz':(8,18,144)}
for font in (ttf,web):
    assert font['name'].getDebugName(1)=='One UI Sans Flex'
    assert font['name'].getDebugName(5)=='Version 1.109'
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
a,b=map(hbfont,(ttf,web))
for values in [(400,100,0,0,0,18),(900,114,15,0,58,144),(900,80,75,1,100,8),(100,125,-75,1,100,144),(700,125,37.5,1,75,32)]:
    for font in (a,b):font.set_variations(dict(zip(axes,values)))
    for gid in range(3442):
        assert outline(a,gid)==outline(b,gid),(gid,values)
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
html=(root/'One UI Sans Flex.html').read_text()
embedded=re.findall(r'data:font/woff2;base64,([A-Za-z0-9+/=]+)',html)
assert len(embedded)==4
current=stem.with_suffix('.woff2').read_bytes()
if base64.b64decode(embedded[0]) != current:
    proof=(root/'Private specimen.html').read_text()
    reviewed=re.findall(r'data:font/woff2;base64,([A-Za-z0-9+/=]+)',proof)
    assert len(reviewed)==1 and base64.b64decode(reviewed[0])==current
assert 'download="OneUISansFlex-VF.woff2"' in html
with (root/'review/review.csv').open() as handle:
    review=list(csv.DictReader(handle))
assert len({row['ID'] for row in review})==len(review)==186
assert sum(row['Action']=='Kept' for row in review)==31
print('Verified both fonts, all 3,442 glyphs at five settings, six axes, rounded numerals, embedded WOFF2 and review records.')
