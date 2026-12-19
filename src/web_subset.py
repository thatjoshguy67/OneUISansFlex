"""Build an optional Latin UI web font without pinning any variable axes."""
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

# Latin, Vietnamese, combining marks, punctuation, currency and UI symbols.
RANGES = ((0x20,0x24f), (0x2b0,0x36f), (0x1e00,0x1eff), (0x2000,0x209f),
          (0x20a0,0x20cf), (0x2100,0x215f), (0x2190,0x21ff), (0xfb00,0xfb04))
CHARS = {c for start,end in RANGES for c in range(start,end+1)} | {0x2189,0x2212,0x2215,0x2236,0x22ef,0x2605,0x2606,0x2665,0x2713,0x2717,0x2260,0x2264,0x2265,0xfeff,0xfffd}


def export_latin(source, target):
    font = TTFont(source, recalcTimestamp=False, recalcBBoxes=False)
    options = subset.Options()
    options.layout_features = ['*']
    options.name_IDs = ['*']
    options.name_languages = ['*']
    options.notdef_outline = True
    builder = subset.Subsetter(options=options)
    builder.populate(unicodes=CHARS)
    builder.subset(font)
    font.flavor = 'woff2'
    font.save(target)


if __name__ == '__main__':
    fonts = Path(__file__).resolve().parents[1] / 'fonts'
    from pack121 import repack
    target = fonts/'OneUISansFlex-Latin.woff2'
    export_latin(fonts/'OneUISansFlex-VF.ttf', target)
    repack(target)
