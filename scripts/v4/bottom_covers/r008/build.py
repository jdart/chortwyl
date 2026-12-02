"""Two millimeter deep, 40-degree underside chamfers, retaining the accepted interfaces."""
import contextlib,importlib.util,json,collections,math
import FreeCAD as A,Part,MeshPart

def build(c):
    R,O,p=c['root'],c['out'],c['params']
    def load(key):
        path=p[key];assert path in c['declared'];sp=importlib.util.spec_from_file_location('cover_'+key,R/path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
    sig=load('signature');validator=load('validator');exact=load('exact');center=load('center');geometry=load('geometry')
    d=A.newDocument('BottomCoverChamfer2mm');rows=[]
    for side,file in p['sources'].items():
        source=Part.read(str(R/file));bottom=max([f for f in source.Faces if isinstance(f.Surface,Part.Plane) and f.BoundBox.ZLength<1e-7 and abs(f.CenterOfMass.z-p['bottom_z_mm'])<1e-7],key=lambda f:f.Area)
        size=p['chamfer_mm'];assert 0<size<2.5
        angle=p['angle_from_underside_degrees'];inset=size/math.tan(math.radians(angle))
        seam_x=p['seam_x_by_side'][side]
        local_chamfer=lambda shape,depth,inset,out,stem:geometry.chamfer(shape,depth,inset,out,stem,seam_x)
        if side=='Center':result,construction=center.envelope(source,bottom,size,inset,O,local_chamfer)
        else:result=local_chamfer(source,size,inset,O,side+'Chamfer');construction=dict(method='Native unequal-leg chamfer; horizontal inset measured on underside reference face')
        assert result.isValid() and result.isClosed() and len(result.Solids)==len(result.Shells)==1,side
        assert result.getTolerance(1)<=p['new_geometry_budget_mm'],(side,result.getTolerance(1))
        keys=collections.Counter(sig.face_signature(f) for f in result.Faces)
        protected=[f for f in source.Faces if f.BoundBox.ZMin>=-2.050001 or isinstance(f.Surface,Part.Cone) or (isinstance(f.Surface,Part.Cylinder) and abs(f.Surface.Radius-1.65)<1e-6)]
        for f in protected:assert keys[sig.face_signature(f)],('Functional face changed',side,f.Area,list(f.CenterOfMass))
        assert result.Volume<source.Volume
        result.exportBrep(str(O/(side+'BottomCover.brep')))
        obj=d.addObject('Part::Feature',side+'BottomCover');obj.Shape=result;obj.addProperty('App::PropertyLength','ChamferSize');obj.ChamferSize=size;obj.addProperty('App::PropertyString','NativeSource');obj.NativeSource=file
        mesh=MeshPart.meshFromShape(Shape=result,LinearDeflection=.05,AngularDeflection=.15,Relative=False);path=O/(side+'BottomCover.stl');mesh.write(str(path))
        with (O/(side+'-validation.log')).open('w') as log,contextlib.redirect_stdout(log):checks=validator.validate(path,O,sections=True,exact_classifier=exact.classify)
        rows.append(dict(side=side,chamfer_mm=size,angle_degrees=angle,angle_reference="Underside plane",horizontal_inset_mm=inset,remaining_straight_rim_mm=2.5-size,excluded_internal_seam_x_mm=seam_x,preserved_interface_faces=len(protected),source_maximum_tolerance_mm=source.getTolerance(1),new_maximum_tolerance_mm=result.getTolerance(1),construction=construction,removed_native_volume_mm3=source.Volume-result.Volume,stl=checks));print('COVER CHAMFER VERIFIED',side,flush=True)
    d.recompute();native=O/'BottomCovers.FCStd';d.saveAs(str(native));A.closeDocument(d.Name);d=A.openDocument(str(native))
    for side in p['sources']:
        s=d.getObject(side+'BottomCover').Shape;assert s.isValid() and s.isClosed() and len(s.Solids)==1
    A.closeDocument(d.Name)
    report=dict(native_reopened_checks_passed=True,covers=rows,source_boundary='Exact accepted native cover solids with baseline tessellations identical to current print triangles; no STL conversion or reconstruction from primitives.',scope='Two millimeter deep, 40-degree underside exposed-perimeter chamfers; internal panel splits remain square. Top seats, screw seats/bores and locating tabs preserved. No case or production print edits. Physical fit, stiffness and slicing unverified.',new_geometry_budget_mm=p['new_geometry_budget_mm'],input_tolerances_reset=False,mesh_repairs_used=False)
    (O/'validation.json').write_text(json.dumps(report,indent=2));return report
