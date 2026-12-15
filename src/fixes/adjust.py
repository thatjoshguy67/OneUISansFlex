# Keep breathing marks and circumflexes separate. Round tips in the
# space occupied by each accent, without scaling the underlying letters.
def band(j,which,lo,hi,**axes):
    idx=[i for k in which for i in rings(j)[k]]
    xy=points(j,**axes)
    _,b,_,t=bbox(xy,idx)
    delta(j,{i:(0,lo+(y-b)*(hi-lo)/(t-b)-y) for i,(x,y) in enumerate(xy) if i in idx},**axes)

def guides(j,k,regular,black,light=None):
    start=len(base["gvar"].variations[names[j]])
    band(j,k,*regular,ROND=1)
    band(j,k,*black,ROND=1,wght=1)
    if light is None:
        # Keep the existing hairline outline. Cancel the Regular offset.
        for v in list(base['gvar'].variations[names[j]])[start:]:
            if set(v.axes)=={'ROND'}:
                delta(j,{i:(-x,-y) for i,(x,y) in enumerate(v.coordinates[:-4])},wght=-1,ROND=1)
                break
    else:band(j,k,*light,ROND=1,wght=-1)
for j in (2172,2618):
    guides(j,[0],(743,891),(763,919),(749,882))
    guides(j,[1],(570,720),(573,734),(568,723))
for j in (2605,2606):
    guides(j,[0],(385,542),(358,529),(404,558))
    guides(j,[1],(568,721),(562,721),(583,721))
for j in (2172,2605,2606,2618):
    # Leave a little extra air before the stroke weight peaks.
    k=0 if j in (2172,2618) else 1
    shift(j,rings(j)[k],dy=8,GRAD=1)
    shift(j,rings(j)[1-k],dy=-4,GRAD=1)
    shift(j,rings(j)[k],dy=9,ROND=1)
# Diaeresis and tilde stacks and Vietnamese marks.
guides(2610,[2],(771,898),(772,929))
guides(1703,[0],(582,739),(584,739))
guides(1703,[1],(773,898),(778,929))
guides(1709,[0],(923,1056),(914,1059))
guides(1709,[1],(756,892),(747,877))
guides(1706,[1],(924,1056),(916,1062))
guides(1702,[0],(582,739),(582,742))
guides(2843,[2],(757,896),(754,879))
guides(2836,[0],(588,733),(582,741))
guides(2837,[0],(760,891),(753,891))
guides(2841,[1],(759,896),(754,895))
guides(2688,[0],(-234,-69),(-245,-47))
guides(683,[0],(784,939),(766,937))
guides(2824,[0],(-269,-148),(-289,-159))
guides(2824,[1],(-125,-6),(-132,-4))
guides(2717,[0],(591,732),(580,740))
guides(2717,[1],(758,889),(768,928))
for j in (2843,2835,2837,2841,683):
    shift(j,range(len(g[names[j]].coordinates)),dy=24,opsz=1)
for j in (2662,2722):
    shift(j,rings(j)[1],dy=14 if j==2662 else -14,wght=1,ROND=1)
shift(2619,rings(2619)[1],dx=12,wght=1,wdth=-1)
shift(2709,rings(2709)[1],dx=12,wght=1,wdth=-1)
# Side marks and punctuation with very short bearings.
for j in (2764,2849,2862):
    for k,idx in enumerate(rings(j)[:4]):
        x=bbox(points(j),idx)[0]
        compress(j,idx,fx=.93,dx=(1 if x>0 else -1)*(22 if abs(x)>320 or x<-380 else -7),wght=1,wdth=-1,ROND=1)
for j in (2845,2846):
    for k,idx in enumerate(rings(j)):
        shift(j,idx,dx=(1 if k==0 else -1)*(46 if j==2845 else 35),wdth=-1)
        shift(j,idx,dx=(1 if k==0 else -1)*17,wdth=-1,wght=1)
for j in (2760,781):
    for k in (0,1):
        shift(j,[k],dx=(1 if k==(0 if j==781 else 1) else -1)*13,wdth=-1,wght=1)
for k in (2,3):
    shift(2855,rings(2855)[k],dx=(1 if k==3 else -1)*16,wdth=-1,ROND=1)
for j in (388,390):
    shift(j,[1],dx=18,wght=1,wdth=-1)
for j in (196,197,198,201,202,203,478):
    shift(j,[0],dx=-11,wght=1,wdth=-1)
    shift(j,range(1,len(subs(j))),dx=9,wght=1,wdth=-1)
shift(199,[0],dx=-8,wght=1,wdth=-1)
shift(199,[2],dx=10,wght=1,wdth=-1)
for j in (1547,1560):
    shift(j,[1],dy=26,opsz=1)
    shift(j,[1],dy=12,wdth=-1)
for k,x in [(0,-20),(3,20)]:
    shift(3220,[k],dx=x,wght=1,wdth=-1)
# A crossbar and a small loop pulling away from the stem in Hairline.
shift(2036,range(15,22),dx=18,wght=-1,wdth=1)
shift(2163,range(32,36),dx=-17,wght=-1,wdth=1)
shift(2163,range(36,44),dx=17,wght=-1,wdth=1)
shift(2163,range(44,48),dx=-17,wght=-1,wdth=1)
shift(1357,range(43,51),dx=-10,dy=-3,wght=-1,wdth=-1)
shift(1357,range(59,65),dx=-3,dy=-10,wght=-1,wdth=-1)

# In the black master the 12 points of the inset counter start a
# quarter-turn earlier. Reindex at black, preserving the actual drawing.
# Keep its center tied to the bowl, without mixing the crossed handles
# into width, grade and optical-size corrections.
j=1306
idx=rings(j)[2]
from itertools import product
coords={}
for w,d,gr,it,op in product((0,-1,1),(0,-1,1),(0,-1,1),(0,1),(0,-1,1)):
    loc=(w,d,gr,it,op)
    xy=points(j,wght=w,wdth=d,GRAD=gr,ital=it,opsz=op)
    neutral=points(j,wght=w)
    cx,cy=[sum(z)/12 for z in zip(*(xy[i] for i in idx))]
    x0,y0=[sum(z)/12 for z in zip(*(neutral[i]for i in idx))]
    sx=(1+.16*d)*(1-.06*gr+.025*op)
    sy=1-.06*gr-.03*op
    row=[]
    for i in idx:
        x,y=neutral[32+(i-32+(3 if w==1 else 0))%12]
        dy=(y-y0)*sy
        row.extend([round(cx+(x-x0)*sx+it*dy*build.slope-xy[i][0]),round(cy+dy-xy[i][1])])
    coords[loc]=row
build.split_differences(coords,5)
for (w,d,gr,it,op),row in coords.items():
    if any(row):
        v=[(0,0)]*(len(g[names[j]].coordinates)+4)
        v[32:44]=list(zip(row[::2],row[1::2]))
        base['gvar'].variations[names[j]].append(TupleVariation(build.region((w,d,gr,it,0,op)),v))
        touched.add(j)

# Restore the intended overlap at the junctions of the fine diagonals.
for j in (678,1749,2209):
    shift(j,range(42,50),dx=7,dy=-3,wght=-1,GRAD=-1)
    shift(j,range(42,50),dx=5,dy=-2,wght=-1,ROND=1)
shift(1357,range(43,51),dx=-10,dy=-4,wght=-1,opsz=1)
shift(1357,range(59,65),dx=-4,dy=-10,wght=-1,opsz=1)

shift(1485,range(12,20),dx=-6,wght=-1,wdth=1)
shift(1485,range(28,36),dy=-10,wght=-1,wdth=1)
# Accents placed above tall capitals and phonetic side marks.
for j in (598,822):
    shift(j,[1],dy=22,opsz=1)
    shift(j,[1],dy=10,wght=1,ROND=1)
    shift(j,[1],dy=12,wght=1,GRAD=1)
for j in (2172,2618):
    shift(j,range(len(g[names[j]].coordinates)),dy=12,ROND=1)
    shift(j,rings(j)[1],dy=9,ROND=1,GRAD=-1)
shift(1702,rings(1702)[1],dy=8,wght=1,ROND=1)
shift(2709,rings(2709)[0],dx=-12,wght=1,wdth=-1)
for j in (2845,2846):
    for k,idx in enumerate(rings(j)):
        side=1 if k==0 else -1
        shift(j,idx,dx=side*(30 if j==2845 else 18),ROND=1)
        shift(j,idx,dx=side*(36 if j==2845 else 15),wght=1,wdth=1)
        shift(j,idx,dx=side*22,opsz=-1)
for k in (0,1):
    shift(2760,[k],dx=14 if k==1 else -14,wght=1,ROND=1)
for k in (2,3):
    shift(2855,rings(2855)[k],dx=(1 if k==3 else -1)*13,wght=1,ROND=1)
for k in (1,2):
    shift(2813,rings(2813)[k],dy=13 if k==1 else -13,wght=1,ROND=1)
# Local tip retreats on open hooks, cross-strokes and attached bars.
def pull(j,start,end,x,y,d=None,**extra):
    axes=dict(wght=1,ROND=1)
    axes.update(extra)
    axes={k:v for k,v in axes.items() if v}
    if d:axes['wdth']=d
    delta(j,{k:(x*min(1,(k-start+1)/3,(end-k)/3),y*min(1,(k-start+1)/3,(end-k)/3)) for k in range(start,end)},**axes)
pull(946,85,99,0,38)
pull(950,61,70,0,-37)
pull(950,92,99,0,-37)
pull(951,50,65,0,-30)
pull(953,11,26,-8,28)
pull(953,37,52,8,-28)
pull(959,26,42,-32,0)

pull(973,61,69,28,0,-1)
pull(973,83,89,28,0,-1)


pull(1440,12,26,-26,45,1)
shift(1440,range(14,24),dx=-5,dy=16,wdth=1,wght=1)
pull(1449,12,26,-12,47)
pull(1449,38,52,12,-47)
shift(1503,range(48,54),dx=-29,wght=1,ROND=1,wdth=-1)
shift(1503,range(84,89),dx=-29,wght=1,ROND=1,wdth=-1)
pull(976,46,61,34,0,-1,ROND=0)
# P and t share their crossbar in the source. Separate only the s.
pull(3038,47,62,-35,0)
shift(3038,range(82,135),dx=13,wght=1,ROND=1)
shift(3038,range(82,135),dx=15,wght=1,wdth=-1)
shift(3038,range(66,70),dx=-12,wght=1,wdth=-1)
shift(3038,range(78,82),dx=-12,wght=1,wdth=-1)
# Draw the short hook with a single smooth cap. The curve turns back
# before it can close onto the descender next to it.
for d in (0,-1,1):
    loc=dict(wght=1,ROND=1)
    if d:loc['wdth']=d
    xy=points(968,**loc)
    x=xy[69][0]-8
    lo=xy[53][1];hi=xy[66][1]
    ry=(hi-lo)*.5;cy=(lo+hi)*.5
    rx=min(ry,x-xy[86][0]-32)
    k=math.sqrt(2)-1
    desired={53:(x,lo),54:(x,lo),55:(x,lo),56:(x,lo),57:(x-k*rx,lo),
             58:(x-rx,cy-k*ry),59:(x-rx,cy),60:(x-rx,cy),
             61:(x-rx,cy+k*ry),62:(x-k*rx,hi),63:(x,hi),
             64:(x,hi),65:(x,hi),66:(x,hi),67:(x+6,hi)}
    delta(968,{i:(tx-xy[i][0],ty-xy[i][1])for i,(tx,ty)in desired.items()},**loc)
# Narrow the horizontal projection of the t foot at the two close joins.
for j,start in [(1399,9),(1321,78)]:
    for d in (0,-1,1):
        loc=dict(wght=1,ROND=1)
        if d:loc['wdth']=d
        xy=points(j,**loc);x=xy[start][0]
        cutoff=xy[50 if j==1399 else 52][0]-29
        end=xy[start+9][0]
        f=min(1,(cutoff-x)/(end-x))
        delta(j,{i:((max(0,xy[i][0]-x))*(f-1),0)for i in range(start+1,start+17)},**loc)
shift(1357,range(59,65),dx=-5,dy=-7,wght=-1,wdth=1)
shift(1357,range(43,51),dx=-7,dy=-3,wght=-1,wdth=1)
shift(388,[1],dx=8,wght=1,GRAD=1)
for k,idx in enumerate(rings(2845)):
    shift(2845,idx,dx=14 if not k else -14,wght=1,ROND=1)
for k,idx in enumerate(rings(2846)):
    shift(2846,idx,dx=35 if not k else -35,opsz=-1)
for k in (0,1):
    shift(2855,rings(2855)[k],dx=30 if not k else -30,wght=1,wdth=-1,ROND=1)
for k in (0,1):
    shift(2855,rings(2855)[k],dx=15 if not k else -15,wght=1,ROND=1)
shift(1595,rings(1595)[1],dx=-15,wght=1,ROND=1)
# Keep the slash distinct from the two dots in the commercial minus.
for k in (1,2):
    shift(2975,[k],dx=15 if k==1 else -15,wght=1,wdth=-1)
# Prevent the inner tip from touching the vertical in the narrow ligature.
compress(1528,rings(1528)[0],fx=.94,dx=-12,wght=1,wdth=-1,ROND=1)
compress(1528,rings(1528)[1],fx=.94,dx=12,wght=1,wdth=-1,ROND=1)
# Reserve space on either side of the slash through the narrow black a.
# The entire diagonal stays straight. Its endpoints move by the same
# amount as their adjacent quadratic controls.
shift(1285,range(4,8),dx=-16,wght=1,wdth=-1)
shift(1285,range(12,16),dx=16,wght=1,wdth=-1)
shift(1285,range(25,28),dx=9,wght=1,wdth=-1)
shift(1285,range(64,69),dx=-10,wght=1,wdth=-1)
