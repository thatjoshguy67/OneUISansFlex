<div align="center">

<img src="docs/readme/icon.png" width="112" alt="One UI Sans Flex icon">

<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/readme/title-dark.png">
    <img src="docs/readme/title.png" width="311" alt="One UI Sans Flex">
  </picture>
</h1>

An unofficial six-axis variable font based on One UI Sans APP VF, by Josh Skinner.

[![6 variable axes](https://img.shields.io/badge/axes-6-7F52FF)](#axes)
[![Desktop font](https://img.shields.io/badge/desktop-TTF-blue)](#try-it)
[![Web font](https://img.shields.io/badge/web-WOFF2-green)](#web-example)

[![Stars](https://img.shields.io/github/stars/thatjoshguy67/OneUISansFlex?style=flat)](https://github.com/thatjoshguy67/OneUISansFlex/stargazers)
[![Last commit](https://img.shields.io/github/last-commit/thatjoshguy67/OneUISansFlex)](https://github.com/thatjoshguy67/OneUISansFlex/commits/)
[![Contributors](https://img.shields.io/github/contributors/thatjoshguy67/OneUISansFlex)](https://github.com/thatjoshguy67/OneUISansFlex/graphs/contributors)

[Desktop&nbsp;font](fonts/OneUISansFlex-VF-desktop.zip) · [Offline&nbsp;playground](One%20UI%20Sans%20Flex.html) · [Axes](#axes) · [Web&nbsp;example](#web-example) · [Build](#verify-or-rebuild)

[Font rights](LICENSE.md#font-rights) · The MIT and CC BY 4.0 licences exclude the fonts, including embedded copies.

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/specimen.png">
    <img src="docs/readme/specimen.webp" width="800" alt="Galaxy 12:45 varying in weight, width and slant, with the current values shown underneath">
  </picture>
</p>

</div>

## Try it

Version **1.122** preserves the original proportions at the default settings. Adjust weight, width, grade, slant, roundness and optical size independently.

Download [One UI Sans Flex.html](One%20UI%20Sans%20Flex.html) and open the file in a browser. The fonts are embedded, so it works offline. Edit the specimen, move the six sliders and use **Save HTML** to keep a copy with your settings.

- [Desktop TTF](fonts/OneUISansFlex-VF.ttf) or [ZIP archive](fonts/OneUISansFlex-VF-desktop.zip) of the same font
- [Full variable WOFF2](fonts/OneUISansFlex-VF.woff2) for multilingual pages
- [Latin variable WOFF2](fonts/OneUISansFlex-Latin.woff2) for Latin interfaces, including Vietnamese
- [Compact offline specimen](Private%20specimen.html) for the optical spacing and light nine presets
- [Glyph review](review/review.csv) with the original test settings and decisions for all 186 flagged glyphs

The playground opens on **ffȉ ffǐ ffĭ ffĩ ffī** at regular weight beside 1.111. Select **OpenType** and **Try sample** to experiment with tabular or proportional spacing, old-style or lining figures, small caps, fractions and ligatures. Enable **Slashed zero** or **Distinct I, l, 1** to try the optional forms. **Copy CSS** and **Save HTML** include these settings.

**Interface preview** shows the same design on a clock, a notification and a settings list. With **Auto** enabled, each element uses the optical size appropriate to its own text size. **Play presets** cycles through the designs. Pause it or move a slider to take over. Transitions respect the system setting for reduced motion.

## Changes

Version 1.122 exposes Slant (`slnt`) for Figma. Use 0 for upright and −11 for the original full italic. To migrate existing CSS, multiply the old `ital` value by −11. Named italic styles retain their original shapes.

Version 1.121 adds **← → ↔ ✓ ✗ ★ ☆ ♥ ⋯** to both the full font and Latin web font. Select **New symbols** in Glyph review or go back five samples from the opening screen. Go back once more and enable **Fractions** to compare *1/32*, *3/32* and *1/1000*.

**Narrow Text** at 60, **Classic Wide** at 125 and **Expanded** at 151 are available in desktop font menus. Each has regular, bold, italic and bold italic styles. The playground’s Expanded preset uses weight 540. Select weight 400 for the desktop regular style.

Condensed 6 and 9 have more even strokes and a rounder join between the spine and bowl. Condensed captions have larger openings in heavy weights. Twenty Latin and Cyrillic pairs gain clearance in narrow text. A nonbreaking space now matches a word space, and a narrow nonbreaking space takes about two thirds of the same width. Œ and § continue expanding beyond 125. The original default and Classic Wide drawings are unchanged. See the [1.121 review](review/flex-1.121.md) for checks and measurements.

Version 1.120 shortens the straight sides of condensed letters and gives their curves more room to turn. Beyond **Classic wide**, strokes gain a little weight to balance the longer spans. Widths 100–125 retain their original drawings. The width range stays at 60–151 and text keeps the same spacing as 1.119.

To compare, go back one sample for **Followers +68** or two for **Open a new window ·**. Choose **Narrow text** and move the width slider through 60, 80, 100, 125 and 151. This keeps weight at 400. See the [width comparison](review/flex-1.120.md) for measurements and checks.

Version 1.119 refines condensed text below optical size 18. The stems of i, j and I match their neighbours more closely, and a, c and e have more room between strokes. Greek and Cyrillic bowls gain straighter sides below width 100. The original **Classic wide** curves remain intact.

Reduced figures, including ½, x² and H₂O, keep widening from 125 to 151. The Latin web font now includes the additional fractions and raised and lowered characters. The [1.119 review](review/flex-1.119.md) covers the drawings, 456 spacing adjustments and device checks.

To compare the new samples, go back three times from the opening screen for Greek and Cyrillic, or four times for fractions. Try **Narrow Black** with optical size 8, then compare **Classic wide** and **Expanded** at the same weight.

Version 1.118 restores the wide curves from 1.114. The longer straight sides appear only below width 100. **Classic wide** sets width 125 and weight 400. The wider settings continue those curves to 151.

In the offline playground, go back two samples from the opening screen to **Open a new window ·** and **1234567890**. Switch between **Classic wide** and **Narrow text** to compare the two ends at the same weight. The [wide curve review](review/flex-1.118.md) covers the reference drawings and checks.

Version 1.117 limits width to **60–151**. The default stays at 100 and weight still spans 100–900. Width 60 keeps the proportions of the earlier 60 setting. Existing requests below 60 stop at 60. The narrow end has lighter horizontal strokes, more open counters in heavy text, smoother S curves and a smaller dot on i and j.

Go back one sample from the opening screen to **Followers +68** and **acges 23569**. Choose **Narrow text** for weight 400 or **Narrow Black** for weight 900. Both use width 60. See the [width and stroke review](review/flex-1.117.md) for measurements and compatibility checks.

Version 1.116 redrew 26 letters and figures for very narrow text, including the joins in 6 and 9. Its Ultra condensed preset was retired in 1.117. The [narrow width review](review/flex-1.116.md) covers the drawings, spacing and tests.

Version 1.115 extends width to **25–151** and keeps the original appearance at **100**. Condensed letters and digits gain longer straight sides, tighter turns and more room around the strokes. Expanded bowls flatten across the top and bottom. Try **Followers +68** and **Eight / Thousand, / Ninety** in the sample list. The [width review](review/flex-1.115.md) covers the curve fixes, spacing tests and remaining limits.

Version 1.114 makes typed and pasted f ligatures match in small caps. It adjusts spacing in words such as «loď», «cieľ» and puffy, corrects accent placement on H and j variants, and gives stacked accents more room. It refines four rounded curves and opens the counters of b, d, g, o, p, q, 6 and 9 below optical size 18. The original 3,442 default outlines remain unchanged. The 12 new glyphs are optional. See the [1.114 review](review/flex-1.114.md) for measurements and limitations.

Version 1.113 opens selected letters, small caps and numeral counters at caption sizes. It smooths rounded joins in phonetic letters, Cyrillic, combining marks and symbols. Tabular 3 and 4 now keep the same width as the other digits at display sizes, including old-style figures. All 3,442 default outlines match 1.111.

The 1.112 spacing pass is included in 1.113. It adjusts 563 glyph pairs across Latin, Greek, Cyrillic and small caps, including accented letters after ff and quotes, QX, QA and f». See the [spacing and outline review](review/flex-1.113.md) for the test coverage and limitations.

Version 1.111 adjusts spacing after ff and opening quotes, including before accented i. Pasted ﬁ ﬂ ﬀ ﬃ ﬄ use the same outlines and advances as their typed equivalents. With ligatures enabled they also share kerning. The internal openings of § ₩ # & Æ Œ grow in heavy condensed settings. The desktop font keeps the overlap marker on the first point of each affected outline.

Version 1.110 keeps the diagonals of K and k joined as roundness increases. It adjusts italic kerning and gives fi, fl, ff, ffi and ffl their own outlines. Straight italic ends and rounded letter spacing stay intact. Selected apostrophe and f pairs with accented i also get extra clearance in upright text where the marks could touch. In heavy condensed text, the counters of @, %, a, e, g, s, 8, B and M have more room. Rounded brackets, braces, straight quotes and the letters in ©, ® and ™ have revised tips.

Turn on **Caps punctuation** to center brackets, hyphens, dashes and guillemets alongside capitals or figures. In italics, the marks follow the slant as they rise. The feature preserves advance widths. **Copy CSS** includes `font-feature-settings: 'case' 1` when enabled, and **Save HTML** remembers the toggle.

Version 1.109 smooths the curved tips of 2, 3 and 5 and closes small gaps where rounded corners meet on 1, 2, 3, 4, 5 and 7. It also updates the smaller digits used in fractions, superscripts and subscripts, including their own drawings of 6 and 9. The full-size 6 and 9 retain their fully rounded 1.108 tips, with a smoother transition at intermediate roundness. The 0 and 8 are unchanged.

Choose **All 186 reviewed** in the playground to inspect any of those glyphs alongside version 1.106. The review changed 155 of them and kept 31. Shared components carried corrections into another 34 glyphs.

## Axes

| Axis | Tag | Range | Default |
| --- | --- | ---: | ---: |
| Weight | `wght` | 100–900 | 400 |
| Width | `wdth` | 60–151 | 100 |
| Grade | `GRAD` | −75 to +75 | 0 |
| Slant | `slnt` | −11–0 | 0 |
| Roundness | `ROND` | 0–100 | 0 |
| Optical size | `opsz` | 8–144 | 18 |

Grade changes stroke weight while preserving advance widths. Italic keeps straight ends on f, i and l. Roundness adjusts the terminals and kerning together.

## Web example

```css
@font-face {
  font-family: "One UI Sans Flex";
  src: url("./fonts/OneUISansFlex-VF.woff2") format("woff2");
  font-weight: 100 900;
  font-stretch: 60% 151%;
  font-display: swap;
}

.specimen {
  font-family: "One UI Sans Flex", sans-serif;
  font-weight: 650;
  font-variation-settings: "wdth" 112, "GRAD" 20, "slnt" -5.5, "ROND" 50;
  font-optical-sizing: auto;
}
```

For a Latin-only page, replace the source URL with `./fonts/OneUISansFlex-Latin.woff2`. Use the full file when Greek, Cyrillic or other characters outside the subset are needed. Both versions support all six axes.

For clocks or codes, enable a slashed zero with `zero` and more distinct I, l and 1 forms with `ss01`. Both are off by default. The alternate I and l take more space. Use tabular figures to keep numeric columns aligned.

```css
.identifier {
  font-family: "One UI Sans Flex", sans-serif;
  font-feature-settings: "zero" 1, "ss01" 1, "tnum" 1;
}
```

## Verify or rebuild

Use a recent Python 3 environment. The verification script works with the checked-in files alone.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python verify.py
```

GitHub Actions runs the font checks and offline browser tests on pushes and pull requests. The workflow reads the checked-in exports and needs no original Samsung font.

For local browser checks, run `node review/playground.cjs` in an environment with Playwright, Chromium and WebKit installed. Set `CHROME_CHANNEL=chrome` to use Google Chrome for the Chromium pass.

A rebuild requires a separate copy of the original One UI Sans APP VF 1.000. The generator checks the source file against the outline topology used for this project.

```sh
.venv/bin/python build.py "/path/to/Variable One UI Sans.ttf"
```

The build recreates the earlier Lab versions in `src/` as intermediate files. It applies the glyph corrections, exports the TTF and both web fonts, packages the desktop ZIP and both offline specimens and runs verification. The original input and intermediate fonts are excluded from Git.

## Attribution

One UI Sans Flex is a private type study by Josh Skinner, based on One UI Sans by Dalton Maag for Samsung. The original copyright and vendor information remain in the fonts. This project is independent of Samsung and Dalton Maag.

## Licensing

The original tooling is licensed under [MIT](LICENSES/MIT.txt) and the original documentation under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [licence scope and third-party notices](LICENSE.md) for details.
