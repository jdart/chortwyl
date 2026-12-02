"""Exact native Boolean operations with parallel/OBB broadphase; no fuzzy tolerance."""
import json,time
import Part
from OCC.Core.BRep import BRep_Builder
from OCC.Core.BRepTools import breptools
from OCC.Core.TopoDS import TopoDS_Shape
from OCC.Core.TopTools import TopTools_ListOfShape
from OCC.Core.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse,BRepAlgoAPI_Common,BRepAlgoAPI_Check

def native(shape,path):
 shape.exportBrep(str(path));s=TopoDS_Shape();assert breptools.Read(s,str(path),BRep_Builder());return s

def operation(kind,base,tools,out,prefix):
 a=native(base,out/(prefix+'Base.brep'));args=TopTools_ListOfShape();args.Append(a);ts=TopTools_ListOfShape()
 for i,t in enumerate(tools):ts.Append(native(t,out/(prefix+'Tool'+str(i)+'.brep')))
 op={'cut':BRepAlgoAPI_Cut,'fuse':BRepAlgoAPI_Fuse,'common':BRepAlgoAPI_Common}[kind]();op.SetArguments(args);op.SetFuzzyValue(0.0);op.SetTools(ts);op.SetNonDestructive(True);op.SetRunParallel(True);op.SetUseOBB(True);start=time.monotonic();op.Build();assert op.IsDone() and not op.HasErrors();path=out/(prefix+'Result.brep');breptools.Write(op.Shape(),str(path));s=Part.read(str(path));assert s.isValid();(out/(prefix+'Operation.json')).write_text(json.dumps({'operation':kind,'parallel':True,'oriented_bounding_box_broadphase':True,'fuzzy_value_mm':op.FuzzyValue(),'elapsed_seconds':time.monotonic()-start,'faces':len(s.Faces),'solids':len(s.Solids),'volume_mm3':s.Volume,'maximum_tolerance_mm':s.getTolerance(1)},indent=2)+'\n',encoding='utf-8');print(prefix,'NATIVE',kind,len(s.Faces),len(s.Solids),s.Volume,flush=True);return s

def check(shape,out,prefix):
 s=native(shape,out/(prefix+'CheckInput.brep'));c=BRepAlgoAPI_Check();c.SetRunParallel(True);c.SetUseOBB(True);c.SetData(s,True,True);start=time.monotonic();c.Perform();report={'native_check':'pass' if c.IsValid() else 'fail','small_edge_and_self_interference_checks':True,'parallel':True,'elapsed_seconds':time.monotonic()-start};(out/(prefix+'DetailedCheck.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');assert c.IsValid(),str(c.Result());print(prefix,'NATIVE DETAILED CHECK PASS',flush=True);return report
