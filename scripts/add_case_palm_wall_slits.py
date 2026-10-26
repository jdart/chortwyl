"""FreeCAD Python: stage mirrored 0.5 mm palm-wall slots, 1.2 mm base bridges."""
from pathlib import Path
import hashlib
import json
import math
import sys
try:
    import FreeCAD as A
except ImportError:
    sys.path.insert(0, '/Applications/FreeCAD.app/Contents/Resources/lib')
    import FreeCAD as A
import Part
root = Path(__file__).resolve().parents[1]
meta = json.loads((root / 'cad/changes/palm-wall-slits-definition.json').read_text())
source = root / 'cad/Keyboard.FCStd'
assert hashlib.sha256(source.read_bytes()).hexdigest() == meta['native_source_sha256']
d = A.openDocument(str(source))
out = root / 'dist/palm-wall-slits'
out.mkdir(parents=True, exist_ok=True)
report = []
for side in ['Left', 'Right']:
    assert not d.getObject('PalmWallSlit' + side)
    start = meta['left_inner_end_native_xy_mm'][:]
    angle = meta['left_angle_deg']
    if side == 'Right':
        start[0] *= -1
        angle = 180 - angle
    rotation = A.Rotation(A.Vector(0, 0, 1), angle)
    tool = d.addObject('Part::Box', 'PalmWallSlit' + side)
    tool.Label = side + ' palm relief slit - 0.5 mm'
    tool.Length = meta['depth_mm']
    tool.Width = meta['width_mm']
    tool.Height = meta['height_mm']
    origin = A.Vector(start[0], start[1], meta['native_bed_z_mm'] + meta['bottom_bridge_mm'])
    tool.Placement = A.Placement(origin + rotation.multVec(A.Vector(0, -meta['width_mm']/2, 0)), rotation)
    d.recompute()
    q = tool.Shape
    for name in dict.fromkeys(meta['sides'][side]['production_features']):
        obj = d.getObject(name)
        shape = obj.Shape
        if not shape.BoundBox.intersect(q.BoundBox):
            continue
        # Cut the constituent construction solids individually, avoiding global union.
        pieces = []
        removed_total = 0.0
        for solid in shape.Solids:
            hit = solid.common(q).Volume
            if hit < 1e-7:
                pieces.append(solid)
                continue
            changed = solid.cut(q)
            assert changed.isValid() and changed.isClosed()
            added = changed.cut(solid).Volume
            lost = solid.cut(changed)
            outside_loss = lost.cut(q).Volume
            print('native cut check', side, name, 'added', added, 'outside_loss', outside_loss, flush=True)
            assert abs(added) < .001 and abs(outside_loss) < .001
            assert changed.common(q).Volume < .001
            removed_total += hit
            pieces.extend(changed.Solids)
        if removed_total > 1e-7:
            old = d.addObject('Part::Feature', 'BeforePalmSlit_' + name)
            old.Shape = shape
            old.Visibility = False
            obj.Shape = Part.makeCompound(pieces) if len(pieces) > 1 else pieces[0]
            report.append({'side': side, 'feature': name, 'removed_volume_mm3': removed_total, 'native_valid_closed': obj.Shape.isValid() and obj.Shape.isClosed()})
            print(report[-1], flush=True)
    assert tool.Shape.common(d.getObject('BottomCover' + side).Shape).Volume < .001
    tool.Visibility = False
    # An exact local cut preserves all original material below the bridge plane.
    assert any(r['side'] == side for r in report)
d.recompute()
d.saveAs(str(out / 'Keyboard.FCStd'))
(out / 'native-audit.json').write_text(json.dumps(report, indent=2) + '\n')
