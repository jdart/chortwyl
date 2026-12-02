"""Give every coupon mesh a globally unique ID for Orca's importer."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[4];O=R/'scripts/v4/mcu_external/r008';P='cad/v4/recipes/mcu-external-coupons-r003';(R/P).mkdir(exist_ok=False)
code=(R/'scripts/v4/mcu_external/r007/project.py').read_text().replace("{'id':'1','type':'model'}","{'id':str(i+1),'type':'model'}").replace("'objectid':'1'","'objectid':str(i+1)").replace("{'id':'1','subtype':'normal_part'}","{'id':str(i+1),'subtype':'normal_part'}").replace("dict(name=row['name'],model_path=mp,","dict(name=row['name'],mesh_id=i+1,root_object_id=oid,model_path=mp,")
(O/'project.py').write_text(code)
old='cad/v4/recipes/mcu-external-coupons-r002/recipe.json';base=json.loads((R/old).read_text());params=json.loads((R/'cad/v4/recipes/mcu-external-coupons-r002/coupons.json').read_text());params['project']='scripts/v4/mcu_external/r008/project.py';(R/P/'coupons.json').write_text(json.dumps(params,indent=2))
paths={f['path'] for f in base['files']}|{old,P+'/coupons.json',params['project'],'scripts/v4/mcu_external/r008/prepare.py'};base.update(revision='mcu-external-coupons-r003',files=[dict(path=f,sha256=hashlib.sha256((R/f).read_bytes()).hexdigest()) for f in sorted(paths)])
base['stages'][0]['parameters']=P+'/coupons.json';(R/P/'recipe.json').write_text(json.dumps(base,indent=2))
cold=(R/'scripts/v4/mcu_external/r007/cold.py').read_text().replace('mcu-external-coupons-r002','mcu-external-coupons-r003');(O/'cold.py').write_text(cold);print('DECLARED ORCA UNIQUE-MESH-ID COUPON REVISION')
