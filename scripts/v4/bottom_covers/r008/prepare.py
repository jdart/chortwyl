"""Exclude the internal split edges when rebuilding the underside bevels."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[4];S=R/'scripts/v4/bottom_covers/r008';P='cad/v4/recipes/cover-chamfer-r003';(R/P).mkdir(exist_ok=False)
code=(R/'scripts/v4/bottom_covers/r006/geometry.py').read_text().replace('import FreeCAD as A,Part','import FreeCAD as A,Part\nimport json').replace('from OCC.Core.BRepAdaptor import BRepAdaptor_Surface','from OCC.Core.BRepAdaptor import BRepAdaptor_Surface,BRepAdaptor_Curve').replace('def chamfer(shape,depth,inset,out,stem):','def chamfer(shape,depth,inset,out,stem,seam_x):')
old="    while ex.More():builder.Add(inset,depth,topods.Edge(ex.Current()),bottom);ex.Next()"
new="""    skipped=[];selected=0
    while ex.More():
        edge=topods.Edge(ex.Current());curve=BRepAdaptor_Curve(edge);a,b=curve.FirstParameter(),curve.LastParameter()
        matches=[x for x in seam_x if max(abs(curve.Value(a+(b-a)*i/4).X()-x) for i in range(5))<1e-7]
        if matches:assert len(matches)==1;skipped.append(matches[0])
        else:builder.Add(inset,depth,edge,bottom);selected+=1
        ex.Next()
    assert sorted(skipped)==sorted(seam_x),(stem,skipped,seam_x)
    assert selected>=2
    (out/(stem+'EdgeSelection.json')).write_text(json.dumps(dict(selected_exterior_edges=selected,excluded_internal_split_x_mm=skipped),indent=2))"""
assert old in code;code=code.replace(old,new);(S/'geometry.py').write_text(code)
code=(R/'scripts/v4/bottom_covers/r006/build.py').read_text().replace("angle=p['angle_from_underside_degrees'];inset=size/math.tan(math.radians(angle))","angle=p['angle_from_underside_degrees'];inset=size/math.tan(math.radians(angle))\n        seam_x=p['seam_x_by_side'][side]\n        local_chamfer=lambda shape,depth,inset,out,stem:geometry.chamfer(shape,depth,inset,out,stem,seam_x)").replace('center.envelope(source,bottom,size,inset,O,geometry.chamfer)','center.envelope(source,bottom,size,inset,O,local_chamfer)').replace("geometry.chamfer(source,size,inset,O,side+'Chamfer')","local_chamfer(source,size,inset,O,side+'Chamfer')").replace('remaining_straight_rim_mm=2.5-size,','remaining_straight_rim_mm=2.5-size,excluded_internal_seam_x_mm=seam_x,').replace('40-degree underside perimeter chamfers.','40-degree underside exposed-perimeter chamfers; internal panel splits remain square.')
(S/'build.py').write_text(code);(S/'cold.py').write_text((R/'scripts/v4/bottom_covers/r006/cold.py').read_text().replace('cover-chamfer-r002','cover-chamfer-r003'))
p=json.loads((R/'cad/v4/recipes/cover-chamfer-r002/covers.json').read_text());p.update(geometry='scripts/v4/bottom_covers/r008/geometry.py',seam_x_by_side=dict(Left=[-82.15],Center=[-81.85,81.85],Right=[82.15]));param=P+'/covers.json';(R/param).write_text(json.dumps(p,indent=2))
base=json.loads((R/'cad/v4/recipes/cover-chamfer-r002/recipe.json').read_text());paths={f['path'] for f in base['files']}|{param,*['scripts/v4/bottom_covers/r008/'+n for n in ['prepare.py','geometry.py','build.py','cold.py']]}
base.update(revision='cover-chamfer-r003',files=[dict(path=f,sha256=hashlib.sha256((R/f).read_bytes()).hexdigest()) for f in sorted(paths)],stages=[dict(id='covers',depends=[],code='scripts/v4/bottom_covers/r008/build.py',parameters=param)],source_boundary='Original unchamfered native cover seeds; 40-degree, 2 mm deep chamfer restricted to the exposed keyboard outline. Internal split edges explicitly excluded.')
(R/P/'recipe.json').write_text(json.dumps(base,indent=2));print('DECLARED EXTERIOR-ONLY COVER CHAMFERS',len(paths),'files')
