"""Crop the left palm area without changing shell geometry or orientation.

Requires numpy and manifold3d. Run from any directory. Component boundaries
and source checksum are pinned in the test's crop definition.
"""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import numpy as np
import manifold3d as M

parser = argparse.ArgumentParser()
parser.add_argument('--trim-rear', action='store_true', help='Keep palm outline plus 9 mm; remove raised rear stock above native Z28')
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
out = root / 'print/tests/palm-lift'
meta = json.loads((out / 'crop-definition.json').read_text())
b = (root / meta['source']).read_bytes()
assert hashlib.sha256(b).hexdigest() == meta['source_sha256'], 'Source changed; review crop metadata'
sizes = meta['component_triangle_counts']
assert sum(sizes) == struct.unpack_from('<I', b, 80)[0]
dtype = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
low = np.array(meta['native_crop_min'], dtype=float)
high = np.array(meta['native_crop_max'], dtype=float)
shift = np.array(meta['native_to_print_translation_mm'], dtype=float)
tool = M.Manifold.cube(tuple(high - low)).translate(tuple(low + shift))
if args.trim_rear:
    outline = json.loads((out / 'palm-outline.json').read_text())
    polygon = np.array(outline['native_xy_outline_mm'], dtype=float)
    area2 = np.sum(polygon[:, 0] * np.roll(polygon[:, 1], -1) - polygon[:, 1] * np.roll(polygon[:, 0], -1))
    if area2 < 0:
        polygon = polygon[::-1]
    footprint = M.CrossSection([polygon]).offset(outline['outer_margin_mm'], circular_segments=128)
    trim = footprint.extrude(outline['native_top_limit_mm'] - low[2]).translate((shift[0], shift[1], low[2] + shift[2]))
    tool = tool ^ trim
offset = 84
parts = []
for num in sizes:
    a = np.frombuffer(b[offset:offset + num * 50], dtype=dtype)
    offset += num * 50
    v, t = np.unique(a['v'].reshape(-1, 3), axis=0, return_inverse=True)
    s = M.Manifold(M.Mesh64(v.astype(float), t.reshape(-1, 3).astype(np.uint64)))
    assert s.status() == M.Error.NoError
    cropped = s ^ tool
    assert cropped.status() == M.Error.NoError
    if cropped.volume() > 1e-7:
        parts.append(cropped)
assert parts
minima = np.min(np.array([s.bounding_box()[:3] for s in parts]), axis=0)
# Translation only. Preserve the original bed plane: never lower raised material.
assert abs(minima[2]) < 1e-4, minima
translation = (-float(minima[0]), -float(minima[1]), 0.0)
chunks = []
for s in parts:
    mesh = s.translate(translation).to_mesh64()
    tri = mesh.vert_properties[mesh.tri_verts, :3]
    a = np.zeros(len(tri), dtype=dtype)
    a['v'] = tri
    normals = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    assert np.all(lengths > 0)
    a['n'] = normals / lengths[:, None]
    # Validate the actual float32 STL representation, component by component.
    v, t = np.unique(a['v'].reshape(-1, 3), axis=0, return_inverse=True)
    q = M.Manifold(M.Mesh64(v.astype(float), t.reshape(-1, 3).astype(np.uint64)))
    assert q.status() == M.Error.NoError
    chunks.append(a)
a = np.concatenate(chunks)
stem = 'Palm-lift-test-left' + ('-flat-bottom' if args.trim_rear else '')
f = out / (stem + '.stl')
f.write_bytes(b'Left palm lift test; original orientation; component crop'.ljust(80, b'\0') + struct.pack('<I', len(a)) + a.tobytes())
report = {
    'source_sha256': meta['source_sha256'],
    'rear_trimmed': args.trim_rear,
    'crop_native_min_mm': low.tolist(), 'crop_native_max_mm': high.tolist(),
    'print_translation_only_mm': list(translation),
    'dimensions_mm': np.ptp(a['v'].reshape(-1, 3), axis=0).tolist(),
    'source_components_retained': len(parts), 'triangles': len(a),
    'float32_component_manifold_checks_pass': True,
    'crop_adds_no_geometry_beyond_current_source': True,
    'slicer_validation': 'pending', 'physical_print': 'pending',
    'stl_sha256': hashlib.sha256(f.read_bytes()).hexdigest(),
}
(out / ('audit-flat-bottom.json' if args.trim_rear else 'audit.json')).write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
