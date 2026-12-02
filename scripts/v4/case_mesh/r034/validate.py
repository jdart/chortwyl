"""Independent saved-STL topology, intersection and planar-section preflight."""
import collections,struct,json,math
import numpy as np
from shapely.geometry import Polygon
import FreeCAD as A,Mesh

def read(path):
 b=path.read_bytes();n=struct.unpack_from('<I',b,80)[0];assert len(b)==84+50*n
 dtype=np.dtype([('normal','<f4',3),('vertices','<f4',(3,3)),('attribute','<u2')]);return np.ndarray((n,),dtype=dtype,buffer=b,offset=84)['vertices'].astype(np.float64)

def audit_intersections(tri,mesh,exact_classifier=None):
 candidates=sorted(set(tuple(sorted([int(row[0]),int(row[1])])) for row in mesh.getSelfIntersections()));records=[]
 for a,b in candidates:
  kind=exact_classifier(tri[a],tri[b]) if exact_classifier is not None else 'unclassified_candidate'
  records.append(dict(facets=[a,b],classification=kind))
 actual=[r for r in records if r['classification'] not in ['disjoint','allowed_contact']]
 return dict(candidate_pairs=len(candidates),actual_intersections=actual,classifications=dict(collections.Counter(r['classification'] for r in records)),pairs=records,predicate='Exact rational arithmetic on saved binary coordinates' if exact_classifier is not None else 'FreeCAD candidate detector')

def vertex_fan_count(tri):
 points,indices=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True);links=collections.defaultdict(list)
 for a,b,c in indices.reshape(-1,3):
  links[int(a)].append((int(b),int(c)));links[int(b)].append((int(c),int(a)));links[int(c)].append((int(a),int(b)))
 bad=0
 for edges in links.values():
  graph=collections.defaultdict(list)
  for a,b in edges:graph[a].append(b);graph[b].append(a)
  if any(len(v)!=2 for v in graph.values()):bad+=1;continue
  visited=set();stack=[next(iter(graph))]
  while stack:
   node=stack.pop()
   if node in visited:continue
   visited.add(node);stack.extend(graph[node])
  if len(visited)!=len(graph):bad+=1
 return bad

def validate(path,out,sections=True,exact_classifier=None):
 tri=read(path);edges=collections.Counter();directions=collections.Counter();facets=collections.Counter()
 for t in tri:
  p=[tuple(v) for v in t];facets[tuple(sorted(p))]+=1
  for a,b in zip(p,p[1:]+p[:1]):edges[tuple(sorted([a,b]))]+=1;directions[(a,b)]+=1
 counts={'boundary_edges':sum(v==1 for v in edges.values()),'nonmanifold_edges':sum(v>2 for v in edges.values()),'duplicate_facets':sum(v-1 for v in facets.values() if v>1),'winding_conflicts':sum(n==2 and (directions[e]==2 or directions[(e[1],e[0])]==2) for e,n in edges.items()),'degenerate_facets':int(np.sum(np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)<1e-14))}
 counts['nonmanifold_vertices']=vertex_fan_count(tri);m=Mesh.Mesh(str(path));intersection_audit=audit_intersections(tri,m,exact_classifier);intersections=intersection_audit['actual_intersections'];report={'facets':len(tri),'topology':counts,'mesh_closed':m.isSolid(),'mesh_components':m.countComponents(),'self_intersection_pairs':len(intersections),'intersection_audit':intersection_audit,'signed_volume_mm3':float(np.sum(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])))/6),'bounds_mm':[np.min(tri,axis=(0,1)).tolist(),np.max(tri,axis=(0,1)).tolist()]}
 (out/(path.stem+'-mesh-check.json')).write_text(json.dumps(report,indent=2));print(path.name,'MESH CHECK',report,flush=True)
 assert all(v==0 for v in counts.values()) and report['mesh_closed'] and report['mesh_components']==1 and not intersections and report['signed_volume_mm3']>0,report
 if sections:
  zs=tri[:,:,2];low=zs.min(axis=1);high=zs.max(axis=1);events=np.unique(zs);layers=[]
  for nominal in np.arange(float(zs.min())+.173,float(zs.max()),.2):
   z=float(nominal)
   for j in range(20):
    idx=int(np.searchsorted(events,z));distance=min(abs(z-events[k]) for k in [max(0,idx-1),min(len(events)-1,idx)])
    if distance>1e-6:break
    z+=.0000137
   selected=tri[(low<z)&(high>z)];points=[]
   for t in selected:
    hits=[]
    for a,b in zip(t,np.roll(t,-1,axis=0)):
     if (a[2]<z<b[2]) or (b[2]<z<a[2]):hits.append(a[:2]+(b[:2]-a[:2])*((z-a[2])/(b[2]-a[2])))
    assert len(hits)==2,(z,t,hits);points.append(hits)
   graph=collections.defaultdict(list);collapsed=0
   for a,b in points:
    ka=tuple(np.round(a,7));kb=tuple(np.round(b,7))
    if ka==kb:collapsed+=1;continue
    graph[ka].append(kb);graph[kb].append(ka)
   bad=[(p,len(v)) for p,v in graph.items() if len(v)!=2];assert not bad,('Open or branching section contour',z,bad[:8])
   unseen=set(graph);areas=[]
   while unseen:
    start=next(iter(unseen));prev=None;current=start;loop=[]
    while True:
     loop.append(current);unseen.discard(current);nxt=next(n for n in graph[current] if n!=prev);prev,current=current,nxt
     if current==start:break
     assert len(loop)<=len(graph)
    poly=Polygon(loop);assert poly.is_valid and poly.area>0,('Invalid section polygon',z);areas.append(poly.area)
   layers.append({'z_mm':z,'contours':len(areas),'closed_and_valid':True,'collapsed_numeric_segments':collapsed})
  report['section_preflight']={'nominal_layer_step_mm':.2,'layers_checked':len(layers),'all_contours_closed_and_valid':True,'layers':layers,'scope':'Geometric horizontal sections of the exact STL; not printer-specific G-code or physical print validation.'}
  (out/(path.stem+'-mesh-check.json')).write_text(json.dumps(report,indent=2));print(path.name,'CLOSED SECTION LAYERS',len(layers),flush=True)
 return report
