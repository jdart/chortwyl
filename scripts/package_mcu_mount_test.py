"""Package the newer mount's four printable pieces plus assembly/reference files."""
from pathlib import Path
import hashlib
import json
import zipfile
root = Path(__file__).resolve().parents[1]
folder = root / 'print/tests/mcu-mount'
files = {p.name: p for p in folder.iterdir() if p.is_file() and p.suffix in {'.stl','.md','.png','.json'}}
files['MCU-mount-fit-test.FCStd'] = root / 'cad/tests/MCU-mount-fit-test.FCStd'
assert sum(name.endswith('.stl') for name in files) == 4
manifest = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name,path in files.items()}
out = root / 'dist/MCU-mount-fit-test.zip'
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for name,path in sorted(files.items()):z.write(path,name)
    z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    for name,sha in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==sha
print(out, out.stat().st_size, 'bytes')
