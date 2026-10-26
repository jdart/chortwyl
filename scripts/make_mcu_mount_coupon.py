"""Crop the current right case for the newer 10 mm-offset MCU fixture.

Requires numpy/manifold3d. Related holders are copied unchanged from production.
"""
from pathlib import Path
import hashlib
import json
import shutil
import struct
import numpy as np
import manifold3d as M
root = Path(__file__).resolve().parents[1]
out = root / 'print/tests/mcu-mount'
meta = json.loads((out / 'coupon-definition.json').read_text())
b = (root / meta['case_source']).read_bytes()
assert hashlib.sha256(b).hexdigest() == meta['case_sha256']
dtype = np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])
low = np.array(meta['native_crop_min_mm']);high = np.array(meta['native_crop_max_mm']);shift = np.array(meta['case_print_shift_mm'])
tool = M.Manifold.cube(tuple(high-low)).translate(tuple(low+shift))
offset=84;parts=[]
for count in meta['component_triangle_counts']:
    data=b[offset:offset+count*50];offset+=count*50
    a=np.frombuffer(data,dtype=dtype)
    v,t=np.unique(a['v'].reshape(-1,3),axis=0,return_inverse=True)
    s=M.Manifold(M.Mesh64(v.astype(float),t.reshape(-1,3).astype(np.uint64)))
    assert s.status()==M.Error.NoError
    q=s^tool
    assert q.status()==M.Error.NoError
    if q.volume()>1e-7:parts.append(q)
assert offset==len(b) and parts
minimum=np.min(np.array([p.bounding_box()[:3] for p in parts]),axis=0)
# Preserve upright orientation; only translate the cropped fixture onto the bed.
translation=-minimum
chunks=[]
for s in parts:
    mesh=s.translate(tuple(translation)).to_mesh64()
    tri=mesh.vert_properties[mesh.tri_verts,:3]
    a=np.zeros(len(tri),dtype=dtype);a['v']=tri
    normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);length=np.linalg.norm(normal,axis=1)
    assert np.all(length>0);a['n']=normal/length[:,None]
    v,t=np.unique(a['v'].reshape(-1,3),axis=0,return_inverse=True)
    q=M.Manifold(M.Mesh64(v.astype(float),t.reshape(-1,3).astype(np.uint64)))
    assert q.status()==M.Error.NoError
    chunks.append(a)
a=np.concatenate(chunks)
f=out/'Right-case-MCU-coupon.stl'
f.write_bytes(b'Current case MCU coupon; exact component crop; upright'.ljust(80,b'\0')+struct.pack('<I',len(a))+a.tobytes())
holders={}
for name in ['SuperMini-Cradle.stl','SuperMini-USBClamp.stl','MCU-EndKeeper.stl']:
    source=root/'print/stl/holders'/name;shutil.copy2(source,out/name)
    assert source.read_bytes()==(out/name).read_bytes()
    holders[name]=hashlib.sha256(source.read_bytes()).hexdigest()
report={'case_source_sha256':meta['case_sha256'],'native_crop_min_mm':low.tolist(),'native_crop_max_mm':high.tolist(),'print_translation_from_full_shell_mm':translation.tolist(),'dimensions_mm':np.ptp(a['v'].reshape(-1,3),axis=0).tolist(),'retained_components':len(parts),'closed_float32_components':True,'holder_copies_byte_identical':holders,'no_added_reinforcement_or_mount_redesign':True,'case_coupon_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'slicer_and_physical_test':'pending'}
(out/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
