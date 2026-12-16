# Matched-width spacing and shape review

Side-by-side reference: Google Fonts build of Google Sans Flex 5.000
(`cedf1e9`). Same cap height and total shaped advance for “Open a new
window ·”, rather than same axis number. At regular weight with optical
size 14, One UI width 80/90/100/112/125 matches Google at approximately
62.8/80.1/97.7/110.5/123.5. No reference outlines or metrics copied.

## Findings

- The prior width proof preserved advances and its original kerning.
  At width 80 its word space was 230 design units; Google's normalized
  measurement was about 200 in the matched line. The tighter visible
  `p–e` minimum was 65 versus 74, despite the longer word spaces.
- At width 125 the original proof opened `e–w` and `o–w` faster.
  Their median same-height ink gaps were 204 and 207, versus Google's
  176 and 173. The earlier reduction in wide bowl width made this worse:
  e.g. the optical proof O was 808 units wide vs 832 before that edit
  and 875 in Google. This is partly letter drawing, not all kerning.
- At width 80 the previous U was 472 units across the ink vs 419 in
  Google; widening the U was not a good response to the squeezed look.
  Google makes different decisions about individual widths. Its width
  values or outlines are not a redesign target.

## Private proof

The revised proof puts some room back into the wide O and o, removes
extra width previously added to the narrow U/e, and keeps the bowl and
aperture changes where they improve the design. Variable word-space
advances and eight selected kerning pairs are adjusted independently.
Width 100 remains exact. Width 80 spaces 230→208; width 125 `e–w` and
`o–w` median gaps 204→185 and 207→180. These are measured examples,
not a claim of matched letterfit across every script.

Checks: default-width shaping exact in a 270-location matrix; sampled
same-height profiles show no added overlaps for the affected pairs or
checked accent combinations; width outline scan stayed at 63 existing
candidates with no new flags or >3-degree worsening. The comparison is
not a complete kerning overhaul.

```sh
git show ac8ebede5f021ba48530b4165fc56b20ffbcd883:fonts/OneUISansFlex-VF.woff2 > /tmp/reviewed-1.109.woff2
python review/rhythm_proof.py /tmp/reviewed-1.109.woff2 /tmp/spacing-proof.woff2
```

The reviewed WOFF2 feeds the existing beta website from the private font repository. The production website was not changed.
