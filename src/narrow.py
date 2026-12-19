"""Reconstruct the narrow shoulders on the 1.115 split contours."""
from itertools import product
from math import pi, tan, radians, cos, sin
from fontTools.ttLib.tables.TupleVariation import TupleVariation

# The shoulder starts at a horizontal tangent and ends at a vertical
# tangent, or the reverse. The controls describe an elliptical quadrant.
def arc(p, start, end, vertical=False, contour=None):
    ids = list(range(start+1, end))
    if end < start:
        lo, hi = contour
        ids = list(range(start+1, hi+1)) + list(range(lo, end))
    assert len(ids) in (1,2,3), (start,end)
    a,b = p[start], p[end]
    corner = complex(a.real,b.imag) if vertical else complex(b.real,a.imag)
    if len(ids)==1:
        p[ids[0]] = corner
        return
    k = tan(pi/(4*len(ids)))
    p[ids[0]] = a+(corner-a)*k
    p[ids[-1]] = b+(corner-b)*k
    if len(ids)==3:
        p[ids[1]] = corner+(a+b-2*corner)*k


def level(p, y, *indices):
    for i in indices:
        p[i] = complex(p[i].real,y)


def cut(p, j, u, v, left, right, height, rounded, contour=None):
    """A horizontal face between concentric curves, with an optional cap."""
    a,b = complex(left,height), complex(right,height)
    if rounded:
        radius = (a-b)*.5
        t = (a+b)*.5 - 1j*radius
        k = tan(pi/8)*radius
        points = [a,a-1j*k,t+k,t,t,t-k,b-1j*k,b]
    else:
        points = [a]*4+[b]*4
    p[j:j+8] = points
    arc(p,u,j)
    arc(p,j+7,v,True,contour)


def ring(p, outer, inner, upper, lower, contours):
    # Pair both walls, keeping identical tangent heights through each turn.
    for i in outer:
        level(p,upper if p[i].imag > (upper+lower)/2 else lower,i)
    for i in inner:
        level(p,upper if p[i].imag > (upper+lower)/2 else lower,i)
    for lo,hi,knots in contours:
        for a,b in zip(knots,knots[1:]+knots[:1]):
            distance = (b-a)%(hi-lo+1)
            if distance>1:
                arc(p,a,b,a in outer or a in inner,(lo,hi))


# Counter and outer contour both wrap at different points in nine.
NINE = [(i+8)%17 for i in range(17)] + [17+(i-17+14)%51 for i in range(17,68)]


def six(p, rounded):
    # A continuous spine carries the lower bowl. Both sides of the bowl
    # share a baseline turn. Bury the joining stroke inside the spine.
    l,r = p[52].real,p[43].real
    ir = p[0].real
    il = l+(r-ir)
    x = (l+r)/2
    bottom, top = p[48].imag, p[56].imag
    rad = (r-l)*.5
    low = bottom+rad+6
    high = top-rad-6
    p[19] = p[20] = complex(x,p[19].imag)
    p[56] = p[57] = complex(x,top)
    p[48] = p[49] = complex(x,bottom)
    p[13] = p[14] = complex(x,p[13].imag)
    p[52], p[53] = complex(l,low),complex(l,high)
    p[23] = complex(il,high)
    p[24] = complex(il,p[38].imag+4)
    p[44] = complex(r,low)
    p[0] = complex(ir,low)
    p[10] = complex(il,low)
    crest = p[38].imag
    # Turn into the bowl along a shallow fillet. The inner edge never
    # doubles back on itself or meets the outer edge at a knife point.
    reach = (x-il)*.34
    p[25] = complex(il,crest-10)
    p[26] = complex(il,crest-20)
    p[27:35] = [complex(il+reach*.32,crest-20)]*8
    p[35] = complex(il+reach*.56,crest-20)
    p[36] = complex(il+reach,crest-9)
    p[37] = complex(x-reach,crest)
    p[38] = p[39] = complex(x+6,crest)
    p[4] = p[5] = complex(x,p[4].imag)
    h = crest-rad-3
    p[9],p[1],p[43] = complex(il,h),complex(ir,h),complex(r,h)
    for a,b,vertical in ((1,4,True),(5,9,False),(10,13,True),(14,0,False),
                         (20,23,False),(39,43,False),(44,48,True),(49,52,False),(53,56,True)):
        arc(p,a,b,vertical,(0,16))
    cut(p,60,57,19,r-2,ir-2,high+(12 if rounded else -13),rounded,(17,67))


def spine(p,upper):
    # The diagonal connects two circular turns. The outer and inner
    # curves share their centers, so the light cut never flares out.
    top, bottom = p[8].real,p[39].real
    thickness = ((p[32].real-top)+(bottom-p[1].real))/2
    theta = radians(34 if upper else 31)
    angle = pi/2-theta
    radius = .49*(bottom-top-thickness)
    reach = (bottom-top-thickness-2*radius)*tan(theta)+2*radius/cos(theta)
    center = 356 if upper else 254
    x = (top+bottom)*.5
    turn = complex(sin(theta),cos(theta))
    along = complex(cos(theta),-sin(theta))
    for side, indices in ((1,(8,7,6,5,32,33,34,35)),(-1,(39,38,37,36,1,2,3,4))):
        pivot = complex(x+side*((thickness*.5+radius)-(bottom-top)*.5),
                        center+side*reach*.5)
        for offset, width in ((0,radius+thickness/2),(4,radius-thickness/2)):
            a,b,c,d = indices[offset:offset+4]
            k = side*width*tan(angle/4)
            p[a] = pivot-side*width
            p[b] = p[a]-1j*k
            p[d] = pivot-side*width*turn
            p[c] = p[d]-k*along


def family(name,p,rnd):
    if name in ('C','G'):
        h = p[5].imag-151
        l = p[29].imag+81
        level(p,h,1,24)
        level(p,l,0,25)
        arc(p,1,5,True)
        arc(p,20,24)
        arc(p,25,29,True)
        arc(p,44 if name=='C' else 60,0,False,(0,len(p)-1))
        right=2*p[5].real-p[0].real-10
        inside=right-(p[24]-p[1]).real
        cut(p,9,6,19,right,inside,h+(8 if rnd else -22),rnd)
        if name=='C':
            cut(p,33,30,43,inside,right,l+(-8 if rnd else 22),rnd)
        else:
            level(p,l,34,55)
            arc(p,30,34)
            arc(p,55,59,True)
    elif name=='D':
        level(p,536,1,25)
        level(p,175,0,26)
        for a,b,vert,limits in ((1,4,1,None),(7,0,0,(0,9)),(21,25,0,None),(26,12,1,(10,27))):
            arc(p,a,b,vert,limits)
    elif name=='U':
        level(p,132,0,9,18,27)
        for a,b,vert in ((9,13,1),(14,18,0),(27,31,1),(32,0,0)):
            arc(p,a,b,vert,(0,35))
    elif name in 'bdpq':
        left = name in 'bp'
        if left:
            # The ascender and descender share the same two shoulders.
            a = 26 if name=='b' else 18
            outer = (a,a+5,a+6,a+10)
            start,end = a-10,a+13
            sign = 1
            side = p[48].real
            high,low = p[a].imag-124,p[a+10].imag+124
            level(p,high,outer[1])
            level(p,low,outer[2])
            arc(p,a+1,a+5)
            arc(p,a+6,a+10,True)
        else:
            outer = (5,1,0,43)
            start,end = 9,33
            sign = -1
            side = p[59].real
            high,low = p[5].imag-124,p[43].imag+124
            level(p,high,1)
            level(p,low,0)
            arc(p,1,5,True)
            arc(p,44,0,False,(0,47))
        for index in range(8):
            p[start+index]=complex(side-sign*(7 if (index>=4)==left else 0),p[outer[0]].imag-62)
            p[end+index]=complex(side-sign*(7 if (index<4)==left else 0),p[outer[3]].imag+62)
        for top,index in ((True,outer[0]),(False,outer[3])):
            y = p[index].imag
            near = complex(side+sign*19,y+(-4 if top else 4))
            far = complex(side+sign*44,y)
            if top==left:
                p[index-2:index]=[near,far]
            else:
                p[index+2:index+4]=[far,near]
        level(p,high,48,59)
        level(p,low,49,58)
        for a,b,vert in ((49,53,1),(54,58,0),(59,63,1),(64,48,0)):
            arc(p,a,b,vert,(48,67))
    elif name in 'hnm':
        # Shorten the entry into the arch, keeping the crown tangent flat.
        top = p[19 if name=='m' else 18].imag
        level(p,top-72,*range(8,16))
        side = p[8].real
        p[16]=complex(side+4,top-20)
        p[17]=complex(side+32,top)
        if name=='m':
            p[18]=complex(p[19].real-11,top)
            level(p,top-108,37,46,54,63,71)
            level(p,top-90,*range(23,31))
            p[21]=complex(p[20].real+46,top)
            p[22]=complex(p[23].real-12,top-23)
            p[31]=complex(p[30].real+31,top)
            p[32]=complex(p[33].real-25,top)
            for a,b,vert in ((34,37,0),(46,49,1),(50,54,0),(63,66,1),(67,71,0)):
                arc(p,a,b,vert)
        else:
            level(p,top-119,21,30,38)
            arc(p,19,21)
            arc(p,30,33,True)
            arc(p,34,38)
    elif name=='u':
        level(p,p[44].imag+119,0,9,17)
        arc(p,9,12,True)
        arc(p,13,17)
        arc(p,45,0,False,(0,47))
        level(p,p[44].imag+72,*range(34,42))
        p[42]=complex(p[34].real-8,p[44].imag+17)
        p[43]=complex(p[44].real+28,p[44].imag)


def design(name,p,rnd):
    family(name,p,rnd)
    if name == 'l':
        # Match the thickness of the two straight stems to the o beside
        # them. Preserve the sidebearings symmetrically and the tip centers.
        center = (p[0].real+p[7].real)/2
        for i,z in enumerate(p):
            p[i] = complex(center+.82*(z.real-center),z.imag)
    elif name in ('six','nine'):
        if name=='six':
            six(p,rnd)
        else:
            # Nine has the opposite contour start, with the same two bowls.
            q = [-p[i] for i in NINE]
            six(q,rnd)
            for i,z in zip(NINE,q):
                p[i] = -z
    elif name == 'o':
        radius = (p[10].real-p[0].real)/2
        ring(p,(0,1,10,11),(20,21,30,31),p[5].imag-radius,p[15].imag+radius,
             [(0,19,[0,1,5,6,10,11,15,16]),(20,39,[20,21,25,26,30,31,35,36])])
    elif name == 'eight':
        upper = p[20].imag-(p[25].real-p[16].real)*.5
        lower = p[45].imag+(p[39].real-p[0].real)*.5
        level(p,upper,16,25,50,59)
        level(p,lower,0,41,74,83)
        level(p,474,15,26,51,58)
        level(p,253,1,40,75,82)
        for a,b,vert in ((16,20,1),(21,25,0),(41,45,1),(46,0,0),(51,54,1),
                         (55,58,0),(59,62,1),(63,50,0),(83,69,1),(70,74,0),
                         (75,78,1),(79,82,0)):
            arc(p,a,b,vert,(0,49) if b==0 else (50,65) if b==50 else (66,83))
    elif name=='c':
        x = p[5].real
        radius = x-p[0].real
        h,l = p[5].imag-radius,p[42].imag+radius
        level(p,h,1,24)
        level(p,l,0,25)
        for a,b,vert in ((1,5,1),(20,24,0),(25,28,1),(43,0,0)):
            arc(p,a,b,vert,(0,46))
        right = x+radius-6
        inside = right-(p[24]-p[1]).real
        cut(p,9,6,19,right,inside,h+(14 if rnd else -6),rnd)
        cut(p,32,29,42,inside,right,l+(-14 if rnd else 6),rnd)
    elif name=='e':
        x = p[5].real
        h = p[5].imag-(x-p[0].real)-5
        l = p[57].imag+(x-p[0].real)+6
        level(p,h,1,10,39)
        level(p,l,0,40)
        # Continue the buried end of the crossbar vertically to the
        # same tangent height as the outside of the eye.
        xeye = p[30].real
        for i in (28,29,30):
            p[i] = complex(xeye,p[27].imag+(h-p[27].imag)*(i-27)/3)
        arc(p,6,10)
        arc(p,30,34,True)
        for a,b,vert in ((1,5,1),(35,39,0),(40,43,1),(58,0,0)):
            arc(p,a,b,vert,(0,61))
        cut(p,47,44,57,p[30].real-3,p[10].real-3,l+(-12 if rnd else 10),rnd)
    elif name=='a':
        right,inside=p[21].real,p[0].real
        h = p[17].imag-(right-p[17].real)
        level(p,h,0,21)
        arc(p,0,3,True)
        arc(p,18,21)
        left=p[30].real+6
        cut(p,7,4,17,left+(right-inside),left,h+(10 if rnd else -3),rnd)
        low = p[66].imag+101
        for j in range(35,43):
            p[j] = complex(min(p[j].real,right-4),p[j].imag)
        # Shorten the diagonal at the bottom right of the counter.
        seat = (inside+p[47].real)*.5
        p[50] = p[51] = complex(seat+4,p[50].imag)
        p[66] = p[67] = complex(seat-16,p[66].imag)
        p[52] = complex(seat+21,p[51].imag)
        # Where the bowl meets the upright, keep the outer join
        # lower than the turn inside the counter, including Hairline.
        thickness = right-inside
        join_y = p[66].imag + max(54,93-thickness*.49)
        for j in range(55,63):
            p[j] = complex(inside+(0 if j<59 else 9),join_y+40 if j<59 else join_y)
        p[54] = complex(inside,p[55].imag-8)
        p[53] = complex(inside,p[51].imag+18)
        if thickness < 36:
            p[52] = complex(p[51].real+26,p[51].imag)
            p[53] = complex(inside,p[55].imag-54)
            p[54] = complex(inside,p[55].imag-18)
        p[63] = complex(inside-19,p[66].imag+7)
        p[64] = complex(inside-30,p[66].imag)
        p[65] = complex(seat-4,p[66].imag)
        level(p,low,30,47)
        level(p,p[34].imag-108,31,46)
        arc(p,67,30,False,(30,70))
        arc(p,31,34,True)
        arc(p,43,46)
        arc(p,47,50,True)
    elif name=='g':
        x=p[45].real
        l=p[45].imag+(p[41].real-x)
        level(p,l,41,0)
        arc(p,41,45,True)
        arc(p,60,0,False,(0,62))
        left=p[16].real+4
        cut(p,49,46,59,left,left+(p[41]-p[0]).real,l+(-12 if rnd else 7),rnd)
        level(p,p[21].imag-122,17,71,82)
        # Match the outer shoulders to the counter at the right stem.
        side=p[0].real
        for j in (81,82):
            p[j] = complex(side,p[j].imag)
        attach=max(48,93-(p[41].real-side)*.61)
        for idx in range(1,9):
            p[idx] = complex(min(side+7,p[idx].real),p[11].imag+attach)
        for idx in range(25,33):
            p[idx] = complex(min(side+7,p[idx].real),p[21].imag-attach)
        p[9] = complex(side-18,p[11].imag+5)
        p[10] = complex(p[11].real+30,p[11].imag)
        p[23] = complex(p[21].real+30,p[21].imag)
        p[24] = complex(side-18,p[21].imag-5)
        level(p,p[11].imag+122,16,72,81)
        for a,b,vert in ((12,16,0),(17,21,1),(67,71,0),(72,76,1),(77,81,0),(82,66,1)):
            arc(p,a,b,vert,(63,82))
    elif name=='S':
        h,l=p[12].imag-125,p[43].imag+125
        level(p,h,9,31)
        level(p,l,0,40)
        level(p,486,8,32)
        level(p,226,1,39)
        arc(p,9,12,True)
        arc(p,28,31)
        arc(p,40,43,True)
        arc(p,58,0,False,(0,60))
        cut(p,17,13,27,p[39].real-3,p[1].real-3,h+(12 if rnd else -13),rnd)
        cut(p,47,44,57,p[8].real+1,p[32].real+1,l+(-12 if rnd else 13),rnd)
        spine(p,True)
    elif name=='s':
        h,l = p[13].imag-104,p[43].imag+104
        level(p,h,9,31)
        level(p,l,0,40)
        spine(p,False)
        arc(p,9,13,True)
        arc(p,28,31)
        arc(p,40,43,True)
        arc(p,58,0,False,(0,60))
        cut(p,17,14,27,p[39].real-5,p[1].real-5,h+(12 if rnd else -7),rnd)
        cut(p,47,44,57,p[8].real+2,p[32].real+2,l+(-12 if rnd else 7),rnd)
    elif name in ('two','three'):
        if name=='two':
            # Two parallel diagonal strokes with matching tangents
            # where the long curves run into the short straight.
            l,ri=p[0].real,p[8].real
            r,li=p[32].real,p[41].real
            mid=(l+r)*.5
            thickness = r-ri
            m = complex(mid,298)
            line = complex(.54,.842)
            offset = line*.5j*thickness
            step = min(80,(ri-li)*.46)
            p[3],p[4] = m+offset-step*line,m+offset+step*line
            p[37],p[36] = m-offset-step*line,m-offset+step*line
            p[8] = complex(ri,486)
            p[32] = complex(r,486)
            # The control polygons meet the diagonal at exactly its
            # slope, with the handle length bounded by the next stem.
            for a,b,indices in ((0,3,[1,2]),(41,37,[40,39,38]),
                                (8,4,[7,6,5]),(32,36,[33,34,35])):
                corner = p[b] - line*((p[b]-p[a]).real/line.real)
                if len(indices)==2:
                    p[indices[0]] = (p[a]+corner)*.5
                    p[indices[1]] = (p[b]+corner)*.5
                else:
                    p[indices[0]] = p[a]+.35*(corner-p[a])
                    p[indices[1]] = .20*(p[a]+p[b])+.60*corner
                    p[indices[2]] = p[b]+.35*(corner-p[b])
            a,b,inside,outside,j=13,26,9,31,16
        else:
            a,b,inside,outside,j=21,34,17,39,24
        h = p[b].imag-(p[outside].real-p[b].real)
        level(p,h,inside,outside)
        arc(p,inside,a-1,True)
        arc(p,b+1,outside)
        left=p[j+7].real
        cut(p,j,a,b,left+(p[outside]-p[inside]).real,left,h+(14 if rnd else -22),rnd)
    if name=='five':
        h=p[46].imag-117
        level(p,h,1,51)
        arc(p,1,4,True)
        arc(p,47,51)
        p[6] = complex(p[4].real-24,p[4].imag)
        if not rnd:
            for i in range(8,12):
                p[i] += 5j
        p[7] = complex(p[8].real+7,p[4].imag-15)
        p[44] = complex(p[40].real+9,p[46].imag-12)
        p[45] = complex(p[46].real-22,p[46].imag)
    if name in ('three','five'):
        a,b,inside,outside,j=(59,73,0,54,63) if name=='three' else (57,70,0,52,60)
        l=p[a].imag+(p[outside].real-p[a].real)
        level(p,l,inside,outside)
        arc(p,outside,a-1,True)
        arc(p,b+1,inside,False,(0,len(p)-1))
        left=p[j].real
        cut(p,j,a,b,left,left+(p[outside]-p[inside]).real,l+(-14 if rnd else 21),rnd)


GLYPHS = tuple('CGSUDbdpqhnmuwNyFETtloecasg') + (
    'plus','uni0307','two','three','five','six','eight','nine')


def narrow(font):
    from relief import polish
    tags = ('wght','GRAD','opsz','ROND')
    grid = list(product((0,-1,1),(0,-1,1),(0,-1,1),(0,1)))
    spaces = {loc:font.getGlyphSet(location=dict(zip(tags,loc),wdth=-1),normalized=True)
              for loc in grid}
    for name in GLYPHS:
        rows = {}
        for loc,space in spaces.items():
            w,g,o,r = loc
            raw = space[name]._getGlyphAndOffset()[0].coordinates
            points = [complex(*pt) for pt in raw]
            design(name,points,r)
            # Retain more of the black master so its high stroke weight
            # leaves room for the two apertures and the rounded caps.
            factor = 1 if w<1 else .45
            points = [complex(x,y)+factor*(z-complex(x,y)) for z,(x,y) in zip(points,raw)]
            if name == 'nine':
                q = [-points[i] for i in NINE]
                polish('six',q,w,r,arc)
                for i,z in zip(NINE,q):
                    points[i] = -z
            else:
                polish(name,points,w,r,arc)
            rows[loc] = [(round(z.real-x),round(z.imag-y)) for z,(x,y) in zip(points,raw)]
        # Interpolate a shallower return into the stem around wdth 60,
        # before the full-width diagonal join resumes.
        if name in ('six','nine'):
            ids = range(68) if name=='six' else NINE
            moves = [0]*68
            for i,y in enumerate((29,46,56,60,*([61]*8),47,25,0),23):
                moves[ids[i]] = y if name=='six' else -y
            for w,k in ((0,1),(1,-.68)):
                for it in (0,1):
                    axes = {'wdth':(-1,-.5,0)}
                    if it:
                        axes['ital']=(0,1,1)
                    if w:
                        axes['wght']=(0,1,1)
                    shift=[(round(y*k*.19438),0) if it else (0,round(y*k)) for y in moves]
                    font['gvar'].variations[name].append(TupleVariation(axes,shift+[(0,0)]*4))
        for it in (0,1):
            changes = {loc:([(round(y*tan(radians(11))),0) for x,y in row] if it else row)
                       for loc,row in rows.items()}
            for axis in range(len(tags)):
                for loc in grid:
                    if loc[axis]:
                        origin = changes[loc[:axis]+(0,)+loc[axis+1:]]
                        changes[loc] = [(x-u,y-v) for (x,y),(u,v) in zip(changes[loc],origin)]
            for loc,row in changes.items():
                if any(x or y for x,y in row):
                    axes = {t:(min(0,v),v,max(0,v)) for t,v in zip(tags,loc) if v}
                    axes['wdth'] = (-1,-1,0)
                    if it:
                        axes['ital'] = (0,1,1)
                    font['gvar'].variations[name].append(TupleVariation(axes,row+[(0,0)]*4))


def build():
    from fontTools.ttLib import TTFont
    from turns import close_tips, CUTS
    from clearance import apply_spacing
    from width_range import restore_wide, trim_width
    from widths import ROOT, shoulders

    font = TTFont(ROOT/'base115.ttf',recalcBBoxes=False,recalcTimestamp=False)
    assert font['name'].getDebugName(5) == 'Version 1.115'
    narrow(font)
    # Shared tips must coincide after integer rounding and italic shear.
    original = TTFont(ROOT/'base114.ttf')
    splits = {name:[i for i,_,double,_ in shoulders(original['glyf'][name],name)
                    if not double] for name in CUTS}
    close_tips(font,splits)
    apply_spacing(font,"spacing116.json",widths=(100,25,151))
    # Retain 25 as a construction master only. Rebase the actual
    # contours and positioning before publishing the new axis limits.
    trim_width(font)
    close_tips(font,splits,trimmed=True)
    restore_wide(font,original)
    del original

    import compact119, family120, figures119, optical119, scripts119
    optical119.apply(font)
    figures119.apply(font)
    figures119.fraction_gaps(font)
    scripts119.apply(font)
    # Measure grade on the same combined rows as the approved width
    # study. Summing fractional coordinates in a different order can put
    # a control point on the other side of a rounding boundary.
    compact119.compact(font)
    family120.apply(font,splits,NINE)
    apply_spacing(font,"spacing119.json",widths=(100,60,125,151))
    font['head'].fontRevision = 1.120
    font['name'].setName('Version 1.120',5,3,1,0x409)
    font.save(ROOT/'OneUISansFlex-VF.ttf')


if __name__ == '__main__':
    build()
