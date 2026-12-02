"""Freeze the 40-degree rim coupon and updated cover-mate exports."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[4];S=R/'scripts/v4/bottom_covers/r007';P='cad/v4/recipes/cover-chamfer-kit-r002';(R/P).mkdir(exist_ok=False)
(S/'coupon_project.py').write_text((R/'scripts/v4/bottom_covers/r005/coupon_project.py').read_text().replace('2 mm cover chamfer test','40 degree cover chamfer test'))
(S/'kit.py').write_text((R/'scripts/v4/bottom_covers/r005/kit.py').read_text())
(S/'cold.py').write_text((R/'scripts/v4/bottom_covers/r005/cold.py').read_text().replace('cover-chamfer-kit-r001','cover-chamfer-kit-r002'))
p=json.loads((R/'cad/v4/recipes/cover-chamfer-kit-r001/parameters.json').read_text());p.update(sources={'Cover':'cad/v4/build/cover-chamfer-r002-cold-01/covers/RightBottomCover.brep'},retained_native='cad/v4/build/cover-chamfer-kit-r001-cold-01/coupons/FitmentCoupons.FCStd',retained_stls='cad/v4/build/cover-chamfer-kit-r001-cold-01/coupons',rim_project='scripts/v4/bottom_covers/r007/coupon_project.py',rim_profile=P+'/rim-profile.json')
p['representation_note']='Original source interfaces retained. New cover chamfer is 40 degrees from the underside, 2 mm deep, with a 2/tan(40) horizontal inset. Source tolerances are not reset.'
profile=json.loads((R/'cad/v4/recipes/cover-chamfer-kit-r001/rim-profile.json').read_text());(R/p['rim_profile']).write_text(json.dumps(profile,indent=2));param=P+'/parameters.json';(R/param).write_text(json.dumps(p,indent=2))
base=json.loads((R/'cad/v4/recipes/cover-chamfer-kit-r001/recipe.json').read_text());cover=json.loads((R/'cad/v4/recipes/cover-chamfer-r002/recipe.json').read_text())
paths={f['path'] for f in base['files']}|{f['path'] for f in cover['files']}|{param,p['rim_project'],p['rim_profile'],*p['sources'].values(),p['retained_native'],'cad/v4/recipes/cover-chamfer-r002/recipe.json',*['scripts/v4/bottom_covers/r007/'+n for n in ['prepare.py','kit.py','cold.py']]}
paths.update(f.relative_to(R).as_posix() for f in (R/p['retained_stls']).glob('*.stl'))
recipe=dict(revision='cover-chamfer-kit-r002',environment=base['environment'],files=[dict(path=f,sha256=hashlib.sha256((R/f).read_bytes()).hexdigest()) for f in sorted(paths)],stages=[dict(id='coupons',depends=[],code='scripts/v4/bottom_covers/r007/kit.py',parameters=param)],source_boundary='Fresh 40-degree cover mates 10/12; eleven other current coupon meshes retained. Dedicated rim coupon copies the exact validated piece 10, original case-Z print orientation.')
(R/P/'recipe.json').write_text(json.dumps(recipe,indent=2));print('DECLARED 40 DEGREE COVER KIT',len(paths),'files')
