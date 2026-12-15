"""Topology-compatible corner treatment for the ROND axis."""
from math import hypot, sqrt

def corner_map(flags, ends, points):
    # Use one point plan for all masters. Clockwise convex corners face out
    # of the ink. Leave concave joins and smooth tangencies alone.
    plan={}
    lo=0
    for hi in ends:
        for j in range(lo,hi+1):
            if not flags[j]&1:continue
            a=j-1 if j>lo else hi
            b=j+1 if j<hi else lo
            x,y=points[j]
            u,v=points[a][0]-x,points[a][1]-y
            s,t=points[b][0]-x,points[b][1]-y
            if u*t-v*s>0 and u*s+v*t>-.92*hypot(u,v)*hypot(s,t):
                plan[j]=(a,b,lo,hi)
        lo=hi+1
    return plan

def arc_points(name,points,flags,plan,radius,*,trim_both=False):
    # Travel equal distances along the two tangents. The turn angle sets
    # the cutback for a given radius. Adjacent cuts share the available edge.
    cuts={}
    move={}
    for j,(a,b,lo,hi) in plan.items():
        x,y=points[j]
        ux,uy=points[a][0]-x,points[a][1]-y
        vx,vy=points[b][0]-x,points[b][1]-y
        lu,lv=hypot(ux,uy),hypot(vx,vy)
        if not lu*lv or ux*vy<=uy*vx:continue
        cos=(ux*vx+uy*vy)/(lu*lv)
        if cos<-.97:continue
        offset=radius*sqrt((1+cos)/max(.001,1-cos))
        # Don't cross a neighbouring control. For short, almost flat end
        # curves the first handle can slide towards the following handle.
        handles=[]
        for k,length,sign in ((a,lu,-1),(b,lv,1)):
            limit=length
            if not flags[k]&1:
                nxt=k+sign
                if nxt<lo:nxt=hi
                if nxt>hi:nxt=lo
                dx,dy=points[nxt][0]-x,points[nxt][1]-y
                if not flags[nxt]&1 and hypot(dx,dy)>length:
                    limit=max(length,.78*hypot(dx,dy))
                    handles.append((k,nxt,length))
            offset=min(offset,.99*limit)
        cuts[j]=[offset,a,b,lu,lv,1/(1+sqrt(max(0,(1-cos)*.5))),handles]
    for j,cut in cuts.items():
        adjacent=cut[2]
        if adjacent in cuts:
            pair=cuts[adjacent]
            if pair[1]==j and cut[0]+pair[0]>cut[4]:
                scale=cut[4]/(cut[0]+pair[0])
                cut[0]*=scale;pair[0]*=scale
    arcs={}
    for j,(d,a,b,lu,lv,k,handles) in cuts.items():
        x,y=points[j]
        for h,nxt,length in handles:
            if d>.65*length:
                tx,ty=points[nxt]
                mx,my=points[h]
                t=min(.94,(d-.65*length)/max(1,hypot(tx-mx,ty)*.88))
                move[h]=(mx+t*(tx-mx),my+t*(ty-my))
        def trim(h,length):
            hx,hy=move.get(h,points[h])
            if h in move:length=hypot(hx-x,hy-y)
            factor=min(1,d/max(length,.01))
            return ((hx-x)*factor,(hy-y)*factor)
        u,v=trim(a,lu);s,t=trim(b,lv)
        arcs[j]=[(x+u,y+v),(x+u*k,y+v*k),(x+s*k,y+t*k),(x+s,y+t)]
    # At the end of a curved stroke, join the two sides with a single
    # smooth cap. Trim each shoulder along its own quadratic, then match
    # those tangents at the start and end of the four short cap segments.
    short_ends={'f':(11,12,8,15),'t':(9,10,6,13),'uni0237':(6,7,3,10),
                'J':(15,0,12,3),'r':(10,11,7,13),'y':(18,0,15,3)}
    for j,(prev,b,lo,hi) in plan.items():
        if b not in arcs or j not in arcs or plan[b][0]!=j:continue
        after=plan[b][1]
        if flags[prev]&1 or flags[after]&1:continue
        def wrap(z):return lo+(z-lo)%(hi+1-lo)
        p,q=points[j],points[b]
        if name in short_ends and short_ends[name][:2]==(j,b):
            # f, r, t, j, y and J have a very short, nearly horizontal
            # last curve. Keep the shoulder monotonic as the tip retreats.
            _,_,l,r=short_ends[name]
            direction=1 if p[1]>q[1] else -1
            ya,yb=points[l][1],points[r][1]
            reach=abs(ya-yb)*.41
            xc=(p[0]+q[0])/2-direction*reach
            for first,last,side,y in [(j,l,-1,ya),(b,r,1,yb)]:
                for k in range(1,abs(last-first)+1):
                    h=first+side*k
                    xx=points[h][0]
                    move[h]=(xc-direction*max(0,direction*(xc-xx)),y)
                h=last+side
                if not flags[h]&1:
                    xx,yy=points[h]
                    move[h]=(xc-direction*max(3,direction*(xc-xx)),yy)
            A,B=(xc,ya),(xc,yb)
            ta=tb=(direction,0)
        else:
            if (flags[wrap(prev-1)]&1 or flags[wrap(after+1)]&1
                or not 12<hypot(p[0]-q[0],p[1]-q[1])<2.75*radius):continue
            # Both shoulders use the original stroke width. Inside shoulder
            # the second endpoint is q, so calculating p-q there gives zero.
            d=.86*min(radius,hypot(p[0]-q[0],p[1]-q[1])/2)
            def shoulder(p,h,k,cut):
                x,y=p
                hx,hy=points[h]
                kx,ky=points[wrap(k)]
                mx,my=(hx+kx)/2,(hy+ky)/2
                t=min(.86,cut/max(1,2*hypot(hx-x,hy-y)))
                for _ in range(3):
                    u,v=(2-t)*(hx-x)+t*(mx-hx),(2-t)*(hy-y)+t*(my-hy)
                    t=min(.91,cut/max(1,hypot(u,v)))
                px,py=x+t*u,y+t*v
                cx,cy=hx+t*(mx-hx),hy+t*(my-hy)
                move[h]=(cx,cy)
                length=max(.01,hypot(px-cx,py-cy))
                return (px,py),((px-cx)/length,(py-cy)/length)
            A,ta=shoulder(p,prev,prev-1,d)
            # Keep the original 1.105 generator reproducible by default.
            B,tb=shoulder(q,after,after+1,d if trim_both else 0)
        dx,dy=(B[0]-A[0])/2,(B[1]-A[1])/2
        tip=(A[0]+dx-dy,A[1]+dy+dx)
        length=.41421356*hypot(dx,dy)
        arcs[j]=[A,(A[0]+length*ta[0],A[1]+length*ta[1]),
                 (tip[0]-.41421356*dx,tip[1]-.41421356*dy),tip]
        arcs[b]=[tip,(tip[0]+.41421356*dx,tip[1]+.41421356*dy),
                 (B[0]+length*tb[0],B[1]+length*tb[1]),B]
    return [pt for j,p in enumerate(points) for pt in (arcs.get(j) or [move.get(j,p)]*(4 if j in plan else 1))]

def rounded_rows(name,glyph,rows,origin,slope):
    flags=glyph.flags
    def xy(row):return list(zip(row[:-8:2],row[1:-8:2]))
    plan=corner_map(flags,glyph.endPtsOfContours,xy(rows[origin]))
    if not plan:return
    # Replace the vertex by two joined quadratic arcs, both collapsed
    # to the old vertex when ROND is zero. Preserve contour overlap flags.
    newflags=bytearray()
    for j,f in enumerate(flags):
        newflags.append(f)
        if j in plan:newflags.extend([0,0,1])
    glyph.endPtsOfContours=[end+3*sum(k<=end for k in plan) for end in glyph.endPtsOfContours]
    glyph.flags=newflags
    deltas={}
    for loc,values in rows.items():
        w,d,g,i=loc
        pts=xy(values)
        expanded=[p for j,p in enumerate(pts) for _ in range(4 if j in plan else 1)]
        rows[loc]=[v for pair in expanded for v in pair]+values[-8:]
        if i and name not in ('f','a','c','e','s','S','C','G','g','six','nine','two','n','h','m','u','U','b','d','p','q'):
            # Shear the same radii in the italic, preserving the stroke.
            delta=deltas[w,d,g,0]
            deltas[loc]=[v for dx,dy in zip(delta[::2],delta[1::2]) for v in (dx+round(slope*dy),dy)]
            continue
        radius=({-1:17,0:48,1:94}[w]+({-1:4,0:9,1:10}[w]*min(g,0)+{ -1:8,0:9,1:4}[w]*max(g,0)))
        # Round the optically adjusted shapes in upright coordinates.
        shape=[(x-i*round(slope*(y-265)),y) for x,y in pts] if i else pts
        rounded=arc_points(name,shape,flags,plan,radius)
        if i:rounded=[(x+round(slope*(y-265)),y) for x,y in rounded]
        deltas[loc]=[v for (x,y),(tx,ty) in zip(expanded,rounded) for v in (round(tx)-x,round(ty)-y)]
    glyph.coordinates=type(glyph.coordinates)(xy(rows[origin]))
    return deltas,plan
