from pathlib import Path
import json,csv
from fontTools.ttLib import TTFont
a=Path('audit');p=Path('fixes');file='OneUISansLab-VF.ttf'
base=TTFont(a/file,recalcTimestamp=False)
names=base.getGlyphOrder()
g=base['glyf']
meta=json.load(open(a/'metadata.json'))
cases={int(j):st for j,st in json.loads(Path(__file__).with_name('review-settings.json').read_text()).items()}
ids=sorted(cases)
def subs(j):return [names.index(c) for c in g[names[j]].getComponentNames(g)]
