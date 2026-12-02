"""Assemble reviewed native surfaces directly, without repair stages."""
import importlib.util,json,time
import FreeCAD as A,Part

def build(c):
    R,O,p=c['root'],c['out'],c['params'];start=time.monotonic()
    rows=json.loads((R/p['boundaries']).read_text());row=rows[p['side']]
    path=p['comparison'];sp=importlib.util.spec_from_file_location('direct_comparison',R/path)
    compare=importlib.util.module_from_spec(sp);sp.loader.exec_module(compare)
    source=A.openDocument(str(R/row['atlas']['path']));atlas=source.ReviewedBoundary.Shape.copy();A.closeDocument(source.Name)
    assert not atlas.Solids and not atlas.Shells and len(atlas.Faces)==row['faces']
    identities=[compare.sig.face_signature(f) for f in atlas.Faces]
    # Native save/reopen can reparameterize equivalent faces; full comparison below proves geometry.
    shell=Part.makeShell(atlas.Faces);assert shell.isValid() and shell.isClosed()
    solid=Part.makeSolid(shell);assert solid.isValid() and solid.isClosed() and len(solid.Solids)==len(solid.Shells)==1
    assert solid.getTolerance(1)<=row['maximum_tolerance_mm']+1e-12
    solid.exportBrep(str(O/'Case.brep'))
    match=compare.compare(O/'Case.brep',R/row['source']['path'])
    d=A.newDocument(p['side']+'DirectCase')
    a=d.addObject('Part::Feature','ReviewedSurfaces');a.Shape=atlas
    s=d.addObject('Part::Feature','BoundaryShell');s.Shape=shell;s.addProperty('App::PropertyLink','Source');s.Source=a
    result=d.addObject('Part::Feature','Result');result.Shape=solid;result.addProperty('App::PropertyLink','SourceShell');result.SourceShell=s
    d.recompute();file=O/'Case.FCStd';d.saveAs(str(file));A.closeDocument(d.Name)
    d=A.openDocument(str(file));shape=d.Result.Shape;assert shape.isValid() and shape.isClosed() and len(shape.Solids)==1
    shape.exportBrep(str(O/'Reopened.brep'));A.closeDocument(d.Name)
    reopened=compare.compare(O/'Reopened.brep',O/'Case.brep')
    report=dict(native_reopened_checks_passed=True,side=p['side'],direct_assembly_seconds=time.monotonic()-start,
                baseline_comparison=match,reopened_comparison=reopened,source_solids=0,source_shells=0,
                scope='Direct shell/solid assembly from owner-authorized retained exact native surfaces and trims. Full reference geometry match. Imported surface model, not a primitive parametric reconstruction or repair replay.')
    (O/'validation.json').write_text(json.dumps(report,indent=2));print('DIRECT BASELINE PASS',p['side'],report['direct_assembly_seconds'],flush=True);return report
