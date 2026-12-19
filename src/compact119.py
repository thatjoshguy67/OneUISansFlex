"""Exact variation-store packing. Input tuples have explicit deltas."""
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib import varStore  # registers the OpenType store methods


def pack_rows(variations):
    # Sum corrections that use the same region before choosing IUP points.
    rows = {}
    for variation in variations:
        key = tuple(sorted(variation.axes.items()))
        if key in rows:
            rows[key] = [(x+u,y+v) for (x,y),(u,v) in zip(rows[key],variation.coordinates,strict=True)]
        else:
            rows[key] = variation.coordinates
    # Keep the two wide masters in matching order. Many rows are shared
    # between 125 and 151 and now form long repeated runs in WOFF2 and ZIP.
    def order(key):
        return (dict(key).get('wdth', (0,0,0)),
                tuple((tag,support) for tag,support in key if tag != 'wdth'))

    return [TupleVariation(dict(key),rows[key]) for key in sorted(rows, key=order)
            if any(x or y for x,y in rows[key])]


def compact(font):
    gvar = font['gvar'].variations
    for name in font.getGlyphOrder():
        gvar[name] = pack_rows(gvar[name])
    # Leave HVAR indices fixed. Remap all GDEF and GPOS device references
    # after regrouping identical positioning rows and removing unused columns.
    for block in font['HVAR'].table.VarStore.VarData:
        block.optimize()
    gdef = font['GDEF'].table
    indices = gdef.VarStore.optimize(use_NO_VARIATION_INDEX=False)
    gdef.remap_device_varidxes(indices)
    font['GPOS'].table.remap_device_varidxes(indices)
