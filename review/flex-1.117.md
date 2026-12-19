# One UI Sans Flex 1.117 width and stroke review

The shipped width range is **60–151**, with 100 as the default. The minimum preserves the proportions of the previous width 60. Weight remains independent at 100–900.

## What changed

The condensed Black drawings have lighter crossbars and more space inside a, e, m and 8. The diagonal joins of w, N and y carry less ink. The new S and s spines have longer turns and a shorter straight section. The dot above i and j is smaller, the plus has longer arms, and the upper and lower bowls of 3 and 8 meet with a short rounded turn. The second arch of the hairline m has a stronger connection to its stem.

In the offline playground, go back one sample from the opening screen. Compare **Narrow text** and **Narrow Black** on *Followers +68* and *acges 23569*. Both presets use width 60, grade 0, upright letters, roundness 0 and optical size 18. The **Condensed** preset uses width 80.

## Measurements

Measurements use a 1,000-unit em. At width 60 and weight 400 the shaped advances are unchanged at 5,016 units for *Followers +68* and 4,586 units for *acges 23569*. At weight 900 the first line changed from 5,720 to 5,722 units through integer rounding.

At width 60 and weight 900, with other axes at their defaults, the eye of e grew from about 90 to 102 units in height. Both openings of m grew from about 100 to 110 units in width. The dot above i narrowed from about 193 to 182 units. The vertical stem remains about 170 units wide.

## Build and checks

Width 25 remains a construction master. The generator resamples the negative width contributions to outlines, advances, anchors and kerning for the shorter range. It keeps the intermediate shoulder adjustment at 62.5. It rounds complete master positions before taking differences and refits the rounded tips at the new endpoint. The normal and expanded drawings keep their original variation data.

The regression suite checks that old width requests below 60 resolve to 60. It checks the historic width-60 proportions, the joins of 6 and 9, the width of the dot and several heavy counters. It also compares the drawings and advances of all 3,454 glyphs at four width-100 settings.

A separate HarfBuzz and Cairo scan checked the number of connected parts and openings in 37 glyphs at 4,410 combinations of width, weight, grade, italic, roundness and optical size. All sampled counts matched. A spacing scan covered 11,132 inputs at 1,620 settings across widths 60–151. The smallest measured gap was about five units among supported pairs with overlapping vertical ranges.

These scans use sampled outlines and raster masks. They cannot guarantee every glyph combination or small-size appearance in a specific app. Existing copies of the font in other apps need a separate update.
