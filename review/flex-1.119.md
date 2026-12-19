# One UI Sans Flex 1.119 review

Width stays at **60–151**, with the original drawing at 100 and the curved wide master at 125. The regression suite compares all 3,454 drawings and advances with the 1.114 references at normal and wide settings. It also checks the individual advances in *Open a new*, *window ·* and *1234567890* at Classic wide.

## Condensed text

At width 60, weight 400 and optical size 8, the standalone i and the i in fi both have an 81-unit stem on a 1,000-unit em. Across 162 caption settings the maximum difference fell from nine to two units. The capital I and H differed by up to 22 units before the change and about four units afterwards. The correction includes the alternate I and l. It tapers away toward weight 100, width 100 and optical size 18.

At width 60, weight 900, grade +75, roundness 100 and optical size 8, the gap between the strokes of a increased from 15 to 35 units. The opening of e grew from 57 to 74 units and its eye from 106 to 116. The opening of c grew from 116 to 138. The advances stay fixed.

Twenty-five Greek and Cyrillic drawings have new straight sections at the sides of their bowls. Forty-two more inherit the changes through components. The curves travel a shorter distance in heavy weights and small counters, including the two bowls of в. At width 100 the extra points coincide again. The verifier checks each transition at seven widths.

## Figures and spacing

The width extension above 125 now covers 69 reduced figures and related glyphs plus figure space and punctuation space. Reduced advances grow by approximately 12% between 125 and 151. Figure space follows the tabular digits and punctuation space follows the period. The checks compare the advance deltas in HVAR with the phantom points in the outlines. Five condensed fractions also have new component positions in heavy weights. In particular the slash stays clear of 7 in ⅐ and 5 in ⅖.

The new spacing table covers 456 pairs. Each row contains adjustments in font units, with optical size changing fastest. The axis order is weight (400, 100, 900), width (100, 60, 125, 151), italic (0, 1), roundness (0, 100) and optical size (18, 8, 144). Measurements use the tightest clearance across grades to keep line lengths stable when grade changes. The build maps the width 125 peak to the midpoint of the positive width axis.

## Checks

The regression suite checks each adjusted pair at the location of its largest correction and samples intermediate combinations, including īŤ at weight 250. It checks the internal gaps in 18 fractions at 27 settings. The Latin web subset includes the extra fractions, superscripts and subscripts. The browser tests exercise their widths in Chromium and WebKit.

The separate off-screen Android proof uses a temporary Canvas process on the Fold8. Pass a third argument of `metrics` to the Java proof for the width and grade checks. Run the drawing proof separately with just the font and output paths. The sample includes the 10–16 px UI text, *Followers +68*, the Classic wide line, Greek and Cyrillic, and fractions. This tests the supplied font in Android text rendering. It does not exercise the system font picker or a specific widget.

The desktop and web exports share the same variation data. The build adds together corrections with identical regions before choosing interpolation points, groups matching width rows to help compression and compacts the positioning tables. It retains all six axes and the full glyph set in the desktop and multilingual web fonts.

A separate HarfBuzz and Cairo scan counted connected parts and openings in 137 glyphs at 5,400 combinations of all six axes. Each matched its regular reference. The spacing scan tested 456 pairs at 3,582 distinct locations. The smallest measured gap was 10.2 units on a 1,000-unit em. These checks cover selected glyphs and settings. At small pixel sizes, text can still look tight even when the outlines stay apart.

## Packaging and Android results

After reconstructing omitted points, all 485,158 combined variation records and the width deltas of all 3,454 glyphs matched the unpacked drawings. Measured in bytes, the desktop file went from 23,373,844 to 22,839,308, the full WOFF2 from 5,847,452 to 5,728,172 and the Latin subset from 2,388,968 to 2,340,968. The desktop ZIP went from 8,371,419 to 8,228,357.

The Fold8 rendered the same bitmap before and after the final repacking. The mixed-script sample measured 533, 588, 637, 770 and 924 px at widths 60, 80, 100, 125 and 151. Each measurement was identical at grades −75 and +75. The ½ advance grew from 126 to 141 px at 96 px text size between widths 125 and 151. Temporary files were removed after each run.
