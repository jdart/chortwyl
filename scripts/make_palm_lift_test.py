"""Crop the left palm area without changing shell geometry or orientation.

Requires numpy and manifold3d. Run from any directory. Component boundaries
and source checksum are pinned in the test's crop definition.
"""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import subprocess
import numpy as np
import manifold3d as M

parser = argparse.ArgumentParser()
parser.add_argument('--trim-rear', action='store_true', help='Keep palm outline plus 9 mm; remove raised rear stock above native Z28')
parser.add_argument('--wall-slits', action='store_true', help='Add two 1.2 mm wall slits, leaving a 1.2 mm bottom bridge; requires --trim-rear')
parser.add_argument('--bottom-chamfer', action='store_true', help='Add a 0.5 mm 45-degree outer bottom bevel; requires --trim-rear')
args = parser.parse_args()
assert not args.bottom_chamfer or (args.trim_rear and not args.wall_slits), 'Use --trim-rear and omit --wall-slits for chamfer comparison'
assert not args.wall_slits or args.trim_rear, '--wall-slits requires --trim-rear'
root = Path(__file__).resolve().parents[1]
out = root / 'print/tests/palm-lift'
meta = json.loads((out / 'crop-definition.json').read_text())
b = (root / meta['source']).read_bytes()
if hashlib.sha256(b).hexdigest() != meta['source_sha256'] and meta.get('source_git_revision'):
    b = subprocess.check_output(['git', 'show', meta['source_git_revision'] + ':' + meta['source']], cwd=root)
assert hashlib.sha256(b).hexdigest() == meta['source_sha256'], 'Pinned test source unavailable; review crop metadata'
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
slits = []
slit_records = []
if args.wall_slits:
    # Place cuts on the front/outside arc identified in the owner's photo.
    polygon = np.array(outline['native_xy_outline_mm'], dtype=float)
    center = np.array([-159.55, -55.0])
    for target in [np.array([-205., -95.]), np.array([-185., -103.])]:
        boundary = polygon[np.argmin(np.linalg.norm(polygon - target, axis=1))]
        direction = boundary - center
        direction /= np.linalg.norm(direction)
        start = boundary - direction * 2.0
        angle = float(np.degrees(np.arctan2(direction[1], direction[0])))
        # 16 mm radial depth spans the rim; 1.2 mm of the original base remains.
        slot = M.Manifold.cube((16., 1.2, 40.)).translate((0., -.6, 1.2))
        slot = slot.rotate((0., 0., angle)).translate((float(start[0] + shift[0] + translation[0]), float(start[1] + shift[1] + translation[1]), 0.))
        slits.append(slot)
        slit_records.append({'native_inner_end_xy_mm': start.tolist(), 'angle_deg': angle, 'width_mm': 1.2, 'radial_depth_mm': 16., 'bottom_bridge_mm': 1.2})
chamfer_tool = None
if args.bottom_chamfer:
    sections = [s.translate(translation).slice(.0001) for s in parts]
    section = M.CrossSection.batch_boolean(sections, M.OpType.Add)
    contours = section.to_polygons()
    def signed_area(p):
        p = np.array(p)
        return np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)) / 2
    polygon = np.array(max(contours, key=lambda p: abs(signed_area(p))))
    if signed_area(polygon) < 0:
        polygon = polygon[::-1]
    wedges = []
    for a, b in zip(polygon, np.roll(polygon, -1, axis=0)):
        delta = b - a
        length = np.linalg.norm(delta)
        if length < 1e-6:
            continue
        t = delta / length
        n = np.array([-t[1], t[0]])
        # Cross-section coordinates are inward distance and height. The diagonal
        # y+z=0.5 defines the 45-degree cut; an overlap closes joins on curved edges.
        wedge = M.CrossSection([[[-1., -1.], [1.5, -1.], [-1., 1.5]]]).extrude(float(length + 1.))
        origin = a - t * .5
        wedge = wedge.transform([[n[0], 0., t[0], origin[0]], [n[1], 0., t[1], origin[1]], [0., 1., 0., 0.]])
        wedges.append(wedge)
    chamfer_tool = M.Manifold.batch_boolean(wedges, M.OpType.Add)
    # Limit the tool strictly to the first 0.5 mm of model height.
    chamfer_tool = chamfer_tool ^ M.Manifold.cube((300., 300., .5)).translate((-50., -50., 0.))
chunks = []
chamfer_removed_volume = 0.0
for s in parts:
    positioned = s.translate(translation)
    for slot in slits:
        positioned = positioned - slot
    if chamfer_tool is not None:
        before_chamfer = positioned
        positioned = positioned - chamfer_tool
        removed = before_chamfer - positioned
        assert (positioned - before_chamfer).volume() < .001
        if removed.volume() > 1e-7:
            slab = M.Manifold.cube((300., 300., .50002)).translate((-50., -50., -.00001))
            assert abs((removed - slab).volume()) < .001
            chamfer_removed_volume += removed.volume()
    assert positioned.status() == M.Error.NoError
    if positioned.volume() < 1e-7:
        continue
    mesh = positioned.to_mesh64()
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
stem = 'Palm-lift-test-left' + ('-flat-bottom' if args.trim_rear else '') + ('-two-slits' if args.wall_slits else '') + ('-chamfer-0p5' if args.bottom_chamfer else '')
f = out / (stem + '.stl')
f.write_bytes(b'Left palm lift test; original orientation; component crop'.ljust(80, b'\0') + struct.pack('<I', len(a)) + a.tobytes())
report = {
    'source_sha256': meta['source_sha256'],
    'rear_trimmed': args.trim_rear,
    'wall_slits': slit_records,
    'outer_bottom_chamfer_mm': .5 if args.bottom_chamfer else 0,
    'chamfer_angle_deg': 45 if args.bottom_chamfer else None,
    'chamfer_removed_volume_mm3': chamfer_removed_volume,
    'crop_native_min_mm': low.tolist(), 'crop_native_max_mm': high.tolist(),
    'print_translation_only_mm': list(translation),
    'dimensions_mm': np.ptp(a['v'].reshape(-1, 3), axis=0).tolist(),
    'source_components_retained': len(parts), 'triangles': len(a),
    'float32_component_manifold_checks_pass': True,
    'crop_adds_no_geometry_beyond_current_source': True,
    'slicer_validation': 'pending', 'physical_print': 'pending',
    'stl_sha256': hashlib.sha256(f.read_bytes()).hexdigest(),
}
(out / ('audit-flat-bottom-chamfer-0p5.json' if args.bottom_chamfer else 'audit-flat-bottom-two-slits.json' if args.wall_slits else ('audit-flat-bottom.json' if args.trim_rear else 'audit.json'))).write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
