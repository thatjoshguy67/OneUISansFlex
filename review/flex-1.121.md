# One UI Sans Flex 1.121

The width axis remains 60–151. The 3,454 existing drawings match 1.120 at the tested normal and Classic Wide settings. The comparison accounts separately for the two nonbreaking spaces. The new font contains 3,463 glyphs.

## Type and spacing

- [Spacing and expanded forms](metrics121.md) covers Œ and §, the two nonbreaking spaces and 20 condensed pairs.
- [Small text](caption121.md) covers heavier condensed captions and the 10–16 px comparison. The smallest Black captions can still have gaps smaller than one pixel.

Narrow Text (60) and Expanded (151) each have upright, bold, italic and bold italic styles. The former Expanded styles keep their coordinates at 125 and are now called Classic Wide. The new instances come after the existing ones to preserve their indices. The STAT width labels and the named instances agree.

## Numbers

At width 60, weight 400 and optical size 18, the upper spine, lower spine, opposite side and crown of 6 measured 71, 86, 74 and 76 units. The revised 6 and 9 both measure 76 units at all four positions. The bowl turns through 88 units vertically at the join, up from 53. The adjustment fades out at width 100 and keeps the original advances. It applies to the standard and tabular lining digits. Both figures retained a single connected shape and opening across 9,900 sampled settings each. A separate comparison before and after this correction checked the advances of all four lining and tabular forms at 5,940 settings. All matched. The outlines at widths 100–151 also matched at every sampled setting.

At width 60, weight 900, grade +75 and optical size 8, both upright digits measure 128 units across the two parts of the spine, the opposite side, crown, middle and base. The opening follows a continuous curve with just eight straight units on each side. The heavy correction fades to zero at weight 400 and width 100.

With fractions turned on, the shaping rules reserve complete fraction drawings for a whole numerator and denominator. For example, *1/32* now uses a raised 1, the fraction slash and two lowered digits. Previously it used the drawing for ⅓ followed by a lowered 2. The date *12/05/2026* stays on the baseline.

The regression tests cover 18 dedicated fractions with both slash characters and with additional digits on either side. The clock, follower count and percentage examples use tabular figures. In the browser tests, the strings *1/32 3/12* and *3/32 1/12* share the same digits. This accounts for the different widths of reduced 1 and 3 at display optical sizes.

## Interface symbols

The full desktop and web fonts and the Latin subset include ← → ↔ ✓ ✗ ★ ☆ ♥ ⋯. Arrows follow the advance of M, ticks follow H, the star and heart shapes follow O, and the centred dots reuse the ellipsis. The symbol study checked the connected parts and openings in 48,600 raster masks across 5,400 combinations of the six axes. The offline atlas shows a single drawing for each new character because the original font has no counterpart.

## File sizes in bytes

| File | 1.120 | 1.121 |
| --- | ---: | ---: |
| Desktop TTF | 22,925,844 | 22,541,068 |
| Full WOFF2 | 5,789,884 | 5,734,280 |
| Latin WOFF2 | 2,390,516 | 2,404,608 |
| Desktop ZIP | 8,299,175 | 8,313,217 |

The build groups kerning classes and checks that the same glyph pairs retain their positioning records. It compares the decompressed WOFF2 payload before keeping a smaller Brotli stream. With the additional glyphs and positioning data, the Latin web font and ZIP remain slightly larger than 1.120.

## Combined checks

A second build from the unpacked 1.120 input reproduced the 1.121 master byte for byte. The font verifier checks the desktop and full web outlines at seven settings, the Latin subset, positioning, metadata, review records and embedded files. Chromium and WebKit loaded both offline specimens and exercised the new samples, glyph filter, fraction spacing and exports.

An off-screen Android Canvas test on a Fold8 checked the new spacing and fraction rules at widths 60, 100, 125 and 151. The mixed-script line kept its 1.120 lengths at both grade extremes at five widths. The same test rendered the rounded Black 6 and 9 at width 60, grade +75 and optical size 8. This used the supplied font in a temporary process. It did not change the system font or exercise a particular widget.
