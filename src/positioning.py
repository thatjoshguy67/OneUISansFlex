"""Opt-in cap-height punctuation and additive italic kerning."""
from functools import lru_cache
from unicodedata import normalize

from fontTools.otlLib.builder import (buildLookup, buildPairPosGlyphs,
                                     buildSinglePosSubtable, buildValue)
from fontTools.ttLib.tables import otTables as ot
from fontTools.varLib.builder import buildVarData, buildVarDevTable, buildVarRegion


def lookup(font, subtables, flags=0):
    table = font['GPOS'].table.LookupList
    index = len(table.Lookup)
    table.Lookup.append(buildLookup(subtables, flags=flags, table='GPOS', extension=True))
    table.LookupCount = len(table.Lookup)
    return index


def pair_spacing(font):
    cmap = font.getBestCmap()
    store = font['GDEF'].table.VarStore
    regions = store.VarRegionList
    tags = [a.axisTag for a in font['fvar'].axes]
    indices = []
    for axis, peak in [('ital', 1), ('opsz', -1), ('opsz', 1), (None, 0)]:
        for weight in (0, -1, 1):
            if not (peak or weight):
                continue
            support = {}
            if peak:
                support[axis] = (min(peak, 0), peak, max(peak, 0))
            if weight:
                support['wght'] = (min(weight, 0), weight, max(weight, 0))
            indices.append(len(regions.Region))
            regions.Region.append(buildVarRegion(support, tags))
    regions.RegionCount = len(regions.Region)
    items = []
    pairs = {}

    @lru_cache(None)
    def value(regular, black, text, display):
        idx = len(store.VarData) << 16 | len(items)
        def weights(row):
            light, base, heavy = row
            return [base, light-base, heavy-base]
        # Caption sizes already have sufficient clearance. Taper toward
        # display spacing independently of grade so lines never reflow.
        base = weights(text)
        delta = [d-b for d,b in zip(weights(display), base)]
        items.append([regular, round(-.55*regular), black-regular,
                      *[-v for v in base], *delta, *base[1:]])
        return buildValue(dict(XAdvance=base[0], XAdvDevice=buildVarDevTable(idx)))

    @lru_cache(None)
    def forms(c):
        base = cmap[ord(c)]
        group = {base}
        if c.isupper():
            for cp, name in cmap.items():
                if normalize('NFD', chr(cp))[0] != c:
                    continue
                gl = font['glyf'][name]
                if gl.isComposite() and any(x.glyphName == base for x in gl.components):
                    group.add(name)
        return sorted(group)

    # These pairs can overlap even upright, particularly at display
    # sizes. Extra clearance at 18 and 144 pt for Light, Regular, Black.
    clearance = {
        "'î": ((0, 34, 0), (0, 54, 0)),
        "’î": ((0, 21, 0), (0, 31, 0)),
        "'ï": ((0, 24, 0), (0, 43, 0)),
        "’ï": ((0, 32, 0), (0, 42, 0)),
        "'ì": ((0,  3, 0), (0, 36, 0)),
        "’ì": ((0, 18, 0), (0, 47, 0)),
        "fï": ((0,  8, 13), (8, 19, 16)),
        "fì": ((0,  0, 0), (15, 18, 6)),
    }

    def pair(left, right, regular, black):
        extra = clearance.get(left+right, ((0, 0, 0),)*2)
        for a in forms(left):
            for b in forms(right):
                pairs[a, b] = value(regular, black, *extra), None

    for c in 'îïìí':
        pair('f', c, 7 if c == 'í' else 16, 13 if c == 'í' else 26)
        for quote in "'’":
            pair(quote, c, 6 if c == 'í' else 12, 10 if c == 'í' else 21)
    for c in "'\"’”)]}":
        pair('f', c, 10, 18)
    for a, b in ('VA', 'WA', 'YA', 'TA', 'FA', 'LT'):
        pair(a, b, 6, 11)
        pair(b, a, -2, -3)
    store.VarData.append(buildVarData(indices, items))
    store.VarDataCount = len(store.VarData)
    index = lookup(font, buildPairPosGlyphs(pairs, font.getReverseGlyphMap()), flags=8)
    for record in font['GPOS'].table.FeatureList.FeatureRecord:
        if record.FeatureTag == 'kern':
            record.Feature.LookupListIndex.append(index)
            record.Feature.LookupCount += 1


def case_feature(font):
    table = font['GPOS'].table
    cmap = font.getBestCmap()
    placements = {}
    # The hyphen already sits higher than the dashes. Align each mark
    # to the centre of a flat capital without changing the advance.
    height = font['glyf'][cmap[ord('H')]].yMax
    for c in '()[]{}-‐‑–—«»‹›':
        if ord(c) in cmap:
            name = cmap[ord(c)]
            g = font['glyf'][name]
            dy = round((height-g.yMax-g.yMin)/2)
            placements[name] = buildValue(dict(YPlacement=dy))
    sub = buildSinglePosSubtable(placements, font.getReverseGlyphMap())
    record = ot.FeatureRecord()
    record.FeatureTag = 'case'
    record.Feature = ot.Feature()
    record.Feature.FeatureParams = None
    record.Feature.LookupListIndex = [lookup(font, [sub])]
    record.Feature.LookupCount = 1
    # Keep features sorted, preserving each language's previous references.
    records = table.FeatureList.FeatureRecord
    assert table.Version == 0x10000 and all(r.FeatureTag != 'case' for r in records)
    slot = sum(r.FeatureTag < 'case' for r in records)
    records.insert(slot, record)
    table.FeatureList.FeatureCount = len(records)
    for script in table.ScriptList.ScriptRecord:
        s = script.Script
        for lang in [s.DefaultLangSys, *(rec.LangSys for rec in s.LangSysRecord)]:
            if lang is None:
                continue
            lang.FeatureIndex = sorted([i+(i >= slot) for i in lang.FeatureIndex]+[slot])
            lang.FeatureCount = len(lang.FeatureIndex)
            if slot <= lang.ReqFeatureIndex < 0xffff:
                lang.ReqFeatureIndex += 1
