# Optical width proof (not deployed)

Baseline: reviewed 1.109 at `ac8ebede5f021ba48530b4165fc56b20ffbcd883`.
Use the exact baseline WOFF2 or the TTF inside its desktop ZIP, not the
earlier loose TTF. The release uses no Google outlines.

## Design

- At width 80, shorten the long straight sections in O and o and
  give the matching inner and outer sides room without changing the
  stroke width at the extrema. Make the U turn deeper, open the e
  aperture, and smooth the n shoulder. Existing components inherit the
  changes. This is not a line squeeze or a new tracking value.
- At width 125 the less assertive adjustments pull the widest bowls
  inward slightly and rework the U turn, keeping the same advance.
- At width 100 all new supports evaluate to zero, whatever the
  other settings. Italic compensation carries vertical movements
  through the continued shear.

The attached specimens compare the owner's phrase at matched width
against current One UI, a mechanical squeeze, and Google Sans Flex
5.000. The final ramp shows width 80, 90, 100, 112 and 125.

## Checks

- All 3,442 glyphs, 291 sampled settings: unchanged advances, no new
  bounding-box collapses, no decreases from width 80 to 125, and no
  grade-related advance changes. Changed extents are intentional.
- All 3,442 glyphs, 366 paired outline-coordinate comparisons: no command
  topology differences. The tangent scan found the same 63 candidate
  glyphs as the baseline, with no new candidate or >3° worsening.
  Sampled regression coverage is not a full continuum or a visual
  sign-off on every language.
- Shape tables and six axis ranges are unchanged. TTF and WOFF2 use
  the same new variations. Existing light-nine and rounded-join fixes
  are retained.

## Reproduce

```sh
python review/optical_width.py fonts/OneUISansFlex-VF.woff2 /tmp/optical-proof.woff2
```

Source-only proof branch. No changes to main, beta or production.
