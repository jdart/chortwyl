"""Exact two-position MCU fastener test crops in their intended print orientations."""
import contextlib,importlib.util,json,collections
import FreeCAD as A,Part,MeshPart
def build(c):
 R,O,p=c['root'],c['out'],c['params']
 def load(path,name):
  assert path in c['declared'];sp=importlib.util.spec_from_file_location(name,R/path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
 native=load(p['native'],'mcu_coupon_native');validator=load(p['validator'],'mcu_coupon_mesh');exact=load(p['exact'],'mcu_coupon_exact');sig=load(p['signature'],'mcu_coupon_signature')
 sources={key:Part.read(str(R/path)) for key,path in p['sources'].items()};doc=A.newDocument('MCUMountCoupons');rows=[];shapes={}
 for row in p['coupons']:
  name=row['name'];source=sources[row['source']];low,high=[A.Vector(*v) for v in [row['low'],row['high']]];box=Part.makeBox(high.x-low.x,high.y-low.y,high.z-low.z,low)
  shape=native.operation('common',source,[box],O,name);assert shape.isValid() and shape.isClosed() and len(shape.Solids)==len(shape.Shells)==1
  assert shape.getTolerance(1)<=p['crop_tolerance_budget_mm']
  shape.exportBrep(str(O/(name+'.brep')));shapes[row['source']]=shape
  # The complete functional bores/cones and receiver end faces must survive the crop.
  expected=[]
  for f in source.Faces:
   t=f.Surface
   if isinstance(t,(Part.Cylinder,Part.Cone)):
    center=getattr(t,'Center',getattr(t,'Apex',A.Vector(-1000,0,0)))
    if abs(abs(t.Axis.y)-1)<1e-8 and abs(center.z-p['screw_z'])<1e-7 and min(abs(center.x-x) for x in p['screw_x'])<1e-7:expected.append(f)
   elif row['source']=='Case' and isinstance(t,Part.Plane) and abs(f.CenterOfMass.y-84.0012048247964)<1e-7 and 25<f.Area<45 and min(abs(f.CenterOfMass.x-x) for x in p['screw_x'])<1.:expected.append(f)
   elif row['source']=='Holder' and isinstance(t,Part.Plane) and abs(f.CenterOfMass.y-p['pilot_floor_y'])<1e-7 and f.Area<10 and min(abs(f.CenterOfMass.x-x) for x in p['screw_x'])<1.:expected.append(f)
  assert len(expected)>=2,(name,len(expected));keys=collections.Counter(sig.face_signature(f) for f in shape.Faces)
  for f in expected:assert keys[sig.face_signature(f)],('Functional surface clipped or changed',name,f.Area,list(f.CenterOfMass))
  obj=doc.addObject('Part::Feature',row['source']+'Coupon');obj.Shape=shape;obj.Label=name+' — original assembly pose'
  printing=shape.copy();rotation=A.Rotation(A.Vector(1,0,0),row['rotation_x_deg']);printing.rotate(A.Vector(),A.Vector(1,0,0),row['rotation_x_deg']);bb=printing.optimalBoundingBox(False);shift=A.Vector(-bb.XMin,-bb.YMin,-bb.ZMin);printing.translate(shift)
  mesh=MeshPart.meshFromShape(Shape=printing,LinearDeflection=.05,AngularDeflection=.15,Relative=False);file=O/(name+'.stl');mesh.write(str(file))
  with (O/(name+'-mesh-validation.log')).open('w') as log,contextlib.redirect_stdout(log):checks=validator.validate(file,O,sections=True,exact_classifier=exact.classify)
  rows.append(dict(row,stl=checks,preserved_functional_faces=len(expected),original_to_stl_rotation_x_deg=row['rotation_x_deg'],original_to_stl_translation_mm=list(shift),maximum_native_tolerance_mm=shape.getTolerance(1),print_size_mm=[bb.XLength,bb.YLength,bb.ZLength]))
 assert abs(shapes['Case'].common(shapes['Holder']).Volume)<1e-6
 screws=[]
 for i,path in enumerate(p['seated_screws']):
  screw=Part.read(str(R/path));assert abs(shapes['Case'].common(screw).Volume)<1e-6
  b=screw.optimalBoundingBox(False);assert b.ZMin>p['coupons'][0]['low'][2] and b.ZMax<p['coupons'][0]['high'][2]
  assert b.YMin>p['coupons'][1]['low'][1] and b.YMax<p['coupons'][0]['high'][1]
  obj=doc.addObject('Part::Feature','ReferenceScrew'+str(i));obj.Shape=screw;obj.Label='Reference only — M2x8 countersunk';screws.append(screw)
 doc.recompute();file=O/'MCUMountCoupons.FCStd';doc.saveAs(str(file));A.closeDocument(doc.Name);doc=A.openDocument(str(file))
 for obj in doc.Objects:assert obj.Shape.isValid() and obj.Shape.isClosed() and len(obj.Shape.Solids)==1
 A.closeDocument(doc.Name);load(p['project'],'mcu_coupon_project').write(c,rows)
 report=dict(native_reopened_checks_passed=True,coupons=rows,parts=2,screw_positions_tested=2,nominal_hardware='M2x8 countersunk; printed 1.7 mm blind tapping pilots',assembly_case_holder_interference_mm3=0,nominal_screw_case_interference_mm3=0,slicing_verified=False,scope='Exact local crops of the current exterior MCU mount preview. Both case wall thicknesses, seats, screw spacing and blind receiver depths retained. Holder flat backing down; case original Z orientation. No tolerance variants, scaling, production changes or physical-fit certification.')
 (O/'validation.json').write_text(json.dumps(report,indent=2));print('MCU MOUNT TEST COUPONS VERIFIED',flush=True);return report

