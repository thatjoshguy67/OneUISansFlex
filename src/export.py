"""Package the corrected 1.110 outlines under their final family name."""
from pathlib import Path
from fontTools.ttLib import TTFont
import sys

def export(source):
    root=Path(__file__).resolve().parents[1]
    stem=root/'fonts'/'OneUISansFlex-VF'
    font=TTFont(source,recalcTimestamp=False,recalcBBoxes=False)
    assert font['name'].getDebugName(5).startswith('Version 1.110')
    values={1:'One UI Sans Flex',3:'1.110;FLEX;OneUISansFlex-Regular',
            4:'One UI Sans Flex Regular',5:'Version 1.110',
            6:'OneUISansFlex-Regular',16:'One UI Sans Flex',25:'OneUISansFlex'}
    for record in font['name'].names:
        if record.nameID in values:
            record.string=values[record.nameID].encode(record.getEncoding())
    font.save(stem.with_suffix('.ttf'))
    print('Wrote TTF',flush=True)
    font.flavor='woff2'
    font.save(stem.with_suffix('.woff2'))
    print('Wrote WOFF2',flush=True)

if __name__=='__main__':
    export(Path(sys.argv[1]) if len(sys.argv)>1 else Path('fixes/OneUISansFlex-VF.ttf'))
