"""45-degree tangent roof reliefs, preserving round horizontal hardware gauges."""
import collections,contextlib,importlib.util,json,math,time
import FreeCAD as A,Part,MeshPart

def load(c,path,name):
    assert path in c['declared'];s=importlib.util.spec_from_file_location(name,c['root']/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def build(c):
    R,O,p=c['root'],c['out'],c['params'];start=time.monotonic()
    source=Part.read(str(c['dependencies'][p['baseline_stage']]/'Case.brep'))
    signature=load(c,p['signature'],'fdm_signature');native=load(c,p['native'],'fdm_native')
    catalog=json.loads((R/p['holes']).read_text());rows=[r for r in catalog if r['side']==p['side']]
    assert len(rows)==(8 if p['side']=='Left' else 6)
    caps=[];masks=[];details=[]
    for i,row in enumerate(rows):
        center=A.Vector(*row['center']);axis=A.Vector(*row['axis']);radius=row['radius_mm'];t0,t1=row['axial_range_mm']
        assert abs(axis.z)<1e-8 and abs(axis.Length-1)<1e-8 and abs(row['angle_span_degrees']-360)<1e-6
        hits=[f for f in source.Faces if isinstance(f.Surface,Part.Cylinder) and abs(f.Surface.Radius-radius)<1e-8 and (f.Surface.Center-center).Length<1e-8 and min((f.Surface.Axis-axis).Length,(f.Surface.Axis+axis).Length)<1e-8]
        assert len(hits)==1,(row,len(hits))
        up=A.Vector(0,0,1);across=axis.cross(up);origin=center+axis*t0
        a=origin+across*(radius/math.sqrt(2))+up*(radius/math.sqrt(2))
        b=origin+up*(radius*math.sqrt(2));d=origin-across*(radius/math.sqrt(2))+up*(radius/math.sqrt(2))
        roof=Part.Face(Part.Wire([Part.makeLine(a,b),Part.makeLine(b,d),Part.Arc(d,origin+up*radius,a).toShape()]))
        cap=roof.extrude(axis*(t1-t0))
        if cap.Volume<0:cap.reverse()
        assert cap.isValid() and cap.isClosed() and len(cap.Solids)==1
        cap.exportBrep(str(O/f'HoleRoof{i:02d}.brep'));caps.append(cap)
        bb=cap.optimalBoundingBox(False);pad=.005
        masks.append(Part.makeBox(bb.XLength+2*pad,bb.YLength+2*pad,bb.ZLength+2*pad,A.Vector(bb.XMin-pad,bb.YMin-pad,bb.ZMin-pad)))
        # Along each bore, measure material above the new apex before removing it.
        samples=[]
        for fraction in [.2,.5,.8]:
            q=center+axis*(t0+(t1-t0)*fraction)
            ray=Part.makeLine(q,q+up*30);intersection=source.common(ray)
            intervals=sorted((min(v.Point.z for v in e.Vertexes),max(v.Point.z for v in e.Vertexes)) for e in intersection.Edges)
            covering=[(lo,hi) for lo,hi in intervals if lo<=center.z+radius*math.sqrt(2)+1e-6 and hi>=center.z+radius*math.sqrt(2)-1e-6]
            assert covering,('Roof relief would open through housing',p['side'],row,q,intervals)
            thickness=max(hi for lo,hi in covering)-(center.z+radius*math.sqrt(2));assert thickness>.2
            samples.append(thickness)
        details.append(dict(row,roof_angle_degrees=45,roof_raise_mm=radius*(math.sqrt(2)-1),minimum_sampled_cover_mm=min(samples)))
    local=load(c,p['local'],'fdm_local')
    result=local.cut(source,caps,O,native)
    assert result.isValid() and result.isClosed() and len(result.Solids)==len(result.Shells)==1
    assert result.getTolerance(1)<=source.getTolerance(1)+1e-9
    # Match every unaffected full native face before comparing changed pieces.
    counts=[collections.Counter(signature.face_signature(f) for f in s.Faces) for s in [source,result]];shared=counts[0]&counts[1];outside=[]
    for shape,count in zip([source,result],counts):
        delta=count-shared;pieces=[]
        for f in shape.Faces:
            key=signature.face_signature(f)
            if not delta[key]:continue
            delta[key]-=1;region=f
            for mask in masks:
                if not region.Faces:break
                if region.optimalBoundingBox(False).intersect(mask.BoundBox):region=region.cut(mask)
            pieces+=region.Faces
        outside.append(pieces)
    gaps=[]
    for fs,gs in [(outside[0],outside[1]),(outside[1],outside[0])]:
        for f in fs:
            near=[g for g in gs if f.optimalBoundingBox(False).intersect(g.optimalBoundingBox(False))]
            area=abs(f.cut(Part.makeCompound(near)).Area) if near else f.Area
            assert area<1e-5,('Unrelated geometry changed',p['side'],area,list(f.CenterOfMass));gaps.append(area)
    result.exportBrep(str(O/'Case.brep'))
    doc=A.newDocument(p['side']+'DirectFDMCases');obj=doc.addObject('Part::Feature','Result');obj.Shape=result
    obj.addProperty('App::PropertyString','HoleParameters','Source');obj.HoleParameters=json.dumps(details)
    obj.addProperty('App::PropertyString','SourceBoundary','Source');obj.SourceBoundary='Direct assembly of retained reviewed native boundary surfaces, followed by parameterized tangent roof reliefs. No repair replay.'
    doc.recompute();file=O/'Case.FCStd';doc.saveAs(str(file));A.closeDocument(doc.Name)
    doc=A.openDocument(str(file));s=doc.Result.Shape;assert s.isValid() and s.isClosed() and len(s.Solids)==1
    s.exportBrep(str(O/'Reopened.brep'));A.closeDocument(doc.Name)
    compare=load(c,p['comparison'],'fdm_compare');comparison=compare.compare(O/'Reopened.brep',O/'Case.brep')
    mesh=MeshPart.meshFromShape(Shape=result,LinearDeflection=.05,AngularDeflection=.15,Relative=False)
    file=O/(p['side']+'Keyboard.stl');mesh.write(str(file))
    validator=load(c,p['validator'],'fdm_mesh');exact=load(c,p['exact'],'fdm_exact')
    with (O/'mesh-validation.log').open('w') as log,contextlib.redirect_stdout(log):checks=validator.validate(file,O,sections=True,exact_classifier=exact.classify)
    report=dict(native_reopened_checks_passed=True,side=p['side'],holes=details,unchanged_native_faces=sum(shared.values()),
                maximum_outside_relief_face_difference_mm2=max(gaps,default=0),reopened_comparison=comparison,stl=checks,
                seconds=time.monotonic()-start,scope='Original circular clearance envelopes/axial intervals preserved. Only top tangent roof reliefs removed. Existing chamfer/roof/dovetail geometry preserved. Horizontal insert/pilot retention and complete case physical fit require test printing.')
    (O/'validation.json').write_text(json.dumps(report,indent=2));print('FDM HOLES PASS',p['side'],report['seconds'],flush=True);return report
