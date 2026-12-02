"""Build the isolated peaked-roof mating coupon from declared native tools."""
from pathlib import Path
import argparse, hashlib, json
import FreeCAD as A, Part, Mesh, MeshPart

R = Path(__file__).resolve().parents[4]
parser = argparse.ArgumentParser()
parser.add_argument('--out', required=True)
args = parser.parse_args()
O = R / args.out
O.mkdir(parents=True, exist_ok=False)
recipe = json.loads((R/'cad/v4/recipes/pointed-dovetail-coupon-r001/recipe.json').read_text())
for row in recipe['files']:
    assert hashlib.sha256((R/row['path']).read_bytes()).hexdigest() == row['sha256'], row['path']
p = recipe['parameters']
d = A.newDocument('PeakedDovetailCoupon')

def feature(name, shape):
    o = d.addObject('Part::Feature', name)
    o.Shape = shape
    return o

def box(name, x, y, z, dx, dy, dz):
    o = d.addObject('Part::Box', name)
    o.Length, o.Width, o.Height = dx, dy, dz
    o.Placement.Base = A.Vector(x,y,z)
    return o

def boolean(kind, name, base, tool):
    o = d.addObject('Part::'+kind, name)
    o.Base, o.Tool = base, tool
    d.recompute()
    return o

tools = {}
for name in ['Male', 'Socket']:
    s = Part.read(str(R/'cad/v4/inputs/pointed-dovetail-coupon-r001'/f'{name}.brep'))
    s.translate(A.Vector(0,65,p['socket_apex_mm']-27.8))
    tools[name] = feature(name+'SourceTool',s)
clip = box('HeightClip',-10,-10,0,25,20,p['height_mm'])
tip = boolean('Common','MaleTongue', tools['Male'],clip)
body = box('MaleGrip',-7,-7.75,0,7,15.5,p['height_mm'])
male = boolean('Fuse','MaleCoupon',body,tip)
stock = box('SocketStock',0,-7.75,0,8.75,15.5,p['height_mm'])
female = boolean('Cut','SocketCoupon',stock,tools['Socket'])
assert abs(male.Shape.common(female.Shape).Volume)<1e-8
d.recompute()
native = O/'PeakedDovetailCoupon.FCStd'
d.saveAs(str(native))
A.closeDocument(d.Name)
d = A.openDocument(str(native))
report = {'scope':'Isolated joint coupon; production cases unchanged. No slicing or physical fit verification.',
          'assembled_interference_mm3':abs(d.MaleCoupon.Shape.common(d.SocketCoupon.Shape).Volume),
          'parameters':p,'parts':[]}
for name in ['MaleCoupon','SocketCoupon']:
    s = d.getObject(name).Shape
    s.check(True)
    assert s.isValid() and s.isClosed() and len(s.Solids)==1
    bounds = s.optimalBoundingBox(False)
    # Each STL is flat on Z0; preserve Z-up printing of the socket ceiling.
    s = s.copy()
    s.translate(A.Vector(-bounds.XMin,-bounds.YMin,-bounds.ZMin))
    mesh = MeshPart.meshFromShape(Shape=s,LinearDeflection=.025,AngularDeflection=.1,Relative=False)
    file = O/(name+'.stl')
    mesh.write(str(file))
    saved = Mesh.Mesh(str(file))
    checks = dict(closed=saved.isSolid(),components=saved.countComponents(),
                  nonmanifold=saved.hasNonManifolds(),bad_orientation=saved.hasNonUniformOrientedFacets(),
                  self_intersections=saved.hasSelfIntersections())
    assert checks == dict(closed=True,components=1,nonmanifold=False,bad_orientation=False,self_intersections=False),checks
    report['parts'].append(dict(name=name,size_mm=[bounds.XLength,bounds.YLength,bounds.ZLength],
                                facets=saved.CountFacets,checks=checks,sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
A.closeDocument(d.Name)
(O/'validation.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
