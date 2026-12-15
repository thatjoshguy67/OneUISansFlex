"""Check the shipped fonts and the embedded playground without the source."""
import base64
import csv
from io import BytesIO
from itertools import product
from math import radians, tan
from pathlib import Path
import re

from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
import uharfbuzz as hb

root=Path(__file__).resolve().parent
stem=root/'fonts/OneUISansFlex-VF'
ttf=TTFont(stem.with_suffix('.ttf'))
web=TTFont(stem.with_suffix('.woff2'))
axes={'wght':(100,400,900),'wdth':(80,100,125),'GRAD':(-75,0,75),
      'ital':(0,0,1),'ROND':(0,0,100),'opsz':(8,18,144)}
for font in (ttf,web):
    assert font['name'].getDebugName(1)=='One UI Sans Flex'
    assert font['name'].getDebugName(5)=='Version 1.108'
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
for values in [(400,100,0,0,0,18),(900,80,75,1,100,8),(100,125,-75,1,100,144),(700,125,37.5,1,75,32)]:
    for font in (a,b):font.set_variations(dict(zip(axes,values)))
    for gid in range(3442):
        assert outline(a,gid)==outline(b,gid),(gid,values)
# At full roundness the tip should lie one radius from the midpoint
# of the shoulders. Measure in upright coordinates, before slanting.
for w,d,g,it,op in product(axes['wght'],axes['wdth'],axes['GRAD'],(0,1),axes['opsz']):
    loc=dict(wght=w,wdth=d,GRAD=g,ital=it,opsz=op,ROND=100)
    gs=ttf.getGlyphSet(location=loc)
    for name,j in [('six',49),('nine',18)]:
        points=gs[name]._getGlyphAndOffset()[0].coordinates
        start,tip,end_tip,end=[complex(x-it*tan(radians(11))*y,y)
                               for x,y in (points[k] for k in (j,j+3,j+4,j+7))]
        assert tip==end_tip,(name,loc)
        assert abs(tip-((start+end)/2-0.5j*(start-end)))<1.5,(name,loc)
html=(root/'One UI Sans Flex.html').read_text()
embedded=re.findall(r'data:font/woff2;base64,([A-Za-z0-9+/=]+)',html)
assert len(embedded)==4
assert base64.b64decode(embedded[0])==stem.with_suffix('.woff2').read_bytes()
assert 'download="OneUISansFlex-VF.woff2"' in html
with (root/'review/review.csv').open() as handle:
    review=list(csv.DictReader(handle))
assert len({row['ID'] for row in review})==len(review)==186
print('Verified both fonts, all 3,442 glyphs at four settings, six axes, rounded numerals, embedded WOFF2 and review records.')
