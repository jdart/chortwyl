"""FreeCAD Python: save an assembly-coordinate MCU coupon and hidden guides."""
from pathlib import Path
import sys
import hashlib
import json
try:
    import FreeCAD as A
except ImportError:
    sys.path.insert(0, '/Applications/FreeCAD.app/Contents/Resources/lib')
    import FreeCAD as A
import Part
root = Path(__file__).resolve().parents[1]
meta = json.loads((root / 'print/tests/mcu-mount/coupon-definition.json').read_text())
source = root / 'cad/Keyboard.FCStd'
assert hashlib.sha256(source.read_bytes()).hexdigest() == meta['native_model_sha256']
d = A.openDocument(str(source))
names = json.loads((root / 'cad/changes/palm-wall-slits-definition.json').read_text())['sides']['Right']['production_features']
low, high = meta['native_crop_min_mm'], meta['native_crop_max_mm']
box = Part.makeBox(high[0]-low[0], high[1]-low[1], high[2]-low[2], A.Vector(*low))
parts = []
for name in dict.fromkeys(names):
    s = d.getObject(name).Shape
    if s.BoundBox.intersect(box.BoundBox):
        q = s.common(box)
        if q.Volume > 1e-7:
            assert q.isValid() and q.isClosed(), name
            parts.append(q)
fixture = Part.makeCompound(parts)
review = A.newDocument('MCUMountFitCoupon')
o = review.addObject('Part::Feature', 'RightCaseMountCoupon')
o.Label = 'Case coupon - native assembly coordinates (STL is translated)'
o.Shape = fixture
report = {'native_case_components': len(parts), 'holder_case_overlap_mm3': {}, 'reference_interference_mm3': {}}
refs = ['MCUBoardEnvelope','SuperMiniUSBMeasuredFlush','SuperMiniEndComponent','USBCableOvermoldAllowance','SuperMiniRowWiresLeft','SuperMiniRowWiresRight','SuperMiniTopRowWiresLeft','SuperMiniTopRowWiresRight','SuperMiniBatteryWireLeft','SuperMiniBatteryWireRight']
for name in ['MCUCradle','SuperMiniUSBClamp','MCUEndKeeper']:
    s = d.getObject(name).Shape
    hit = s.common(fixture).Volume
    assert abs(hit) < .001, (name,hit)
    report['holder_case_overlap_mm3'][name] = hit
    obj = review.addObject('Part::Feature', name)
    obj.Shape = s
    report['reference_interference_mm3'][name] = {}
    for refname in refs:
        hit = s.common(d.getObject(refname).Shape).Volume
        assert abs(hit) < .001, (name,refname,hit)
        report['reference_interference_mm3'][name][refname] = hit
for name in refs:
    obj = review.addObject('Part::Feature', name+'Reference')
    obj.Shape = d.getObject(name).Shape
    obj.Visibility = False
review.recompute()
out = root / 'cad/tests/MCU-mount-fit-test.FCStd'
review.saveAs(str(out))
(root / 'print/tests/mcu-mount/native-assembly-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print(report,flush=True)
