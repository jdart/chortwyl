"""Stage local underside mesh unions, preserving every non-base mesh chunk.

Requires numpy/manifold3d. Run after level_palm_undersides.py, before promoting
its staged native model and meshes. Source checksums pin the previous baseline.
"""
from pathlib import Path
import hashlib
import json
import struct
import numpy as np
import manifold3d as M

root = Path(__file__).resolve().parents[1]
out = root / 'dist/palm-underside-fill'
meta = json.loads((root / 'cad/changes/palm-underside-source-layout.json').read_text())
dtype = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
def raw(data):
    a = np.frombuffer(data, dtype=dtype)
    v, t = np.unique(a['v'].reshape(-1, 3), axis=0, return_inverse=True)
    s = M.Manifold(M.Mesh64(v.astype(float), t.reshape(-1, 3).astype(np.uint64)))
    assert s.status() == M.Error.NoError
    return s
report = []
for side in ['Left', 'Right']:
    b = (root / ('print/stl/case/Case' + side + '.stl')).read_bytes()
    info = meta[side]
    assert hashlib.sha256(b).hexdigest() == info['source_sha256']
    count = info['component_triangle_counts'][0]
    original = raw(b[84:84 + count * 50])
    row = json.loads((out / (side + '-fill-mesh.json')).read_text())
    fill = M.Manifold(M.Mesh64(np.array(row['vertices'], dtype=float), np.array(row['triangles'], dtype=np.uint64)))
    assert fill.status() == M.Error.NoError
    fill = fill.translate(tuple(info['print_shift_mm']))
    new = original + fill
    assert new.status() == M.Error.NoError
    assert (original - new).volume() < .001
    gain = new - original
    assert abs(gain.volume() - 6444.7343779) < .2
    fill_bounds = fill.bounding_box()
    local_box = M.Manifold.cube((fill_bounds[3] - fill_bounds[0] + .02, fill_bounds[4] - fill_bounds[1] + .02, 1.022)).translate((fill_bounds[0] - .01, fill_bounds[1] - .01, -.001))
    outside_volume = (gain - local_box).volume()
    assert abs(outside_volume) < .001, outside_volume
    mesh = new.to_mesh64()
    tri = mesh.vert_properties[mesh.tri_verts, :3]
    a = np.zeros(len(tri), dtype=dtype)
    a['v'] = tri
    norm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    lengths = np.linalg.norm(norm, axis=1)
    assert np.all(lengths > 0)
    a['n'] = norm / lengths[:, None]
    chunk = a.tobytes()
    raw(chunk)
    tail = b[84 + count * 50:]
    result = b'Palm underside filled flush; original print orientation'.ljust(80, b'\0') + struct.pack('<I', len(a) + len(tail) // 50) + chunk + tail
    assert result[-len(tail):] == tail
    (out / ('Case' + side + '.stl')).write_bytes(result)
    updated = dict(info)
    updated['component_triangle_counts'] = [len(a)] + info['component_triangle_counts'][1:]
    updated['source_sha256'] = hashlib.sha256(result).hexdigest()
    (out / (side + '-updated-layout.json')).write_text(json.dumps(updated, indent=2) + '\n')
    report.append({'side': side, 'added_volume_mm3': gain.volume(), 'outside_fill_region_volume_mm3': outside_volume, 'old_base_triangles': count, 'new_base_triangles': len(a), 'all_other_chunks_byte_identical': True, 'float32_base_mesh_closed': True, 'sha256': updated['source_sha256']})
(out / 'mesh-audit.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
