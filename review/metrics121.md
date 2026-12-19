# Spacing and expanded glyphs in 1.121

## Word spaces

A nonbreaking space now takes the same room as a regular space. A narrow nonbreaking space uses two thirds of that advance, with each variable adjustment rounded to the nearest font unit. The ordinary word space retains its 1.120 HVAR advance. The same values now appear in its outline's phantom points so readers using either source get consistent spacing.

At weight 400 and optical size 18, the advances in units per 1,000 em are as follows.

| Width | Space and NBSP | Narrow NBSP |
| --- | ---: | ---: |
| 60 | 208 | 139 |
| 100 | 255 | 170 |
| 125 | 284 | 189 |
| 151 | 350 | 233 |

## Expanded forms

Beyond Classic wide, Œ and § gain another 12% of their advance by width 151, matching the proportion used for Æ and œ. Each control follows the movement of the original drawing from 100 to 125. The points forming each rounded tip move together. The existing single strokes in I, i and l retain their spacing. At weight 400 the i already has 69 and 68 units beside its dot at width 125. Both gaps stay within two units of those values at 151.

## Pair clearance

Four Cyrillic pairs and 16 accented Latin pairs have more room below width 100. The adjustment depends on width and weight, so changing grade alone preserves text lengths. For the isolated spacing build, a HarfBuzz outline scan checked 161 pairs at 2,268 settings. At weights 100, 200 and 300 and widths 60, 70 and 80, the smallest measured gap for Ґё increased from 9.52 to 19.52 units, and for Тё from 10.99 to 20.99. The scan included both neutral and maximum grade, three slants, three roundness values and three optical sizes.

In a separate raster check of Œ and § at 4,725 settings from width 125 to 151, each retained a single connected shape and one opening. These measurements cover the sampled combinations. The visual review also included the single strokes in *minimum*, *Ill* and *fellow*, and the rounded joins of both expanded glyphs.
