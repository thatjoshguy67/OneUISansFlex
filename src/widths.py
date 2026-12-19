"""Width masters for One UI Sans Flex. All edits vanish at wdth=100."""
from copy import deepcopy
from pathlib import Path
import json

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from fontTools.varLib.builder import buildVarData, buildVarDevTable

ROOT = Path(__file__).parent / 'fixes'
WEIGHTS = (0, -1, 1)
GRID = [(w, d) for d in (-1, 1) for w in WEIGHTS]
ALTERNATES = dict(enumerate((35,686,3274,45,3284,149,178,36,687,3275,46,3285), 3442))

# Half-lengths in design units at the narrow master. Shoulders on the two
# sides of a stroke are paired. The waist of the eight needs less travel
# than the back of the six. Inner bowls have their own turning radii.
SIDES = {
    'o': (100, 90), 'O': (145, 142), 'Q': (145, 142), 'zero': (160, 155),
    'e': {0:119}, 'c': {0:118,21:100}, 'a': {28:45,43:35},
    's': {0:33,7:43,27:31,34:44}, 'g': {15:104,65:91,73:91},
    'two': {8:33,28:46}, 'three': {0:49,15:42,35:54,48:60},
    'five': {0:61,48:73}, 'six': {0:67,7:59,36:82,43:119},
    'eight': {0:59,14:55,22:55,36:59,44:46,50:46,63:52,69:52},
    'nine': {0:59,6:67,49:82,56:119},
}
# Retain the semicircles and the cuts on the ends of numeral strokes.
ENDS = {37:(14,),38:(21,56),40:(55,),
        41:(49,),44:(18,)}
ROUND = set('abcdeghmnopqsuBCDGOPQRSU') | set(SIDES) | {'glyph00686','glyph03274'}


def shoulders(gl, name):
    """Find smooth extrema. Each tuple describes an old index, direction
    (0 for horizontal, 1 for vertical), existing straight and travel.
    """
    if name not in ROUND:
        return []
    out = []
    xy = gl.coordinates
    start = 0
    for contour, end in enumerate(gl.endPtsOfContours):
        for j in range(start, end+1):
            if not gl.flags[j] & 1:
                continue
            before = j-1 if j > start else end
            after = j+1 if j < end else start
            double = after != start and xy[j] == xy[after] and gl.flags[after] & 1
            if double:
                after = after+1 if after < end else start
            if gl.flags[before] & 1 or gl.flags[after] & 1:
                continue
            for axis in (0, 1):
                if not xy[before][1-axis] == xy[j][1-axis] == xy[after][1-axis]:
                    continue
                a, b = (xy[k][axis]-xy[j][axis] for k in (before,after))
                if a*b >= 0:
                    continue
                if axis:
                    recipe = SIDES.get(name, {})
                    if isinstance(recipe, tuple):
                        travel = recipe[contour - (name == 'Q')]
                    else:
                        travel = recipe.get(j, min(102, round(min(abs(a),abs(b))*1.5)))
                else:
                    travel = min(108, round(min(abs(a),abs(b))*1.35))
                out.append((j, axis, double, travel if b > 0 else -travel))
        start = end+1
    return out


def add_knots(gl, variations, nodes):
    """Split a smooth tangent without changing its original curve."""
    insert = {j for j, _, double, _ in nodes if not double}
    if not insert:
        return
    def extend(row):
        return [v for j,v in enumerate(row) for _ in range(1 + (j in insert))]
    gl.coordinates = GlyphCoordinates(extend(gl.coordinates))
    gl.flags = bytearray(extend(gl.flags))
    for j in range(1,len(gl.flags)):
        gl.flags[j] &= ~0x40
    gl.endPtsOfContours = [e + sum(j <= e for j in insert) for e in gl.endPtsOfContours]
    for v in variations:
        v.coordinates = extend(v.coordinates)


def turn(gl, nodes, weight):
    # Pull both tangent handles with each new side. The outer control
    # polygon eases into the turn. Leave the extrema on the other axis fixed.
    delta = [[0,0] for _ in gl.coordinates]
    extra = 0
    for j, axis, double, travel in nodes:
        i = j + extra
        extra += not double
        if axis != 1:
            continue
        end = next(e for e in gl.endPtsOfContours if e >= i)
        start = max([e+1 for e in gl.endPtsOfContours if e < i],default=0)
        length = end+1-start
        for sign, origin in ((-1,i),(1,i+1)):
            # Reparameterize the run up to its next knot. A control
            # sharing the next extremum must stay exactly on that tangent.
            run = [origin]
            while True:
                k = start + (run[-1]-start+sign) % length
                run.append(k)
                if gl.flags[k] & 1:
                    break
            end_value = gl.coordinates[k][axis]
            span = gl.coordinates[origin][axis] - end_value
            if span:
                for k in run[:-1]:
                    factor = (gl.coordinates[k][axis]-end_value)/span
                    delta[k][axis] += round(sign*travel*factor*weight)
    return delta


def joins(name, i):
    # Lift the inner crotches and take weight out of the shoulders where
    # two strokes converge. Move each square corner with all its controls.
    if name in ('m','n','h'):
        if 8 <= i < 16 or name == 'm' and 22 <= i < 30:
            return 0, -30
        if i in ((50,51,66,67) if name == 'm' else (35,36)):
            return 0, -27
    if name == 'w':
        if i//4 in (2,3,14,15):
            return 0, 30
        if i//4 in (8,9):
            return 0, -32
    if name == 'v' and i < 8:
        return 0, 36
    if name == 'y' and 10 <= i < 15:
        return 0, 18
    if name == 'e':
        # Extend the flat inside of the eye to meet the crossbar.
        if i in (34,35,36,37,38):
            return 0, (16,27,40,-64,-38)[i-34]
        if 43 <= i <= 50:
            return (-7,-9)
    if name == 'a' and 6 <= i <= 13:
        return (7,-16)
    return 0,0


def support(w, d, italic=False):
    axes = {'wdth': (-1,d,0) if d < 0 else (0,d,1)}
    if w:
        axes['wght'] = (min(0,w),w,max(0,w))
    if italic:
        axes['ital'] = (0,1,1)
    return axes


def add(vs, axes, data):
    if not any(x or y for x,y in data):
        return
    for v in vs:
        if v.axes == axes:
            v.coordinates = [(x+a,y+b) for (x,y),(a,b) in zip(v.coordinates,data)]
            return
    vs.append(TupleVariation(axes, data))


def masters(font, name):
    base, _ = font['glyf']._getCoordinatesAndControls(name,font['hmtx'].metrics)
    rows = {(w,d): base.copy() for w,d in GRID}
    for v in font['gvar'].variations[name]:
        if v.axes.keys() - {'wght','wdth'}:
            continue
        delta = GlyphCoordinates(v.coordinates)
        for loc, coords in rows.items():
            if all(loc[i] == v.axes[tag][1] for i,tag in enumerate(('wght','wdth')) if tag in v.axes):
                coords += delta
    return rows


def advance(coords):
    return coords[-3][0]-coords[-4][0]


def profile(gid, name, w, d, adv):
    # The weight difference supplies a local estimate of the stroke normal.
    # Compensate for the stroke lost as the skeleton gets narrower. Keep more
    # room for black weights and for glyphs with several neighbouring stems.
    if not adv or gid in (108,221) or 55 <= gid <= 84 or 16 <= gid <= 34:
        return 1,0,0
    if name in ('l','I','dotlessi','i','j','uni0237','bar') or adv < 175:
        return 1,0,0
    main = 141 <= gid <= 203 or 35 <= gid <= 54 or 686 <= gid <= 721 or 3274 <= gid <= 3293 or name in ('plus','minus','space','at')
    if d < 0:
        if main:
            k = {0:.56,-1:.52,1:.73}[w]
            gain = {0:.37,-1:.18,1:.22}[w]
            pad = {0:68,-1:65,1:56}[w]
            if name in ('f','t','r','J','one') or 194 <= gid <= 203:
                k += .10
                gain *= .7
            if name in ('m','w','M','W','at'):
                k += .04
            return k, gain, pad
        return .83,0,min(45,adv*.16)
    if main:
        return 1.22, {0:-.27,-1:-.10,1:-.48}[w], 0
    return 1.12,0,0


def adjustments(rows, gid, name):
    result = {}
    for (w,d), coords in rows.items():
        adv = advance(coords)
        k, gain, pad = profile(gid,name,w,d,adv)
        result[w,d] = round(adv*(k-1) + pad)
    return result


def body(gl, rows, gid, name, w, d, change):
    pts = rows[w,d]
    adv = advance(pts)
    k, gain, _ = profile(gid,name,w,d,adv)
    high, low = (rows[1,d],rows[0,d]) if w == 1 else (rows[0,d],rows[-1,d])
    growth = (advance(high)-advance(low))/2
    shifts = []
    for j,(x,y) in enumerate(pts[:-4]):
        dx,dy = joins(name,j) if d < 0 else (0,0)
        dx += (k-1)*(x-adv/2) + change/2 + gain*(high[j][0]-low[j][0]-growth)
        if gain and d < 0:
            dy -= {0:.14,-1:.04,1:.20}[w]*(high[j][1]-low[j][1])
        shifts.append((round(dx),round(dy)))
    for j in ENDS.get(gid,()):
        ids = [(j+i)%len(shifts) for i in range(8)]
        mean = tuple(round(sum(shifts[i][axis] for i in ids)/8) for axis in (0,1))
        for i in ids:
            shifts[i] = mean
    return shifts


def rounded_pairs(font, name, gl):
    # At ROND=100 two separate corners can become a single tip. Keep
    # those knots coincident without moving the buried ends of joins.
    coords = gl.coordinates.copy()
    for v in font['gvar'].variations[name]:
        if set(v.axes) == {'ROND'}:
            coords += GlyphCoordinates(v.coordinates[:-4])
    start = 0
    for end in gl.endPtsOfContours:
        for i in range(start,end+1):
            j = i+1 if i < end else start
            if coords[i] == coords[j] and gl.coordinates[i] != gl.coordinates[j]:
                yield i,j
        start = end+1


def reshape(font, name, gid, rows, shifts, advances):
    gl = font['glyf'][name]
    vs = font['gvar'].variations[name]
    base = font.getGlyphName(gid)
    nodes = []
    pairs = []
    if gl.numberOfContours > 0:
        nodes = shoulders(gl,base)
        pairs = list(rounded_pairs(font,name,gl))
    split = {j for j,_,double,_ in nodes if not double}
    data = {}
    for w,d in GRID:
        loc = w,d
        change = shifts[name][loc]
        if gl.isComposite():
            shape = []
            for component,(x,y) in zip(gl.components,rows[loc]):
                child = component.glyphName
                width = advances[child][loc]
                fraction = (x+width/2)/max(1,advances[name][loc])
                offset = change*min(1,max(0,fraction)) - shifts[child][loc]/2
                shape.append((round(offset),0))
        else:
            shape = body(gl,rows,gid,base,w,d,change)
        tip = [(0,0)]*len(shape)
        for a,b in pairs:
            for axis in (0,1):
                mid = round((shape[a][axis]+shape[b][axis])/2)
                for i in (a,b):
                    tip[i] = (*tip[i][:axis],mid-shape[i][axis],*tip[i][axis+1:])
        if w == 1 and d < 0:
            # Leave room for a full-radius cap beside the shoulder at
            # black weights, where the short connecting curve can reverse.
            for first,last,dx,dy in {
                'six': [(49,56,22,4)], 'nine': [(18,25,-22,-4)],
                'e': [(43,50,10,12)], 'a': [(6,13,-7,-9)],
            }.get(base,()):
                for i in range(first,last+1):
                    x,y = tip[i]
                    tip[i] = (x+dx,y+dy)
        data[w,d,False,False] = shape + [(0,0),(change,0),(0,0),(0,0)]
        if pairs or any(x or y for x,y in tip):
            data[w,d,True,False] = tip + [(0,0)]*4
    if nodes:
        add_knots(gl,vs,nodes)
        for key,row in list(data.items()):
            data[key] = [v for i,v in enumerate(row) for _ in range(1+(i in split))]
        # Keep the split points for compatible outlines. Separate them only
        # on the vertical sides of condensed forms, including at 62.5.
        for w in WEIGHTS:
            factor = {0:1,-1:1.08,1:.68}[w]
            corners = turn(gl,nodes,factor) + [(0,0)]*4
            shape = data[w,-1,False,False]
            data[w,-1,False,False] = [(x+a,y+b) for (x,y),(a,b) in zip(shape,corners)]
            data[w,-.5,False,False] = [(round(a*.14),round(b*.14)) for a,b in corners]
    for (w,d,r,_),row in list(data.items()):
        if base not in ('f','i','l'):
            data[w,d,r,True] = [(round(y*.19438),0) for x,y in row]
    for (w,d,r,it),row in data.items():
        if w:
            origin = data.get((0,d,r,it))
            if origin:
                row = [(x-u,y-v) for (x,y),(u,v) in zip(row,origin)]
        axes = support(w,d,it)
        if r:
            axes['ROND'] = (0,1,1)
        add(vs,axes,row)


def preserve_wide_metrics(store):
    """Keep the original positive deltas at 125 before adding the 151 shifts."""
    regions = store.VarRegionList
    copies = {}
    for i,region in enumerate(list(regions.Region)):
        if region.VarRegionAxis[1].PeakCoord != 1:
            continue
        middle = deepcopy(region)
        middle.VarRegionAxis[1].PeakCoord = .5
        copies[i] = len(regions.Region)
        regions.Region.append(middle)
    regions.RegionCount = len(regions.Region)
    for block in store.VarData:
        cols = [(j,copies[col]) for j,col in enumerate(block.VarRegionIndex) if col in copies]
        block.VarRegionIndex.extend(col for _,col in cols)
        for row in block.Item:
            row.extend(row[j] for j,_ in cols)
        block.VarRegionCount = len(block.VarRegionIndex)
        block.calculateNumShorts()


def position(font, shifts):
    # Keep the original GDEF devices and HVAR regions, adding the new
    # terms to copies so shared rows and anchors cannot affect other glyphs.
    for tag in ('HVAR','GDEF'):
        store = font[tag].table.VarStore
        indices = {}
        for i,region in enumerate(store.VarRegionList.Region):
            peaks = tuple(a.PeakCoord for a in region.VarRegionAxis)
            if not any(peaks[2:]):
                indices.setdefault(peaks[:2],i)
        preserve_wide_metrics(store)
        records = {}
        def adjust(index, name, divisor):
            old = {}
            if index is not None and index != 0xffffffff:
                block = store.VarData[index>>16]
                old = dict(zip(block.VarRegionIndex,block.Item[index&65535]))
            for w,d in GRID:
                col = indices[w,d]
                delta = round(shifts[name][w,d]/divisor)
                if w:
                    delta -= round(shifts[name][0,d]/divisor)
                old[col] = old.get(col,0)+delta
            key = tuple(sorted((k,v) for k,v in old.items() if v))
            return (len(store.VarData)<<16) | records.setdefault(key,len(records))
        if tag == 'HVAR':
            mapping = font[tag].table.AdvWidthMap.mapping
            for name in font.getGlyphOrder():
                if any(shifts[name].values()):
                    mapping[name] = adjust(mapping[name],name,1)
        else:
            for lookup in font['GPOS'].table.LookupList.Lookup:
                for sub in lookup.SubTable:
                    sub = getattr(sub,'ExtSubTable',sub)
                    if not hasattr(sub,'BaseCoverage'):
                        continue
                    for name,rec in zip(sub.BaseCoverage.glyphs,sub.BaseArray.BaseRecord):
                        if not any(shifts[name].values()):
                            continue
                        rec.BaseAnchor = deepcopy(rec.BaseAnchor)
                        for anchor in rec.BaseAnchor:
                            if anchor is None:
                                continue
                            dev = getattr(anchor,'XDeviceTable',None)
                            idx = (dev.StartSize<<16)|dev.EndSize if dev else None
                            anchor.Format = 3
                            anchor.YDeviceTable = getattr(anchor,'YDeviceTable',None)
                            anchor.XDeviceTable = buildVarDevTable(adjust(idx,name,2))
        cols = sorted({k for key in records for k,v in key})
        rows = [[dict(key).get(col,0) for col in cols] for key in records]
        store.VarData.append(buildVarData(cols,rows))
        store.VarDataCount = len(store.VarData)


def smooth_glyphs(font):
    return sorted(ROUND | set(font.getGlyphOrder()[141:193]) |
                  {'plus','minus','one','four','seven','glyph03442','glyph03443',
                   'glyph03444','glyph03451'})


def build():
    from clearance import apply_spacing
    from turns import smooth, close_tips, blend_cuts
    font = TTFont(ROOT/'base114.ttf',recalcBBoxes=False,recalcTimestamp=False)
    assert font['name'].getDebugName(5) == 'Version 1.114'
    names = font.getGlyphOrder()
    gids = {name:ALTERNATES.get(i,i) for i,name in enumerate(names)}
    samples = {name:masters(font,name) for name in names}
    advances = {n:{loc:advance(row) for loc,row in rows.items()} for n,rows in samples.items()}
    shifts = {n:adjustments(samples[n],gid,names[gid]) for n,gid in gids.items()}
    for n in names:
        gl = font['glyf'][n]
        if gl.isComposite():
            for c in gl.components:
                if c.flags & 512:
                    shifts[n] = shifts[c.glyphName]
    for target,source in ALTERNATES.items():
        shifts[names[target]] = shifts[names[source]]
    splits = {n:[j for j,_,double,_ in shoulders(font['glyf'][n],names[gids[n]]) if not double]
              for n in smooth_glyphs(font)}
    changed = set(json.loads((ROOT/'changed.json').read_text()))
    for n,gid in gids.items():
        if any(shifts[n].values()) or font['glyf'][n].isComposite():
            reshape(font,n,gid,samples[n],shifts,advances)
            if any(shifts[n].values()):
                changed.add(n)
    position(font,shifts)
    apply_spacing(font, "spacing115.json", widths=(100,25,151))
    width = next(a for a in font['fvar'].axes if a.axisTag == 'wdth')
    width.minValue, width.maxValue = 25,151
    smooth(font,splits)
    close_tips(font,splits)
    blend_cuts(font)
    font['head'].fontRevision = 1.115
    font['name'].setName('Version 1.115',5,3,1,0x409)
    font.save(ROOT/'base115.ttf')
    (ROOT/'changed.json').write_text(json.dumps(sorted(changed),indent=1))


if __name__ == '__main__':
    build()
