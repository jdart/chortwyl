"""Refresh affected support-extension coupons; retain other current coupons."""
import contextlib,importlib.util,json,shutil
import FreeCAD as A,Part,MeshPart

def build(c):
    R,O,p=c['root'],c['out'],c['params']
    def load(path,name):
        assert path in c['declared']
        sp=importlib.util.spec_from_file_location(name,R/path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
    native=load(p['helpers']['native'],'coupon_native')
    validator=load(p['helpers']['validator'],'coupon_validator')
    exact=load(p['helpers']['exact'],'coupon_exact')
    sources={s:Part.read(str(R/path)) for s,path in p['sources'].items()}
    old=A.openDocument(str(R/p['retained_native']))
    doc=A.newDocument('FitmentCoupons');rows=[]
    for row in p['coupons']:
        name=row['name'];index=int(name[:2]);objname='Coupon'+name[:2]
        if index in p['updated_indices']:
            low,high=[A.Vector(*v) for v in [row['low'],row['high']]]
            box=Part.makeBox(high.x-low.x,high.y-low.y,high.z-low.z,low)
            shape=native.operation('common',sources[row['source']],[box],O,name)
            printing=shape.copy();bounds=printing.optimalBoundingBox(False)
            printing.translate(A.Vector(-bounds.XMin,-bounds.YMin,-bounds.ZMin))
            mesh=MeshPart.meshFromShape(Shape=printing,LinearDeflection=.05,AngularDeflection=.15,Relative=False)
            file=O/(name+'.stl');mesh.write(str(file))
            with (O/(name+'-mesh-validation.log')).open('w') as log,contextlib.redirect_stdout(log):
                checks=validator.validate(file,O,sections=True,exact_classifier=exact.classify)
            print('UPDATED REAR SUPPORT COUPON',name,flush=True)
        else:
            shape=old.getObject(objname).Shape.copy()
            shutil.copy2(R/p['retained_stls']/(name+'.stl'),O/(name+'.stl'))
            checks={'unchanged_accepted_stl':True}
        assert shape.isValid() and shape.isClosed() and len(shape.Solids)==len(shape.Shells)==1
        obj=doc.addObject('Part::Feature',objname);obj.Label=name+' (original assembly pose)';obj.Shape=shape
        rows.append(dict(row,stl=checks))
    A.closeDocument(old.Name);doc.recompute();file=O/'FitmentCoupons.FCStd';doc.saveAs(str(file));A.closeDocument(doc.Name)
    doc=A.openDocument(str(file))
    for obj in doc.Objects:assert obj.Shape.isValid() and obj.Shape.isClosed() and len(obj.Shape.Solids)==1
    A.closeDocument(doc.Name)
    load(p['project'],'coupon_project').write(c,rows)
    report=dict(native_reopened_checks_passed=True,coupons=rows,updated_case_coupons=p['updated_indices'],
                retained_stls_unchanged=True,source_boundary='Current native crops and STLs retained where outside the changed support-extension region; exact case crops updated only on intersection.',slicing_verified=False)
    (O/'validation.json').write_text(json.dumps(report,indent=2));return report

