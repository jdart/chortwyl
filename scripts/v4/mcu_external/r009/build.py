"""Reverse the MCU fastening: exterior countersunk M2x8 into blind holder pilots."""
import contextlib,importlib.util,json,math,collections
import FreeCAD as A,Part,MeshPart
def build(c):
 R,O,p=c['root'],c['out'],c['params'];I=R/p['interfaces']
 def read(name):return Part.read(str(I/(name+'.brep')))
 def load(path,name):
  assert path in c['declared'];sp=importlib.util.spec_from_file_location(name,R/path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
 native=load(p['native'],'external_mcu_native');original=Part.read(str(c['dependencies'][p['parent']]/'Case.brep'));case=original if p['side']=='Right' else original.mirror(A.Vector(),A.Vector(1,0,0));
 if case.Volume<0:case.reverse()
 original_case_tolerance=case.getTolerance(1);skin=load(p['skin'],'external_skin');case,skin_report=skin.prepare(case,O,native);rear=p['rear_y'];z=p['screw_z'];base=read('LoweredBaseReference');oldholder=read('InternalHolder')
 def bore(x,y,r,length,direction,up):
  a=A.Vector(x,y,z);d=A.Vector(0,direction,0);roundhole=Part.makeCylinder(r,length,a,d);q=r/math.sqrt(2)
  pts=[A.Vector(x-q,y,z+up*q),A.Vector(x,y,z+up*r*math.sqrt(2)),A.Vector(x+q,y,z+up*q)]
  cap=Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(d*length);return roundhole.fuse(cap)
 ears=[];pilots=[];tools=[];hardware=[];drivers=[];mounts=[]
 for i,x in enumerate(p['screw_x']):
  # The exterior is curved in XY, so spotface each head independently.
  exits=[]
  for dx in [-p['spotface_radius'],0,p['spotface_radius']]:
   ray=case.common(Part.makeLine(A.Vector(x+dx,83,z),A.Vector(x+dx,105,z)));assert ray.Vertexes
   exits.append(max(v.Point.y for v in ray.Vertexes))
  entry=min(exits)-p['spotface_recess_mm'];tip=entry-p['screw_length_mm'];engagement=rear-tip
  assert tip>=p['pilot_floor_y']+.2 and engagement>=3.,(x,tip,engagement)
  assert entry-p['sink_depth_mm']-rear>=1.2
  ears.append(Part.makeBox(5.8,rear-p['ear_front_y'],6.5,A.Vector(x-2.9,p['ear_front_y'],12)))
  pilots.append(bore(x,rear+.1,p['pilot_radius'],rear+.1-p['pilot_floor_y'],-1,-1))
  clearance=bore(x,rear-.1,p['clearance_radius'],entry-rear+.1,1,1)
  # Planar pocket walls intersect the original ruled skin accurately. Its
  # 12-sided perimeter surrounds the circular countersink with 0.1 mm clearance.
  radius=p['spotface_radius']/math.cos(math.pi/12)
  perimeter=[A.Vector(x+radius*math.cos(math.pi/12+k*math.pi/6),entry,z+radius*math.sin(math.pi/12+k*math.pi/6)) for k in range(12)]
  pocket=Part.Face(Part.makePolygon(perimeter+[perimeter[0]])).extrude(A.Vector(0,105-entry,0))
  sink=Part.makeCone(p['sink_radius'],p['clearance_radius'],p['sink_depth_mm'],A.Vector(x,entry,z),A.Vector(0,-1,0))
  cutter=clearance.fuse(sink).fuse(pocket);assert cutter.isValid() and len(cutter.Solids)==1;tools.append(cutter)
  head=Part.makeCone(p['head_radius'],p['shaft_radius'],p['head_radius']-p['shaft_radius'],A.Vector(x,entry,z),A.Vector(0,-1,0));headlength=p['head_radius']-p['shaft_radius'];shaft=Part.makeCylinder(p['shaft_radius'],p['screw_length_mm']-headlength,A.Vector(x,entry-headlength,z),A.Vector(0,-1,0));screw=head.fuse(shaft);screw.exportBrep(str(O/f'Screw{i}.brep'));hardware.append(screw)
  driver=Part.makeCylinder(2.,25,A.Vector(x,entry+.2,z),A.Vector(0,1,0));drivers.append(driver)
  mounts.append(dict(x_mm=x,z_mm=z,head_top_y_mm=entry,screw_length_mm=p['screw_length_mm'],tip_y_mm=tip,nominal_holder_engagement_mm=engagement,blind_floor_tip_clearance_mm=tip-p['pilot_floor_y'],case_bearing_thickness_mm=entry-p['sink_depth_mm']-rear))
 holder=native.operation('fuse',base,ears,O,'ExtendedHolderEars');holder=native.operation('cut',holder,pilots,O,'BlindHolderPilots');result=native.operation('cut',case,tools,O,'ExternalCaseFasteners')
 for name,s,ref in [('case',result,case),('holder',holder,oldholder)]:
  assert s.isValid() and s.isClosed() and len(s.Solids)==len(s.Shells)==1,name
  assert s.getTolerance(1)<=(p['new_cut_tolerance_budget_mm'] if name=='case' else ref.getTolerance(1)+1e-9)
 assert abs(result.common(holder).Volume)<1e-6
 references={n:read(n) for n in p['reference_names']};checks={}
 for name,s in references.items():
  volume=abs(holder.common(s).Volume);assert volume<1e-6,(name,volume);checks[name]=volume
 cap=read('PullingVCap');assert abs(holder.common(cap).Volume)<1e-6
 for screw,driver in zip(hardware,drivers):
  assert abs(screw.common(result).Volume)<1e-6
  assert abs(driver.common(result).Volume)<1e-6
  assert abs(driver.common(references['USBCableOvermoldAllowanceReference']).Volume)<1e-6
 # Board/USB pose and the existing cap stay fixed; only mount ear material changes.
 sig=load(p['signature'],'external_mcu_signature');keys=collections.Counter(sig.face_signature(f) for f in result.Faces);region=Part.makeCompound(tools).optimalBoundingBox(False);far=0
 for f in case.Faces:
  if not f.optimalBoundingBox(False).intersect(region):
   assert keys[sig.face_signature(f)],('Distant case face changed',f.Area,list(f.CenterOfMass));far+=1
 if p['side']=='Left':
  result=result.mirror(A.Vector(),A.Vector(1,0,0))
  if result.Volume<0:result.reverse()
 for stem,s in [('Case',result),('Holder',holder)]:
  s.exportBrep(str(O/(stem+'.brep')));d=A.newDocument('ExternalMCU'+stem);obj=d.addObject('Part::Feature','Result');obj.Shape=s;d.recompute();d.saveAs(str(O/(stem+'.FCStd')));A.closeDocument(d.Name);d=A.openDocument(str(O/(stem+'.FCStd')));assert d.Result.Shape.isValid() and d.Result.Shape.isClosed() and len(d.Result.Shape.Solids)==1;A.closeDocument(d.Name)
 validator=load(p['validator'],'external_mcu_mesh');exact=load(p['exact'],'external_mcu_exact');meshes={}
 for name,s in [(p['side']+'Keyboard',result),('InternalMCUHolder',holder)]:
  mesh=MeshPart.meshFromShape(Shape=s,LinearDeflection=.05,AngularDeflection=.15,Relative=False);file=O/(name+'.stl');mesh.write(str(file))
  with (O/(name+'-validation.log')).open('w') as log,contextlib.redirect_stdout(log):meshes[name]=validator.validate(file,O,sections=True,exact_classifier=exact.classify)
 report=dict(native_reopened_checks_passed=True,skin_preservation=skin_report,source_case_maximum_tolerance_mm=original_case_tolerance,result_case_maximum_tolerance_mm=result.getTolerance(1),new_intersection_tolerance_budget_mm=p['new_cut_tolerance_budget_mm'],mounts=mounts,holder_ear_front_y_mm=p['ear_front_y'],pilot_floor_y_mm=p['pilot_floor_y'],pilot_diameter_mm=2*p['pilot_radius'],case_clearance_diameter_mm=2*p['clearance_radius'],reference_interferences_mm3=checks,holder_case_interference_mm3=0,external_screw_and_driver_case_interference_mm3=0,unchanged_distant_case_faces=far,meshes=meshes,side=p['side'],scope='Paired case and common MCU holder production construction. Existing countersunk M2x8 nominal heads retained; mounting screws enter from the rear exterior into deeper blind printed tapping holes. Holder flat backing down: pilot roof points toward native -Z. Original board/USB/clamp pose unchanged. Physical thread fit, screw-head dimensions and strength unverified.')
 (O/'validation.json').write_text(json.dumps(report,indent=2));print('EXTERIOR MCU MOUNT PREVIEW VERIFIED',mounts,flush=True);return report


