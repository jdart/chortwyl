"""Stage mirrored palm slots in source STL components; numpy/manifold3d required."""
from pathlib import Path
import hashlib
import json
import struct
import math
import numpy as np
import manifold3d as M
root = Path(__file__).resolve().parents[1]
meta = json.loads((root / 'cad/changes/palm-wall-slits-definition.json').read_text())
out = root / 'dist/palm-wall-slits'
out.mkdir(parents=True, exist_ok=True)
dtype = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
def load(data):
    a = np.frombuffer(data, dtype=dtype)
    v, t = np.unique(a['v'].reshape(-1, 3), axis=0, return_inverse=True)
    s = M.Manifold(M.Mesh64(v.astype(float), t.reshape(-1, 3).astype(np.uint64)))
    assert s.status() == M.Error.NoError
    return s
report = {}
for side in ['Left', 'Right']:
    info = meta['sides'][side]
    b = (root / f'print/stl/case/Case{side}.stl').read_bytes()
    assert hashlib.sha256(b).hexdigest() == info['source_sha256']
    start = meta['left_inner_end_native_xy_mm'][:]
    angle = meta['left_angle_deg']
    if side == 'Right':
        start[0] *= -1
        angle = 180 - angle
    shift = info['print_shift_mm']
    tool = M.Manifold.cube((meta['depth_mm'], meta['width_mm'], meta['height_mm'])).translate((0., -meta['width_mm']/2, 0.))
    tool = tool.rotate((0., 0., angle)).translate((start[0] + shift[0], start[1] + shift[1], meta['native_bed_z_mm'] + meta['bottom_bridge_mm'] + shift[2]))
    chunks, counts, changes = [], [], []
    offset = 84
    for index, count in enumerate(info['component_triangle_counts']):
        data = b[offset:offset + count*50]
        offset += count*50
        original = load(data)
        hit = (original ^ tool).volume()
        if hit > 1e-7:
            changed = original - tool
            assert changed.status() == M.Error.NoError
            assert (changed - original).volume() < .001
            assert abs((original - changed - tool).volume()) < .001
            assert abs((changed ^ tool).volume()) < .001
            mesh = changed.to_mesh64()
            tri = mesh.vert_properties[mesh.tri_verts, :3]
            a = np.zeros(len(tri), dtype=dtype)
            a['v'] = tri
            n = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0])
            lengths = np.linalg.norm(n, axis=1)
            assert np.all(lengths > 0)
            a['n'] = n / lengths[:,None]
            data = a.tobytes()
            load(data)
            changes.append({'component_index': index, 'removed_volume_mm3': hit, 'triangles_before': count, 'triangles_after': len(a), 'float32_closed': True})
        chunks.append(data)
        counts.append(len(data)//50)
    assert offset == len(b) and changes
    result = b'Case palm wall slots; 0.5 mm gap; 1.2 mm base bridge'.ljust(80,b'\0') + struct.pack('<I',sum(counts)) + b''.join(chunks)
    f = out / f'Case{side}.stl'
    f.write_bytes(result)
    report[side] = {'source_sha256': info['source_sha256'], 'output_sha256': hashlib.sha256(result).hexdigest(), 'changes': changes, 'all_untouched_chunks_byte_identical': True, 'component_triangle_counts': counts, 'print_shift_mm': shift, 'slicing_and_physical_test': 'pending'}
(out / 'mesh-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({side: {k: v for k,v in report[side].items() if k != 'component_triangle_counts'} for side in report},indent=2))
