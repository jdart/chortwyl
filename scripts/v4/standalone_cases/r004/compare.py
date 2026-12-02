"""Native surface/trim comparison; exact signatures first, face operations second."""
from pathlib import Path
import argparse,collections,hashlib,importlib.util,json
import FreeCAD as A,Part
from scipy.spatial import cKDTree
R=Path(__file__).resolve().parents[4]
sp=importlib.util.spec_from_file_location('native_signature',Path(__file__).with_name('signature.py'));sig=importlib.util.module_from_spec(sp);sp.loader.exec_module(sig)
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def compare(actual,reference):
 a=Part.read(str(actual));b=Part.read(str(reference))
 for s in [a,b]:assert s.isValid() and s.isClosed() and len(s.Solids)==len(s.Shells)==1
 assert (len(a.Faces),len(a.Edges),len(a.Vertexes))==(len(b.Faces),len(b.Edges),len(b.Vertexes)),('topology counts',len(a.Faces),len(b.Faces))
 assert a.getTolerance(1)<=b.getTolerance(1)+1e-9
 gap=max(float(max(cKDTree([list(v.Point) for v in y.Vertexes]).query([list(v.Point) for v in x.Vertexes])[0])) for x,y in [(a,b),(b,a)]);assert gap<1e-7
 remaining=collections.defaultdict(list)
 for i,f in enumerate(b.Faces):remaining[sig.face_signature(f)].append(i)
 used=set();pending=[];exact=0
 for index,f in enumerate(a.Faces):
  key=sig.face_signature(f)
  if remaining[key]:used.add(remaining[key].pop());exact+=1
  else:pending.append((index,f))
 print('EXACT NATIVE SURFACE/TRIM MATCHES',exact,'FALLBACK',len(pending),flush=True)
 tree=cKDTree([list(f.CenterOfMass) for f in b.Faces]);maxarea=0.;maxedge=0.
 for index,f in pending:
  matches=[i for i in tree.query_ball_point(list(f.CenterOfMass),1e-5) if i not in used and abs(f.Area-b.Faces[i].Area)<1e-5 and type(f.Surface)==type(b.Faces[i].Surface)];assert len(matches)==1,(index,len(matches),f.Area,list(f.CenterOfMass))
  i=matches[0];g=b.Faces[i];used.add(i);assert f.Orientation==g.Orientation
  difference=max(abs(f.cut(g).Area),abs(g.cut(f).Area));maxarea=max(maxarea,difference);assert difference<1e-6,(index,difference)
  for x,y in [(f,g),(g,f)]:
   for e in x.Edges:
    q=e.valueAt((e.FirstParameter+e.LastParameter)/2);d=Part.Vertex(q).distToShape(y)[0];maxedge=max(maxedge,d);assert d<1e-7,(index,d)
 assert len(used)==len(b.Faces)
 return dict(valid_closed_single_solid=True,matched_native_faces=len(a.Faces),native_surface_trim_signatures_at_1e_minus_8_mm=exact,facewise_native_operation_matches=len(pending),matched_edges=len(a.Edges),matched_vertices=len(a.Vertexes),maximum_bidirectional_vertex_gap_mm=gap,maximum_fallback_mutual_face_difference_mm2=maxarea,maximum_fallback_bidirectional_edge_midpoint_gap_mm=maxedge,maximum_tolerance_mm=a.getTolerance(1),whole_case_boolean_subtraction_used=False)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--actual',required=True);ap.add_argument('--reference',required=True);ap.add_argument('--out',required=True);p=ap.parse_args();result=compare(R/p.actual,R/p.reference);result.update(actual=dict(path=p.actual,sha256=sha(R/p.actual)),reference=dict(path=p.reference,sha256=sha(R/p.reference)),comparison_code=dict(path=Path(__file__).relative_to(R).as_posix(),sha256=sha(Path(__file__))));(R/p.out).write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result),flush=True)

