"""Balance condensed caption stems and leave space between opposing strokes."""
from math import radians, tan

from fontTools.ttLib.tables.TupleVariation import TupleVariation

# The two alternate forms are the ss01 I and l with extra crossbars.
STEMS = ('dotlessi', 'uni0237', 'I', 'glyph03447', 'glyph03448')
GLYPHS = frozenset((*STEMS, 'a', 'e', 'c'))


def stem(name, black, rounded):
    """Bring standalone stems into line with H, n and the i in fi."""
    inset = (9 if black else 4) if name in ('I','glyph03447') else (5 if black else 4)
    # Move each shoulder with its stem. Taper the correction to zero at
    # the common tip of two fully rounded corners to avoid a reversed edge.
    side = (inset, inset, round(.4142*inset), 0) if rounded else (inset,)*4
    cap = side + tuple(-v for v in reversed(side))
    if name == 'uni0237':
        # Keep the j hook intact, easing the two stem sides into its bowl.
        moves = {0:-inset, 1:-inset, 2:-inset//2, 17:inset//2, 18:inset, 19:inset}
        moves.update(enumerate(cap,20))
    else:
        start = -1 if name == 'dotlessi' else 1
        moves = {i:start*x for i,x in enumerate(cap+tuple(-v for v in cap))}
    return {i:(x,0) for i,x in moves.items()}


def openings(name, black):
    # Keep each rounded end and its two adjacent tangent handles together.
    # All moves stay inside the original exterior and leave advances alone.
    moves = {}
    def move(i, j, dy):
        moves.update((k,(0,dy)) for k in range(i,j+1))
    if name == 'a':
        move(1,1,3 if black else 1)
        move(2,5,9 if black else 4)
        move(6,15,20 if black else 10)
    elif name == 'e':
        # Lift the inner crown to enlarge the eye without thinning the bar.
        move(31,31,3 if black else 1)
        move(32,32,7 if black else 3)
        move(33,36,10 if black else 5)
        move(37,37,7 if black else 3)
        move(38,38,3 if black else 1)
        move(42,45,-8 if black else -4)
        move(46,55,-17 if black else -9)
    else:
        move(8,17,11 if black else 6)
        move(31,40,-11 if black else -6)
    return moves


def apply(font):
    # Both adjustments vanish at normal width and at optical size 18.
    # Fade out towards Hairline, where the existing apertures are generous.
    for name in sorted(GLYPHS):
        count = len(font['glyf'][name].coordinates)
        def master(black, rounded, italic):
            moves = stem(name,black,rounded) if name in STEMS else openings(name,black)
            row = [(0,0)]*(count+4)
            for i,(dx,dy) in moves.items():
                row[i] = (round(dy*tan(radians(11))),0) if italic else (dx,dy)
            return row

        for italic in ((False,) if name in STEMS else (False,True)):
            for rounded in ((False,True) if name in STEMS else (False,)):
                regular = master(False,rounded,italic)
                heavy = master(True,rounded,italic)
                def difference(a,b):
                    return [(x-u,y-v) for (x,y),(u,v) in zip(a,b)]
                if rounded:
                    regular = difference(regular, master(False,False,italic))
                    heavy = difference(heavy, master(True,False,italic))
                for weight,row in ((0,regular),(-1,[(-x,-y) for x,y in regular]),
                                   (1,difference(heavy,regular))):
                    if not any(x or y for x,y in row):
                        continue
                    support = dict(wdth=(-1,-1,0),opsz=(-1,-1,0))
                    if weight:
                        support['wght'] = (min(0,weight),weight,max(0,weight))
                    if italic:
                        support['ital'] = (0,1,1)
                    if rounded:
                        support['ROND'] = (0,1,1)
                    font['gvar'].variations[name].append(TupleVariation(support,row))
