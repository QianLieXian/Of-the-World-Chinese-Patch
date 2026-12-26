"""Build a Windows player ZIP from verified deltas in one language menu."""
import argparse, hashlib, json, re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
ALLOWED = re.compile(r'[a-z]{2}(?:-[a-z]{2,8})?')
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('rom',type=Path)
ap.add_argument('output',type=Path)
a=ap.parse_args()
from build import checked_rom
source=checked_rom(a.rom)
variants=json.loads((ROOT/'manifest.json').read_text(encoding='utf8'))
paths=['Patch-Multilingual.bat','apply.ps1','manifest.json']
documentation=(ROOT/'README.md').read_text(encoding='utf8')
import gzip
seen=set()
for v in variants:
    lang=v['id']
    if not ALLOWED.fullmatch(lang) or lang in seen:
        raise SystemExit(f'Unknown or duplicate language: {lang}')
    seen.add(lang)
    if v.get('original'):
        if lang!='en':
            raise SystemExit('Only the verified official English ROM can bypass patching.')
        continue
    p=f'patches/{lang}.gz'
    diff=gzip.decompress((ROOT/p).read_bytes())
    digest=hashlib.sha256(bytes(x^y for x,y in zip(source,diff,strict=True))).hexdigest()
    if digest!=v['sha256']:
        raise SystemExit(f'Invalid patch or hash for {lang}')
    paths.append(p)
    if (ROOT/f'qa-{lang}.json').is_file():
        paths.append(f'qa-{lang}.json')
with ZipFile(a.output,'w',ZIP_DEFLATED,compresslevel=9) as z:
    for f in paths:
        z.write(ROOT/f,f)
    for f in sorted((REPO/'docs').glob('gameplay-*.png')):
        z.write(f,f.relative_to(REPO).as_posix())
    for f in sorted((REPO/'font').rglob('*')):
        if f.is_file() and f.suffix.lower()=='.txt':
            z.write(f,f.relative_to(REPO).as_posix())
    doc=documentation.replace('../docs/gameplay-','docs/gameplay-')
    doc=doc.replace('../README.md#版本与兼容性','https://github.com/QianLieXian/Of-the-World-Chinese-Patch#版本与兼容性')
    z.writestr('README.md',doc)
with ZipFile(a.output) as z:
    assert z.testzip() is None
    assert not any(n.endswith(('.gb','.gbc','.sav','.ttf','.rom')) for n in z.namelist())
print(a.output,len(a.output.read_bytes()),hashlib.sha256(a.output.read_bytes()).hexdigest())
