"""Optical-width beta follow-up. Correct only tested width-extreme spacing."""
import argparse,hashlib,unicodedata
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.otlLib.builder import buildPairPosClassesSubtable,buildLookup,buildValue
from fontTools.varLib.builder import buildVarData,buildVarRegion,buildVarDevTable

REGIONS=[{'wdth':(-1,-1,0)},{'wdth':(0,1,1)}]
# Delta at width 80/125, respectively. Both supports are zero at 100.
PAIRS={'Op':(12,-9),'pe':(4,-7),'en':(-4,-8),'ne':(3,-9),
       'ew':(-4,-14),'ow':(0,-16),'wi':(0,-8),'do':(5,-8)}
SPACE=(-22,-18)

def font_axis_tags(font):return [a.axisTag for a in font['fvar'].axes]
def region_index(store,tag,w):
 for i,r in enumerate(store.VarRegionList.Region):
  if len(r.VarRegionAxis)==len(tag):
   m={k:(a.StartCoord,a.PeakCoord,a.EndCoord) for k,a in zip(tag,r.VarRegionAxis) if a.PeakCoord}
   if m==w:return i
 idx=len(store.VarRegionList.Region)
 store.VarRegionList.Region.append(buildVarRegion(w,tag));store.VarRegionList.RegionCount=len(store.VarRegionList.Region)
 return idx

def space_adjust(font):
 h=font['HVAR'].table;store=h.VarStore
 widths=[region_index(store,font_axis_tags(font),q) for q in REGIONS]
 for c in [' ','\u00a0']:
  n=font.getBestCmap()[ord(c)]
  old=h.AdvWidthMap.mapping[n];data=store.VarData[old>>16]
  support=list(data.VarRegionIndex);delta=list(data.Item[old&65535])
  for region,value in zip(widths,SPACE):
   if region not in support: support.append(region);delta.append(value)
   else: delta[support.index(region)]+=value
  new_index=len(store.VarData)<<16
  store.VarData.append(buildVarData(support,[delta]))
  h.AdvWidthMap.mapping[n]=new_index
 store.VarDataCount=len(store.VarData)

def pair_adjust(font):
 cmap=font.getBestCmap();gl=font['glyf']
 classes={c:{cmap[ord(c)]} for c in set(''.join(PAIRS))}
 for cp,n in cmap.items():
  ch=chr(cp);base=unicodedata.normalize('NFD',ch)[0]
  if ch==base or base not in classes or not gl[n].isComposite():continue
  if any(x.glyphName==cmap[ord(base)] and x.flags&512 for x in gl[n].components):
   classes[base].add(n)
 classes={k:tuple(sorted(v)) for k,v in classes.items()}
 gpos=font['GPOS'].table; store=font['GDEF'].table.VarStore
 indices=[region_index(store,font_axis_tags(font),q) for q in REGIONS]
 base=len(store.VarData)<<16;rows=[]
 @lru_cache(None)
 def value(v):
  i=base+len(rows);rows.append(list(v))
  return buildValue({'XAdvance':0,'XAdvDevice':buildVarDevTable(i)})
 values={(classes[a],classes[b]):(value(d),None) for (a,b),d in PAIRS.items()}
 store.VarData.append(buildVarData(indices,rows))
 store.VarDataCount=len(store.VarData)
 sub=buildPairPosClassesSubtable(values,font.getReverseGlyphMap())
 look=buildLookup([sub],flags=8,table='GPOS',extension=True)
 lookup_idx=len(gpos.LookupList.Lookup)
 gpos.LookupList.Lookup.append(look);gpos.LookupList.LookupCount=len(gpos.LookupList.Lookup)
 for record in gpos.FeatureList.FeatureRecord:
  if record.FeatureTag=='kern':
   record.Feature.LookupListIndex.append(lookup_idx)
   record.Feature.LookupCount=len(record.Feature.LookupListIndex)
def main():
 from optical_width_rhythm import add_optical_width
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('baseline',type=Path);p.add_argument('output',type=Path)
 a=p.parse_args()
 if hashlib.sha256(a.baseline.read_bytes()).hexdigest() not in {
 'a012bfc9b4da6e997ce0b9486a43aadfb6a6a6d83385e78e0035afa0d81afda5',
 'dbeef53f5e13b42659204b5776e529a93f51c7ba5ed05a95434f77730c1ec5b5',
 }:p.error('use the reviewed 1.109 TTF or WOFF2 at ac8ebed')
 if a.output.resolve()==a.baseline.resolve() or a.output.suffix not in {'.ttf','.woff2'}:p.error('choose a separate TTF or WOFF2 output')
 f=TTFont(a.baseline);f.recalcTimestamp=False
 add_optical_width(f);space_adjust(f);pair_adjust(f)
 f.flavor='woff2' if a.output.suffix=='.woff2' else None;f.save(a.output)

if __name__=='__main__':main()
