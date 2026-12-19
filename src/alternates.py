"""Optional slashed zero and disambiguated UI characters."""
from copy import deepcopy
from itertools import product
from math import hypot

from fontTools.otlLib.builder import buildSingleSubstSubtable
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates, flagOverlapSimple
from fontTools.ttLib.tables.TupleVariation import TupleVariation
from compat import append_lookup
from optical import SLOPE


def register(font, tag, mapping):
    table = font['GSUB'].table
    lookup = append_lookup(table, buildSingleSubstSubtable(mapping))
    record = ot.FeatureRecord()
    record.FeatureTag = tag
    record.Feature = ot.Feature()
    record.Feature.FeatureParams = None
    record.Feature.LookupListIndex = [lookup]
    record.Feature.LookupCount = 1
    records = table.FeatureList.FeatureRecord
    index = next((i for i,r in enumerate(records) if r.FeatureTag > tag), len(records))
    records.insert(index, record)
    table.FeatureList.FeatureCount = len(records)
    for script in table.ScriptList.ScriptRecord:
        langs = [script.Script.DefaultLangSys] + [r.LangSys for r in script.Script.LangSysRecord]
        for lang in langs:
            if lang is None:
                continue
            if index <= lang.ReqFeatureIndex < 0xffff:
                lang.ReqFeatureIndex += 1
            lang.FeatureIndex = sorted([i + (i >= index) for i in lang.FeatureIndex] + [index])
            lang.FeatureCount = len(lang.FeatureIndex)


def bar(left, right, y, height, rounding):
    # Eight on-curve points and eight quadratic handles, including at ROND=0.
    r = rounding * height / 2
    h = .4142 * r
    top = y + height
    return [(left,top-r),(left,top-r+h),(left+r-h,top),(left+r,top),
            (right-r,top),(right-r+h,top),(right,top-r+h),(right,top-r),
            (right,y+r),(right,y+r-h),(right-r+h,y),(right-r,y),
            (left+r,y),(left+r-h,y),(left,y+r-h),(left,y+r)]


def extra(name, points, shear, rounding):
    p = [(x-shear*y,y) for x,y in points]
    if name in ('zero','glyph03274','glyph00686'):
        # Connect the two sides inside the bowl. Follow both the inner
        # width and the available stroke so heavy counters remain open.
        l, r, bottom, top, outside = {
            'zero': (9,0,14,5,24), 'glyph03274': (16,22,19,25,0),
            'glyph00686': (12,18,15,21,0)}[name]
        cx = (p[l][0]+p[r][0])/2
        cy = (p[bottom][1]+p[top][1])/2
        stem = p[l][0] - p[outside][0]
        dx = (p[r][0]-cx)*.75 + stem*.30
        dy = (p[top][1]-cy)*.75 + stem*.20
        half = min(stem*.32, (cx-p[l][0])*.34)
        scale = half/hypot(dx,dy)
        u,v = -dy*scale,dx*scale
        pts = [(cx+a*dx+b*u,cy+a*dy+b*v) for a,b in ((-1,1),(1,1),(1,-1),(-1,-1))]
    else:
        left, right = p[-1][0], p[-8][0]
        stem = right-left
        h = stem*.84
        if name == 'I':
            x0, x1 = left-88, right+88
            pts = bar(x0,x1,0,h,rounding) + bar(x0,x1,p[3][1]-h,h,rounding)
        elif name == 'l':
            pts = bar(left,right+89,0,h,rounding)
        else:
            pts = bar(left*.38,right+56,0,h,rounding)
    return [(round(x+shear*y),round(y)) for x,y in pts]


def attach(font, name, target, spaces, axes):
    gl = font['glyf'][target]
    # Additional space lets I and l carry their new terminals. Keep the
    # figures metrically identical for tabular styles and mixed columns.
    shift, padding = {'I': (67,134), 'l': (0,90)}.get(name, (0,0))
    count = len(gl.coordinates)
    gl.coordinates.translate((shift,0))
    rows = {}
    for loc, gs in spaces.items():
        pts = gs[name]._getGlyphAndOffset()[0].coordinates
        rows[loc] = [(x+shift,y) for x,y in extra(name,pts,loc[3]*SLOPE,loc[4]/100)]
    default = tuple(v[0] for v in axes.values())
    added = rows[default]
    gl.coordinates.extend(GlyphCoordinates(added))
    gl.flags[0] |= flagOverlapSimple
    if len(added) == 4:
        gl.flags.extend([1]*4)
        gl.endPtsOfContours.append(count+3)
    else:
        gl.flags.extend([1,0,0,1]*(len(added)//4))
        gl.endPtsOfContours.extend(range(count+15,count+len(added),16))
    gl.numberOfContours = len(gl.endPtsOfContours)
    gl.recalcBounds(font['glyf'])
    advance, _ = font['hmtx'][name]
    font['hmtx'][target] = advance+padding, gl.xMin
    variations = font['gvar'].variations[target]
    for v in variations:
        v.coordinates[count:count] = [(0,0)]*len(added)
    # Tensor differences, with the same axis order as the source masters.
    for i, value in enumerate(default):
        for loc, pts in rows.items():
            if loc[i] != value:
                origin = rows[loc[:i]+(value,)+loc[i+1:]]
                rows[loc] = [(x-u,y-v) for (x,y),(u,v) in zip(pts,origin)]
    for loc, pts in rows.items():
        if loc == default or not any(x or y for x,y in pts):
            continue
        support = {tag: ((0,1,1) if x > d else (-1,-1,0))
                   for tag,x,d in zip(axes,loc,default) if x != d}
        variations.append(TupleVariation(support, [(0,0)]*count + pts + [(0,0)]*4))


def alternates(font):
    axes = {'wght': (400,100,900), 'wdth': (100,80,125), 'GRAD': (0,-75,75),
            'ital': (0,1), 'ROND': (0,100), 'opsz': (18,8,144)}
    spaces = {loc:font.getGlyphSet(location=dict(zip(axes,loc))) for loc in product(*axes.values())}
    advances = font['HVAR'].table.AdvWidthMap.mapping
    classes = font['GDEF'].table.GlyphClassDef.classDefs
    for tag, ids in [('zero',(35,686,3274,45,3284)), ('ss01',(149,178,36,687,3275,46,3285))]:
        mapping = {}
        for gid in ids:
            name = font.getGlyphName(gid)
            target = 'glyph%05d' % len(font.getGlyphOrder())
            mapping[name] = target
            font['glyf'][target] = gl = deepcopy(font['glyf'][name])
            font['hmtx'][target] = font['hmtx'][name]
            font['gvar'].variations[target] = deepcopy(font['gvar'].variations[name])
            advances[target] = advances[name]
            if name in classes:
                classes[target] = classes[name]
            if gl.isComposite():
                component, = gl.components
                component.glyphName = mapping[component.glyphName]
                gl.recalcBounds(font['glyf'])
                font['hmtx'][target] = font['hmtx'][name][0], gl.xMin
            else:
                attach(font, name, target, spaces, axes)
            yield target
        register(font,tag,mapping)
