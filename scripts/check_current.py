"""Verify current CAD/STL identity; no claim of CAD/mesh validity."""
from pathlib import Path
import hashlib
import json

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / 'cad/current-manifest.json').read_text())
failures = []
for row in manifest['files']:
    file = root / row['file']
    if not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest() != row['sha256']:
        failures.append(row['file'])
if failures:
    raise SystemExit('Changed/missing current files:\n' + '\n'.join(failures))
print(f"Verified {len(manifest['files'])} current CAD/STL files.")
