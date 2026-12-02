"""Synchronize fitment exports with the exterior-only cover chamfers."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[4];S=R/'scripts/v4/bottom_covers/r009';P='cad/v4/recipes/cover-chamfer-kit-r003';(R/P).mkdir(exist_ok=False)
for name in ['coupon_project.py','kit.py']:(S/name).write_text((R/'scripts/v4/bottom_covers/r007'/name).read_text())
(S/'cold.py').write_text((R/'scripts/v4/bottom_covers/r007/cold.py').read_text().replace('cover-chamfer-kit-r002','cover-chamfer-kit-r003'))
p=json.loads((R/'cad/v4/recipes/cover-chamfer-kit-r002/parameters.json').read_text());previous_profile=p['rim_profile'];p.update(sources={'Cover':'cad/v4/build/cover-chamfer-r003-cold-01/covers/RightBottomCover.brep'},retained_native='cad/v4/build/cover-chamfer-kit-r002-cold-01/coupons/FitmentCoupons.FCStd',retained_stls='cad/v4/build/cover-chamfer-kit-r002-cold-01/coupons',rim_project='scripts/v4/bottom_covers/r009/coupon_project.py',rim_profile=P+'/rim-profile.json')
p['representation_note']='The 40-degree, 2 mm deep bevel follows only the exposed keyboard outline. Internal cover splits remain square at their original positions.'
(R/p['rim_profile']).write_text((R/previous_profile).read_text());param=P+'/parameters.json';(R/param).write_text(json.dumps(p,indent=2))
base=json.loads((R/'cad/v4/recipes/cover-chamfer-kit-r002/recipe.json').read_text());cover=json.loads((R/'cad/v4/recipes/cover-chamfer-r003/recipe.json').read_text())
paths={f['path'] for f in base['files']}|{f['path'] for f in cover['files']}|{param,p['rim_project'],p['rim_profile'],*p['sources'].values(),p['retained_native'],'cad/v4/recipes/cover-chamfer-r003/recipe.json',*['scripts/v4/bottom_covers/r009/'+n for n in ['prepare.py','kit.py','cold.py']]}
paths.update(f.relative_to(R).as_posix() for f in (R/p['retained_stls']).glob('*.stl'))
recipe=dict(revision='cover-chamfer-kit-r003',environment=base['environment'],files=[dict(path=f,sha256=hashlib.sha256((R/f).read_bytes()).hexdigest()) for f in sorted(paths)],stages=[dict(id='coupons',depends=[],code='scripts/v4/bottom_covers/r009/kit.py',parameters=param)],source_boundary='Exterior-only 40-degree cover chamfers; fresh cover mates 10/12 and matching rim coupon, eleven retained core samples.')
(R/P/'recipe.json').write_text(json.dumps(recipe,indent=2));print('DECLARED EXTERIOR-ONLY COVER FITMENT',len(paths),'files')
