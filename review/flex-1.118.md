# One UI Sans Flex 1.118 wide curves

The width axis still spans 60–151. Below 100, the sides of bowls straighten as they condense. At 100 the outline returns to the original drawing. At 125 the font reaches the wide master from 1.114, including its spacing. From 125 to 151 the bowls keep their curved tops and bottoms as the letters expand further.

## How to compare

Choose **Classic wide** in either offline specimen. In the main playground, go back two samples from the opening screen. Look at the O and e in *Open a new*, the o in *window ·* and the two openings of the 8. Keep weight at 400 and move width through 60, 100, 125 and 151.

## What the build preserves

The build uses the wide outlines, advances, mark anchors and kerning from 1.114 at 125. It adds matching points where the condensed drawings need them. These points coincide on the wide side, so the horizontal straight sections introduced in 1.115 disappear. The stroke and spacing adjustments for the extra expansion start above 125. The source font from before the expansion had no widths above 125.

The regression tests compare all 3,454 glyphs with 1.114 at widths 100, 112.5 and 125 and with 1.117 at widths 60 and 80. They compare drawing commands and advances after skipping zero-length lines at coincident points. The tests also check the individual advances in all three lines of the wide sample. Intermediate positions may differ slightly through rounding of variation coordinates and advances.

A separate raster check covered 33 glyphs at 5,670 settings from width 100 through 151. The number of connected parts and openings matched the regular reference throughout. A spacing scan sampled 11,117 inputs at 1,458 settings. The smallest gap between supported pairs with overlapping vertical ranges was about five units on a 1,000-unit em. These checks cover sampled settings and text.

At width 125, HarfBuzz matched the glyph IDs, advances and offsets of 1.114 for 11,123 inputs at four settings. In Chromium and WebKit, the regular wide sample differed from 1.114 at 33 and 43 edge pixels respectively in an 830 × 490 capture. At width 60, both browsers rendered the sample identically to 1.117 at weights 400 and 900.

Keeping a separate wide master increases the TTF from 15.67 to 23.37 MB and the full WOFF2 from 5.39 to 5.85 MB.
