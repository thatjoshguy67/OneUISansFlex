"""Build 1.121 from the approved, unpacked 1.120 width drawings."""
from copy import deepcopy
from pathlib import Path

from fontTools.otlLib.builder import buildCoverage, buildLookup
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot


def fractions(font):
    # The existing frac feature first changes eligible slashes, then makes
    # precomposed fractions, then raises and lowers any remaining digits.
    # Guard the second step so 1/32 and 21/3 cannot contain a stray ⅓.
    table = font['GSUB'].table
    feature, = [r.Feature for r in table.FeatureList.FeatureRecord if r.FeatureTag == 'frac']
    lookups = table.LookupList.Lookup
    index, = [i for i in feature.LookupListIndex if lookups[i].LookupType == 4]
    ligatures = lookups[index]
    nested = len(lookups)
    cmap = font.getBestCmap()
    digits = [cmap[ord(ch)] for ch in '0123456789']
    slash = [cmap[0x2044]]
    one, zero = [digits[1]], [digits[0]]
    glyphs = font.getReverseGlyphMap()

    def rule(before, inputs, after, substitute=False):
        sub = ot.ChainContextSubst()
        sub.Format = 3
        for attr, groups in [('Backtrack', before), ('Input', inputs), ('LookAhead', after)]:
            setattr(sub, attr+'GlyphCount', len(groups))
            setattr(sub, attr+'Coverage', [buildCoverage(group, glyphs) for group in groups])
        sub.SubstLookupRecord = []
        if substitute:
            action = ot.SubstLookupRecord()
            action.SequenceIndex = 0
            action.LookupListIndex = nested
            sub.SubstLookupRecord.append(action)
        sub.SubstCount = len(sub.SubstLookupRecord)
        return sub

    # Only ⅒ has two digits in the denominator. Check for a third first.
    lookups[index] = buildLookup([
        rule([digits], [digits], [slash]),
        rule([], [digits], [slash, digits, digits, digits]),
        rule([], [one, slash, one, zero], [], True),
        rule([], [digits], [slash, digits, digits]),
        rule([], [digits, slash, digits], [], True),
    ], table='GSUB')
    lookups.append(ligatures)
    table.LookupList.LookupCount = len(lookups)


def instances(font):
    # Preserve existing instance indices and coordinates for saved styles.
    names = font['name']
    styles = font['fvar'].instances
    wide = [i for i in styles if i.coordinates['wdth'] == 125]
    assert len(wide) == 4
    stat = font['STAT'].table
    axis = next(i for i,a in enumerate(stat.DesignAxisRecord.Axis) if a.AxisTag == 'wdth')
    values = stat.AxisValueArray.AxisValue
    classic, = [v for v in values if v.AxisIndex == axis and v.Value == 125]
    assert classic.ValueNameID == wide[0].subfamilyNameID
    for width, label in [(60, 'Narrow Text'), (151, 'Expanded')]:
        for style in wide:
            clone = deepcopy(style)
            clone.coordinates['wdth'] = width
            suffix = names.getDebugName(style.subfamilyNameID).removeprefix('Expanded')
            clone.subfamilyNameID = names.addName(label + suffix, platforms=((3,1,0x409),))
            styles.append(clone)
            if not suffix:
                entry = deepcopy(classic)
                entry.Value = width
                entry.ValueNameID = clone.subfamilyNameID
                pos = next(i for i,v in enumerate(values) if v.AxisIndex == axis) if width == 60 else values.index(classic)+1
                values.insert(pos, entry)
    stat.AxisValueCount = len(values)
    for style in wide:
        key = style.subfamilyNameID
        names.setName(names.getDebugName(key).replace('Expanded', 'Classic Wide'), key, 3, 1, 0x409)


def build():
    import bowls121, caption121, metrics121, symbols121, pack121
    root = Path(__file__).parent/'fixes'
    font = TTFont(root/'base120.ttf', recalcBBoxes=False, recalcTimestamp=False)
    assert font['name'].getDebugName(5) == 'Version 1.120'
    fractions(font)
    instances(font)
    caption121.apply(font)
    bowls121.apply(font)
    metrics121.apply(font)
    symbols121.apply(font)
    pack121.kerning(font)
    font['head'].fontRevision = 1.121
    font['name'].setName('Version 1.121', 5, 3, 1, 0x409)
    font.save(root/'OneUISansFlex-VF.ttf')


if __name__ == '__main__':
    build()
