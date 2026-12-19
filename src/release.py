"""Keep the 1.111 reference, then build spacing and optical corrections."""
from pathlib import Path
import json
from fontTools.ttLib import TTFont
from clearance import apply_spacing
from optical import captions, rounded, tabular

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

changed = set(json.loads((p/'changed.json').read_text()))
changed.update(rounded(font))
changed.update(captions(font))
changed.update(tabular(font))
(p/'changed.json').write_text(json.dumps(sorted(changed), indent=1))
font['head'].fontRevision = 1.113
font['name'].setName('Version 1.113', 5, 3, 1, 0x409)
font.save(p/'OneUISansFlex-VF.ttf')
