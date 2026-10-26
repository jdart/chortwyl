"""Add one vertical slit to the original tray without placement changes.

Requires numpy and manifold3d. The unmodified source/control is tracked beside
its output so this generator does not depend on the ignored legacy archive.
"""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import numpy as np
import manifold3d as M

parser = argparse.ArgumentParser()
parser.add_argument('--width', type=float, default=1.2, help='Slit width in millimeters; centerline and bridge remain fixed')
args = parser.parse_args()
assert 0 < args.width < 5
width = args.width
suffix = '' if abs(width - 1.2) < 1e-9 else '-' + format(width, 'g').replace('.', 'p') + 'mm'
root = Path(__file__).resolve().parents[1]
out = root / 'print/tests/original-tray'
source = out / 'Original-tray-half-control.stl'
b = source.read_bytes()
dtype = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
a = np.frombuffer(b[84:], dtype=dtype)
assert len(a) == struct.unpack_from('<I', b, 80)[0]
v, t = np.unique(a['v'].reshape(-1, 3), axis=0, return_inverse=True)
original = M.Manifold(M.Mesh64(v.astype(float), t.reshape(-1, 3).astype(np.uint64)))
assert original.status() == M.Error.NoError
# At native Y250, the outer palm wall runs approximately X306.18..309.45.
# Reach slightly into the floor edge; do not cut the original bottom bridge.
slit_min = (304., 250. - width / 2, -1.8)
slit_size = (12., width, 20.)
slit = M.Manifold.cube(slit_size).translate(slit_min)
changed = original - slit
assert changed.status() == M.Error.NoError and len(changed.decompose()) == 1
assert (changed - original).volume() < .001
removed = original - changed
assert removed.volume() > 1
assert abs((removed - slit).volume()) < .001
assert np.max(np.abs(np.array(changed.bounding_box()) - np.array(original.bounding_box()))) < .001
mesh = changed.to_mesh64()
tri = mesh.vert_properties[mesh.tri_verts, :3]
a = np.zeros(len(tri), dtype=dtype)
a['v'] = tri
normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
length = np.linalg.norm(normal, axis=1)
assert np.all(length > 0)
a['n'] = normal / length[:, None]
v, t = np.unique(a['v'].reshape(-1, 3), axis=0, return_inverse=True)
loaded = M.Manifold(M.Mesh64(v.astype(float), t.reshape(-1, 3).astype(np.uint64)))
assert loaded.status() == M.Error.NoError and len(loaded.decompose()) == 1
control = np.frombuffer(b[84:], dtype=dtype)['v'].astype(float)
def bed_area(tris):
    tris = tris[np.max(abs(tris[:, :, 2] + 3.), axis=1) < 1e-5]
    return float(np.linalg.norm(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1).sum() / 2)
old_area, new_area = bed_area(control), bed_area(a['v'].astype(float))
assert abs(old_area - new_area) < .01
file = out / ('Original-tray-half-one-slit' + suffix + '.stl')
file.write_bytes(b'Original tray; one palm wall slit; original coordinates'.ljust(80, b'\0') + struct.pack('<I', len(a)) + a.tobytes())
audit = {
    'original_source': 'legacy beam-tray-half.stl; tracked control is byte-identical',
    'control_sha256': hashlib.sha256(b).hexdigest(),
    'output_sha256': hashlib.sha256(file.read_bytes()).hexdigest(),
    'slit_min_native_xyz_mm': slit_min, 'slit_box_size_mm': slit_size,
    'slit_width_mm': width, 'bottom_bridge_mm': 1.2,
    'original_native_bed_z_mm': -3., 'original_coordinates_preserved': True,
    'dimensions_mm': [original.bounding_box()[i+3] - original.bounding_box()[i] for i in range(3)],
    'removed_volume_mm3': removed.volume(),
    'control_bed_contact_area_mm2': old_area, 'test_bed_contact_area_mm2': new_area,
    'float32_mesh_closed_connected': True,
    'slicer_negative_crop': 'Not reproduced; retain original slicer crop and object transform',
    'physical_result': 'Owner reports 1.2 mm slit prevented observed lifting; narrower slit tests pending',
}
(out / ('audit' + suffix + '.json')).write_text(json.dumps(audit, indent=2) + '\n')
print(json.dumps(audit, indent=2))
