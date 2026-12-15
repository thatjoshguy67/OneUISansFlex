"""Apply the approved ROND-dependent kerning from the spacing study."""
from pathlib import Path
from itertools import product
import unicodedata as ud
from fontTools.otlLib.builder import buildPairPosClassesSubtable,buildLookup,buildValue
from fontTools.varLib.builder import buildVarDevTable,buildVarRegion,buildVarData
from functools import lru_cache
import json

def add_kerning(font):
    values=json.loads((Path(__file__).parent/'kerning.json').read_text())
    letters='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
    chars=letters+'.,'
    grid=list(product((0,-1,1),repeat=2))
    delayed=set('AA QX VV VY YV YY kA kv kw kx ky yw yy'.split())
    # Reuse base pairs with accents composed from that exact base, so that
    # diacritics don't cause a spacing change.
    cmap=font.getBestCmap()
    classes={c:{cmap[ord(c)]}for c in chars}
    for cp,n in cmap.items():
        ch=chr(cp)
        base=ud.normalize('NFD',ch)[0]
        if base not in letters or ch==base or not font['glyf'][n].isComposite():continue
        if any(c.glyphName==cmap[ord(base)] and c.flags&512 for c in font['glyf'][n].components):
            classes[base].add(n)
    classes={c:tuple(sorted(v))for c,v in classes.items()}
    gpos=font['GPOS'].table
    store=font['GDEF'].table.VarStore
    regions=store.VarRegionList
    axes=[a.axisTag for a in font['fvar'].axes]
    indices=[]
    for op,knot in [(0,False),(-1,False),(0,True),(-1,True)]:
        for w,d in grid:
            support={k:(min(0,v),v,max(0,v)) for k,v in [('wght',w),('wdth',d),('ROND',1),('opsz',op)]if v}
            if knot:support['ROND']=(0,.25,1)
            indices.append(len(regions.Region))
            regions.Region.append(buildVarRegion(support,axes))
    regions.RegionCount=len(regions.Region)
    items=[]
    @lru_cache(None)
    def value(vals,late):
        data=[]
        for factor in (1,-.28,-.25 if late else 0,.07 if late else 0):
            row={loc:round(v*factor)for loc,v in zip(grid,vals)}
            for w,d in grid:
                data.append(row[w,d]-(row[0,d] if w else 0)-(row[w,0] if d else 0)+(row[0,0] if d and w else 0))
        idx=(len(store.VarData)<<16)+len(items)
        items.append(data)
        return buildValue(dict(XAdvance=0,XAdvDevice=buildVarDevTable(idx)))
    pairsByClass={(classes[ab[0]],classes[ab[1]]):(value(tuple(row),ab in delayed),None)for ab,row in values.items()}
    store.VarData.append(buildVarData(indices,items))
    store.VarDataCount=len(store.VarData)
    sub=buildPairPosClassesSubtable(pairsByClass,font.getReverseGlyphMap())
    lookup=buildLookup([sub],flags=8,table='GPOS',extension=True)
    for rec in gpos.FeatureList.FeatureRecord:
        if rec.FeatureTag=='kern':
            rec.Feature.LookupListIndex.append(len(gpos.LookupList.Lookup))
            rec.Feature.LookupCount+=1
    gpos.LookupList.Lookup.append(lookup);gpos.LookupList.LookupCount+=1
