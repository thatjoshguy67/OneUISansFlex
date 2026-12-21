"""Check 1.121 space metrics, variable advances and the expanded tips."""
from itertools import product

import uharfbuzz as hb

from .figures119 import check_metrics


def check(font, desktop=None):
    for name in ('space', 'uni00A0', 'uni202F', 'OE', 'section'):
        check_metrics(font, name)
    for weight, optical in product((-1, 0, 1), repeat=2):
        previous = {}
        for width in (-1, -.5, 0, .25, .5, .75, 1):
            gs = font.getGlyphSet(location=dict(wght=weight, wdth=width, opsz=optical),
                                  normalized=True)
            assert gs['uni00A0'].width == gs['space'].width
            assert abs(gs['uni202F'].width - gs['space'].width * 2/3) <= 2
            for name in ('OE', 'section'):
                assert gs[name].width > previous.get(name, 0)
                previous[name] = gs[name].width

    for name, tips in [('OE', (33, 57, 73)), ('section', (26, 66))]:
        for weight, rounding in product((-1, 0, 1), (0, .5, 1)):
            def points(width):
                gs = font.getGlyphSet(location=dict(wght=weight, wdth=width, ROND=rounding,
                                                    slnt=-1, GRAD=1), normalized=True)
                return gs[name]._getGlyphAndOffset()[0].coordinates
            classic, expanded = points(.5), points(1)
            for i in tips:
                moves = {(u-x, v-y) for (x, y), (u, v) in
                         zip(classic[i:i+8], expanded[i:i+8], strict=True)}
                assert len(moves) == 1 and next(iter(moves))[0] > 0, (name, i, moves)


    if desktop is not None:
        check_pairs(desktop)


def check_pairs(desktop):
    # The first advance includes the shaped pair adjustment. The display
    # cut at weight 200 is especially tight next to a Cyrillic diaeresis.
    for width, expected in [
        (60, [392, 360, 396, 392, 280, 296, 278]),
        (80, [405, 421, 411, 406, 291, 308, 284]),
        (100, [418, 481, 423, 418, 299, 319, 290]),
    ]:
        for grade in (-75, 0, 75):
            desktop.set_variations(dict(wght=200, wdth=width, opsz=144, GRAD=grade, ROND=0, slnt=0))
            for pair, advance in zip('Гё Тё Ґё Ѓё ĭì ǐĭ ïï'.split(), expected, strict=True):
                buf = hb.Buffer()
                buf.add_str(pair)
                buf.guess_segment_properties()
                hb.shape(desktop, buf)
                assert buf.glyph_positions[0].x_advance == advance, (width, grade, pair)
