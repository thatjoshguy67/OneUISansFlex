"""Regression checks for the variable UI symbols in either web or desktop fonts."""

from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen

from .figures119 import check_metrics


def check(font):
    cmap = font.getBestCmap()
    symbols = '←→↔✓✗★☆♥⋯'
    names = [cmap[ord(c)] for c in symbols]
    assert len(set(names)) == len(symbols)
    assert {37,38,46,47} <= font['OS/2'].getUnicodeRanges()
    for table in font['cmap'].tables:
        if table.isUnicode():
            assert [table.cmap[ord(c)] for c in symbols] == names
    for name in names:
        check_metrics(font,name)

    for weight,grade,roundness,italic,size in [
        (400,0,0,0,18), (100,-75,0,1,144), (900,75,100,1,8),
        (900,-75,0,0,144), (650,35,50,.5,12)]:
        last = {}
        for width in (60,80,100,125,138,151):
            gs = font.getGlyphSet(location=dict(wdth=width,wght=weight,GRAD=grade,
                                                 ROND=roundness,slnt=-11*italic,opsz=size))
            areas = {}
            for c,n,ref in zip(symbols,names,'MMMHHOOO…',strict=True):
                glyph = gs[n]
                assert glyph.width == gs[cmap[ord(ref)]].width
                assert glyph.width > last.get(c,0)
                last[c] = glyph.width
                area = AreaPen(gs)
                glyph.draw(area)
                areas[c] = -area.value
                assert areas[c] > 0, (c,width)
                pen = BoundsPen(gs)
                glyph.draw(pen)
                left,bottom,right,top = pen.bounds
                assert -60 < bottom < top < 750, (c,width,pen.bounds)
                assert -80 < left < right < glyph.width+80, (c,width,pen.bounds)
            # Both stars share the same silhouette. The central opening
            # must retain visible area even at the heaviest dark grade.
            assert .08 < areas['☆']/areas['★'] < .98
            assert abs(areas['←']-areas['→']) < .025*areas['→']

    # Grade should affect the ink even in the filled silhouettes. The
    # phantom-point check above separately protects grade-neutral advances.
    for width in (60,100,151):
        previous = {}
        for grade in (-75,0,75):
            gs = font.getGlyphSet(location=dict(wdth=width,GRAD=grade))
            for name in names:
                pen = AreaPen(gs)
                gs[name].draw(pen)
                area = -pen.value
                assert area > previous.get(name,0), (name,grade,width)
                previous[name] = area
