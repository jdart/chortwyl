"""Local native boundary subtraction; retain distant reviewed faces unchanged."""
import json
import FreeCAD as A,Part
from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_Sewing
from OCC.Core.BRepTools import breptools

def cut(source,caps,out,native):
    tool=caps[0]
    for cap in caps[1:]:tool=tool.fuse(cap)
    assert tool.isValid()
    bounds=[cap.optimalBoundingBox(False) for cap in caps]
    faces=[];affected=0
    for f in source.Faces:
        bb=f.optimalBoundingBox(False)
        if any(bb.intersect(b) for b in bounds):
            part=f.cut(tool);faces+=part.Faces;affected+=1
        else:faces.append(f)
    added=0
    for f in tool.Faces:
        if not isinstance(f.Surface,Part.Plane):continue
        inside=f.common(source)
        for face in inside.Faces:
            q=face.CenterOfMass;u,v=face.Surface.parameter(q);q=face.valueAt(u,v);n=face.normalAt(u,v)
            # Coincident old external faces are trimmed above, not added back.
            if not (source.isInside(q+n*.0001,1e-7,False) and source.isInside(q-n*.0001,1e-7,False)):continue
            face.reverse();faces.append(face);added+=1
    compound=Part.makeCompound(faces);compound.exportBrep(str(out/'LocalBoundaryFaces.brep'))
    shape=native.native(compound,out/'SewInput.brep')
    sewing=BRepBuilderAPI_Sewing(1e-7);sewing.Add(shape);sewing.Perform()
    breptools.Write(sewing.SewedShape(),str(out/'SewnBoundary.brep'))
    sewn=Part.read(str(out/'SewnBoundary.brep'))
    assert len(sewn.Shells)==1 and sewn.isClosed(),('Unclosed local boundary',len(sewn.Shells),sewing.NbFreeEdges())
    result=Part.makeSolid(sewn.Shells[0]);assert result.isValid() and result.isClosed() and len(result.Solids)==1
    (out/'local-cut.json').write_text(json.dumps(dict(source_faces=len(source.Faces),nearby_faces_cut=affected,new_faces=added,sewing_tolerance_mm=1e-7,free_edges=sewing.NbFreeEdges()),indent=2))
    print('LOCAL BOUNDARY CUT',affected,'source faces;',added,'new faces',flush=True);return result
