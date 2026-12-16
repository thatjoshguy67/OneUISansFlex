# Adaptive-outline review

Baseline 1.109, `89f7951`. This branch is generator source and notes only.
The separately delivered private TTF/WOFF2 builds were produced from
the committed 1.109 WOFF2; they are not a full build from the original
One UI Sans APP VF 1.000, which is not tracked. The committed production
font and specimen are untouched.

## Changes

Twenty glyph outlines have new localized variation tuples. The
full-size nine opens the pinch at the upper-left bowl. The other
nineteen cover rounded joins in phonetic, Latin Extended, Cyrillic,
subscript, punctuation and quote forms. Composites that reference
those components pick up the repairs. No global width remap or shear
change; regular default outlines, metrics, feature tables and axis
ranges are preserved.

## Checks

- Google Sans Flex 5.000 (Google Fonts upstream `cedf1e9`) was compared
  at matching cap height and relative sample advance, not identical
  axis numbers. It was a reference, not a source of outlines.
- HarfBuzz compared all 3,442 glyphs at 366 variation locations with
  corresponding upright/default-width references at matched other axes.
  This covers approximately 1.26 million paired cases, including
  quarter, midpoint and three-quarter italic settings. No mismatched
  curve-command topology; curvature was compared where adjacent handles
  were at least six units long and the reference tangent was within
  ten degrees. Flags are candidates, not automatic defects.
- At 291 sampled settings, bounds and advances were unchanged between
  the baseline and corrected builds. No previously visible glyph
  collapsed, no significant decrease in advances from 80 to 125 width,
  and no grade-dependent advance change were found.
- The number of glyphs with a tangent-angle increase above 40° fell
  from 18 to 1. The remaining major candidate is in a contextual quote
  alternate (`glyph02848`); 63 glyphs retain at least one lower-threshold
  or higher flag. Not all are visual defects. This is a sampled pass,
  not a claim of a hand-inspected or spotless continuous design space.
- All 648 local checks on the light nine repeat the results in
  [the nine proof](light-nine-proof.md). Only the upper-left inside
  curve changes, without a width or default-outline change.

No published release, website deployment or main-branch update.
