# One UI Sans Flex 1.114 review

## Text and spacing

The small-cap substitutions now cover the five encoded f ligatures and their shaped equivalents. The verifier compares typed and pasted words with ligatures on and off, including office, file, flow, waffle and off. It checks both outlines and positions.

The additional positioning lookup in `src/spacing114.json` covers 3,483 glyph pairs. The rows use the same axis order as [the 1.113 spacing review](flex-1.113.md). They add space to the previous positioning result. The calculation uses the tightest grade at each sampled location, keeping the lookup independent of grade. Intermediate locations needed extra space on 68 pairs.

A HarfBuzz scan of the exported TTF used 7,372 candidate strings at 1,480 settings, including 400 random locations. It compared the horizontal boundaries of outlines at shared heights for strings shaped into two supported glyphs. The smallest measured gap was approximately 5.03 units on a 1,000-unit em. At small pixel sizes adjacent strokes can still look joined.

## Accents and line height

Latin H with a combining acute now uses the normal top anchor. The Greek tonos rule still applies to Greek Eta. Circumflex j and dotless j inherit the below-mark anchor of j. The new I and l have their own base anchors.

The original typographic and hhea ascent, descent and line gap stay at 1,024, −312 and 0. The head table covers the sampled unpositioned glyph extremes of 1,101 and −333. The Windows clipping bounds cover the sampled two-mark stacks, which reached 1,232 and −471. The font requests typographic line metrics. Older renderers using Windows metrics for line spacing may show taller lines.

The Fold8 off-screen Android Canvas check used a temporary process with the exported TTF and its own fallback map. At 64 px the tall capital sample measured 70 px above the baseline. Android initially reported a padded top of 68 px. With the updated bounds it reported 71 px. The normal ascent was 66 px. Apps that disable font padding or constrain lines to a fixed height should allow additional space for tall accents. Stacks such as a dot below a descender can extend beyond even the padded bounds. The check left the device settings untouched and did not exercise the system font picker.

## Optical size and alternates

At optical sizes 10, 12, 14 and 16 the internal openings of b, d, g, o, p, q, 6 and 9 widen. The exterior and advances stay fixed. The changes taper away toward Hairline and disappear at optical size 18. The four rounded italic curves flagged in 1.113 now turn by less than 5 degrees at their original worst settings. A repeat of the 760-setting sweep on the revised core outlines found no turn increase over 35 degrees among the original 3,442 glyphs.

The optional zero and ss01 features add 12 glyphs across regular, small-cap, old-style and tabular forms. The alternate I has crossbars and the lowercase l and numeral 1 have distinct feet. The figures preserve their nominal advances. Proportional pair spacing can change with the alternates. Tabular clock strings remain equal in width. The Fold8 reported 52 px per tabular digit for both numeral styles and the same 528 px sample width at both grade endpoints.

## Distribution

The TTF decreased from 14,821,256 to 13,685,968 bytes. The export omits variation deltas only when interpolation reconstructs every original delta exactly. The complete WOFF2 grew from 4,511,968 to 4,630,472 bytes with the expanded positioning and glyph coverage. The optional Latin WOFF2 is 1,906,940 bytes and retains 1,133 encoded characters and 1,728 glyphs. It includes Vietnamese, combining marks, currency, punctuation and selected symbols. Use the full font for Greek and Cyrillic.

The verifier compares the original default outlines with the embedded 1.111 reference, all 3,454 desktop and web glyphs at five settings, and positioned samples in the Latin subset. The optional offline browser test covers feature controls, CSS, saved files, responsive layouts, the Latin font and the full download.
