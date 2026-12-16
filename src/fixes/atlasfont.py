from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
import json,unicodedata
p=Path(__file__).parent
t=TTFont(p/'OneUISansFlex-VF.ttf',recalcTimestamp=False)
names=t.getGlyphOrder()
cm={v:k for k,v in t.getBestCmap().items()}
rows=[]
changed=set(json.loads((p/'changed.json').read_text()))
def affected(n):
 gl=t['glyf'][n]
 return n in changed or gl.isComposite() and any(affected(c.glyphName) for c in gl.components)
for j,n in enumerate(names):
 c=cm.get(n)
 rows.append([n,chr(c) if c is not None else '',unicodedata.name(chr(c),'') if c is not None else '',int(affected(n)),int(t['glyf'][n].isComposite())])
print(len(rows),sum(r[3] for r in rows),'inherited or direct changes',flush=True)
(p/'metadata.json').write_text(json.dumps(rows))
# A private, display-only copy gives direct access to otherwise unencoded glyphs.
tbl=CmapSubtable.newSubtable(12)
tbl.platformID=3;tbl.platEncID=10;tbl.language=0
tbl.cmap={0xF0000+j:n for j,n in enumerate(names) if j}
t['cmap'].tables=[tbl]
for tag in ['GSUB','GPOS','GDEF']:del t[tag]
t.flavor='woff2'
t.save(p/'atlas-only.woff2')
