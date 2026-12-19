# One UI Sans Flex 1.120 width comparison

The width axis still spans 60–151. The default drawing at 100 and the earlier wide drawing at 125 anchor the transition. The corrections below 100 and above 125 use separate variation regions. Neither region changes advances, kerning or line metrics.

## Shorter sides below 100

The condensed drawings keep their horizontal positions. The points on the sides and shoulders move vertically toward the normal drawing, allowing each curve to begin turning sooner. At width 60 and weight 400, the straight part of the lowercase o falls from 181 to 60 units on a 1,000-unit em. It measures about 32 units at width 80 and closes at 100. The outside width of the o stays at 357 units at the narrow end.

The correction depends on the shape of the letter. The arch of n gets more movement than the bowl of g. The 6 and 9 retain their short inner joins so the bowl meets the spine cleanly. At Black, the strokes have less room to move. The build halves the correction there and protects the openings of a, c and e and the waist of 8. Rounded terminals move together, and the italic corrections follow the existing slant.

The changes extend to selected Greek and Cyrillic bowls, ligatures, alternate forms and the accented letters built from the adjusted components.

## More ink beyond 125

Each expanded drawing uses its own grade variation to determine where to add ink. At width 151, weight 400 and neutral grade, the top stroke of o grows from 80 to 85 units and the left stem from 94 to 99. The added weight fades toward both grade limits to preserve the lightest and heaviest settings.

## Checks

The regular comparison uses optical size 18, neutral grade, upright letters and roundness 0. The regression suite checks both sides of o, its top stroke and its left stem at eight widths. It checks the original reference outlines and the advances of *Open a new*, *window ·* and *1234567890* at Classic wide.

A separate raster scan compared the number of connected parts and openings in 225 glyphs at 5,400 combinations of the six axes with their regular references. All counts matched. The 456 pairs adjusted in 1.119 retained a minimum measured clearance of 10.2 units across 3,582 settings. A broader scan of 11,117 inputs at 224 settings found a minimum of 5.12 units among supported pairs with overlapping vertical ranges. These checks sample the design space and do not guarantee how every app will rasterize small text.

The 1.120 and 1.119 desktop fonts produced the same drawing commands for all 3,454 glyphs at widths 100, 102.5, 112, 120 and 125 across four combinations of the other axes. Their base outlines, metrics, kerning and substitution tables match byte for byte. An independent rebuild from the earlier construction masters reproduced the 1.120 master exactly.

The Fold8 rendered the desktop font off-screen. The mixed-script sample kept the same lengths as in 1.119 at the five tested widths and both grade limits. No system font or device settings changed. The proof covers Android Canvas with the supplied font and does not exercise a specific widget.
