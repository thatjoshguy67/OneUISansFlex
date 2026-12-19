# Condensed captions in 1.121

At 10–12 px, the densest rounded captions left little white space inside **a**, **e** and **8**. The correction opens the ends of **a**, **e** and **g** and enlarges the spaces inside those letters and both sets of **6**, **8** and **9**. The tabular figures inherit the same changes. The strokes keep their existing outer bounds, and the italic drawings carry the vertical changes along their slant.

The caption adjustment applies only below width 100, above weight 400 and below optical size 18. Corrections peak at width 60, weight 900 and optical size 8. They taper to zero at the three boundaries. The light samples retained distinct strokes and open counters, so this pass leaves those outlines alone.

At the peak correction with grade +75, roundness 100 and upright text, the following distances are in units per 1,000-unit em.

| Measurement | 1.120 | 1.121 |
| --- | ---: | ---: |
| Vertical gap at the opening of a | 35 | 53 |
| Vertical gap at the opening of e | 74 | 86 |
| Vertical gap above the tail of g | 49 | 63 |
| Height of the eye of e | 116 | 128 |
| Width of the upper counter of 8 | 139 | 167 |
| Width of the upper counter of old-style 8 | 111 | 143 |

The heavy condensed lining 6 and 9 also have a separate correction above weight 400 at all optical sizes. It rounds the opening and the join between the spine and bowl. At optical size 8, it compensates for the extra opening introduced by the caption adjustment.

At width 60, weight 900, optical size 8, full roundness and grade +75, the inside turn is 75 units from the crest. Two points coincide there to avoid a short flat step. The bowl starts at about 59 degrees and turns progressively towards the horizontal. The regression test measures the midpoint of each of the three curves against the reference arc. The checks cover stroke thickness, the shape of the opening and the slope of the turn at three grades and three roundness settings.

## Checks

These comparisons isolated the caption change against the unpacked 1.120 master. A HarfBuzz and Cairo scan compared nine drawings across 11,340 settings each. All 102,060 raster masks retained their reference counts of connected parts and internal openings.

A second check rendered *Followers +68*, *age 689*, *Bluetooth*, *09:46* and old-style figures with FreeType at 10, 12, 14 and 16 px. Optical size was either 8 or the numeric pixel size. The 384 comparisons covered widths 60 and 80, weights 200 and 900, both italic and roundness extremes, and grades −75, 0 and +75. The main line kept its length in every case. All 192 light samples were pixel-identical. At the smallest size, the finest gaps in Black can still measure less than one pixel. Their appearance depends on rasterisation.

After the heavy 6 and 9 adjustment, a repeat comparison against the first 1.121 build added weights 400 and 650 to the same grid. All 768 samples kept their line lengths. The 384 samples at weights 200 and 400 were pixel-identical. A point comparison of the final taper against the first balanced Black figures at 3,456 settings per digit found changes only in the shoulder and join. The counter outlines stayed intact.
