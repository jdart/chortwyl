"""Extend the existing rear dovetail stock to the floating roof at 45 degrees."""
import contextlib,importlib.util,json,math,collections
import FreeCAD as A,Part,MeshPart
def build(c):
 R,O,p=c['root'],c['out'],c['params']
 def load(path,name):
  assert path in c['declared'];sp=importlib.util.spec_from_file_location(name,R/path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
 original=Part.read(str(c['dependencies'][p['parent']]/'Case.brep'))
 source=original if p['side']=='Right' else original.mirror(A.Vector(),A.Vector(1,0,0))
 if source.Volume<0:source.reverse()
 roofs=[f for f in source.Faces if abs(f.Area-p['roof_area_mm2'])<1e-6 and (f.CenterOfMass-A.Vector(*p['roof_center_mm'])).Length<1e-6];assert len(roofs)==1
 roof=roofs[0];z=roof.CenterOfMass.z;y0=min(v.Point.y for v in roof.Vertexes)
 walls=[f for f in source.Faces if isinstance(f.Surface,Part.Plane) and abs(f.CenterOfMass.y-58.5)<1e-7 and abs(f.Area-401.28466048624114)<1e-5];assert len(walls)==1
 block=walls[0];x0=min(v.Point.x for v in block.Vertexes);x1=max(v.Point.x for v in block.Vertexes);y1=block.CenterOfMass.y+p['block_overlap_mm'];slope=math.tan(math.radians(p['slope_deg']))
 pts=[A.Vector(x0,y0,z),A.Vector(x0,y1,z-(y1-y0)*slope),A.Vector(x0,y1,z+p['roof_overlap_mm']),A.Vector(x0,y0,z+p['roof_overlap_mm'])]
 wedge=Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(A.Vector(x1-x0,0,0))
 if wedge.Volume<0:wedge.reverse()
 assert wedge.isValid() and wedge.isClosed() and len(wedge.Solids)==1;wedge.exportBrep(str(O/'SupportConstruction.brep'))
 added=wedge.cut(source);assert added.isValid() and added.Volume>0;added.exportBrep(str(O/'AddedMaterial.brep'))
 panel=Part.read(str(R/p['panel']));gap=added.distToShape(panel)[0];overlap=abs(added.common(panel).Volume);assert overlap<1e-7 and gap>=.09999,(gap,overlap)
 # Removal above the installed panel keeps the same XY exclusion: no ramp enters it.
 assert added.optimalBoundingBox(False).YMin-panel.optimalBoundingBox(False).YMax>=.09999
 checks=[]
 for file in p['protected_joint_tools']:
  t=Part.read(str(R/file));volume=abs(added.common(t).Volume) if added.BoundBox.intersect(t.BoundBox) else 0.;assert volume<1e-7;checks.append(dict(path=file,new_overlap_mm3=volume))
 if p['side']=='Left':
  source=original;wedge=wedge.mirror(A.Vector(),A.Vector(1,0,0));added=added.mirror(A.Vector(),A.Vector(1,0,0))
  if wedge.Volume<0:wedge.reverse()
  if added.Volume<0:added.reverse()
 added.exportBrep(str(O/'AddedMaterial.brep'))
 native=load(p['native'],'ramp_native');result=native.operation('fuse',source,[wedge],O,'SupportUnion');assert result.isValid() and result.isClosed() and len(result.Solids)==len(result.Shells)==1;assert result.getTolerance(1)<=source.getTolerance(1)+1e-9
 bounds=max(abs(getattr(source.BoundBox,k)-getattr(result.BoundBox,k)) for k in ['XMin','YMin','ZMin','XMax','YMax','ZMax']);assert bounds<1e-7
 sig=load(p['signature'],'ramp_sig');keys=collections.Counter(sig.face_signature(f) for f in result.Faces);far=0
 for f in source.Faces:
  if not f.optimalBoundingBox(False).intersect(added.optimalBoundingBox(False)):
   assert keys[sig.face_signature(f)],('Distant face changed',f.Area,list(f.CenterOfMass));far+=1
 result.exportBrep(str(O/'Case.brep'));d=A.newDocument(p['side']+'DovetailRoofRamp');obj=d.addObject('Part::Feature','Result');obj.Shape=result;d.recompute();d.saveAs(str(O/'Case.FCStd'));A.closeDocument(d.Name);d=A.openDocument(str(O/'Case.FCStd'));assert d.Result.Shape.isValid() and d.Result.Shape.isClosed() and len(d.Result.Shape.Solids)==1;A.closeDocument(d.Name)
 mesh=MeshPart.meshFromShape(Shape=result,LinearDeflection=.05,AngularDeflection=.15,Relative=False);file=O/(p['side']+'Keyboard.stl');mesh.write(str(file));validator=load(p['validator'],'ramp_mesh');exact=load(p['exact'],'ramp_exact')
 with (O/'mesh-validation.log').open('w') as log,contextlib.redirect_stdout(log):stl=validator.validate(file,O,sections=True,exact_classifier=exact.classify)
 report=dict(native_reopened_checks_passed=True,side=p['side'],angle_degrees=p['slope_deg'],width_mm=x1-x0,reach_mm=block.CenterOfMass.y-y0,block_intersection_mm3=abs(wedge.common(source).Volume),added_volume_mm3=added.Volume,panel_distance_mm=gap,panel_new_overlap_mm3=overlap,protected_joint_checks=checks,unchanged_distant_faces=far,maximum_bounds_change_mm=bounds,stl=stl,scope='Parameterized integral 45-degree ramp from this half original dovetail stock to its existing floating roof. Reviewed roof, 4 mm wall and mating interfaces retained. Physical strength, warping, removal and new slicing unverified.')
 (O/'validation.json').write_text(json.dumps(report,indent=2));print('DOVETAIL SUPPORT RAMP VERIFIED',flush=True);return report

