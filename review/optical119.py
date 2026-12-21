"""Caption regression checks for a full One UI Sans Flex desktop font."""
from itertools import product
from math import radians, tan
from pathlib import Path
import sys

from fontTools.ttLib import TTFont


def check(font):
    # Compare actual stem edges after undoing the italic shear. Include the
    # crossbar I and footed l from ss01 as well as the ordinary letters.
    for d,w,r,g,it in product((60,70,80),(400,650,900),(0,65,100),(-75,0,75),(0,1)):
        loc = dict(wdth=d,wght=w,opsz=8,ROND=r,GRAD=g,slnt=-11*it)
        gs = font.getGlyphSet(location=loc)

        def stem(name, left=0, right=7):
            pts = gs[name]._getGlyphAndOffset()[0].coordinates
            x,y = pts[left]
            u,v = pts[right]
            return abs((x-u) - (y-v)*it*tan(radians(11)))

        reference = stem('uniFB01',45,52)
        for name,edge in (('dotlessi',7),('uni0237',19),('glyph03448',7),('l',7)):
            assert abs(stem(name,0,edge)-reference) < 3, (name,loc)
        for name in ('I','glyph03447'):
            assert abs(stem(name)-stem('H')) < 4.1, (name,loc)

    # The unrounded end is not the tightest case. The caps swell into the
    # openings at full roundness, positive grade and the heaviest weight.
    for it in (0,1):
        gs = font.getGlyphSet(location=dict(wdth=60,wght=900,GRAD=75,slnt=-11*it,ROND=100,opsz=8))
        for name,upper,lower,minimum in (
            ('a',(7,15),(30,38),34),
            ('e',(11,23),(47,55),73),
            ('c',(9,17),(32,40),137),
        ):
            pts = gs[name]._getGlyphAndOffset()[0].coordinates
            bottom = min(y for x,y in pts[slice(*upper)])
            top = max(y for x,y in pts[slice(*lower)])
            assert bottom-top >= minimum, (name,it,bottom-top)
        eye = gs['e']._getGlyphAndOffset()[0].coordinates
        assert eye[34][1]-eye[22][1] >= 115, it


if __name__ == '__main__':
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'fonts/OneUISansFlex-VF.ttf'
    check(TTFont(path))
    print('Verified condensed caption stems and openings.')
