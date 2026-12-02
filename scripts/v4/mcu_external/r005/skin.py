"""Exact native surface segmentation around the rear mounting area."""
import json
import FreeCAD as A,Part
from OCC.Core.BRep import BRep_Tool,BRep_Builder
from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_Copy,BRepBuilderAPI_Sewing
from OCC.Core.BRepTools import breptools
from OCC.Core.TopoDS import topods
from OCC.Core.TopLoc import TopLoc_Location
from OCC.Core.Geom import Geom_BSplineSurface
from OCC.Core.TopExp import TopExp_Explorer
from OCC.Core.TopAbs import TopAbs_EDGE
def prepare(source,out,native):
 fs=[f for f in source.Faces if f.Area>10000 and isinstance(f.Surface,Part.BSplineSurface)];assert len(fs)==1;old=fs[0];u0,u1,v0,v1=old.ParameterRange
 assert abs(u0)<1e-7 and abs(u1-600)<1e-7 and old.Surface.NbUPoles==1353
 mask=old.Surface.toShape(574.,594.,v0,v1);mid=old.common(mask);outside=old.cut(mask);assert len(mid.Faces)==1 and len(outside.Faces)==2
 ranges=sorted([f.ParameterRange[:2] for f in mid.Faces+outside.Faces]);assert abs(ranges[0][0]-u0)<1e-7 and abs(ranges[-1][1]-u1)<1e-7;partitiongap=max(abs(ranges[i][1]-ranges[i+1][0]) for i in range(len(ranges)-1));assert partitiongap<1e-7
 mid=mid.Faces[0];top=native.native(mid,out/'OriginalLocalSkin.brep');face=topods.Face(BRepBuilderAPI_Copy(top,True,False).Shape());location=TopLoc_Location();surface=Geom_BSplineSurface.DownCast(BRep_Tool.Surface(face,location));curves=[];ex=TopExp_Explorer(face,TopAbs_EDGE)
 while ex.More():
  edge=topods.Edge(ex.Current());curves.append((edge,BRep_Tool.CurveOnSurface(edge,face),BRep_Tool.Tolerance(edge)));ex.Next()
 surface.Segment(*mid.ParameterRange);builder=BRep_Builder();builder.UpdateFace(face,surface,location,BRep_Tool.Tolerance(face))
 for edge,(curve,first,last),tolerance in curves:
  builder.UpdateEdge(edge,curve,face,tolerance);builder.Range(edge,face,first,last)
 breptools.Write(face,str(out/'ReducedLocalSkin.brep'));reduced=Part.read(str(out/'ReducedLocalSkin.brep')).Faces[0];assert reduced.isValid()
 a,b,c,d=mid.ParameterRange;gap=max((mid.valueAt(a+(b-a)*i/30,c+(d-c)*j/10)-reduced.valueAt(a+(b-a)*i/30,c+(d-c)*j/10)).Length for i in range(31) for j in range(11));assert gap<1e-8
 facegap=max(abs(mid.cut(reduced).Area),abs(reduced.cut(mid).Area));assert facegap<1e-6
 faces=[f for f in source.Faces if not f.isSame(old)]+outside.Faces+[reduced];shape=native.native(Part.makeCompound(faces),out/'SkinSewInput.brep');sew=BRepBuilderAPI_Sewing(1e-7);sew.Add(shape);sew.Perform();breptools.Write(sew.SewedShape(),str(out/'SkinSewn.brep'));sewn=Part.read(str(out/'SkinSewn.brep'));assert sewn.isClosed() and len(sewn.Shells)==1 and sew.NbFreeEdges()==0
 result=Part.makeSolid(sewn.Shells[0]);assert result.isValid() and result.getTolerance(1)<=source.getTolerance(1)+1e-9
 report=dict(parameter_partition_gap=partitiongap,segmented_face_mutual_difference_mm2=facegap,sampled_surface_gap_mm=gap,old_u_poles=1353,new_u_poles=reduced.Surface.NbUPoles,sewing_tolerance_mm=1e-7,free_edges=0,source_tolerances_edited=False,scope='Exact BSpline knot segmentation and native trim partition; original exterior geometry retained, not a planar replacement.')
 (out/'skin-preservation.json').write_text(json.dumps(report,indent=2));return result,report

