# Light-weight nine proof

Baseline: 1.109, commit `89f7951436dc1ee2a3459e7d0aed46ac119e75c2`.

The full-size nine has a thin spot around the upper-left bowl at light
weight, 125% width, −75 grade, full italic, full roundness and optical
size 144. The patch adds support-weighted adjustments to two control
points on the inner contour. The outer contour, tail and advance width
are unmodified. All added supports have zero effect at 400 and above.

The separate local TTF/WOFF2 proof used the checked-in WOFF2 as its input
and exactly these four variation tuples. It is not an upstream rebuild:
the original APP VF 1.000 source is not in Git, and the initial proof branch left the
committed font and playground files at the baseline.

At the affected location, radial thickness measured at 106°–156° at
five-degree increments improved from 13.2–18.9 units to 22.1–22.7 units.
The 648-setting nine-specific regression found unchanged advances and outer
contours throughout, and exact outline parity at weights 400 and 900.
A HarfBuzz bounds and advance sweep tested all 3,442 glyphs at 291
locations per font. No visible glyph collapsed, no grade-dependent
advance was found, and this local proof did not alter advances or external
bounds. This sweep is not a visual sign-off on every outline.

Reference: the Google Fonts build of Google Sans Flex 5.000 (upstream
`cedf1e9`). At matching cap height, with regular weight and optical
size 18, Google widths roughly 72 and 119 produced the same relative
sample advances as One UI widths 80 and 125. One UI uses an `ital`
scale, not degree-valued `slnt`. No outline or point was copied.
