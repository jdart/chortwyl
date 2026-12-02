"""Unequal-leg native chamfers, with an explicit underside reference face."""
import FreeCAD as A,Part
from OCC.Core.BRep import BRep_Builder
from OCC.Core.BRepTools import breptools
from OCC.Core.BRepAdaptor import BRepAdaptor_Surface
from OCC.Core.BRepFilletAPI import BRepFilletAPI_MakeChamfer
from OCC.Core.BRepGProp import brepgprop
from OCC.Core.GProp import GProp_GProps
from OCC.Core.GeomAbs import GeomAbs_Plane
from OCC.Core.TopAbs import TopAbs_FACE,TopAbs_EDGE
from OCC.Core.TopExp import TopExp_Explorer
from OCC.Core.TopoDS import TopoDS_Shape,topods

def chamfer(shape,depth,inset,out,stem):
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
    while ex.More():builder.Add(inset,depth,topods.Edge(ex.Current()),bottom);ex.Next()
    builder.Build();assert builder.IsDone(),stem
    path=out/(stem+'Result.brep');breptools.Write(builder.Shape(),str(path));result=Part.read(str(path));assert result.isValid() and result.isClosed() and len(result.Solids)==1
    return result
