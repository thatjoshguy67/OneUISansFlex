"""Keep the original rhythm as the bowls narrow and the strokes widen."""
from itertools import product
from math import radians, tan

from fontTools.ttLib.tables.TupleVariation import TupleVariation

from scripts119 import TARGETS
from compact119 import pack_rows
from turns import CUTS
from widths import ALTERNATES

# Fraction of the vertical movement back toward the normal drawing. Keep
# the narrower x coordinates, side bearings, and split contour topology.
DEPTH = {
    **dict.fromkeys(('o','O','Q','zero','glyph00686','glyph03274'), .67),
    **dict.fromkeys(('six','nine'), .47),
    **dict.fromkeys('agbdpq', .57),
    **dict.fromkeys('ecCG', .64),
    **dict.fromkeys('mnhu', .66),
    **dict.fromkeys(('l','dotlessi','I','w','v','y','t','r','f','one','seven'), .22),
}
NARROW = (-1,-1,0)
EXPANDED = (.5,1,1)
POS = (0,1,1)


def targets(font):
    names = font.getGlyphOrder()
    # Include both encoded ligatures and shaped ones. Accented forms and
    # tabular digits inherit the movements from their component glyphs.
    group = set(names[35:55] + names[141:193] + names[194:204] +
                names[686:722] + names[3274:3294] + names[3442:3454])
    group.update(('dotlessi','uni0307','uni0237','plus','minus','comma','period','periodcentered'))
    group.update(TARGETS)
    return sorted(n for n in group if n in font['glyf'] and font['glyf'][n].numberOfContours > 0)


def emit(variations, width, rows):
    # Shear complete masters before taking differences, or neighbouring
    # rounded tips can round in opposite directions and pull apart.
    for italic in (False, True):
        moves = {key: ([(round(y*tan(radians(11))),0) for x,y in row] if italic else row)
                 for key,row in rows.items()}
        emit_plane(variations,width,moves,italic)


def emit_plane(variations,width,rows,italic):
    # Each row is an absolute adjustment for one weight and roundness.
    # Factor the grid only after snapping the complete moves to font units.
    for axis in (0,1):
        for key, row in rows.items():
            if key[axis]:
                base = rows[key[:axis]+(0,)+key[axis+1:]]
                rows[key] = [(x-u,y-v) for (x,y),(u,v) in zip(row,base,strict=True)]
    for (weight, rounding),row in rows.items():
        support = dict(wdth=width)
        if weight:
            support['wght'] = POS if weight==1 else NARROW
        if rounding:
            support['ROND'] = (0,rounding,1)
        if italic:
            support['ital'] = POS
        if not any(x or y for x,y in row):
            continue
        variations.append(TupleVariation(support, row+[(0,0)]*4))
        if width == EXPANDED:
            # Grade endpoints keep their existing ink limits.
            reverse = [(-x,-y) for x,y in row] + [(0,0)]*4
            for grade in (NARROW,POS):
                variations.append(TupleVariation(dict(support,GRAD=grade),reverse))


def finish(name, w, r, short, long, splits, nine):
    # Keep the short return at the inner junction of 6 and 9. It needs
    # its own tangent as the spine straightens into the bowl.
    if name in ('six','nine'):
        ids = nine if name == 'nine' else range(68)
        for i in range(24,38):
            short[ids[i]] = (0,0)
        for i in (22,23,53,54):
            short[ids[i]] = (0,round(short[ids[i]][1]*(.4 if w!=1 else .25)))
    if w==1:
        # Protect the eye of e, the waist of 8 and the heavy caption mouths.
        for a,b in {'e':[(11,39),(46,56)], 'eight':[(51,59),(75,83)],
                    'a':[(6,16),(33,43)], 'c':[(8,18),(31,41)]}.get(name,()):
            short[a:b] = [(0,0)]*(b-a)
    if w==1 and name in ('uniFB01','glyph00199'):
        # The existing dot is centred over the italic stem. Preserve
        # that alignment where an additional half-unit rounds to one.
        long[-12:] = [(0,0)]*12
    for old,_,_ in CUTS.get(name,()):
        j = old + sum(i < old for i in splits[name])
        for row in (short,long):
            # Move a full round end as a unit. Also keep the angle of the
            # heaviest cut where there is little space for a longer arc.
            if r or w==1:
                shift = tuple(round((x+y)/2) for x,y in zip(row[j],row[j+7]))
                row[j:j+8] = [shift]*8


def ease_cuts(variations,name,short,splits):
    # The study changes the angle of the flat cuts. Fade just that
    # rotation as the cap rounds so both curves meet the shrinking
    # flat at the same angle. Preserve the displacement of its centre.
    if name not in CUTS:
        return
    rows = {}
    for w in (0,-1,1):
        square = short[w,0]
        row = [(0,0)]*len(square)
        for old,_,_ in CUTS[name]:
            j = old+sum(i < old for i in splits[name])
            middle = (square[j][1]+square[j+7][1])/2
            for i in range(j,j+8):
                row[i] = (0,round(.75*(middle-square[i][1])))
        rows[w,.25] = row
        rows[w,0] = [(0,0)]*len(row)
    emit(variations,NARROW,rows)


def apply(font,splits,nine):
    grid = list(product((0,-1,1),(0,1)))
    spaces = {(w,r,d,g):font.getGlyphSet(normalized=True,
              location=dict(wght=w,ROND=r,wdth=d,GRAD=g))
              for w,r in grid for d,g in [(-1,0),(0,0),(1,0),(1,35/75)]}
    for name in targets(font):
        gid = font.getGlyphID(name)
        base = font.getGlyphName(ALTERNATES.get(gid,gid))
        short, long = {}, {}
        for w,r in grid:
            def points(d, g=0):
                return spaces[w,r,d,g][name]._getGlyphAndOffset()[0].coordinates

            depth = DEPTH.get(base,.60)
            if w == 1:
                depth *= .50
            short[w,r] = [(0,round(depth*(ry-y)))
                          for (x,y),(rx,ry) in zip(points(-1),points(0),strict=True)]
            # Follow the glyph's own grade drawing, with a stronger
            # correction across long horizontal spans than vertical stems.
            long[w,r] = [(round((u-x)*.50),round((v-y)*.85))
                         for (x,y),(u,v) in zip(points(1),points(1,35/75),strict=True)]
            finish(name,w,r,short[w,r],long[w,r],splits,nine)
        variations = font['gvar'].variations[name]
        ease_cuts(variations,name,short,splits)
        emit(variations,NARROW,short)
        emit(variations,EXPANDED,long)
        font['gvar'].variations[name] = pack_rows(variations)
