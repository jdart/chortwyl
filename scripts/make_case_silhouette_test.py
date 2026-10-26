"""Create a filled, 20 mm tall left-case footprint test. Requires numpy/manifold3d."""
from pathlib import Path
import hashlib
import json
import struct
import subprocess
import numpy as np
import manifold3d as M

root = Path(__file__).resolve().parents[1]
out = root / 'print/tests/palm-lift'
b = (root / 'print/stl/case/CaseLeft.stl').read_bytes()
if hashlib.sha256(b).hexdigest() != '220d6d9416aba0bb74458727541ff43ddfe3158f9f987e90a13f2859991573d7':
    b = subprocess.check_output(['git', 'show', 'e88dac3:print/stl/case/CaseLeft.stl'], cwd=root)
assert hashlib.sha256(b).hexdigest() == '220d6d9416aba0bb74458727541ff43ddfe3158f9f987e90a13f2859991573d7', 'Pinned test source unavailable'
info = json.loads((root / 'cad/changes/palm-underside-source-layout.json').read_text())['Left']
sizes = info['component_triangle_counts'][:]
sizes[0] = struct.unpack_from('<I', b, 80)[0] - sum(sizes[1:])
dtype = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
offset = 84
sections = []
for count in sizes:
    a = np.frombuffer(b[offset:offset + count * 50], dtype=dtype)
    offset += count * 50
    v, t = np.unique(a['v'].reshape(-1, 3), axis=0, return_inverse=True)
    s = M.Manifold(M.Mesh64(v.astype(float), t.reshape(-1, 3).astype(np.uint64)))
    assert s.status() == M.Error.NoError
    sections.append(s.project())
assert offset == len(b)
projection = M.CrossSection.batch_boolean(sections, M.OpType.Add)
def area(p):
    p = np.asarray(p)
    return np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)) / 2
polygon = np.array(max(projection.to_polygons(), key=lambda p: abs(area(p))))
if area(polygon) < 0:
    polygon = polygon[::-1]
polygon -= polygon.min(axis=0)
footprint = M.CrossSection([polygon])
assert abs(footprint.area() - 36766.95423135) < .01
height = 20.
s = footprint.extrude(height)
assert s.status() == M.Error.NoError and len(s.decompose()) == 1
mesh = s.to_mesh64()
tri = mesh.vert_properties[mesh.tri_verts, :3]
a = np.zeros(len(tri), dtype=dtype)
a['v'] = tri
normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
length = np.linalg.norm(normal, axis=1)
assert np.all(length > 0)
a['n'] = normal / length[:, None]
v, t = np.unique(a['v'].reshape(-1, 3), axis=0, return_inverse=True)
check = M.Manifold(M.Mesh64(v.astype(float), t.reshape(-1, 3).astype(np.uint64)))
assert check.status() == M.Error.NoError and len(check.decompose()) == 1
f = out / 'Case-half-silhouette-20mm.stl'
f.write_bytes(b'Left case outer silhouette; filled extrusion; height 20 mm'.ljust(80, b'\0') + struct.pack('<I', len(a)) + a.tobytes())
meta = {'source': 'print/stl/case/CaseLeft.stl', 'source_sha256': hashlib.sha256(b).hexdigest(), 'outline_xy_mm': polygon.tolist(), 'extrusion_height_mm': height, 'footprint_area_mm2': footprint.area(), 'dimensions_mm': np.ptp(a['v'].reshape(-1, 3), axis=0).tolist(), 'filled_outer_silhouette': True, 'closed_connected_mesh': True, 'slicer_and_physical_tests': 'pending'}
(out / 'silhouette-definition.json').write_text(json.dumps(meta, indent=2) + '\n')
print({k: v for k, v in meta.items() if k != 'outline_xy_mm'})
