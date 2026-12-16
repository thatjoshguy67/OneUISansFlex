"""One UI Sans Flex 1.111, built from the reviewed 1.110 intermediate."""
from copy import deepcopy
from functools import lru_cache
from math import radians, tan
from pathlib import Path
import json

from fontTools.otlLib.builder import (buildLookup, buildPairPosGlyphs, buildSinglePosSubtable,
                                      buildSingleSubstSubtable, buildValue)
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.ttLib.tables._g_l_y_f import flagOverlapSimple
from fontTools.varLib.builder import buildVarData, buildVarDevTable, buildVarRegion

from positioning import lookup
from fixes.terminals import apply_terminals
import build_font as build

SLOPE = tan(radians(11))
LIGATURES = {'uniFB01': 'glyph00199', 'uniFB02': 'glyph00200', 'uniFB03': 'glyph00201',
             'uniFB04': 'glyph00202', 'uniFB00': 'glyph00203'}


def sync_ligatures(font):
    # Retain both sets of glyph IDs for cmap, layout and the proof atlas.
    # An explicit ligature must match the corresponding GSUB result,
    # including its phantom points and variation-store advance mapping.
    glyf = font['glyf']
    variations = font['gvar'].variations
    advances = font['HVAR'].table.AdvWidthMap.mapping
    for encoded, shaped in LIGATURES.items():
        glyf[encoded] = deepcopy(glyf[shaped])
        variations[encoded] = deepcopy(variations[shaped])
        font['hmtx'][encoded] = font['hmtx'][shaped]
        advances[encoded] = advances[shaped]

    # With ligatures enabled, route pasted forms through the same glyphs
    # before kerning. Otherwise the older encoded pair classes also apply.
    gsub = font['GSUB'].table
    liga = next(r.Feature for r in gsub.FeatureList.FeatureRecord if r.FeatureTag == 'liga')
    liga.LookupListIndex.append(len(gsub.LookupList.Lookup))
    liga.LookupCount = len(liga.LookupListIndex)
    sub = buildSingleSubstSubtable(LIGATURES)
    gsub.LookupList.Lookup.append(buildLookup([sub], table='GSUB', extension=True))
    gsub.LookupList.LookupCount = len(gsub.LookupList.Lookup)

    # Flattening a second f also copied its first-point overlap flag.
    # Keep the marker only on the first point of the complete outline.
    for name in font.getGlyphOrder():
        gl = glyf[name]
        if gl.numberOfContours > 0 and any(f & flagOverlapSimple for f in gl.flags[1:]):
            gl.flags[0] |= flagOverlapSimple
            for i in range(1, len(gl.flags)):
                gl.flags[i] &= ~flagOverlapSimple


def spacing(font):
    cmap = font.getBestCmap()
    table = font['GPOS'].table
    store = font['GDEF'].table.VarStore
    regions = store.VarRegionList
    tags = [a.axisTag for a in font['fvar'].axes]
    indices = []
    # Each adjustment has three weight masters. Optical size, width and
    # italic add their own weight-dependent differences.
    for axis, peak in [('ital', 1), ('opsz', -1), ('opsz', 1), ('wdth', -1), (None, 0)]:
        for weight in (0, -1, 1):
            if not (peak or weight):
                continue
            support = {k: (min(0, v), v, max(0, v))
                       for k, v in ((axis, peak), ('wght', weight)) if v}
            indices.append(len(regions.Region))
            regions.Region.append(buildVarRegion(support, tags))
    regions.RegionCount = len(regions.Region)
    items = []
    zero = (0, 0, 0)

    @lru_cache(None)
    def device(base=zero, italic=zero, caption=zero, display=zero, narrow=zero):
        def weights(row):
            light, regular, black = row
            return [regular, light-regular, black-regular]
        index = len(store.VarData) << 16 | len(items)
        items.append([*weights(italic), *weights(caption), *weights(display),
                      *weights(narrow), *weights(base)[1:]])
        return buildVarDevTable(index)

    pairs = {}
    def adjust(left, right, base, italic=zero, caption=zero, display=zero, narrow=zero):
        dev = device(base, italic, caption, display, narrow)
        value = buildValue(dict(XAdvance=base[1], XAdvDevice=dev))
        for a in left:
            for c in right:
                pairs[a, cmap[ord(c)]] = value, None

    # Values are in font units at Hairline, Regular and Black. Cover the
    # full grade range with one advance to keep GRAD layout-neutral.
    ff = ('glyph00203', 'uniFB00')
    adjust(ff, 'î', (0, 16, 70), (4, 10, 15), (0, -12, -24), (0, 9, 8))
    adjust(ff, 'ï', (21, 54, 90), (5, 11, 15), (0, -22, -29), (0, 10, 7), (2, 8, 0))
    adjust(ff, 'ì', (37, 52, 61), (4, 10, 15), (-36, -43, -43), (20, 20, 15))
    adjust(ff, 'í', (0, 0, 6), (3, 6, 11))
    adjust(ff, ')]}', (4, 9, 22), (5, 10, 17), (-4, -8, -12), (3, 5, 5), (8, 11, 12))
    adjust(ff, """'"’”""", (3, 14, 26), (4, 9, 15), (-3, -10, -15), (4, 7, 6))
    adjust(ff, '*?', (0, 0, 26), (0, 5, 14), (0, 0, -13), (0, 0, 6))
    adjust(ff, '“', (3, 14, 28), (4, 9, 15), (-3, -10, -14), (4, 7, 6))
    adjust(('f',), '*?', (0, 0, 8), (0, 4, 11), (0, 0, -8))
    adjust(('f',), '“', zero, (4, 9, 15))
    adjust(('L',), 'VWY', zero, (2, 5, 8))
    opening = [cmap[ord(c)] for c in '"‘“']
    adjust(opening, 'î', (0, 42, 0), (3, 8, 9), (0, -25, 0), (0, 15, 0))
    adjust(opening, 'ï', (0, 52, 1), (3, 9, 9), (0, -22, 0), (0, 13, 4))
    adjust(opening, 'ì', (0, 30, 0), (3, 8, 9), (0, -30, 0), (0, 26, 0))

    features = {r.FeatureTag: r.Feature for r in table.FeatureList.FeatureRecord}
    kern = features['kern']
    glyph_map = font.getReverseGlyphMap()
    kern.LookupListIndex.append(lookup(font, buildPairPosGlyphs(pairs, glyph_map), flags=8))
    kern.LookupCount = len(kern.LookupListIndex)

    # Follow the italic stem when raising a mark, retaining its advance.
    index, = features['case'].LookupListIndex
    wrapper, = table.LookupList.Lookup[index].SubTable
    sub = wrapper.ExtSubTable
    assert sub.Format == 2
    placements = {}
    for name, value in zip(sub.Coverage.glyphs, sub.Value):
        dy = value.YPlacement
        dx = round(dy*SLOPE)
        placements[name] = buildValue(dict(YPlacement=dy, XPlacement=0,
                                           XPlaDevice=device(italic=(dx, dx, dx))))
    wrapper.ExtSubTable = buildSinglePosSubtable(placements, glyph_map)
    store.VarData.append(buildVarData(indices, items))
    store.VarDataCount = len(store.VarData)


def dense_symbols(font):
    # Black Condensed displacements in the upright drawing. Shift full
    # arcs together so the two halves of rounded tips stay connected.
    moves = {}
    def shift(name, start, stop, dx=0, dy=0):
        for i in range(start, stop):
            moves.setdefault(name, {})[i] = (dx, dy)

    def expand(name, start, stop, cx, cy, fx, fy):
        gs = font.getGlyphSet(location=dict(wght=900, wdth=80, GRAD=75))
        points = gs[name]._getGlyphAndOffset()[0].coordinates
        for i in range(start, stop):
            x, y = points[i]
            shift(name, i, i+1, (x-cx)*fx, (y-cy)*fy)

    expand('section', 79, 93, 264, 268, .09, .18)
    shift('section', 35, 38, dy=7)
    shift('section', 75, 78, dy=-7)

    # Thin the central bridge of the won and deepen all three notches.
    # The submerged tips are moved as units to avoid a spur at ROND=100.
    won = 'uni20A9'
    shift(won, 0, 8, dy=-41)
    shift(won, 8, 12, dx=10)
    shift(won, 12, 16, dx=-10)
    shift(won, 16, 24, dy=-41)
    shift(won, 24, 32, dx=10)
    shift(won, 36, 40, dx=12)
    shift(won, 40, 48, dy=42)
    shift(won, 48, 52, dx=-12)
    shift(won, 56, 64, dx=-10)
    shift(won, 64, 76, dy=-10)
    shift(won, 76, 92, dy=10)

    shift('numbersign', 0, 16, dx=-9)
    shift('numbersign', 16, 32, dx=9)
    shift('numbersign', 32, 48, dy=-8)
    shift('numbersign', 48, 64, dy=8)

    # The two eyes of & are formed by crossing strokes in one contour.
    expand('ampersand', 6, 17, 263, 532, .21, .14)
    shift('ampersand', 27, 29, dx=7)
    shift('ampersand', 43, 46, dy=7)
    shift('ampersand', 46, 49, dx=-9)
    shift('ampersand', 49, 52, dy=-8)
    shift('ampersand', 52, 54, dx=7)

    # Give both E halves the same white space. Keep the diagonal of Æ
    # clear of the spine and lighten its crossbar at the same time.
    for name, upper, lower, bar in [('AE', 3, 12, 80), ('OE', 40, 49, 69)]:
        shift(name, upper-3, upper+9, dy=9)
        shift(name, lower, lower+12, dy=-9)
        shift(name, bar, bar+8, dy=-7)
        shift(name, bar+8, bar+16, dy=7)
    shift('AE', 28, 40, dx=8)
    shift('AE', 40, 48, dx=-9)
    shift('AE', 64, 72, dy=6)
    shift('AE', 72, 80, dy=-8)
    expand('OE', 85, 101, 322, 356, .055, .045)

    for name, offsets in moves.items():
        for grade, factor in [(0, .7), (1, .3)]:
            for italic in (0, 1):
                support = {'wght': (0, 1, 1), 'wdth': (-1, -1, 0)}
                if grade:
                    support['GRAD'] = (0, 1, 1)
                if italic:
                    support['ital'] = (0, 1, 1)
                vec = [(0, 0)]*(len(font['glyf'][name].coordinates)+4)
                for i, (dx, dy) in offsets.items():
                    if italic:
                        dx, dy = dy*SLOPE, 0
                    vec[i] = round(dx*factor), round(dy*factor)
                if any(x or y for x,y in vec):
                    font['gvar'].variations[name].append(TupleVariation(support, vec))
    # Refit affected ends after thinning. Moving just the corners would
    # leave tiny flat cuts or crossed handles as roundness approaches 100.
    apply_terminals(font, build, {}, {
        'numbersign': [0, 8, 16, 24, 36, 44, 52, 60],
        won: [8, 24, 32, 48, 56, 72, 88],
        'AE': [20, 60, 68, 84],
        'OE': [33, 57, 73, 81],
    })
    # Both Æ bars end inside the spine. A cap here would expose a
    # scallop where the crossbar meets the upright, just as it did on K.
    for v in font['gvar'].variations['AE']:
        if 'ROND' in v.axes:
            for i in (*range(64, 68), *range(76, 84), *range(92, 96)):
                v.coordinates[i] = (0, 0)
    return moves.keys()


if __name__ == '__main__':
    p = Path(__file__).parent/'fixes'
    font = TTFont(p/'base110.ttf', recalcTimestamp=False)
    assert font['name'].getDebugName(5) == 'Version 1.110'
    sync_ligatures(font)
    spacing(font)
    changed = set(json.loads((p/'changed.json').read_text()))
    changed.update(dense_symbols(font))
    (p/'changed.json').write_text(json.dumps(sorted(changed), indent=1))
    font['head'].fontRevision = 1.111
    font['name'].setName('Version 1.111', 5, 3, 1, 0x409)
    font.save(p/'OneUISansFlex-VF.ttf')
