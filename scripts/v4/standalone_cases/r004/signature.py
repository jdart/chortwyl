"""Local subset proof plus native outside-face surface/trim equality."""
import json,hashlib,collections
import FreeCAD as A,Part

def rounded(x):
 if isinstance(x,(list,tuple)):return [rounded(v) for v in x]
 return round(float(x),8)

def curve_signature(edge):
 if edge.Degenerated:return ['degenerate',sorted([rounded(list(v.Point)) for v in edge.Vertexes])]
 en=edge.toNurbs().Edges[0];curve=en.Curve.copy()
 if isinstance(curve,Part.BezierCurve):curve=curve.toBSpline()
 curve.segment(en.FirstParameter,en.LastParameter)
 if tuple(curve.value(curve.LastParameter))<tuple(curve.value(curve.FirstParameter)):curve.reverse()
 curve.scaleKnotsToBounds(0.,1.)
 return [curve.Degree,rounded([list(q) for q in curve.getPoles()]),rounded(curve.getWeights()),rounded(curve.getKnots()),curve.getMultiplicities()]

def face_signature(face):
 surf=face.toNurbs().Faces[0].Surface
 if not hasattr(surf,'getUKnots'):surf=surf.toBSpline()
 surface=[type(face.Surface).__name__,surf.UDegree,surf.VDegree,rounded([[list(q) for q in row] for row in surf.getPoles()]),rounded(surf.getWeights()),rounded(surf.getUKnots()),rounded(surf.getVKnots()),surf.getUMultiplicities(),surf.getVMultiplicities()]
 wires=[]
 for wire in face.Wires:
  edges=sorted(json.dumps(curve_signature(e),sort_keys=True) for e in wire.Edges);wires.append(edges)
 data=[face.Orientation,surface,sorted(wires)]
 return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()


