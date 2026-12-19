# One UI Sans Flex 1.116 narrow width review

The two-line sample uses **Followers +68** and **acges 23569**. Both narrow presets use weight 400, grade 0, upright letters, roundness 0 and optical size 18. Move the width slider between 25 and 60 to follow the same outlines through the transition.

## Drawings

In 1.115 the inside and outside of some strokes started to bend at different heights. Even with a smooth tangent on each curve this could leave a thin wedge. The new design pairs the turns on both sides of the stroke, shortens the return into the stems of 6 and 9, and gives 2, S and s more even diagonals. At width 25 the exposed ends of curved strokes now have horizontal cuts. Increasing roundness rounds those ends.

The revised base drawings are C G S U D, b d p q h n m u l o e c a s g, and 2 3 5 6 8 9. Composite glyphs that use them inherit the changes. The heaviest master retains more of its previous shape to keep the internal spaces open. At width 62.5 an extra adjustment controls the transition of 6 and 9 back toward their original joins. All corrections fade to zero at 100. The width range remains 25–151.

## Checks

- At width 25, the distance from the crest of the 6 bowl to its join with the spine fell from 218 to 20 units on a 1,000-unit em. The 9 mirrors this. At 60 the distance is about 53 units, down from 216. Verification checks these joins, the alignment of the turns and the openings in o, 6, 8 and 9 at five-unit intervals.
- The spacing pass adds clearance to 37 pairs, including Gî, Gĵ and Yă. The corrections vary with width, weight, italic, roundness and optical size. Grade leaves the advances unchanged.
- An external HarfBuzz scan covered 11,117 inputs at 648 settings and added intermediate widths 30 through 60 at 1,134 settings. A final check of 344 close or potentially close inputs across all 1,782 settings found a minimum horizontal gap of about seven units. The scan samples common heights in pairs that shape to two supported glyphs.
- The width-100 regression compares drawing commands and advances for all 3,454 glyphs at four settings. The browser checks select both presets and measure the sample as its width increases.

The drawings focus on the Latin shapes and lining figures in the specimen. Other scripts and alternate figures have their own outlines. The checks sample the design space and cannot cover every combination of text, axes and renderer.
