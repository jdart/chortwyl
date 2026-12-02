"""Join the center outline's short native curves for a continuous bevel envelope."""
import FreeCAD as A,Part

def envelope(source,bottom,size,inset,out,chamfer):
    def joined(edges):
        curves=[]
        for edge in sorted(edges,key=lambda e:e.CenterOfMass.x):
            if isinstance(edge.Curve,Part.Line):
                points=sorted([v.Point for v in edge.Vertexes],key=lambda p:p.x);curve=Part.BSplineCurve();curve.buildFromPolesMultsKnots(points,[2,2],[0.,1.],False,1)
            else:
                curve=edge.Curve.copy();curve.segment(edge.FirstParameter,edge.LastParameter)
                if curve.value(curve.FirstParameter).x>curve.value(curve.LastParameter).x:curve.reverse()
            curves.append(curve)
        curve=curves[0]
        for other in curves[1:]:assert curve.join(other)
        return curve.toShape()
    front_edges=[e for e in bottom.OuterWire.Edges if e.BoundBox.YMax< -70];rear_edges=[e for e in bottom.OuterWire.Edges if e.BoundBox.YMin>85]
    assert len(front_edges)==5 and len(rear_edges)==7
    front=joined(front_edges);rear=joined(rear_edges)
    def start(e):return e.valueAt(e.FirstParameter)
    def end(e):return e.valueAt(e.LastParameter)
    wire=Part.Wire([front,Part.makeLine(end(front),end(rear)),rear.reversed(),Part.makeLine(start(rear),start(front))]);face=Part.Face(wire);face.exportBrep(str(out/'CenterEnvelopeProfile.brep'))
    # Joining native curve pieces may move their tiny joins within the declared
    # construction budget. The source seating/upper rim is never replaced.
    gap=0.
    for a,b in [(bottom.OuterWire,wire),(wire,bottom.OuterWire)]:
        for edge in a.Edges:
            for i in range(101):
                point=edge.valueAt(edge.FirstParameter+(edge.LastParameter-edge.FirstParameter)*i/100);gap=max(gap,Part.Vertex(point).distToShape(b)[0])
    assert gap<.005,gap
    plate=face.extrude(A.Vector(0,0,2.5));lower=max([f for f in plate.Faces if isinstance(f.Surface,Part.Plane) and abs(f.CenterOfMass.z+4.5)<1e-7],key=lambda f:f.Area)
    bevel=chamfer(plate,size,inset,out,"CenterAuxChamfer");assert bevel.isValid() and len(bevel.Solids)==1
    bevel.exportBrep(str(out/'CenterBeveledEnvelope.brep'));bounds=source.BoundBox
    upper=Part.makeBox(bounds.XLength+2,bounds.YLength+2,5,A.Vector(bounds.XMin-1,bounds.YMin-1,-4.5+size))
    result=source.common(bevel.fuse(upper))
    return result,dict(method='Native joined-curve auxiliary bevel envelope, intersected with original cover; all source material above the bevel retained',sampled_bidirectional_outline_gap_mm=gap,construction_budget_mm=.005)
