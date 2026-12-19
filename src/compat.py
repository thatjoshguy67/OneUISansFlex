"""Text shaping and optical refinements added after the 1.113 pass."""
from fontTools.otlLib.builder import buildLookup, buildMultipleSubstSubtable


def append_lookup(table, subtable):
    lookups = table.LookupList
    lookups.Lookup.append(buildLookup([subtable], table='GSUB', extension=True))
    lookups.LookupCount = len(lookups.Lookup)
    return lookups.LookupCount - 1


def small_cap_ligatures(font):
    # The source has separate small-cap lookups for dotted-i languages.
    # Expand both the Unicode characters and the results of the liga lookup.
    table = font['GSUB'].table
    cmap = font.getBestCmap()
    for record in table.FeatureList.FeatureRecord:
        if record.FeatureTag != 'smcp':
            continue
        feature = record.Feature
        letters = {ch: cmap[ord(ch)] for ch in 'fil'}
        for index in feature.LookupListIndex:
            for sub in table.LookupList.Lookup[index].SubTable:
                letters = {ch: sub.mapping.get(g, g) for ch, g in letters.items()}
        mapping = {}
        for gid, char, text in zip(range(199, 204), 'ﬁﬂﬃﬄﬀ', ('fi','fl','ffi','ffl','ff')):
            targets = [letters[ch] for ch in text]
            mapping[cmap[ord(char)]] = mapping[font.getGlyphName(gid)] = targets
        feature.LookupListIndex.append(append_lookup(table, buildMultipleSubstSubtable(mapping)))
        feature.LookupCount = len(feature.LookupListIndex)


def clipping_bounds(font):
    # Windows clipping bounds cover the 1232 / -471 sampled mark stacks plus
    # room for rounding. Use the original typo metrics to keep hhea and line spacing intact.
    # Android Paint derives top/bottom from head, including for variable
    # instances. Use the envelope of all sampled unpositioned glyphs.
    font['head'].yMax, font['head'].yMin = 1101, -333
    os2 = font['OS/2']
    assert os2.version >= 4 and os2.sTypoAscender == font['hhea'].ascent
    os2.usWinAscent, os2.usWinDescent = 1248, 488
    os2.fsSelection |= 1 << 7


def mark_anchors(font):
    from copy import deepcopy

    # H + acute is not Greek Eta + tonos. The latter has a dedicated
    # side anchor, whereas Latin H needs the normal top anchor.
    context = font['GSUB'].table.LookupList.Lookup[14].SubTable[0]
    assert context.InputCoverage[0].glyphs == ['acutecomb']
    context.BacktrackCoverage[0].glyphs.remove('H')
    # MarkBasePos coverage and base records are parallel, in glyph order.
    for lookup in font['GPOS'].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            sub = getattr(sub, 'ExtSubTable', sub)
            if not hasattr(sub, 'BaseCoverage'):
                continue
            records = dict(zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord))
            if 'dotbelowcomb' in sub.MarkCoverage.glyphs:
                cls = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index('dotbelowcomb')].Class
                for name in ('jcircumflex', 'uni0237'):
                    if name not in records:
                        records[name] = deepcopy(records['j'])
                        records[name].BaseAnchor = [None] * sub.ClassCount
                    records[name].BaseAnchor[cls] = deepcopy(records['j'].BaseAnchor[cls])
            for base, target, shift in [('I','glyph03447',67), ('l','glyph03448',0)]:
                if base in records:
                    records[target] = deepcopy(records[base])
                    for anchor in records[target].BaseAnchor:
                        if anchor:
                            anchor.XCoordinate += shift
            sub.BaseCoverage.glyphs = sorted(records, key=font.getGlyphID)
            sub.BaseArray.BaseRecord = [records[n] for n in sub.BaseCoverage.glyphs]
            sub.BaseArray.BaseCount = len(records)
