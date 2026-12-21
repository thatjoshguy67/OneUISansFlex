"""Embed current and reference fonts, glyph maps and review notes for offline use."""
from notes import *
from base64 import b64encode
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
root=Path(__file__).resolve().parents[2]
current=json.load(open(p/'metadata.json'))
review = {}
for j in ids:
    values = list(cases[j])
    values[3] *= -11
    review[j] = [values, notes[j], j not in kept]
with (root/'review/review.csv').open('w',newline='') as h:
    out=csv.writer(h,lineterminator='\n')
    out.writerow(['ID','Glyph','Unicode','Action','Weight','Width','Grade','Slant','Roundness','Optical size','Review'])
    for j in ids:
        row=current[j]
        out.writerow([j,row[0],('U+%04X'%ord(row[1]) if row[1] else ''),'Kept' if j in kept else 'Revised',*review[j][0],notes[j]])
html=(root/'src/playground.template.html').read_text()
for token,values in [('__META__',current),('__CASES__',review)]:
    html=html.replace(token,json.dumps(values).replace('<','\\u003c'))
for token,font in [('__FONT__',root/'fonts/OneUISansFlex-VF.woff2'),
                   ('__OLD__',p/'previous.woff2'),
                   ('__ATLAS__',p/'atlas-only.woff2'),
                   ('__PREVIOUS_ATLAS__',a/'atlas-only.woff2')]:
    html=html.replace(token,b64encode(font.read_bytes()).decode())
(root/'One UI Sans Flex.html').write_text(html)

# Keep the lightweight proof and desktop archive on the same build.
proof=(root/'src/private.template.html').read_text()
web=(root/'fonts/OneUISansFlex-VF.woff2').read_bytes()
(root/'Private specimen.html').write_text(proof.replace('__FONT__', b64encode(web).decode()))
desktop=root/'fonts/OneUISansFlex-VF.ttf'
with ZipFile(desktop.with_name('OneUISansFlex-VF-desktop.zip'), 'w') as archive:
    archive.writestr(ZipInfo(desktop.name), desktop.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
