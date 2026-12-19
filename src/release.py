"""Keep the 1.111 reference, then build spacing and optical corrections."""
from pathlib import Path
import json
from fontTools.ttLib import TTFont
from clearance import apply_spacing
from optical import captions, rounded, tabular, caption_counters
from compat import small_cap_ligatures, clipping_bounds, mark_anchors
from alternates import alternates

p = Path(__file__).parent / 'fixes'
font = TTFont(p/'base111.ttf', recalcTimestamp=False, recalcBBoxes=False)
assert font['name'].getDebugName(5) == 'Version 1.111'
font.flavor = 'woff2'
font.save(p/'previous.woff2')
font.flavor = None

apply_spacing(font)
font['head'].fontRevision = 1.112
font['name'].setName('Version 1.112', 5, 3, 1, 0x409)
font.save(p/'base112.ttf')

small_cap_ligatures(font)
apply_spacing(font, 'spacing114.json')
clipping_bounds(font)
changed = set(json.loads((p/'changed.json').read_text()))
changed.update(rounded(font))
changed.update(captions(font))
changed.update(tabular(font))
changed.update(caption_counters(font))
changed.update(alternates(font))
mark_anchors(font)
(p/'changed.json').write_text(json.dumps(sorted(changed), indent=1))
font['head'].fontRevision = 1.114
font['name'].setName('Version 1.114', 5, 3, 1, 0x409)
font.save(p/'OneUISansFlex-VF.ttf')
