# One UI Sans Flex 1.115 width review

The width axis now runs from 25 to 151. Its default is 100. The value describes a design position. A word at 25 will generally take more than a quarter of its normal space.

## What to look for

Try **Followers +68** at weight 200 and width 69. Move toward 25 while watching the left edge of the e and both counters of the 8. Then raise the weight and roundness and watch the tips of the 6 and 9. At the wide end try **Eight**, **Thousand,** and **Ninety**.

At weight 200 and width 69, the straight portion of the left side of the o measures 132 units and its left bearing measures 43 units on a 1,000-unit em. The e has a 133-unit straight section. At width 25 the two sides measure 260 and 251 units respectively. The extra space between strokes and the increasingly upright sides help the counters stay legible.

New tangent points separate along the vertical axis in condensed designs and along the horizontal axis in wide designs. Additional masters at 62.5 and 125.5 control how early the flat sections appear. Stroke compensation uses the difference between adjacent weights. The m, n, h, w, v and y also have local adjustments at their joins.

The build fits the shoulders of a, c, e, g, s, C, G, S, 2, 3, 5, 6 and 9 to the direction of their cuts. Each rounded terminal shares its tangent with the adjacent curve. The earlier intermediate roundness corrections fade out toward the new extremes. The two sides of a full round tip meet even after integer rounding and italic shear.

## Checks

- The width-100 checks compare every glyph's advance and drawing commands against 1.114 at four settings. The comparison omits zero-length lines where new points coincide. Two additional fractional settings had identical advances and a maximum coordinate difference below 0.00013 units in HarfBuzz.
- The curve checks cover straight-to-curve transitions at seven widths, three weights and three roundness settings. At weight 900, grade 15 and optical size 144, the largest measured tangent error for the six curved numeral ends was below 2° at roundness 58 and 85 across six widths.
- The spacing pass adjusted 491 pairs. An external HarfBuzz scan sampled 11,117 input strings across 648 locations including widths 25, 62.5, 125.5 and 151. For strings that shaped to two supported glyphs with overlapping vertical ranges, the smallest measured horizontal gap was about seven units. This scan samples the outlines at matching heights.
- The desktop TTF, ZIP, both web fonts and embedded specimens passed verification. The offline playground passed the Chromium and WebKit checks.
- The offline playground and compact specimen both expose the entire axis. The earlier comparison fonts keep their original ranges. They stop changing when a slider passes their limits.

## Scope

The most detailed drawings are for the Latin alphabet and lining figures. Other scripts and symbols have more conservative width adjustments. Some narrow stems, marks and smaller figures retain their earlier endpoint drawings. The spacing sample cannot rule out contact in every language or intermediate combination. Applications that bundle an earlier font or restrict the width range need a separate update.
