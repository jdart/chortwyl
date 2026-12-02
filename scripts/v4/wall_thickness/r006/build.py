"""Parameterized original-profile corner wall, after direct case assembly."""
import contextlib,importlib.util,json,time,collections
import FreeCAD as A,Part,MeshPart

def build(c):
 R,O,p=c['root'],c['out'],c['params'];start=time.monotonic()
 def load(path,name):
  assert path in c['declared'];sp=importlib.util.spec_from_file_location(name,R/path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
 original=Part.read(str(c['dependencies'][p['parent']]/'Case.brep'))
 source=original if p['side']=='Right' else original.mirror(A.Vector(),A.Vector(1,0,0))
 if source.Volume<0:source.reverse()
 skins=[f for f in source.Faces if f.Area>10000 and isinstance(f.Surface,Part.BSplineSurface)];assert len(skins)==1
 low,high=[A.Vector(*v) for v in p['region']];patch=skins[0].common(Part.makeBox(high.x-low.x,high.y-low.y,high.z-low.z,low));assert len(patch.Faces)==1
 patch=patch.Faces[0];patch.exportBrep(str(O/'OriginalProfile.brep'))
 wall=Part.makeShell([patch]).makeOffsetShape(-p['thickness_mm'],1e-7,join=2,fill=True)
 assert wall.isValid() and wall.isClosed() and len(wall.Solids)==1;wall=wall.Solids[0]
 if wall.Volume<0:wall.reverse()
 wall.exportBrep(str(O/'ProfileWall.brep'));added=wall.cut(source);assert added.isValid() and added.Volume>0;added.exportBrep(str(O/'CanonicalAddedMaterial.brep'))
 print('PROFILE WALL',p['side'],p['thickness_mm'],'ADDED',added.Volume,flush=True)
 clearance=[]
 for file in p['frames']:
  root=Part.read(str(R/file)).Faces[0];n=root.normalAt(0,0)
  if n.z>0:n=-n
  envelope=Part.Face(root.OuterWire).extrude(n*70)
  if envelope.Volume<0:envelope.reverse()
  gap=abs(added.common(envelope).Volume) if added.BoundBox.intersect(envelope.BoundBox) else 0.
  assert gap<1e-6,('PCB footprint encroachment',file,gap);clearance.append(dict(reference=file,new_overlap_mm3=gap))
 cover=Part.read(str(R/p['cover_tool']));covergap=abs(added.common(cover).Volume);assert covergap<1e-6
 if p['side']=='Left':added=added.mirror(A.Vector(),A.Vector(1,0,0))
 if added.Volume<0:added.reverse()
 added.exportBrep(str(O/'AddedMaterial.brep'));native=load(p['native'],'wall_native');result=native.operation('fuse',original,[added],O,'CornerWall')
 assert result.isValid() and result.isClosed() and len(result.Solids)==len(result.Shells)==1
 assert result.getTolerance(1)<=original.getTolerance(1)+1e-9
 bounds=max(abs(getattr(original.BoundBox,k)-getattr(result.BoundBox,k)) for k in ['XMin','YMin','ZMin','XMax','YMax','ZMax']);assert bounds<1e-7
 sig=load(p['signature'],'wall_signature');keys=collections.Counter(sig.face_signature(f) for f in result.Faces);far=0
 for f in original.Faces:
  if not f.optimalBoundingBox(False).intersect(added.optimalBoundingBox(False)):
   assert keys[sig.face_signature(f)],('Unrelated native face changed',f.Area,list(f.CenterOfMass));far+=1
 result.exportBrep(str(O/'Case.brep'));d=A.newDocument(p['side']+'ProfileWall');obj=d.addObject('Part::Feature','Result');obj.Shape=result;obj.addProperty('App::PropertyFloat','CornerWallThickness');obj.CornerWallThickness=p['thickness_mm'];d.recompute();d.saveAs(str(O/'Case.FCStd'));A.closeDocument(d.Name)
 d=A.openDocument(str(O/'Case.FCStd'));s=d.Result.Shape;assert s.isValid() and s.isClosed() and len(s.Solids)==1;A.closeDocument(d.Name)
 mesh=MeshPart.meshFromShape(Shape=result,LinearDeflection=.05,AngularDeflection=.15,Relative=False);file=O/(p['side']+'Keyboard.stl');mesh.write(str(file))
 validator=load(p['validator'],'wall_mesh');exact=load(p['exact'],'wall_exact')
 with (O/'mesh-validation.log').open('w') as log,contextlib.redirect_stdout(log):checks=validator.validate(file,O,sections=True,exact_classifier=exact.classify)
 report=dict(native_reopened_checks_passed=True,side=p['side'],wall_thickness_mm=p['thickness_mm'],added_volume_mm3=added.Volume,maximum_bounds_change_mm=bounds,unchanged_distant_faces=far,frame_envelope_checks=clearance,canonical_cover_tool_new_overlap_mm3=covergap,stl=checks,elapsed_seconds=time.monotonic()-start,scope='Original exterior profile offset inward; only missing material fused. Left constructed in mirrored canonical coordinates using symmetric frame footprint references. Existing thicker walls retained. Actual PCB fit, strength and new slicing unverified.')
 (O/'validation.json').write_text(json.dumps(report,indent=2));print('4 MM PROFILE WALL VERIFIED',p['side'],flush=True);return report
