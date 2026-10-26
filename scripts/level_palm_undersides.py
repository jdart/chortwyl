"""FreeCAD Python: level both palm underside pockets; stage for review in dist/."""
from pathlib import Path
import json
import sys
try:
    import FreeCAD as A
except ImportError:
    sys.path.insert(0, '/Applications/FreeCAD.app/Contents/Resources/lib')
    import FreeCAD as A
import Part
import MeshPart

root = Path(__file__).resolve().parents[1]
out = root / 'dist/palm-underside-fill'
out.mkdir(parents=True, exist_ok=True)
d = A.openDocument(str(root / 'cad/Keyboard.FCStd'))
assert not d.getObject('PalmUndersideFillLeft'), 'Already applied'
report = []
for side in ['Left', 'Right']:
    base = d.getObject('BaseShell' + side)
    original = base.Shape.copy()
    floors = [f for f in original.Faces if f.BoundBox.ZLength < 1e-5 and abs(f.BoundBox.ZMin + 1) < 1e-5 and f.Area > 5000]
    assert len(floors) == 1
    floor = floors[0]
    history = d.addObject('Part::Feature', 'BeforePalmUndersideFill' + side)
    history.Label = side + ' shell before palm underside fill'
    history.Shape = original
    history.Visibility = False
    profile = d.addObject('Part::Feature', 'PalmUndersideFillProfile' + side)
    profile.Shape = floor.copy()
    profile.Shape = profile.Shape.translated(A.Vector(0, 0, .02))
    profile.Visibility = False
    fill = d.addObject('Part::Extrusion', 'PalmUndersideFill' + side)
    fill.Base = profile
    fill.DirMode = 'Custom'
    fill.Dir = A.Vector(0, 0, -1)
    fill.LengthFwd = 1.02
    fill.Solid = True
    d.recompute()
    q = fill.Shape
    assert q.isValid() and q.isClosed() and len(q.Solids) == 1
    cover_overlap = q.common(d.getObject('BottomCover' + side).Shape).Volume
    assert cover_overlap < .001
    # Keep existing overlapping construction solids; this is a local addition,
    # not an unreliable global BREP union of the right shell.
    gain = q.cut(original)
    loss = 0.0
    assert abs(gain.Volume - floor.Area) < .02
    assert gain.BoundBox.ZMin > -2.0001 and gain.BoundBox.ZMax < -0.9999
    new = Part.makeCompound(list(original.Solids) + [q])
    assert new.isValid() and new.isClosed()
    base.Shape = new
    fill.Visibility = False
    profile.Visibility = False
    mesh = MeshPart.meshFromShape(Shape=q, LinearDeflection=.005, AngularDeflection=.05, Relative=False)
    pts, tris = mesh.Topology
    (out / (side + '-fill-mesh.json')).write_text(json.dumps({'vertices': [list(v) for v in pts], 'triangles': tris}))
    report.append({'side': side, 'pocket_depth_mm': 1, 'added_volume_mm3': gain.Volume, 'removed_volume_mm3': loss, 'bottom_cover_overlap_mm3': cover_overlap, 'native_valid_closed': True, 'native_solids_before': len(original.Solids), 'native_solids_after': len(new.Solids), 'native_fill_is_overlapping_construction_solid': True})
    print(side, report[-1], flush=True)
d.recompute()
d.saveAs(str(out / 'Keyboard.FCStd'))
(out / 'native-audit.json').write_text(json.dumps(report, indent=2) + '\n')
