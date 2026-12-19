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


def export(source):
    root=Path(__file__).resolve().parents[1]
    stem=root/'fonts'/'OneUISansFlex-VF'
    font=TTFont(source,recalcTimestamp=False,recalcBBoxes=False)
    assert font['name'].getDebugName(5).startswith('Version 1.121')
    values={1:'One UI Sans Flex',3:'1.121;FLEX;OneUISansFlex-Regular',
            4:'One UI Sans Flex',5:'Version 1.121',
            6:'OneUISansFlex-Regular',9:'Josh Skinner',
            10:'One UI Sans Flex by Josh Skinner. Based on One UI Sans APP VF by Dalton Maag for Samsung.',
            16:'One UI Sans Flex',25:'OneUISansFlex'}
    # The source designer URL does not belong to the Flex author.
    font['name'].removeNames(nameID=12)
    for record in font['name'].names:
        if record.nameID in values:
            record.string=values[record.nameID].encode(record.getEncoding())
    compact_variations(font)
    font.save(stem.with_suffix('.ttf'))
    print('Wrote TTF',flush=True)
    font.flavor='woff2'
    font.save(stem.with_suffix('.woff2'))
    repack(stem.with_suffix('.woff2'))
    print('Wrote WOFF2',flush=True)

if __name__=='__main__':
    export(Path(sys.argv[1]) if len(sys.argv)>1 else Path('fixes/OneUISansFlex-VF.ttf'))
