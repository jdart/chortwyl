"""Freeze a 40-degree cover revision without changing accepted 45-degree inputs."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[4];S=R/'scripts/v4/bottom_covers/r006';P='cad/v4/recipes/cover-chamfer-r002';(R/P).mkdir(exist_ok=False)
center=(R/'scripts/v4/bottom_covers/r004/center.py').read_text().replace('def envelope(source,bottom,size,out):','def envelope(source,bottom,size,inset,out,chamfer):').replace('bevel=plate.makeChamfer(size,lower.OuterWire.Edges)','bevel=chamfer(plate,size,inset,out,"CenterAuxChamfer")');(S/'center.py').write_text(center)
code=(R/'scripts/v4/bottom_covers/r004/build.py').read_text().replace('import contextlib,importlib.util,json,collections','import contextlib,importlib.util,json,collections,math').replace("center=load('center')","center=load('center');geometry=load('geometry')")
code=code.replace("size=p['chamfer_mm'];assert 0<size<2.5","size=p['chamfer_mm'];assert 0<size<2.5\n        angle=p['angle_from_underside_degrees'];inset=size/math.tan(math.radians(angle))")
code=code.replace('center.envelope(source,bottom,size,O)','center.envelope(source,bottom,size,inset,O,geometry.chamfer)').replace("result=source.makeChamfer(size,bottom.OuterWire.Edges);construction=dict(method='Native equal-distance perimeter chamfer')","result=geometry.chamfer(source,size,inset,O,side+'Chamfer');construction=dict(method='Native unequal-leg chamfer; horizontal inset measured on underside reference face')")
code=code.replace('angle_degrees=45.,','angle_degrees=angle,angle_reference="Underside plane",horizontal_inset_mm=inset,')
code=code.replace('Two millimeter 45-degree underside chamfers','Two millimeter deep, 40-degree underside chamfers').replace('Two millimeter underside perimeter chamfer preview.','Two millimeter deep, 40-degree underside perimeter chamfers.')
(S/'build.py').write_text(code)
(S/'cold.py').write_text((R/'scripts/v4/bottom_covers/r004/cold.py').read_text().replace('cover-chamfer-r001','cover-chamfer-r002'))
base=json.loads((R/'cad/v4/recipes/cover-chamfer-r001/recipe.json').read_text());p=json.loads((R/'cad/v4/recipes/cover-chamfer-r001/covers.json').read_text());p.update(angle_from_underside_degrees=40.,center='scripts/v4/bottom_covers/r006/center.py',geometry='scripts/v4/bottom_covers/r006/geometry.py');param=P+'/covers.json';(R/param).write_text(json.dumps(p,indent=2))
paths={row['path'] for row in base['files']}|{param,*['scripts/v4/bottom_covers/r006/'+n for n in ['geometry.py','center.py','build.py','cold.py','prepare.py']]}
base.update(revision='cover-chamfer-r002',files=[dict(path=f,sha256=hashlib.sha256((R/f).read_bytes()).hexdigest()) for f in sorted(paths)],stages=[dict(id='covers',depends=[],code='scripts/v4/bottom_covers/r006/build.py',parameters=param)],source_boundary='Original accepted unchamfered native cover solids; new 40-degree underside chamfer with 2 mm vertical depth and 2/tan(40) horizontal inset.')
(R/P/'recipe.json').write_text(json.dumps(base,indent=2));print('DECLARED 40 DEGREE COVER REVISION',len(paths),'files')
