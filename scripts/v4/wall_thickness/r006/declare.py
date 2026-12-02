"""Freeze the complete input closure for the 4 mm paired wall revision."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[4];P='cad/v4/recipes/profile-wall-case-r001';(R/P).mkdir(exist_ok=False)
base=json.loads((R/'cad/v4/recipes/direct-roof-case-r001/recipe.json').read_text());paths={f['path'] for f in base['files']}
frames=sorted(f.relative_to(R).as_posix() for f in (R/'cad/v4/inputs/underside-tools-r001/frame-roots').glob('Right*Underside.brep'));assert len(frames)==15
cover='cad/v4/inputs/right-finishing-work-r002/BottomCoverMountedCaseTool0.brep';paths.update(frames+[cover,'scripts/v4/wall_thickness/r006/build.py','scripts/v4/wall_thickness/r006/run.py','scripts/v4/wall_thickness/r006/declare.py'])
for side in ['Left','Right']:
 params=dict(side=side,parent='fdm-'+side.lower(),thickness_mm=4.,region=[[148,70,-2],[178,90,43]],frames=frames,cover_tool=cover,native='scripts/v4/flare_restart/r100/parallel.py',signature='scripts/v4/standalone_cases/r004/signature.py',validator='scripts/v4/case_mesh/r034/validate.py',exact='scripts/v4/case_mesh/r027/exact_intersection.py')
 file=P+'/'+side.lower()+'.json';(R/file).write_text(json.dumps(params,indent=2));paths.add(file);base['stages'].append(dict(id='wall-'+side.lower(),depends=[params['parent']],code='scripts/v4/wall_thickness/r006/build.py',parameters=file))
base.update(revision='profile-wall-case-r001',files=[dict(path=f,sha256=hashlib.sha256((R/f).read_bytes()).hexdigest()) for f in sorted(paths)],source_boundary='Reviewed front-roof surface atlas, parameterized FDM bore roofs and a parameterized 4 mm original-profile corner wall per half.',method='Three stages per half; reviewed native surfaces assembled directly, bore roofs retained, original exterior profile offset inward and missing wall volume fused.')
(R/P/'recipe.json').write_text(json.dumps(base,indent=2));print('DECLARED 4 MM WALL',len(paths),'files')
