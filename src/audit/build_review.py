"""Create a separate proof from 1.105 and the original outline masters."""
from pathlib import Path
import sys
import math
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import build_font as build
import round_corners
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.TupleVariation import TupleVariation

out=root/'audit'
base=TTFont(root/'OneUISansLab-VF.ttf',recalcTimestamp=False)
TT=TTFont(root/'OneUISansLab-VF.ttf')
assert '1.105' in base['name'].getDebugName(5)
regular_refine=build.refine
def refine(n,pts,w,d,i,opt):
    # The last point of the outer contour of six precedes its first
    # handle at index 13. The handle at zero belongs to the inner loop.
    first=pts[0]
    ans=regular_refine(n,pts,w,d,i,opt)
    if n=='six':
        x,y=ans[13]
        ans[13]=(x+ans[0][0]-first[0],y+ans[0][1]-first[1])
        ans[0]=first
    return ans

ordinary=round_corners.arc_points
hooks=('uni01B2','uni028B','uni1DB9')
def caps(n,points,flags,plan,radius):
    result=ordinary(n,points,flags,plan,radius,trim_both=True)
    if n not in hooks:return result
    # A full semicircle projects across the open side of these hooks.
    # Set the horizontal radius independently from the vertical one.
    y0,y1=points[13][1],points[20][1]
    ry=(y1-y0)/2
    x=min(points[12][0]-3,points[16][0]+ry*.67)
    tip=max(points[2][0]+min(42,ry*.65),points[16][0]-ry*.22,x-ry)
    rx=x-tip
    assert rx>0
    cy=(y0+y1)/2
    k=math.sqrt(2)-1
    # Points 1 and 2 each expanded by three. Replace the two rounded
    # corners on the hook, keeping tangent connections on both sides.
    result[22:30]=[(x,y0),(x-k*rx,y0),(tip,cy-k*ry),(tip,cy),
                   (tip,cy),(tip,cy+k*ry),(x-k*rx,y1),(x,y1)]
    for j in (19,20,21):result[j]=(max(x,points[j-6][0]),y0)
    for j in (30,31,32):result[j]=(max(x,points[j-12][0]),y1)
    return result

build.refine=refine
round_corners.arc_points=caps
import json
targets=json.loads((out/'review-list.json').read_text())
print(len(targets),'outlines with curved ends',flush=True)
def align_tips(n):
    # Optical size moves the two original endpoints independently. Where
    # a rounded terminal joins at a single tip, make both halves share
    # the same optical shift. Keep its two tangent handles parallel.
    glyph=build.glyf[n]
    xy=glyph.coordinates
    tuples=build.variations[n]
    # A ROND delta cancels the original gap, including its dependence
    # on all the other axes. Test each coefficient of that sum.
    deltas={tuple(sorted((k,t[1]) for k,t in v.axes.items())):v.coordinates
            for v in tuples if 'opsz' not in v.axes}
    keys={tuple(a for a in key if a[0]!='ROND') for key in deltas}
    def matches(j,key):
        x=y=0
        for k in (key,tuple(sorted(key+(('ROND',1),)))):
            row=xy if not k else deltas.get(k)
            if row is None:continue
            a,b=row[j:j+2]
            x+=a[0]-b[0];y+=a[1]-b[1]
        # The italic ae shears its upright tip after rounding the
        # deltas to font units. Ignore only that horizontal rounding.
        if n=='ae' and ('ital',1) in key and abs(x)<=2:return y==0
        return x==y==0
    pairs=[j for j in range(3,len(xy)-4) if xy[j]!=xy[j+1] and
           xy[j]==xy[j-3] and xy[j+1]==xy[j+4] and all(matches(j,k) for k in keys)]
    for v in list(tuples):
        if 'opsz' not in v.axes:continue
        adjust=[(0,0)]*len(v.coordinates)
        for j in pairs:
            a,b=v.coordinates[j:j+2]
            center=tuple(round((x+y)/2) for x,y in zip(a,b))
            for k in range(j-1,j+3):
                adjust[k]=tuple(x-y for x,y in zip(center,v.coordinates[k]))
        if any(x or y for x,y in adjust):
            tuples.append(TupleVariation(dict(v.axes,ROND=(0,1,1)),adjust))

for n in targets:
    build.outlines(n)
    if build.variations[n]!=TT['gvar'].variations[n]:align_tips(n)
    assert build.glyf[n].coordinates==base['glyf'][n].coordinates
    assert build.glyf[n].endPtsOfContours==base['glyf'][n].endPtsOfContours
    base['gvar'].variations[n]=build.variations[n]

# Keep the paired dots round, with space between them even in Black
# Condensed. Preserve their combined centre and the text advance.
n='uni0308'
gl=base['glyf'][n]
from fontTools.varLib.models import supportScalar
region=build.region((1,-1))
xy=gl.coordinates.copy()
for t in base['gvar'].variations[n]:
    if supportScalar(dict(wght=1,wdth=-1),t.axes):
        for j,(dx,dy) in enumerate(t.coordinates[:-4]):
            x,y=xy[j];xy[j]=x+dx,y+dy
delta=[]
for start,offset in [(0,-4),(12,4)]:
    ring=xy[start:start+12]
    xs,ys=zip(*ring)
    cx=(min(xs)+max(xs))/2;cy=(min(ys)+max(ys))/2
    delta.extend((round(.135*(cx-x))+offset,round(.135*(cy-y)))for x,y in ring)
base['gvar'].variations[n].append(TupleVariation(region,delta+[(0,0)]*4))
for idx,txt in [(3,'1.106;LAB;OneUISansLab-Regular'),(5,'Version 1.106; Review proof')]:
    base['name'].setName(txt,idx,3,1,0x409)
base['head'].fontRevision=1.106
changed=[n for n in targets if base['gvar'].variations[n]!=TT['gvar'].variations[n]]+['uni0308']
(out/'changed.json').write_text(json.dumps(changed,indent=1))
print(len(changed),'changed glyphs',flush=True)
base.save(out/'OneUISansLab-VF.ttf')
print('Saved TTF',flush=True)
if __import__('os').getenv('PROOF_ONLY'):sys.exit()
web=TTFont(out/'OneUISansLab-VF.ttf',recalcTimestamp=False)
web.flavor='woff2'
web.save(out/'OneUISansLab-VF.woff2')
print('Saved WOFF2')
