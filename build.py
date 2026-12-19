"""Rebuild from a separately supplied copy of the original One UI Sans."""
import os
from pathlib import Path
import subprocess
import sys

root=Path(__file__).resolve().parent
env=os.environ.copy()
if len(sys.argv)>1:
    env['ONE_UI_SANS_SOURCE']=str(Path(sys.argv[1]).expanduser().resolve())
env.pop('PROOF_ONLY',None)
for stage in ('build_font.py','audit/build_review.py','audit/atlasfont.py',
              'fixes/build.py','refine.py','finish.py','release.py','widths.py','narrow.py','update121.py','fixes/atlasfont.py','export.py','web_subset.py','fixes/package.py'):
    print(f'Building {stage}',flush=True)
    subprocess.run([sys.executable,stage],cwd=root/'src',env=env,check=True)
subprocess.run([sys.executable,'verify.py'],cwd=root,check=True)
