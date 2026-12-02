"""Construct the actual right MCU mounting; retain the left battery case."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[4];P='cad/v4/recipes/mcu-external-case-r003';(R/P).mkdir(exist_ok=False)
base=json.loads((R/'cad/v4/recipes/dovetail-support-case-r001/recipe.json').read_text());preview=json.loads((R/'cad/v4/recipes/mcu-external-preview-r004/recipe.json').read_text())
paths={f['path'] for f in base['files']}|{f['path'] for f in preview['files'] if f['path'].startswith('cad/v4/inputs/mcu-external-r001/')}|{'scripts/v4/mcu_external/r005/skin.py','scripts/v4/mcu_external/r009/build.py','scripts/v4/mcu_external/r020/run.py','scripts/v4/mcu_external/r020/prepare.py'}
p=json.loads((R/'cad/v4/recipes/mcu-external-case-r001/right.json').read_text());file=P+'/right.json';(R/file).write_text(json.dumps(p,indent=2));paths.add(file)
base['stages'].append(dict(id='mcu-right',depends=['ramp-right'],code='scripts/v4/mcu_external/r009/build.py',parameters=file))
base.update(revision='mcu-external-case-r003',files=[dict(path=f,sha256=hashlib.sha256((R/f).read_bytes()).hexdigest()) for f in sorted(paths)],source_boundary='Reviewed native surface atlas, FDM bores, 4 mm walls and dovetail supports; retained original right MCU holder base and fixed electronics interfaces. Left battery case retained. No finished regional case is a construction input.',method='Four stages for the unchanged left battery half; five for the right half including exterior MCU mounting and blind-pilot holder construction.')
(R/P/'recipe.json').write_text(json.dumps(base,indent=2));print('DECLARED RIGHT MCU AND RETAINED LEFT CASE',len(paths),'files')
