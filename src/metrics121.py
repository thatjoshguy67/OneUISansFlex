"""Spaces, late expansion and condensed pair clearances for 1.121."""
from fontTools.otlLib.builder import buildPairPosGlyphs, buildValue
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.builder import buildVarData, buildVarDevTable

from compact119 import pack_rows
from figures119 import EXTENDED, WEIGHTS, correction
from positioning import lookup


def supports(font, store):
    tags = [axis.axisTag for axis in font['fvar'].axes]
    return [{tag: (a.StartCoord, a.PeakCoord, a.EndCoord)
             for tag, a in zip(tags, region.VarRegionAxis, strict=True) if a.PeakCoord}
            for region in store.VarRegionList.Region]


def advances(font):
    hvar = font['HVAR'].table
    store = hvar.VarStore
    regions = supports(font, store)
    mapping = hvar.AdvWidthMap.mapping
    variations = font['gvar'].variations
    rows = []

    def metrics(name):
        index = mapping[name]
        block = store.VarData[index >> 16]
        return dict(zip(block.VarRegionIndex, block.Item[index & 65535], strict=True))

    def append(name, row):
        mapping[name] = (len(store.VarData) << 16) | len(rows)
        rows.append(row)

    # The original optical spacing pass adjusted HVAR independently of
    # the space's phantom points. Use its published advances in both places.
    # NBSP follows the word space. Narrow NBSP takes two thirds of it.
    space = metrics('space')
    for name in ('space', 'uni00A0', 'uni202F'):
        assert font['glyf'][name].numberOfContours == 0
        if name == 'uni202F':
            font['hmtx'][name] = (round(font['hmtx']['space'][0] * 2/3), 0)
            row = {k: round(v * 2/3) for k, v in space.items()}
            append(name, row)
        else:
            font['hmtx'][name] = font['hmtx']['space']
            mapping[name] = mapping['space']
            row = space
        variations[name] = [TupleVariation(regions[k], [(0, 0), (v, 0), (0, 0), (0, 0)])
                            for k, v in row.items() if v]

    # Follow the existing 100–125 movement of each control, with the
    # same 12% extra advance as Æ and œ. Translate complete round caps
    # and internal corners so neighbouring tangent points stay together.
    for name, tips in [('OE', (0, 21, 33, 41, 49, 57, 73)),
                       ('section', (10, 26, 49, 66))]:
        row = metrics(name)
        # The original narrow section sign rounded a weight delta
        # independently in gvar. Match its published HVAR advance.
        for v in variations[name]:
            if v.axes.keys() == {'wght', 'wdth'} and v.axes['wdth'][1] == -1:
                delta = row.get(regions.index(v.axes), 0)
                v.coordinates[-3] = (v.coordinates[-4][0] + delta, 0)
        shifts = {}
        for weight in WEIGHTS:
            dx = correction(font, name, font.getGlyphID(name), weight)
            for start in tips:
                dx[start:start+8] = [round(sum(dx[start:start+8])/8)] * 8
            shifts[weight] = dx
        for weight, dx in shifts.items():
            axes = {'wdth': EXTENDED}
            if weight:
                axes['wght'] = (min(weight, 0), weight, max(weight, 0))
                dx = [x-u for x, u in zip(dx, shifts[0], strict=True)]
            col = regions.index(axes)
            row[col] = row.get(col, 0) + dx[-3]
            variations[name].append(TupleVariation(axes, [(x, 0) for x in dx]))
        variations[name] = pack_rows(variations[name])
        append(name, row)

    columns = sorted({k for row in rows for k, v in row.items() if v})
    store.VarData.append(buildVarData(columns, [[row.get(k, 0) for k in columns] for row in rows]))
    store.VarDataCount = len(store.VarData)


def clearances(font):
    # Grade-independent additions for marks that came within 13 units
    # at light weights below width 90. Taper to zero at normal width.
    cmap = font.getBestCmap()
    store = font['GDEF'].table.VarStore
    regions = supports(font, store)
    narrow = {'wdth': (-1, -1, 0)}
    columns = [regions.index(narrow), regions.index(dict(narrow, wght=(0, 1, 1)))]
    rows, pairs = [], {}
    for samples, light, black in [
        ('Ѓё Гё Тё Ґё', 10, 5),
        ('íĭ ïï ïĩ ĩř ĩȉ īř īǐ ĭì ĭř ĳï řī řĭ Ťĩ ǐī ǐĭ ȉî', 5, 0),
    ]:
        index = (len(store.VarData) << 16) | len(rows)
        rows.append([light, black - light])
        value = buildValue(dict(XAdvance=0, XAdvDevice=buildVarDevTable(index)))
        for sample in samples.split():
            pairs[tuple(cmap[ord(c)] for c in sample)] = value, None
    store.VarData.append(buildVarData(columns, rows))
    store.VarDataCount = len(store.VarData)
    index = lookup(font, buildPairPosGlyphs(pairs, font.getReverseGlyphMap()), flags=8)
    for record in font['GPOS'].table.FeatureList.FeatureRecord:
        if record.FeatureTag == 'kern':
            record.Feature.LookupListIndex.append(index)
            record.Feature.LookupCount += 1


def apply(font):
    advances(font)
    clearances(font)
