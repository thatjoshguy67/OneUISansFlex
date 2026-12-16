# One UI Sans Flex

An unofficial six-axis variation of One UI Sans APP VF. Version **1.109** preserves the original proportions at the default settings and adds width, grade, italic, roundness and optical size alongside weight.

## Current outline review

This private 1.109 build includes the earlier 20 outline fixes, plus [optical width and spacing corrections](review/optical-spacing-proof.md). The default width is unchanged.

- [Current offline specimen](Private%20specimen.html)
- [Current desktop TTF archive](fonts/OneUISansFlex-VF-desktop.zip)
- [Current variable WOFF2](fonts/OneUISansFlex-VF.woff2)

The desktop ZIP contains the exact reviewed TTF. The standalone TTF and original historical specimen below preserve the earlier 1.109 reference.

## Earlier 1.109 comparison

Download [One UI Sans Flex.html](One%20UI%20Sans%20Flex.html) and open the file in a browser. The fonts are embedded, so it works offline. Edit the specimen, move the six sliders and use **Save HTML** to keep a copy with your settings.

- [Reference TTF](fonts/OneUISansFlex-VF.ttf) from before the outline review
- [Glyph review](review/review.csv) with the original test settings and decisions for all 186 flagged glyphs

The opening sample compares all ten digits with version 1.108 at 58% roundness. Use the next arrow to inspect the curved tips, straight stroke ends, superscripts and fractions. Set Roundness to zero to see the original cuts.

Version 1.109 smooths the curved tips of 2, 3 and 5 and closes small gaps where rounded corners meet on 1, 2, 3, 4, 5 and 7. It also updates the smaller digits used in fractions, superscripts and subscripts, including their own drawings of 6 and 9. The full-size 6 and 9 retain their fully rounded 1.108 tips, with a smoother transition at intermediate roundness. The 0 and 8 are unchanged.

Choose **All 186 reviewed** in the playground to inspect any of those glyphs alongside version 1.106. The review changed 155 of them and kept 31. Shared components carried corrections into another 34 glyphs.

## Axes

| Axis | Tag | Range | Default |
| --- | --- | ---: | ---: |
| Weight | `wght` | 100–900 | 400 |
| Width | `wdth` | 80–125 | 100 |
| Grade | `GRAD` | −75 to +75 | 0 |
| Italic | `ital` | 0–1 | 0 |
| Roundness | `ROND` | 0–100 | 0 |
| Optical size | `opsz` | 8–144 | 18 |

Grade changes stroke weight while preserving advance widths. Italic keeps straight ends on f, i and l. Roundness adjusts the terminals and kerning together.

## Web example

```css
@font-face {
  font-family: "One UI Sans Flex";
  src: url("./fonts/OneUISansFlex-VF.woff2") format("woff2");
  font-weight: 100 900;
  font-stretch: 80% 125%;
  font-display: swap;
}

.specimen {
  font-family: "One UI Sans Flex", sans-serif;
  font-weight: 650;
  font-variation-settings: "wdth" 112, "GRAD" 20, "ital" 0.5, "ROND" 50;
  font-optical-sizing: auto;
}
```

## Verify or rebuild

Use a recent Python 3 environment. The verification script works with the checked-in files alone.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python verify.py
```

A rebuild requires a separate copy of the original One UI Sans APP VF 1.000. The generator checks the source file against the outline topology used for this project.

```sh
.venv/bin/python build.py "/path/to/Variable One UI Sans.ttf"
```

The build recreates the earlier Lab versions in `src/` as intermediate files. It applies the glyph corrections, exports both Flex fonts, regenerates the offline playground and runs verification. The original input and intermediate fonts are excluded from Git.

## Attribution

Private type study based on One UI Sans by Dalton Maag for Samsung. The original copyright and vendor information remain in the fonts. This project is independent of Samsung and Dalton Maag.
