"""Check the Greek and Cyrillic turns in the shipped One UI Sans Flex TTF."""
from itertools import product
from pathlib import Path
import sys

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.scripts119 import TARGETS, runs


def verify(font):
    arcs = {name: list(runs(font['glyf'][name], recipe))
            for name, recipe in TARGETS.items()}
    for weight, grade, italic, rounding, size in product(
            (100, 400, 900), (-75, 75), (0, 1), (0, 100), (8, 144)):
        previous = {}
        for width in (60, 62.5, 80, 95, 100, 125, 151):
            loc = dict(wght=weight, GRAD=grade, slnt=-11*italic, ROND=rounding,
                       opsz=size, wdth=width)
            gs = font.getGlyphSet(location=loc)
            for name, turns in arcs.items():
                coords = gs[name]._getGlyphAndOffset()[0].coordinates
                for extra, original in enumerate(sorted(TARGETS[name])):
                    j = original + extra
                    height = abs(coords[j+1][1] - coords[j][1])
                    # The straight section grows with condensation. Verify
                    # that both points coincide on the entire wide side.
                    if width < 100:
                        assert 0 < height < previous.get((name,j), 1000), (name,j,loc)
                    else:
                        assert coords[j] == coords[j+1], (name,j,loc)
                    previous[name,j] = height
                for control, end, _ in turns:
                    # A control reversing in y creates a dent. Allow one
                    # unit for rounding where the curve meets the horizontal.
                    y = [coords[k][1] for k in (*control, end)]
                    sign = 1 if y[-1] > y[0] else -1
                    assert all((b-a)*sign >= -1 for a,b in zip(y,y[1:])), (name,control,loc)


if __name__ == '__main__':
    verify(TTFont(sys.argv[1] if len(sys.argv)>1 else ROOT/'fonts/OneUISansFlex-VF.ttf'))
    print(f'Checked {len(TARGETS)} Greek and Cyrillic drawings across seven widths.')
