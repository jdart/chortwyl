"""Freeze updated cover mates and a dedicated small rim coupon."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[4];S=R/'scripts/v4/bottom_covers/r005';P='cad/v4/recipes/cover-chamfer-kit-r001';(R/P).mkdir(exist_ok=False)
code=(R/'scripts/v4/mcu_external/r008/project.py').read_text().replace('MCUMountCoupons.3mf','CoverChamferCoupon.3mf').replace('MCU exterior mounting test','2 mm cover chamfer test').replace("shift=np.array([x,y,0])-low","shift=np.r_[150.-size[0]/2,150.-size[1]/2,0.]-low")
(S/'coupon_project.py').write_text(code)
code=(R/'scripts/v4/panel_ribs/r004/kit.py').read_text().replace('support-extension','cover-chamfer').replace('UPDATED REAR SUPPORT COUPON','UPDATED COVER MATE COUPON')
needle="    report=dict(native_reopened_checks_passed=True"
extra="""    C=O/'rim-coupon';C.mkdir();shutil.copy2(O/'10-Cover-screw-mate.stl',C/'CoverChamferCoupon.stl')
    original=A.openDocument(str(file));shape=original.Coupon10.Shape.copy();A.closeDocument(original.Name)
    single=A.newDocument('CoverChamferCoupon');obj=single.addObject('Part::Feature','Result');obj.Shape=shape;single.recompute();native_file=C/'CoverChamferCoupon.FCStd';single.saveAs(str(native_file));A.closeDocument(single.Name)
    single=A.openDocument(str(native_file));assert single.Result.Shape.isValid() and single.Result.Shape.isClosed() and len(single.Result.Shape.Solids)==1;A.closeDocument(single.Name)
    single_params=dict(p,profile=p['rim_profile']);single_context=dict(c,out=C,params=single_params)
    load(p['rim_project'],'rim_project').write(single_context,[dict(name='CoverChamferCoupon')])
    rim_checks=next(row['stl'] for row in rows if row['name']=='10-Cover-screw-mate')
    (C/'validation.json').write_text(json.dumps(dict(native_reopened_checks_passed=True,stl=rim_checks,source_coupon='10-Cover-screw-mate',exact_copy_of_validated_stl=True,original_case_Z_print_orientation=True,supports_enabled=False),indent=2))
"""
assert needle in code;code=code.replace(needle,extra+needle);(S/'kit.py').write_text(code)
p=json.loads((R/'cad/v4/recipes/mcu-external-kit-r001/parameters.json').read_text());p.update(sources={'Cover':'cad/v4/build/cover-chamfer-r001-cold-01/covers/RightBottomCover.brep'},retained_native='cad/v4/build/mcu-external-kit-r001-cold-01/coupons/FitmentCoupons.FCStd',retained_stls='cad/v4/build/mcu-external-kit-r001-cold-01/coupons',updated_indices=[10,12],rim_project='scripts/v4/bottom_covers/r005/coupon_project.py',rim_profile=P+'/rim-profile.json')
profile=json.loads((R/p['profile']).read_text());profile['enable_support']='0';(R/p['rim_profile']).write_text(json.dumps(profile,indent=2))
params=P+'/parameters.json';(R/params).write_text(json.dumps(p,indent=2))
base=json.loads((R/'cad/v4/recipes/mcu-external-kit-r001/recipe.json').read_text());cover=json.loads((R/'cad/v4/recipes/cover-chamfer-r001/recipe.json').read_text())
paths={r['path'] for r in base['files']}|{r['path'] for r in cover['files']}|{params,p['rim_project'],p['rim_profile'],*p['sources'].values(),p['retained_native'],'cad/v4/recipes/cover-chamfer-r001/recipe.json','scripts/v4/bottom_covers/r005/prepare.py','scripts/v4/bottom_covers/r005/kit.py','scripts/v4/bottom_covers/r005/cold.py'}
paths.update(f.relative_to(R).as_posix() for f in (R/p['retained_stls']).glob('*.stl'))
recipe=dict(revision='cover-chamfer-kit-r001',environment=base['environment'],files=[dict(path=f,sha256=hashlib.sha256((R/f).read_bytes()).hexdigest()) for f in sorted(paths)],stages=[dict(id='coupons',depends=[],code='scripts/v4/bottom_covers/r005/kit.py',parameters=params)],source_boundary='Accepted 2 mm cover geometry; exact recrops of cover mates 10/12; other accepted coupon meshes retained. Single rim coupon is the validated 10 crop, in original case-Z orientation.')
(R/P/'recipe.json').write_text(json.dumps(recipe,indent=2));print('DECLARED COVER MATES AND RIM COUPON',len(paths),'files')
