"""Unequal-leg native chamfers, with an explicit underside reference face."""
import FreeCAD as A,Part
import json
from OCC.Core.BRep import BRep_Builder
from OCC.Core.BRepTools import breptools
from OCC.Core.BRepAdaptor import BRepAdaptor_Surface,BRepAdaptor_Curve
from OCC.Core.BRepFilletAPI import BRepFilletAPI_MakeChamfer
from OCC.Core.BRepGProp import brepgprop
from OCC.Core.GProp import GProp_GProps
from OCC.Core.GeomAbs import GeomAbs_Plane
from OCC.Core.TopAbs import TopAbs_FACE,TopAbs_EDGE
from OCC.Core.TopExp import TopExp_Explorer
from OCC.Core.TopoDS import TopoDS_Shape,topods

def chamfer(shape,depth,inset,out,stem,seam_x):
    path=out/(stem+'Input.brep');shape.exportBrep(str(path));native=TopoDS_Shape();assert breptools.Read(native,str(path),BRep_Builder())
    ex=TopExp_Explorer(native,TopAbs_FACE);bottoms=[]
    while ex.More():
        face=topods.Face(ex.Current());surface=BRepAdaptor_Surface(face)
        if surface.GetType()==GeomAbs_Plane:
            plane=surface.Plane()
            if abs(plane.Location().Z()+4.5)<1e-7 and abs(plane.Axis().Direction().Z())>1-1e-9:
                props=GProp_GProps();brepgprop.SurfaceProperties(face,props);bottoms.append((props.Mass(),face))
        ex.Next()
    assert bottoms;bottom=max(bottoms,key=lambda pair:pair[0])[1]
    builder=BRepFilletAPI_MakeChamfer(native);ex=TopExp_Explorer(breptools.OuterWire(bottom),TopAbs_EDGE)
    skipped=[];selected=0
    while ex.More():
        edge=topods.Edge(ex.Current());curve=BRepAdaptor_Curve(edge);a,b=curve.FirstParameter(),curve.LastParameter()
        matches=[x for x in seam_x if max(abs(curve.Value(a+(b-a)*i/4).X()-x) for i in range(5))<1e-7]
        if matches:assert len(matches)==1;skipped.append(matches[0])
        else:builder.Add(inset,depth,edge,bottom);selected+=1
        ex.Next()
    assert sorted(skipped)==sorted(seam_x),(stem,skipped,seam_x)
    assert selected>=2
    (out/(stem+'EdgeSelection.json')).write_text(json.dumps(dict(selected_exterior_edges=selected,excluded_internal_split_x_mm=skipped),indent=2))
    builder.Build();assert builder.IsDone(),stem
    path=out/(stem+'Result.brep');breptools.Write(builder.Shape(),str(path));result=Part.read(str(path));assert result.isValid() and result.isClosed() and len(result.Solids)==1
    return result
