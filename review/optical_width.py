"""Add authored width-endpoint adjustments to the private QA build."""
from math import tan,radians,copysign
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.TupleVariation import TupleVariation

# Upright endpoint adjustments are in the original 1000 UPM units.
# Side coordinates stay fixed. Work across corresponding inner and
# outer segments rather than squeezing the whole contour.
NARROW = {
 'O':{
   0:(0,12),1:(0,-12),2:(0,-5),3:(-3,-3),4:(3,0),6:(-3,0),7:(3,-3),8:(0,-5),9:(0,-12),
   10:(0,12),11:(0,5),12:(3,3),13:(-3,0),15:(3,0),16:(-3,3),17:(0,5),
   18:(-4,8),19:(3,0),21:(-3,0),22:(4,8),23:(0,20),24:(0,33),25:(0,-33),26:(0,-20),
   27:(4,-8),28:(-3,0),30:(3,0),31:(-4,-8),32:(0,-20),33:(0,-33),34:(0,33),35:(0,20),
 },
 'o':{
   0:(0,21),1:(0,-21),2:(0,-13),3:(3,-5),4:(-1,0),6:(1,0),7:(-3,-5),8:(0,-13),9:(0,-21),
   10:(0,21),11:(0,13),12:(-3,5),13:(1,0),15:(-1,0),16:(3,5),17:(0,13),
   18:(0,-2),19:(0,2),20:(0,3),21:(1,2),22:(1,0),24:(-1,0),25:(-1,2),26:(0,3),
   27:(0,2),28:(0,-2),29:(0,-3),30:(-1,-2),31:(-1,0),33:(1,0),34:(1,-2),35:(0,-3),
 },
 'U':{
   0:(0,25),9:(0,25),10:(0,13),11:(-4,2),12:(-2,0),14:(2,0),15:(4,2),
   16:(0,13),17:(0,25),26:(0,25),27:(0,16),28:(3,2),29:(1,0),
   31:(-1,0),32:(-3,2),33:(0,16),
 },
 'n':{16:(1,0),17:(-3,0),19:(0,-7),20:(0,-14),29:(0,-12),30:(0,-7),31:(-2,0),33:(-2,0),34:(-3,-2)},
 'e':{
   1:(0,-6),2:(3,-1),6:(-3,0),7:(0,-2),8:(0,-2),
   29:(0,4),30:(1,3),31:(3,0),33:(-3,0),34:(-1,0),35:(0,-4),
   41:(-2,0),42:(-10,-3),43:(-12,-8),44:(-12,-8),45:(-12,-8),46:(-12,-8),
   47:(-12,-8),48:(-12,-8),49:(-12,-8),50:(-12,-8),51:(-5,-3),52:(-2,0),
 },
}
SHEAR=tan(radians(11))
POINT_COUNTS={'O':36,'o':36,'U':34,'e':57,'n':45}

# Invest part of the existing sidebearing in open bowls, without moving
# advances. The centre of a curve stays put; outside segments take most of
# the room. Matched inner/outer extrema receive the same correction so the
# stroke doesn't gain the width of the opening as weight.
BOWLS={
 'O':((0,18,12),(18,36,12)),
 'o':((0,18,7),(18,36,7)),
 'U':((0,34,12),),
 'e':((0,57,5),),
}
# The wide endpoint needs a lighter touch: rein in the bowls rather than
# pushing the whole character outwards, and give the U a deeper turn.
WIDE = {
 'O':{2:(0,9),3:(-3,4),7:(3,4),8:(0,9),11:(0,-9),12:(3,-4),16:(-3,-4),17:(0,-9),
      18:(-3,-4),22:(3,-4),23:(0,-9),26:(0,9),27:(3,4),31:(-3,4),32:(0,9),35:(0,-9)},
 'o':{2:(0,7),3:(3,3),7:(-3,3),8:(0,7),11:(0,-7),12:(-3,-3),16:(3,-3),17:(0,-7),
      20:(0,-6),21:(1,-2),25:(-1,-2),26:(0,-6),29:(0,6),30:(-1,2),34:(1,2),35:(0,6)},
 'U':{0:(0,31),9:(0,31),10:(0,17),11:(-1,3),15:(1,3),16:(0,17),17:(0,31),
      26:(0,31),27:(0,19),28:(1,3),32:(-1,3),33:(0,19)},
 'e':{1:(0,6),7:(0,6),29:(0,5),35:(0,5),38:(0,-4),56:(0,-5)},
}
WIDE_BOWLS={
 'O':((0,18,-12),(18,36,-12)),
 'o':((0,18,-8),(18,36,-8)),
 'U':((0,34,-10),),
 'e':((0,57,-7),),
}

def add_optical_width(f):
 for peak,width,master,bowls in [
     (-1,80,NARROW,BOWLS),
     (1,125,WIDE,WIDE_BOWLS),
 ]:
  source=f.getGlyphSet(location={'wdth':width})
  region=(min(0,peak),peak,max(0,peak))
  for name,deltas in master.items():
   g=f['glyf'][name]
   assert not g.isComposite() and len(g.coordinates)==POINT_COUNTS[name], name
   coords=[(0,0)]*(len(g.coordinates)+4)
   shear=[(0,0)]*len(coords)
   points=source[name]._getGlyphAndOffset()[0].coordinates
   for first,last,extra in bowls.get(name,()):
    xmin=min(p[0] for p in points[first:last])
    xmax=max(p[0] for p in points[first:last])
    centre=(xmin+xmax)/2
    for i in range(first,last):
     q=(points[i][0]-centre)/((xmax-xmin)/2)
     coords[i]=(round(copysign(abs(q)**1.15,q)*extra),0)
   for i,(dx,dy) in deltas.items():
    coords[i]=(coords[i][0]+dx,dy)
    shear[i]=round(SHEAR*dy),0
   f['gvar'].variations[name].extend([
     TupleVariation({'wdth':region},coords),
     TupleVariation({'wdth':region,'ital':(0,1,1)},shear),
   ])

def main():
    import argparse
    import hashlib
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    verified={
      'a012bfc9b4da6e997ce0b9486a43aadfb6a6a6d83385e78e0035afa0d81afda5',
      'dbeef53f5e13b42659204b5776e529a93f51c7ba5ed05a95434f77730c1ec5b5',
    }
    if hashlib.sha256(args.baseline.read_bytes()).hexdigest() not in verified:
        parser.error('use the exact reviewed 1.109 desktop TTF or WOFF2 from ac8ebed')
    if args.output.suffix.lower() not in {'.ttf','.woff2'}:
        parser.error('output must be .ttf or .woff2')
    if args.baseline.resolve()==args.output.resolve():
        parser.error('write a separate proof file')
    f=TTFont(args.baseline)
    f.recalcTimestamp=False
    add_optical_width(f)
    f.flavor='woff2' if args.output.suffix.lower()=='.woff2' else None
    f.save(args.output)

if __name__=='__main__':
    main()
