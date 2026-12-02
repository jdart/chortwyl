"""Retain the exact accepted native covers, with current-print provenance."""
from pathlib import Path
import hashlib,json
import numpy as np
import FreeCAD as A,Part,Mesh
R=Path(__file__).resolve().parents[4];P=R/'cad/v4/inputs/cover-chamfer-r001';P.mkdir(exist_ok=False)
source=R/'cad/v4/acceptance/cage-perimeter-chamfer-r007/native/CagePerimeterChamfer.FCStd'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
d=A.openDocument(str(source));rows=[]
for side in ['Left','Center','Right']:
    name=side+'BottomCover';s=d.getObject(name).Shape.copy();assert s.isValid() and s.isClosed() and len(s.Solids)==1
    path=P/(side+'.brep');s.exportBrep(str(path));mesh=Mesh.Mesh(s.tessellate(.05));test=P/(name+'-baseline.stl');mesh.write(str(test));current=R/'print/parts'/(name+'.stl')
    def points(file):return np.frombuffer(file.read_bytes(),dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),offset=84)['v']
    assert np.array_equal(points(test),points(current)),name
    faces=[f for f in s.Faces if isinstance(f.Surface,Part.Plane) and f.BoundBox.ZLength<1e-7 and abs(f.CenterOfMass.z+4.5)<1e-7];bottom=max(faces,key=lambda f:f.Area)
    print(name,'faces',len(s.Faces),'bottom faces',len(faces),'outline edges',len(bottom.OuterWire.Edges),'tol',s.getTolerance(1),flush=True)
    rows.append(dict(name=name,path=path.relative_to(R).as_posix(),sha256=sha(path),current_print=current.relative_to(R).as_posix(),current_stl_sha256=sha(current),baseline_tessellation_matches_current_triangles_exactly=True,bottom_z_mm=-4.5,bottom_outer_edges=len(bottom.OuterWire.Edges)))
A.closeDocument(d.Name)
(P/'provenance.json').write_text(json.dumps(dict(source_native=source.relative_to(R).as_posix(),source_sha256=sha(source),role='Exact accepted native cover solids retained as editable CAD inputs. All three baseline tessellations match current print triangles exactly; no STL-to-CAD conversion.',parts=rows),indent=2))
