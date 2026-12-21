"""Package the corrected 1.121 outlines under their final family name."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.iup import iup_delta
from pack121 import repack
import sys


def compact_variations(font):
    # Only omit points if TrueType interpolation reconstructs every delta
    # exactly. This also checks the phantom points used for advances.
    glyf = font['glyf']
    for name in font.getGlyphOrder():
        if glyf[name].numberOfContours < 1:
            continue
        points, controls = glyf._getCoordinatesAndControls(name, font['hmtx'].metrics)
        for variation in font['gvar'].variations[name]:
            original = variation.coordinates
            variation.optimize(points, controls.endPts, tolerance=0)
            if variation.coordinates is not original:
                if iup_delta(variation.coordinates, points, controls.endPts) != original:
                    variation.coordinates = original


def expose_slant(font):
    """Keep master design coordinates internal. Rightward slant is negative."""
    axes = font['fvar'].axes
    index = next(i for i, a in enumerate(axes) if a.axisTag == 'ital')
    axis = axes[index]
    axis.axisNameID = font['name'].addName('Slant')
    axis.minValue, axis.maxValue = -11, 0
    for instance in font['fvar'].instances:
        coords = instance.coordinates
        coords['slnt'] = -11 * coords.pop('ital')

    stat = font['STAT'].table
    record = stat.DesignAxisRecord.Axis[index]
    assert record.AxisTag == 'ital'
    record.AxisTag, record.AxisNameID = 'slnt', axis.axisNameID
    for value in stat.AxisValueArray.AxisValue:
        if value.AxisIndex == index:
            value.Value *= -11
            if value.Format == 3:
                value.LinkedValue *= -11

    # Reflect normalized supports, including kerning and advance regions.
    segments = font['avar'].segments
    segments['slnt'] = {-x: -y for x, y in segments.pop('ital').items()}
    for variations in font['gvar'].variations.values():
        for variation in variations:
            if 'ital' in variation.axes:
                variation.axes['slnt'] = tuple(-x for x in reversed(variation.axes.pop('ital')))
    for tag in ('GDEF', 'HVAR'):
        for region in font[tag].table.VarStore.VarRegionList.Region:
            a = region.VarRegionAxis[index]
            a.StartCoord, a.PeakCoord, a.EndCoord = -a.EndCoord, -a.PeakCoord, -a.StartCoord
    # Decode all tag-dependent tables before changing fvar.
    axis.axisTag = 'slnt'


def export(source):
    root=Path(__file__).resolve().parents[1]
    stem=root/'fonts'/'OneUISansFlex-VF'
    font=TTFont(source,recalcTimestamp=False,recalcBBoxes=False)
    assert font['name'].getDebugName(5).startswith('Version 1.121')
    values={1:'One UI Sans Flex',3:'1.122;FLEX;OneUISansFlex-Regular',
            4:'One UI Sans Flex',5:'Version 1.122',
            6:'OneUISansFlex-Regular',9:'Josh Skinner',
            10:'One UI Sans Flex by Josh Skinner. Based on One UI Sans APP VF by Dalton Maag for Samsung.',
            16:'One UI Sans Flex',25:'OneUISansFlex'}
    # The source designer URL does not belong to the Flex author.
    font['name'].removeNames(nameID=12)
    for record in font['name'].names:
        if record.nameID in values:
            record.string=values[record.nameID].encode(record.getEncoding())
    compact_variations(font)
    expose_slant(font)
    font["head"].fontRevision = 1.122
    font.save(stem.with_suffix('.ttf'))
    print('Wrote TTF',flush=True)
    font.flavor='woff2'
    font.save(stem.with_suffix('.woff2'))
    repack(stem.with_suffix('.woff2'))
    print('Wrote WOFF2',flush=True)

if __name__=='__main__':
    export(Path(sys.argv[1]) if len(sys.argv)>1 else Path('fixes/OneUISansFlex-VF.ttf'))
