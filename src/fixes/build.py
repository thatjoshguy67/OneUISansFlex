"""Targeted changes to the 1.106 variable outlines. Run in project root."""
from cases import *
from terminals import TAILS, CURVES, STRAIGHT, apply_terminals
import sys,math
from fontTools.ttLib.tables.TupleVariation import TupleVariation
sys.path.insert(0,str(Path.cwd()))
import build_font as build
import round_corners
from fontTools.varLib.models import supportScalar
touched=set()
def delta(j,deltas,**axes):
    name=names[j]
    reg={key:(min(0,val),val,max(0,val)) for key,val in axes.items()}
    gl=g[name];count=len(gl.components) if gl.isComposite() else len(gl.coordinates)
    vec=[(0,0)]*(count+4)
    for i,(x,y) in deltas.items():
        assert 0<=i<count
        vec[i]=(round(x),round(y))
    if not any(x or y for x,y in vec):return
    base['gvar'].variations[name].append(TupleVariation(reg,vec))
    touched.add(j)
    if not axes.get('ital') and any(y for x,y in vec):
        delta(j,{i:(y*build.slope,0)for i,(x,y)in deltas.items()},**axes,ital=1)
def shift(j,idx,dx=0,dy=0,**axes):
    delta(j,{i:(dx,dy) for i in idx},**axes)
def points(j,**axes):
    n=names[j]
    gl=g[n]
    xy=[(c.x,c.y) for c in gl.components] if gl.isComposite() else list(gl.coordinates)
    for v in base['gvar'].variations[n]:
        k=supportScalar(axes,v.axes)
        if k:xy=[(x+dx*k,y+dy*k)for (x,y),(dx,dy)in zip(xy,v.coordinates)]
    return xy
def rings(j):
    ends=[-1]+list(g[names[j]].endPtsOfContours)
    return [range(x+1,y+1)for x,y in zip(ends,ends[1:])]
def bbox(xy,idx):
    xs,ys=zip(*(xy[i]for i in idx))
    return min(xs),min(ys),max(xs),max(ys)
def compress(j,r,fx=1,fy=1,dx=0,dy=0,**axes):
    xy=points(j,**axes);lo,b,hi,t=bbox(xy,r)
    delta(j,{i:((xy[i][0]-(lo+hi)/2)*(fx-1)+dx,(xy[i][1]-(b+t)/2)*(fy-1)+dy) for i in r},**axes)

# Paired shoulders of curved terminals need a common cutback. Use the
# same method as the revised e, including at display optical sizes.
original=round_corners.arc_points
round_corners.arc_points=lambda *args:original(*args,trim_both=True)
def curves(j):
    n=names[j];build.outlines(n)
    assert g[n].coordinates==build.glyf[n].coordinates
    assert g[n].endPtsOfContours==build.glyf[n].endPtsOfContours
    if base['gvar'].variations[n]==build.variations[n]:return
    base['gvar'].variations[n]=build.variations[n]
    touched.add(j)
    orig=g[n].coordinates
    rounded=points(j,ROND=1)
    tips=[i for i in range(3,len(orig)-4) if orig[i]!=orig[i+1] and orig[i-3]==orig[i] and orig[i+1]==orig[i+4] and rounded[i]==rounded[i+1]]
    for v in list(base['gvar'].variations[n]):
        if 'opsz' not in v.axes:continue
        correction={}
        for i in tips:
            a,b=v.coordinates[i:i+2]
            cx,cy=[round((x+y)/2)for x,y in zip(a,b)]
            for h in range(i-1,i+3):
                x,y=v.coordinates[h];correction[h]=(cx-x,cy-y)
        delta(j,correction,**{k:v[1] for k,v in v.axes.items()},ROND=1)
for j in [204,225,534,569,839,857,904,905,907,910,911,944,946,947,950,951,953,954,959,968,973,976,986,1320,1321,1331,1333,1335,1337,1339,1399,1440,1449,1458,1484,1487,1500,1501,1503,1528,1534,1925,2017,3018]:
    curves(j)
# TUNING
exec(compile((p/'adjust.py').read_text(),'fixes/adjust.py','exec'))
# Keep the 1.108 outlines for the playground's before/after comparison.
original_tails = {name: list(base['gvar'].variations[name]) for name in TAILS}
apply_terminals(base,build,TAILS,{},reference=True)
touched.update(names.index(name) for name in TAILS)
for key,txt in [(3,'1.108;LAB;OneUISansLab-Regular'),(5,'Version 1.108; Rounded numerals')]:
    base['name'].setName(txt,key,3,1,0x409)
base['head'].fontRevision=1.108
base.flavor='woff2'
base.save(p/'previous.woff2')
base.flavor=None

# Fit the final and intermediate cuts from the original contours.
for name, original in original_tails.items():
    base['gvar'].variations[name] = original
apply_terminals(base,build,{**TAILS, **CURVES},STRAIGHT)
# Keep the upper-left counter of the full-size nine from pinching at
# light weights, particularly wide, negative-grade italic instances.
# All supports are zero from the regular weight onward. Do not change the
# outside contour, neighboring points, the numeral's advance, or its tail.
nine = names.index('nine')
assert len(g['nine'].coordinates) == 57 and list(g['nine'].endPtsOfContours) == [12, 56]
for patch, region in (
    ({4: (9, 0), 5: (0, -6)}, {'wght': -1}),
    ({4: (5, 0), 5: (0, -3)}, {'wght': -1, 'wdth': 1}),
    ({4: (2, 0), 5: (0, -3)}, {'wght': -1, 'GRAD': -1}),
    ({5: (-2, 0)}, {'wght': -1, 'ital': 1}),
):
    # Use the measured horizontal shear compensation once rather than
    # rounding a small independent compensation for each support.
    vector = [(0, 0)] * (len(g['nine'].coordinates) + 4)
    for point, movement in patch.items():
        vector[point] = movement
    support = {tag: (min(0, value), value, max(0, value))
               for tag, value in region.items()}
    base['gvar'].variations['nine'].append(TupleVariation(support, vector))
touched.add(nine)
# Keep adjacent curves flowing into rounded ends at the weight/width/italic
# extremes. These are manual control-point indices for the 1.000 topology,
# tuned on rendered 1.109 outlines. Only off-curve controls are adjusted
# here, with zero influence on a default-width or upright instance.
wide_rounded_joins = (
    ('uni1D94', 33, 11, -3),
    ('uni025C', 19, 11, -2),
    ('uni025D', 19, 12, -2),
    ('uni046F', 26, 14, -1),
    ('uni0505', 11, 11, -2),
    ('uni0507', 11, 13, -2),
    ('uniA685', 19, 14, -2),
    ('uni2091', 40, -12, 4),
    ('uni2094', 40, 13, -4),
)
narrow_rounded_joins = (
    ('uni1D94', 33, 10, -1),
    ('uni025C', 19, 10, -1),
    ('uni025D', 19, 11, 0),
    ('uni046F', 26, 12, 1),
    ('uni0505', 11, 10, 0),
    ('uni0507', 11, 10, 0),
    ('uniA685', 19, 12, 3),
    ('uni2091', 40, -13, 0),
    ('uni2094', 40, 14, 0),
    ('uni1D93', 25, 5, 4),
    ('glyph02845', 4, 2, 9),
    ('glyph02846', 4, 1, 9),
    ('glyph02848', 52, -2, -9),
    ('glyph02849', 97, -1, 3),
    ('uni2E14', 21, -6, 1),
    ('uni2E15', 21, 6, -1),
    ('u1F16A', 88, -5, 2),
    ('glyph02845', 35, -1, -9),
    ('glyph02846', 35, -1, -9),
    ('glyph02848', 83, -1, -9),
    ('uni1ABC', 11, 0, -2),
    ('glyph02845', 8, 3, 6),
    ('glyph02846', 8, 3, 6),
    ('glyph02848', 8, 1, 7),
    ('glyph02848', 4, 3, 7),
)
for width, joins in ((1, wide_rounded_joins), (-1, narrow_rounded_joins)):
    for name, point, dx, dy in joins:
        assert not (g[name].flags[point] & 1), (name, point)
        delta(names.index(name), {point: (dx, dy)},
              wght=1, wdth=width, ital=1, ROND=1)
# The rounded join on U+AB44 can double back horizontally at heavy
# condensed settings even without italic. Put the three points in order.
assert list(g['uniAB44'].endPtsOfContours) == [15, 31, 47, 88]
delta(names.index('uniAB44'), {52: (3, 0), 53: (11, 0), 54: (-16, 0)},
      wght=1, wdth=-1, ROND=1)
touched.update(names.index(name) for name in CURVES.keys() | STRAIGHT.keys())
changed=[names[j] for j in sorted(touched)]
(p/'changed.json').write_text(json.dumps(changed,indent=1))
def affected(j):return j in touched or any(affected(c) for c in subs(j))
active=[]
for j,row in enumerate(meta):
    row[3]=int(affected(j))
    if row[3]:active.append(j)
print(len(changed),'direct changes',len(active),'total',flush=True)
(p/'metadata.json').write_text(json.dumps(meta))
(p/'active.txt').write_text(' '.join(map(str,active)))
(p/'test.txt').write_text(' '.join(map(str,sorted(set(active)|set(ids)))))
for key,txt in [(3,'1.109;LAB;OneUISansLab-Regular'),(5,'Version 1.109; Rounded numerals')]:
    base['name'].setName(txt,key,3,1,0x409)
base['head'].fontRevision=1.109
base.save(p/'temp.ttf')
(p/'temp.ttf').replace(p/file)