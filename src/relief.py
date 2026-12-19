"""Optical corrections for the wdth 25 masters, before the italic shear.

Point numbers refer to the split outlines from widths.py. A positive
vertical adjustment on a top arch opens the counter. No advances change.
"""

from math import hypot


def soften_spine(p, upper, black):
    """Fit a short common tangent between two longer S turns.

    Offset both edges along the normal to the diagonal. End the inner
    turns earlier than the outside to keep the waist light in Black.
    """
    center = complex((p[8].real+p[39].real)/2, (p[12 if upper else 13].imag+p[43].imag)/2)
    slope = .59 if upper else .52
    tangent = complex(1, -slope)
    normal = tangent*1j/hypot(1, slope)
    span = (p[39]-p[8]).real
    stroke = ((p[32]-p[8]).real+(p[39]-p[1]).real)*.5
    half = stroke*(.439 if black else .492)
    run = (span-stroke)*.092
    rise = (140 if upper else 103) + (12 if black else 0)
    for sign, outer, inner in ((1,8,32),(-1,39,1)):
        for side,start,step in ((-1,outer,-1),(1,inner,1)):
            a,b,c,d = [start+k*step for k in range(4)]
            end = center + sign*(side*half*normal-run*tangent)
            begin = complex(p[a].real, center.imag+sign*(rise-side*stroke*.10))
            corner = end+(begin.real-end.real)*tangent
            p[a] = begin
            p[b] = begin+(corner-begin)*.48
            p[c] = end+(corner-end)*.39
            p[d] = end


def corners(p, moves, rounded):
    """Translate square corners, keeping adjacent rounded tips together."""
    old = p[:]
    for i,change in moves.items():
        for j in range(i,i+4):
            p[j] += change
    if rounded:
        for j in range(3,len(p),4):
            k = (j+1)%len(p)
            if abs(old[j]-old[k]) < 3:
                p[j] = p[k] = (p[j]+p[k])/2


def polish(name,p,w,rounded,arc):
    black = w == 1
    # Regular and Black have different amounts of excess horizontal
    # weight. The thin master needs only the S turns and arch corrections.
    if name in ('S','s') and not black:
        soften_spine(p,name=='S',False)
    if name == 'm':
        # Enter the second arch on the same tangent as the first.
        # Two consecutive top controls leave a flat spot on the crown.
        if w < 0:
            # Let the second arch start inside the middle stem. Its
            # outer edge used to graze the inner curve at low grade.
            for i in range(27,31):
                p[i] -= 7
        arc(p,20,23)
        arc(p,30,33,True)
        p[31] += 7
    if w < 0:
        if name in ('h','n','m'):
            p[16] -= 15j
            p[17] -= 11
        elif name == 'u':
            p[42] += 11j
            p[43] += 10
        return

    def move(a,b,z):
        for i in range(a,b+1):
            p[i] += z

    def scale(a,b,origin,x=1,y=1):
        for i in range(a,b+1):
            z = p[i]-origin
            p[i] = origin+complex(z.real*x,z.imag*y)

    def inside(a,b,c,d,dy):
        # The two apex points on either side of a short flat move
        # together. Rebuild both quadrants to their existing tangents.
        move(b,c,1j*dy)
        arc(p,a,b,True)
        arc(p,c,d)

    def elbow(start, corner, entry, exit):
        # A short concave fillet replaces two buried corner loops. Both
        # sides terminate at the same knot even when the bar gets thinner.
        u = entry if rounded else 0
        v = exit if rounded else 0
        p[start:start+8] = [corner+z for z in
            (u,.586*u,.414*u+.086*v,.293*(u+v),.293*(u+v),.086*u+.414*v,.586*v,v)]

    def waist(start, tip, direction):
        # Keep the outside waist of 3 and 8 clear of the opposing bowl.
        # Use the spare corner knots to connect both shoulders with a
        # small round turn, instead of crossing two buried diagonals.
        radius = (12 if rounded else 7) if black else (8 if rounded else 5)
        tip = complex(round(tip.real),round(tip.imag))
        r = direction*radius
        for side in (-1,1):
            k = start if side == -1 else start+7
            v = 1j*side
            p[k] = tip+r*(-.65+v)
            p[k-side] = tip+r*(-.21+.67*v)
            p[k-2*side] = tip+r*(.26*v)
            p[k-3*side] = tip
            p[k+side] = p[k]+direction*(-1+.75*v)*(29 if black else 19)

    cap = 32 if black else 8
    body = 27 if black else 7
    if name == 'uni0307':
        # The shared dot above also supplies i and j. Preserve its
        # center and the relative placement of all mark anchors.
        scale(0,11,(p[0]+p[6])/2,.89 if black else .93,.93 if black else .96)
    elif name == 'plus':
        center = (p[0]+p[8])/2
        scale(0,15,center,1.15 if black else 1.20,.79 if black else .88)
        scale(16,31,center,y=.86)
    elif name in ('F','E','T','t'):
        if name in ('F','E'):
            scale(0,15,p[3],y=.79 if black else .88)
            elbow(12,complex(p[19].real,p[11].imag),10,-10j)
            start = 28 if name=='F' else 40
            scale(start,start+15,(p[start+3]+p[start+11])/2,y=.78 if black else .85)
            if name=='E':
                scale(24,39,0,y=.79 if black else .88)
                elbow(20,complex(p[19].real,p[27].imag),10j,10)
        else:
            start = 16 if name=='T' else 29
            scale(start,start+15,p[start+3],y=.78 if black else .87)
    elif name == 'N' and black:
        corners(p,{4:-10,16:9,28:10,40:-9},rounded)
        for j,side in ((8,1),(32,-1)):
            scale(j,j+7,p[j+7],x=.44)
            move(j,j+7,side*9)
    elif name == 'w':
        k = 1 if black else .51
        corners(p,{i:v*k for i,v in {
            0:6,4:-6,16:8,24:-4,28:4,
            40:-4,44:4,52:-8}.items()},rounded)
        for j in (8,32,56):
            scale(j,j+7,(p[j]+p[j+7])/2,x=.42 if black else .64)
    elif name == 'y' and black:
        move(15,18,9)
        move(46,49,-11)
        move(34,37,-14)
    elif name in ('b','d','p','q'):
        inside(49,53,54,58,-cap)
        move(63,64,cap*1j)
        arc(p,59,63,True)
        arc(p,64,48,False,(48,67))
        if black:
            start,end = {'b':(16,39),'p':(8,31),'d':(9,33),'q':(9,33)}[name]
            move(start,start+7,-17j)
            move(end,end+7,17j)
    elif name in ('h','n','m'):
        if black:
            # Narrow the side stems toward their counters. The middle
            # stem of m loses equal amounts on the left and right.
            move(4,15,-10)
            if name == 'm':
                move(42,46,9)
                move(54,54,-9)
                move(63,63,9)
                move(71,72,-10)
                scale(55,62,(p[55]+p[62])/2,x=.86)
                move(23,30,-20j)
            else:
                move(26,30,10)
                move(38,39,-10)
            move(8,15,-14j)
        for j in ([46,63] if name=='m' else [30]):
            inside(j,j+3,j+4,j+8,body)
    elif name == 'u':
        if black:
            move(5,9,-10)
            move(17,21,10)
            move(30,37,10)
            move(34,41,14j)
        inside(9,12,13,17,-body)
    elif name == 'o':
        inside(21,25,26,30,-cap)
        move(35,36,cap*1j)
        arc(p,31,35,True)
        arc(p,36,20,False,(20,39))
    elif name == 'U':
        inside(9,13,14,18,-cap)
    elif name == 'D':
        move(4,5,cap*1j)
        move(6,7,-cap*1j)
        arc(p,1,4,True)
        arc(p,7,0,False,(0,9))
    elif name in ('c','C','G'):
        lift = body if name=='c' else cap
        move(18,20,lift*1j)
        bottom = 28 if name=='c' else 29
        move(bottom,bottom+2,-lift*1j)
        arc(p,25,bottom,True)
        arc(p,20,24)
        if name == 'G':
            move(43,50,16 if black else 6)
            scale(39,54,(p[43]+p[51])/2,y=.80 if black else .92)
            x,y = p[34].real,p[42].imag
            p[34] = complex(x,min(p[34].imag,y-14))
            arc(p,30,34)
            elbow(35,complex(x,y),-6j,-6)
            if rounded:
                left = p[46].real
                scale(43,50,left,x=min(1,(x-left-8)/(p[43].real-left)))
        elif name == 'c':
            move(31,31,lift*.65j)
    elif name in ('s','S'):
        lift = (23 if name=='s' else cap) if black else 7
        move(26,28,lift*1j)
        move(56,58,-lift*1j)
        if black:
            move(31,32,-8-12j)
            move(0,1,8+12j)
            soften_spine(p,name=='S',True)
        arc(p,28,31)
        arc(p,58,0,False,(0,60))
    elif name == 'g':
        inside(72,76,77,81,-body)
        move(66,67,body*1j)
        arc(p,82,66,True,(63,82))
        arc(p,67,71)
        move(58,60,-(32 if black else 11)*1j)
        arc(p,60,0,False,(0,62))
        if black:
            move(1,8,14j)
            move(25,32,-14j)
    elif name == 'e':
        if black:
            move(27,30,6)
            move(39,40,-6)
        inside(30,34,35,39,18 if black else 7)
        scale(11,26,(p[14]+p[22])/2,y=.92)
        # Turn the crossbar up into the right side of the eye.
        # A backwards loop here shows as a white hole with round ends.
        x,y = p[30].real,p[22].imag
        r = min(11,max(0,p[30].imag-y)) if rounded else 0
        p[23:28] = [complex(x-r,y),complex(x-.586*r,y),complex(x,y+.586*r),
                    complex(x,y+r),complex(x,y+r)]
        for i in (28,29):
            p[i] = p[27]+(p[30]-p[27])*((i-27)/3)
        move(43,45,-(20 if black else 7)*1j)
        arc(p,40,43,True)
    elif name == 'a':
        if black:
            move(26,29,5)
            move(0,0,5)
            move(46,47,-6)
            move(55,62,6-19j)
            move(63,63,-8j)
        move(3,5,(23 if black else 7)*1j)
        arc(p,0,3,True)
        move(34,35,-4j)
        move(36,38,-4j)
        move(39,43,3j)
        move(50,52,-(21 if black else 7)*1j)
        move(53,53,-(19 if black else 5)*1j)
        move(54,54,(6-19j) if black else -1j)
        arc(p,31,34,True)
        arc(p,43,46)
        arc(p,47,50,True)
    elif name == 'six':
        if black:
            move(9,10,-6)
            move(0,1,5)
            # Carry the spine directly into a shallow return. Retain
            # clearance over the crest for the descending round terminal.
            x,y = p[23].real,p[38].imag-10
            p[23] = complex(x,max(p[23].imag,y+22))
            p[24:27] = [complex(x,y+h) for h in (2,-13,-25)]
            p[27:35] = [complex(x+10,y-25)]*8
            p[35:38] = [complex(x+18,y-25),complex(x+28,y),complex(p[38].real-18,y)]
            move(38,39,-10j)
            arc(p,39,43)
        inside(1,4,5,9,body)
        move(13,14,-body*1j)
        arc(p,10,13,True)
        arc(p,14,0,False,(0,16))
        move(18,20,body*1j)
        arc(p,20,23)
    elif name == 'eight':
        if black:
            scale(50,65,(p[50]+p[59])/2,x=1.18)
            scale(66,83,(p[74]+p[83])/2,x=1.09)
        lift = 7 if black else 3
        inside(51,54,55,58,-lift)
        inside(75,78,79,82,lift)
        y = (p[54].imag+p[78].imag)*.5
        inset = 69 if black else 56
        waist(5,complex(p[1].real+inset,y),1)
        waist(29,complex(p[40].real-inset,y),-1)
        move(62,63,(17 if black else 7)*1j)
        # The lower bowl has an additional off-curve point per side.
        for i,step in ((1,1),(40,-1)):
            z = p[i]
            delta = p[i+4*step]-z
            p[i+step] = z+.32j*delta.imag
            p[i+2*step] = z+complex(.16*delta.real,.64*delta.imag)
        arc(p,59,62,True)
        arc(p,63,50,False,(50,65))
        move(69,70,-(17 if black else 7)*1j)
        arc(p,83,69,True,(66,83))
        arc(p,70,74)
    elif name == 'two':
        move(12,14,body*1j)
        arc(p,9,12,True)
        scale(41,56,0,y=.78 if black else .88)
        scale(57,60,0,y=.78 if black else .88)
        move(40,40,-body*.5j)
        # Keep the tangents parallel where the rising diagonal leaves
        # the base and where it flows into the upright shoulder.
        for a,b in ((3,4),(37,36)):
            direction = (p[b]-p[a])/abs(p[b]-p[a])
            step = 1 if b>a else -1
            for j,k in ((a,-step),(b,step)):
                p[j+k] = p[j]+k*step*direction*abs(p[j+k]-p[j])
    elif name == 'three':
        scale(4,13,(p[4]+p[13])/2,y=.89)
        waist(43,complex(p[40].real-(57 if black else 37),(p[4]+p[13]).imag/2),-1)
        move(20,22,body*1j)
        move(72,74,-body*1j)
        arc(p,1,4,True)
        arc(p,13,16)
        arc(p,17,20,True)
        arc(p,74,0,False,(0,76))
    elif name == 'five':
        scale(16,31,p[19],y=.78 if black else .88)
        elbow(28,complex(p[35].real,p[27].imag),11,-11j)
        move(4,6,body*1j)
        move(7,7,body*.65j)
        move(69,71,-body*1j)
        arc(p,1,4,True)
        arc(p,71,0,False,(0,73))
