"""FreeCAD Python: make an editable extrusion from the test outline."""
from pathlib import Path
import json
import sys
try:
    import FreeCAD as A
except ImportError:
    sys.path.insert(0, '/Applications/FreeCAD.app/Contents/Resources/lib')
    import FreeCAD as A
import Part
root = Path(__file__).resolve().parents[1]
meta = json.loads((root / 'print/tests/palm-lift/silhouette-definition.json').read_text())
d = A.newDocument('CaseSilhouetteTest')
points = [A.Vector(x, y, 0) for x, y in meta['outline_xy_mm']]
wire = Part.makePolygon(points + [points[0]])
profile = d.addObject('Part::Feature', 'CaseHalfOutline')
profile.Label = 'Full-size left case outer silhouette'
profile.Shape = Part.Face(wire)
body = d.addObject('Part::Extrusion', 'SilhouetteExtrusion')
body.Base = profile
body.DirMode = 'Normal'
body.LengthFwd = meta['extrusion_height_mm']
body.Solid = True
d.recompute()
assert body.Shape.isValid() and body.Shape.isClosed() and len(body.Shape.Solids) == 1
assert abs(body.Shape.Volume - meta['footprint_area_mm2'] * meta['extrusion_height_mm']) < .01
profile.Visibility = False
out = root / 'cad/tests/Case-half-silhouette.FCStd'
out.parent.mkdir(parents=True, exist_ok=True)
d.saveAs(str(out))
print(out, flush=True)
