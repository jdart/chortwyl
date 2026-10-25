"""Package existing print exports using only the Python standard library."""
from pathlib import Path
import hashlib
import json
import zipfile

root = Path(__file__).resolve().parents[1]
files = sorted((root / 'print/stl').rglob('*.stl'))
if len(files) != 9:
    raise SystemExit(f'Expected nine production STLs, found {len(files)}')
rows = [{'file': str(f.relative_to(root / 'print/stl')), 'sha256': hashlib.sha256(f.read_bytes()).hexdigest()} for f in files]
out = root / 'dist/chortwyl-print-set.zip'
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for f, row in zip(files, rows):
        z.write(f, row['file'])
    z.writestr('manifest.json', json.dumps(rows, indent=2) + '\n')
    z.write(root / 'docs/assembly.md', 'assembly.md')
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for row in rows:
        assert hashlib.sha256(z.read(row['file'])).hexdigest() == row['sha256']
print(out)
