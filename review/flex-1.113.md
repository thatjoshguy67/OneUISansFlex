# One UI Sans Flex 1.113 review

The comparison build is 1.111 (`38dff86`). The final files were produced from the reviewed 1.111 intermediate. The build stores the 1.112 spacing pass as an intermediate before adding the optical changes. The desktop ZIP contains the same TTF as the loose download. Both specimens embed the current WOFF2.

## Spacing

HarfBuzz shaped the test strings with kerning enabled. The scan compared the right and left ink boundaries at shared heights after applying advances and offsets, flattening quadratic segments. It covered extended Latin, small caps, punctuation, Greek and Cyrillic. Sample strings that did not resolve to two supported glyphs were skipped. The measured clearances are approximate and use a 1,000-unit em.

The full set of 14,871 input rows was tested at 486 combinations of three weights, widths, grades, roundness values and optical sizes, with italic on and off. A subset of 1,364 rows covering close pairs was checked at 5,218 sampled settings, including intermediate values. The smallest measured gaps were 5.01 and 4.49 units respectively. These are measurements of outlines. At small sizes rasterization can still make a gap disappear.

`src/clearance.json` stores adjustments for 563 glyph pairs. Each row gives additional advance in design units, indexed by the Cartesian product of the following lists, with optical size varying fastest.

| Axis | Values in order |
| --- | --- |
| Weight | 400, 100, 900 |
| Width | 100, 80, 125 |
| Italic | 0, 1 |
| Roundness | 0, 100 |
| Optical size | 18, 8, 144 |

The initial adjustment for close pairs targeted 14 units of clearance at each sample, using the tightest grade and accounting for half roundness at both endpoints. Additional adjustments protect intermediate weights, particularly before ī and ḯ. The positioning lookup has no grade support, so changing grade preserves the advance. Encoded and typed ff share the correction.

## Shapes and figures

A fresh sweep compared all 3,442 glyphs at 760 settings with upright, normal-width references at the same other settings. It measured turns at corresponding segments after removing slant, using handles at least six units long and reference turns up to ten degrees. The count of glyphs with a turn increase over 40 degrees fell from 38 to zero. Four remained above 35 degrees. No glyph's worst flagged turn increased by more than three degrees. This sweep uses a different sample grid from the historical 63-candidate review. It does not establish that every candidate was a defect or that every shape is perfect.

The changes affect variation data for 50 glyphs directly. They include rounded terminals, small-text apertures, numeral counters and four tabular composites. Shared components propagate the changes. Both HVAR and outline phantom points use the tabular zero advance for the affected threes and fours.

## Runtime checks

- The repository verifier checks font and archive parity, default outlines against 1.111, optical-size behavior, selected joins, spacing, grade neutrality, OpenType features, naming and embedded assets.
- Chrome and WebKit loaded the offline playground, restored the controls and edited text from saved HTML, copied feature settings and downloaded the matching font. Layout checks covered widths from 320 to 1,220 CSS pixels.
- A native Android 17 emulator proof loaded the exported TTF. The test line measured 506 px at both grade endpoints and 415 to 618 px across widths. All ten digits measured 32 px each in both tabular styles at the tested display setting. The proof used app text views. Samsung system installation and system-wide rendering remain unverified.
- A separate off-screen Android Canvas test on a Samsung Galaxy Z Fold8 and the emulator produced byte-identical PNGs at a fixed pixel size. The line measured 528 px at both grades and 432 to 642 px across widths. Each tabular digit advanced 52 px in both styles. This test initialized a fallback map from the supplied file in the test process only. It did not exercise the system font picker or replace the phone's font.

The optional [Android proof](AndroidFontProof.java) takes a TTF input path and a PNG output path. It is a standalone Android test runner for the tested Android 17 framework. Compile it against the Android SDK and convert it with D8 for an isolated `app_process` run. Its process-local font initialization uses internal framework methods that may vary by Android version.
