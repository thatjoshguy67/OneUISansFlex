"""Trim the internal 25–151 design space to 60–151 for distribution."""
from collections import defaultdict
from itertools import product

from fontTools.ttLib.tables.TupleVariation import TupleVariation


# Normalized negative coordinates span 40 width units instead of 75.
# A linear term now reaches 40/75 of its old value. The intermediate
# shoulder at 62.5 retains its peak and reaches 35/37.5 at the new edge.
END = (-1,-1,0)
MID = (-1,-.5,0)
NEW_MID = (-1,-.9375,0)
TAIL = (-1,-1,-.9375)
TAGS = ('wght','GRAD','opsz','ital','ROND')


def resample(rows):
    """Round complete master positions, then take differences again.

    Rounding each individual tuple instead can pull coincident points
    apart by several units in a heavy rounded italic.
    """
    values = [sorted({0} | {loc[i] for loc in rows}) for i in range(len(TAGS))]
    grid = list(product(*values))
    # Other roundness peaks hold corrections to the end-to-end blend.
    # They have separate supports and are processed separately below.
    for i in range(len(TAGS)):
        for loc in grid:
            if loc[i]:
                base = rows.get(loc[:i]+(0,)+loc[i+1:])
                if base:
                    rows[loc] = ([(x+u,y+v) for (x,y),(u,v) in zip(rows[loc],base)]
                                 if loc in rows else base)
    for loc,row in rows.items():
        rows[loc] = [(round(x*8/15),round(y*8/15)) for x,y in row]
    for i in range(len(TAGS)):
        for loc in grid:
            if loc[i] and loc in rows:
                base = rows.get(loc[:i]+(0,)+loc[i+1:])
                if base:
                    rows[loc] = [(x-u,y-v) for (x,y),(u,v) in zip(rows[loc],base)]


def trim_glyph(variations):
    new = []
    groups = defaultdict(dict)
    for v in variations:
        support = v.axes.get('wdth')
        if not support or support[1] >= 0:
            new.append(v)
            continue
        if support == MID:
            new.append(TupleVariation(dict(v.axes,wdth=NEW_MID),v.coordinates))
            tail = [(round(x*14/15),round(y*14/15)) for x,y in v.coordinates]
            new.append(TupleVariation(dict(v.axes,wdth=TAIL),tail))
            continue
        assert support == END
        rnd = v.axes.get('ROND')
        intermediate = rnd if rnd and rnd[1] != 1 else None
        rows = groups[intermediate]
        loc = tuple(v.axes[t][1] if t in v.axes else 0 for t in TAGS)
        if loc in rows:
            rows[loc] = [(x+u,y+v) for (x,y),(u,v) in zip(rows[loc],v.coordinates)]
        else:
            rows[loc] = v.coordinates
    for intermediate,rows in groups.items():
        resample(rows)
        for loc,row in rows.items():
            if any(x or y for x,y in row):
                axes = {t:(min(0,a),a,max(0,a)) for t,a in zip(TAGS,loc) if a}
                if intermediate:
                    axes['ROND'] = intermediate
                new.append(TupleVariation(dict(axes,wdth=END),row))
    return new


def trim_width(font):
    axes = font['fvar'].axes
    index = next(i for i,a in enumerate(axes) if a.axisTag=='wdth')
    width = axes[index]
    assert (width.minValue,width.defaultValue,width.maxValue)==(25,100,151)
    assert font['avar'].segments['wdth']=={-1:-1,0:0,1:1}
    width.minValue = 60
    for tag in ('HVAR','GDEF'):
        # Advances, anchors and kerning have linear width supports.
        store = font[tag].table.VarStore
        narrow = set()
        for i,region in enumerate(store.VarRegionList.Region):
            axis = region.VarRegionAxis[index]
            if axis.PeakCoord < 0:
                assert (axis.StartCoord,axis.PeakCoord,axis.EndCoord)==END
                narrow.add(i)
        for data in store.VarData:
            cols = [i for i,col in enumerate(data.VarRegionIndex) if col in narrow]
            for row in data.Item:
                for col in cols:
                    row[col] = round(row[col]*8/15)
    variations = font['gvar'].variations
    for name in font.getGlyphOrder():
        variations[name] = trim_glyph(variations[name])


def restore_wide(font, original):
    """Keep 1.114 through width 125 and extend its curves from 125 to 151."""
    from widths import ALTERNATES, add_knots, shoulders

    # Put the original wide master at an exactly representable midpoint.
    # The negative mapping (and thus the entire condensed design) is unchanged.
    font['avar'].segments['wdth'][25/51] = .5
    for tag in ('HVAR','GDEF'):
        # The old 125 columns were copied before the 151 spacing pass.
        for region in font[tag].table.VarStore.VarRegionList.Region:
            axis = region.VarRegionAxis[1]
            if axis.PeakCoord == 1:
                axis.StartCoord = .5

    for gid,name in enumerate(font.getGlyphOrder()):
        rows = font['gvar'].variations[name]
        for v in rows:
            if v.axes.get('wdth') == (0,1,1):
                v.axes['wdth'] = (.5,1,1)
        wide = [v for v in original['gvar'].variations[name]
                if v.axes.get('wdth') == (0,1,1)]
        if not wide:
            continue
        # Match the extra on-curve points used by the condensed drawings.
        gl = original['glyf'][name]
        if gl.numberOfContours > 0 and len(gl.coordinates) != len(font['glyf'][name].coordinates):
            base = original.getGlyphName(ALTERNATES.get(gid,gid))
            add_knots(gl,wide,shoulders(gl,base))
            assert len(gl.coordinates) == len(font['glyf'][name].coordinates), name
        for v in wide:
            v.axes['wdth'] = (0,.5,1)
        rows.extend(wide)
