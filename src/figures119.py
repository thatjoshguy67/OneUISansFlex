"""Continue the reduced figures and fraction signs beyond Classic wide."""
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.builder import buildVarData

EXTENDED = (.5, 1, 1)
WEIGHTS = (0, -1, 1)

# Both sides of each stroke end must move together, including at ROND=100.
# The positions below index the denominator contours used by all three
# levels of figures. A 7 has a tip spanning the end of its contour.
TIPS = {
    56: (0, 8, 24), 57: (14, 36, 44), 58: (4, 21, 37, 54),
    59: (0, 8, 16, 40), 60: (6, 18, 26, 34, 53), 61: (20, 49),
    62: (4, 12, 20, 28), 63: (3, 22), 64: (15, 44), 78: (0, 8),
}


def master(font, name, weight, width):
    """Horizontal coordinates and phantom points before grade or shear."""
    xy, _ = font['glyf']._getCoordinatesAndControls(name, font['hmtx'].metrics)
    xs = [x for x,y in xy]
    for v in font['gvar'].variations[name]:
        if v.axes.keys() - {'wght', 'wdth'}:
            continue
        if 'wdth' in v.axes and v.axes['wdth'][1] != width:
            continue
        if 'wght' in v.axes and v.axes['wght'][1] != weight:
            continue
        xs = [x+dx for x,(dx,dy) in zip(xs, v.coordinates)]
    return xs


def correction(font, name, gid, weight):
    base, classic, extended = [master(font, name, weight, d) for d in (0, .5, 1)]
    advance = classic[-3] - classic[-4]
    # Figure space follows the full-size tabular digits (+22%). Punctuation
    # space follows the period, and reduced figures follow ⁺, ⁻ and ⁼ (+12%).
    change = round(advance * (.22 if gid == 24 else .12))
    gl = font['glyf'][name]
    if gl.isComposite():
        # Some fractions already have their 151 advance and moved components.
        # Reposition from 125 once, accounting for the newly wider components.
        moves = [round(x * .12) + x - y for x,y in zip(classic[:-4], extended)]
    else:
        # Continue each control's actual 100–125 travel. This preserves
        # stem weight better than scaling the ink by the full advance ratio.
        moves = [round((x-u) * .64) for x,u in zip(classic[:-4], base)]
        for start in TIPS.get(gid, ()):
            ids = [(start+j) % len(moves) for j in range(8)]
            common = round(sum(moves[i] for i in ids)/8)
            for i in ids:
                moves[i] = common
    extra = advance + change - (extended[-3] - extended[-4])
    return moves + [0, extra, 0, 0]


def apply(font):
    """Run after restore_wide, before gvar compaction."""
    order = font.getGlyphOrder()
    targets = set(order[55:85]) | {'uni2007', 'uni2008'}
    for name in order:
        gl = font['glyf'][name]
        if gl.isComposite() and any(c.glyphName in targets for c in gl.components):
            targets.add(name)

    hvar = font['HVAR'].table
    store = hvar.VarStore
    mapping = hvar.AdvWidthMap.mapping
    # Extend only the positive end region. Keep HVAR records private to
    # these glyphs because advances can be shared with unrelated symbols.
    columns = {}
    narrow = {}
    for index,region in enumerate(store.VarRegionList.Region):
        w, d, *rest = region.VarRegionAxis
        if any(a.PeakCoord for a in rest):
            continue
        if (d.StartCoord, d.PeakCoord, d.EndCoord) == EXTENDED:
            columns[w.PeakCoord] = index
        if d.PeakCoord == -1 and w.PeakCoord:
            narrow[w.PeakCoord] = index
    records = {}
    for name in sorted(targets):
        gid = font.getGlyphID(name)
        rows = {w:correction(font, name, gid, w) for w in WEIGHTS}
        index = mapping[name]
        block = store.VarData[index >> 16]
        metrics = dict(zip(block.VarRegionIndex, block.Item[index & 65535]))
        # The 60 master rounded some phantom advances independently by a
        # unit. Match HVAR without changing the shaped advance or outline.
        for v in font['gvar'].variations[name]:
            if v.axes.keys() == {'wght', 'wdth'} and v.axes['wdth'][1] == -1:
                dx = metrics.get(narrow[v.axes['wght'][1]], 0)
                v.coordinates[-3] = (v.coordinates[-4][0] + dx, 0)
        for w,row in rows.items():
            axes = {'wdth': EXTENDED}
            if w:
                row = [x-u for x,u in zip(row, rows[0])]
                axes['wght'] = (min(w,0), w, max(w,0))
            if any(row):
                font['gvar'].variations[name].append(TupleVariation(axes, [(x,0) for x in row]))
            col = columns[w]
            metrics[col] = metrics.get(col, 0) + row[-3]
        key = tuple(sorted((k,v) for k,v in metrics.items() if v))
        mapping[name] = (len(store.VarData) << 16) | records.setdefault(key, len(records))
    cols = sorted({k for key in records for k,v in key})
    store.VarData.append(buildVarData(cols, [[dict(key).get(k,0) for k in cols] for key in records]))
    store.VarDataCount = len(store.VarData)


def fraction_gaps(font):
    # The slash can meet an adjacent corner in Black below width 80.
    # Move the components within their original advance. At regular weight
    # and at normal width the correction disappears completely.
    moves = {
        '⅐': {'fraction': -15},
        '⅒': {'fraction': -4},
        '⅔': {'fraction': 2, 'glyph00057': -6},
        '⅖': {'fraction': -2, 'glyph00057': -10, 'glyph00060': 6},
        '⅘': {'fraction': -8},
    }
    cmap = font.getBestCmap()
    for char, offsets in moves.items():
        name = cmap[ord(char)]
        components = font['glyf'][name].components
        assert offsets.keys() <= {c.glyphName for c in components}
        delta = [(offsets.get(c.glyphName, 0), 0) for c in components]
        axes = dict(wdth=(-1,-1,0), wght=(0,1,1))
        font['gvar'].variations[name].append(TupleVariation(axes, delta + [(0,0)]*4))
