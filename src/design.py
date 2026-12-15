"""Outline and spacing decisions for the APP VF v1.000 topology.
All coordinates are in the source's 1000-unit em. No donor outlines.
"""
from functools import lru_cache

# Percentage of the available width change taken by each family.
WIDTH={}
for chars,amount in [('Iilj',.55),('ft',.77),('rJ',.80),('nuhpdbq',.88),
                     ('amn',.865),('s',.90),('OQ',1.06),('o',.99),
                     ('CGD',.99),('ec',.95),('US',.965),('Ww',1.04),
                     ('M',.945),('BPR',.92),('VvXYxy',.96)]:
    WIDTH.update(dict.fromkeys(chars,amount))
WIDTH.update(dotlessi=.55,uni0237=.55,one=.76,space=.76,nonbreakingspace=.76)
def model(font,adv,advance):
    glyf=font['glyf']
    chars={n:chr(c) for c,n in font.getBestCmap().items()}
    aliases={}
    for n in adv:
        gl=glyf[n]
        if gl.isComposite():
            for c in gl.components:
                if c.flags & 512:
                    aliases[n]=c.glyphName
                    break
    @lru_cache(None)
    def stretch(n,w,d):
        if not d:return 1.
        if n in aliases:return stretch(aliases[n],w,d)
        a=adv[n][0]
        amount=WIDTH.get(n,.62 if 0<a<285 else .825 if 0<a<410 else .94)
        if 0x2500<=ord(chars.get(n,' '))<=0x259f:amount=1.
        elif w==1 and d<0 and a:
            # Reserve more counter space for the heaviest master.
            amount-=.15 if n in ('m','e','a','g','s','B','eight') else .079
        if n in ('uniFB00','uniFB01','uniFB02','uniFB03','uniFB04'):
            parts=[c.glyphName for c in glyf[n].components if advance(c.glyphName,w)]
            return sum(round(advance(c,w)*stretch(c,w,d)) for c in parts)/advance(n,w)
        return 1+(-.20 if d<0 else .245)*amount
    @lru_cache(None)
    def padding(n,w,opt):
        if not opt or not adv[n][0]:return 0
        if n in aliases:return padding(aliases[n],w,opt)
        if 0x2500<=ord(chars.get(n,' '))<=0x259f:return 0
        if n in ('uniFB00','uniFB01','uniFB02','uniFB03','uniFB04'):
            return sum(padding(c.glyphName,w,opt)for c in glyf[n].components)
        if n=='space':return 34 if opt<0 else -22
        if opt<0:return 26 if w==1 else 32
        gl=glyf[n]
        # Leave enough room on tight pairs at display sizes.
        tight=min(getattr(gl,'xMin',0),adv[n][0]-getattr(gl,'xMax',adv[n][0]))
        return -min(12 if w==1 else 22,max(4,round(tight*.55)))
    return stretch,padding,chars

# Separate the left and right extrema into tangent line segments when
# condensed. At normal width the extra nodes collapse to zero length.
OVALS={'O':[(0,16),(16,32)],'zero':[(0,16),(16,32)],
       'o':[(0,16),(16,32)],'Q':[(8,24),(24,41)]}
def side_indices(n):
    if n not in OVALS:return ()
    return {'O':(0,8,22,30),'zero':(0,8,22,30),'o':(0,8,16,24),
            'Q':(15,23,31,39)}[n]
# Index of the right tangent and start of the 16-point counter ring.
COUNTERS={'g':(49,34),'o':(24,16),'O':(0,0),'Q':(23,8),'zero':(0,0),
          **dict.fromkeys('bdpq',(29,21))}
def counter(n,pts,w,d,i):
    # Give related letters the same turns while retaining their own
    # centres and stroke weights. Dimensions come from One UI Sans.
    right,lo=COUNTERS[n]
    def at(j):return lo+(right-lo+j)%16
    x0,x1=pts[at(8)][0],pts[right][0]
    y0,y1=pts[at(12)][1],pts[at(4)][1]
    cx,cy=(x0+x1)/2,(y0+y1)/2
    rx,ry=(x1-x0)/2,(y1-y0)/2
    # The descender lifts the floor of g. In the darkest cuts bring the
    # heights of the related openings closer without moving the baseline.
    if w>0 and n in ('o','g','b','d','p','q'):
        if n=='g':
            ry+=9 if d<0 else 6
        else:
            ry-=10 if d<0 else 6
            rx+=4 if d<0 else 2
    # Where there are two side nodes, limit the straight section to a
    # fraction of the counter, especially as heavier strokes close it up.
    straight=0.
    if d<0 and n in OVALS:
        straight=ry*({'o':.04,'O':.13,'Q':.13,'zero':.22}[n])
    # Each quarter turns through three quadratic controls. Apply a
    # small optical correction ahead of the final stem slant.
    a,b=.28,.75
    quadrant=[(1,0),(1,a),(b,b),(a,1)]
    for k in range(4):
        for j,(u,v) in enumerate(quadrant):
            y=(ry-straight)*v+(straight if v>0 else -straight if v<0 else 0)
            pts[at(4*k+j)]=(cx+rx*u-.05*i*y,cy+y)
        quadrant=[(-v,u) for u,v in quadrant]
    return straight

def oval(n,pts,w,d,i):
    split=side_indices(n)
    heights={'O':75,'zero':91,'o':46,'Q':75}
    flat=heights[n]*(1.14 if w==1 else 1.) if d<0 else 0
    amount={'O':1.,'Q':1.,'o':.83,'zero':.72}[n]
    # Balance the curved stroke against the stem angle. Shift the north
    # and south extrema inwards and stagger the two side tangencies.
    k=amount*({-1:22,0:32,1:38}[d])*i
    z=amount*({-1:17,0:28,1:34}[d])*i
    out=pts[:OVALS[n][0][0]]
    for lo,hi in OVALS[n]:
        if w>=0 and (d<0 or i) and lo==COUNTERS[n][1]:
            straight=counter(n,pts,w,d,i)
            for j in range(lo,hi):
                x,y=pts[j]
                if j in split:
                    first=1 if j==COUNTERS[n][0] else -1
                    for h in (-first*straight,first*straight):
                        out.append((x-.05*i*h,y+h))
                else:out.append((x,y))
            continue
        ring=pts[lo:hi]
        xmin,xmax=min(x for x,y in ring),max(x for x,y in ring)
        ymin,ymax=min(y for x,y in ring),max(y for x,y in ring)
        cx,cy=(xmin+xmax)/2,(ymin+ymax)/2
        for j in range(lo,hi):
            x,y=pts[j]
            nearx=abs(x-xmin)<1 or abs(x-xmax)<1
            neary=abs(y-ymin)<1 or abs(y-ymax)<1
            v=1 if y>cy else -1
            h=1 if x>cx else -1
            if j in split:
                first=1 if pts[j-1 if j>lo else hi-1][1]>cy else -1
                out.extend([(x,y+sign*flat-z*h) for sign in (first,-first)])
            else:
                t=abs(y-cy)/((ymax-ymin)/2)
                y+=v*(1-t)*flat
                if i:
                    x-=k*v*(1 if neary else 0 if nearx else .4)
                    y-=z*h*(1 if nearx else 0 if neary else .42)
                out.append((x,y))
    return out

# Stroke endpoints facing the white space in open forms. Move endpoint
# pairs together to keep the local stroke angle and ease adjoining curves.
APERTURES={
 'e':[(28,29,-9,-9)],'c':[(7,8,-8,10),(21,22,-8,-10)],
 'C':[(7,8,-10,13),(22,23,-10,-13)],'G':[(7,8,-9,10)],
 'a':[(6,7,7,10)],'g':[(27,28,9,-9)],
 'S':[(14,15,-8,9),(34,35,8,-9)],'s':[(14,15,-6,6),(34,35,6,-6)],
 'two':[(14,15,7,7)],'six':[(43,44,-8,8)],'nine':[(18,19,8,-8)],
}
def refine(n,pts,w,d,i,opt=0):
    if n in OVALS:return oval(n,pts,w,d,i)
    def push(indices,x=0,y=0):
        for j in indices:
            a,b=pts[j];pts[j]=(a+x,b+y)
    narrow=int(d<0)
    heavy=int(w>0)
    opened=narrow*(1+.28*heavy)+.32*i+(.87 if opt<0 else -.16 if opt>0 else 0)
    if opened:
        for a,b,x,y in APERTURES.get(n,()):
            push([a,b],x*opened,y*opened)
            push([a-1,(b+1)%len(pts)],x*opened*.50,y*opened*.50)
    # In the italic these displacements are applied before the stem shear.
    # Retain the width of vertical stems, while changing where bowls turn.
    lean=i*(.78 if narrow else 1.12 if d>0 else 1.)
    pinch=narrow*(1+.18*heavy)
    if n in ('n','h','m'):
        for off in ([0,8] if n=='m' else [0]):
            push([off+4],-4*lean,10*pinch+4*lean)
            push([off+5],-8*lean-4*pinch,5*pinch)
            push([off+6],-11*lean,0)
        u=9 if n=='m' else 0
        push([u+7],-2*lean,0)
        push([u+8,u+11],0,41*pinch-13*lean)
        push([u+12],0,17*pinch-5*lean)
        push([u+13,u+14],-10*lean,0)
        push([u+15],-6*lean,0)
        push([u+16],-4*lean,6*pinch)
        if n=='m':
            push([30],0,34*pinch-11*lean)
            push([31],0,16*pinch)
            push([32,33,34],-8*lean,0)
    elif n=='u':
        push([0,3],0,-34*pinch+14*lean)
        push([4],0,-12*pinch)
        push([5,6,7,18,19,20],10*lean,0)
        push([17],5*lean,-6*pinch-6*lean)
    elif n=='U':
        push([0,3],0,-48*pinch+20*lean)
        push([11,14],0,-48*pinch-20*lean)
        push([4,21],0,-21*pinch+10*lean)
        push([10,15],0,-21*pinch-10*lean)
        push([5,6,7,8,9,16,17,18,19,20],19*lean,0)
    elif n in ('b','p','d','q','g'):
        if n=='g' and narrow:
            # Keep the crown just above x-height. Lower the inner and outer
            # tangencies together so the top stroke holds its weight.
            drop=pts[13][1]-pts[18][1]-4
            push([12,13,14,36,37,38],0,-drop)
            push([11,15,35,39],0,-.5*drop)
            # At the condensed end, bring the terminal to the bowl's left
            # edge. Carry that change around both curves of the descender.
            reach=pts[9][0]-pts[27][0]+i*6
            for j,k,f in [(27,28,1),(26,29,.78),(25,30,.4),(24,31,.23),(23,32,.12)]:
                push([j,k],reach*f)
        left=n in ('d','q','g')
        side={'g':9,'d':0,'q':0,'p':10,'b':12}[n]
        inner=41 if n=='g' else 21 if left else 29
        for mid,start,end,up in [(side,0,21,1 if left else -1),
                                 (inner,34 if n=='g' else 21,50 if n=='g' else 37,-1 if left else 1)]:
            if mid==inner and w>=0 and (narrow or i):
                counter(n,pts,w,d,i)
                continue
            def at(k):return start+(mid+up*k-start)%(end-start)
            z=14*lean*(1 if left else -1)
            # Scale the side handles with the available height. The short
            # inner arc in a condensed black g folds with a fixed offset.
            bend=23*pinch
            if n=='g' and narrow:
                bend=(pts[mid+2*up][1]-pts[mid-2*up][1])*.028
            push([mid],0,z)
            for sign in [-1,1]:
                push([at(sign)],0,sign*bend+z)
                push([at(2*sign)],-5*lean*sign,z*.42)
                push([at(j*sign) for j in (3,4,5)],-14*lean*sign,0)
    elif n in ('e','c','C','G'):
        large=n in ('C','G')
        k=lean*(22 if large else 15)
        inner=21 if n=='e' else 15
        for j in ((0,) if n=='e' else (0,inner)):
            push([j],0,k)
            push([j+1],0,k+pinch*(30 if large else 21)*(1 if j==0 else -1))
            push([j+2],(-1 if j==0 else 1)*k*.46,k*.46)
        if n=='e':
            push([21,22],0,k)
            push([23],0,k-18*pinch)
            push([20],0,k+17*pinch)
            push([19,35],0,k*.45)
            push([34],k*.35,4*pinch)
            push([3,4,5,16,17,18],-k,0)
            push([24,25,26,31,32,33],k,0)
            push([6,15],-k*.43,-k*.5)
            push([7,8,14],0,10*pinch-k*.73)
            # Slightly thinner crossbar and a more open lower aperture.
            push([9,10],0,3*pinch+2*(opt<0))
            push([11,12],0,-2*pinch)
        else:
            push([3,4,5,10,11,12],-k,0)
            push([13],-k*.38,k*.5)
            push([14],0,k+22*pinch)
            push([18,19,20],k,0)
            if n!='G':
                t=26 if n=='C' else 25
                push([t-1,t,t+1],k,0)
                push([t+2],k*.4,k*.5)
                push([t+3],0,k-22*pinch)
            else:
                push([32,33,34],k,0)
                push([36],0,k-22*pinch)
    elif n in ('S','s'):
        k=lean*(17 if n=='S' else 12)
        push([9,10,11,17,18,19],-k,0)
        push([30,31,32,37,38,39],k,0)
        push([6,7,8,20,21,22],0,k*.7)
        push([0,1,27,28,29,40],0,-k*.7)
        push([3,4,24,25],0,2*pinch)
        push([12,13,14,15,16],-k*.38,-k*.22)
        push([33,34,35,36],k*.38,k*.22)
    elif n=='a':
        push([2,3,4,9,10,11],-11*lean,0)
        push([1,12],0,-6*lean)
        push([16,17,24,25,26,40],0,8*lean)
        push([27,28,29,36,37,38],7*lean,0)
        push([18,19,20,21,22,23],-5*lean,-3*pinch)
    return pts

# For the remaining curved outlines, find smooth north / south and east /
# west tangencies from the native on-curve points. Move both handles with
# the extremum so that joins stay tangent, including in non-Latin scripts.
def tangencies(gl):
    result=[]
    if gl.isComposite() or gl.numberOfContours<=0:return result
    lo=0
    for hi in gl.endPtsOfContours:
        for j in range(lo,hi+1):
            a=hi if j==lo else j-1;b=lo if j==hi else j+1
            if not gl.flags[j]&1 or gl.flags[a]&1 or gl.flags[b]&1:continue
            x,y=gl.coordinates[j]
            ax,ay=gl.coordinates[a];bx,by=gl.coordinates[b]
            a2=lo+(j-2-lo)%(hi-lo+1)
            b2=lo+(j+2-lo)%(hi-lo+1)
            u,v=gl.coordinates[a2];s,t=gl.coordinates[b2]
            if ay==y==by and (v-y)*(t-y)>0 and (ax-x)*(bx-x)<0:
                result.append(((a,j,b),0,1 if v>y else -1,min(abs(x-ax),abs(bx-x),88)))
            if ax==x==bx and (u-x)*(s-x)>0 and (ay-y)*(by-y)<0:
                result.append(((a,j,b),1,1 if u>x else -1,min(abs(y-ay),abs(by-y),88)))
        lo=hi+1
    return result

def balance(pts,handles,d):
    for ids,vertical,sign,r in handles:
        delta=sign*r*(.13 if d<0 else .18)
        for j in ids:
            x,y=pts[j]
            pts[j]=(x,y+delta) if vertical else (x+delta,y)
