"""Verify reduced figures in the full One UI Sans Flex TTF or WOFF2."""
from collections import defaultdict
from pathlib import Path
import sys

from fontTools.ttLib import TTFont
from fontTools.varLib.iup import iup_delta


def check_metrics(font, name):
    """Compare all advance deltas, including the sparse gvar phantom points."""
    hvar = font['HVAR'].table
    idx = hvar.AdvWidthMap.mapping[name]
    block = hvar.VarStore.VarData[idx >> 16]
    support = hvar.VarStore.VarRegionList.Region
    differences = defaultdict(int)
    for col, value in zip(block.VarRegionIndex, block.Item[idx & 65535]):
        axes = {a.axisTag: (r.StartCoord, r.PeakCoord, r.EndCoord)
                for a,r in zip(font['fvar'].axes, support[col].VarRegionAxis) if r.PeakCoord}
        assert not value or 'GRAD' not in axes, name
        differences[frozenset(axes.items())] += value
    xy, controls = font['glyf']._getCoordinatesAndControls(name, font['hmtx'].metrics)
    for v in font['gvar'].variations[name]:
        row = v.coordinates
        if None in row[-4:]:
            row = iup_delta(row, xy, controls.endPts)
        delta = row[-3][0] - row[-4][0]
        differences[frozenset(v.axes.items())] -= delta
    assert not any(differences.values()), name


def check(font):
    names = font.getGlyphOrder()
    reduced = set(names[55:85])
    for name in names:
        gl = font['glyf'][name]
        if gl.isComposite() and any(c.glyphName in reduced for c in gl.components):
            reduced.add(name)
    reduced.update(('uni2007', 'uni2008'))
    for name in reduced:
        check_metrics(font, name)

    # Normalized 0.5 is Classic wide, 1 is Expanded. Both full forms
    # and components should grow through the interval at all three weights.
    for weight in (-1, 0, 1):
        previous = {}
        for width in (.5, .625, .75, .875, 1):
            gs = font.getGlyphSet(location=dict(wdth=width, wght=weight), normalized=True)
            for name in reduced:
                glyph = gs[name]
                if name in previous:
                    assert glyph.width > previous[name], (name, weight, width)
                previous[name] = glyph.width
            assert gs['uni2007'].width == gs[names[45]].width
            assert gs['uni2008'].width == gs['period'].width
            for gid in range(55,65):
                gl = gs[names[gid]]._getGlyphAndOffset()[0]
                span = max(x for x,_ in gl.coordinates) - min(x for x,_ in gl.coordinates)
                if gid in previous:
                    assert span > previous[gid], (gid, weight, width)
                previous[gid] = span
            if weight == 0:
                assert gs['onehalf'].width == gs['onethird'].width
                assert gs['uni00B2'].width == gs['uni207A'].width


if __name__ == '__main__':
    default = Path(__file__).resolve().parents[1] / 'fonts' / 'OneUISansFlex-VF.ttf'
    check(TTFont(sys.argv[1] if len(sys.argv) > 1 else default))
    print('Verified reduced figure growth and HVAR/gvar advance agreement.')
