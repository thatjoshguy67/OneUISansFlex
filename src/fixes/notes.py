from cases import *
notes={}
def group(text,*glyphs):
 for j in glyphs:
  assert j in cases and j not in notes,j
  notes[j]=text
group('The condensed zero has straight sides by design. Its inner and outer curves turn together.',35,45)
group('The e opening remains clear. The angle flagged by the scan is at the join between the two letters.',224,575,601,1949)
group('The fine z stroke stops short of the stem in the original hairline drawing. The adjoining baseline is intact.',1114)
group('The ring or accent stays separate. At the lightest weights a few pixels changed the component count.',1125,1170)
group('The triangular counter has a deliberate corner where the diagonals meet. It remains open.',1844,1846,2070,2071,2099,3141)
group('The small, separate marks are intact at higher resolution. The coarse scan miscounted some of them.',1872,2120,2122,2953,3182,3189)
group('The circles deliberately overlap. The little spaces between them close with increasing weight, while the seven inner dots remain visible.',2118)
group('The currency bars deliberately cross the stem. Their fine ends are continuous in the enlarged rendering.',3035,3042)
group('The numerator, slash and denominator are intact at larger scale. The scan split thin diagonal strokes into separate pixel groups.',3093,3094,3095,3096)
group('The branches meet the central stem at an angle. The small spaces at the joins vary with weight. The stem stays continuous.',3200)
group('The symbol contains small detached elements. Its outlines remain legible at the flagged setting.',3437,3438)
# Preserve the review decisions even when a later change affects a
# shared component, such as the numerator of a fraction.
kept = frozenset(notes)
assert len(kept) == 31

group('Gave adjacent stems and crossbars more clearance in the black condensed ligature.',196,197,198,199,201,202,203,478)
group('Moved the caron away from the upright in the heaviest condensed cuts.',388,390)
group('Rebalanced the two sides of the rounded terminal to keep the opening clear.',204,225,534,569,839,857,904,905,907,910,911,944,954,986,1331,1333,1335,1337,1339,1458,1484,1487,1500,1501,1534,1925,1927,2017,3018,3059,3060)
group('Adjusted the hook or crossing stroke so rounding leaves room at the join.',946,947,950,951,953,959,968,973,976,1320,1321,1399,1440,1449,1503,1528,2813)
group('Restored the overlap where the thin diagonal joins the descending stroke.',678,1974,1976,2244)
group('Adjusted the separation of the ring and the letter at tight or display settings.',598,822,1547,1560)
group('Repositioned the accent to clear the outline at the optical-size extremes.',610,618,622,644,648,1151,1197,1198,1199,1221,1237,1651,1653,1607)
group('Reduced the width of the slash at the black condensed extreme and made more room on both sides.',1285)
group('Aligned the starting points of the low ring in the weight masters so the inner curve no longer twists between them.',1306)
group('Extended the connection at the fine join to prevent a break at display sizes.',1357,1485,2036,2163)
group('Adjusted the spacing of close side marks and neighbouring components.',781,1539,1579,1581,1585,1587,2760,2764,2849,2850,2855,2862,2975,3220)
group('Gave each part of the stacked accent its own vertical space as roundness increases.',1702,1703,1706,1709,2662,2717,2722,2824,2843)
group('Separated the dots and the accent at tight settings.',2269,2544,2563,2578,2610)
group('Added clearance between the breathing mark and the grave accent.',2368,2555,2619)
group('Preserved the shared P and t crossbar and pulled the t foot away from the s.',3038)
for j in ids:
 if j not in notes:
  assert j==2172 or 2372<=j<=2618,j
  notes[j]='Separated the Greek breathing mark and circumflex, including between the medium and black weights.'
