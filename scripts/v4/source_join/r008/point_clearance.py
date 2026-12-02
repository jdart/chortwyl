"""Remove stock-only point contacts from an immutable cold foundation input."""
import collections,importlib.util,json,math
import FreeCAD as A,Part

class Key:
 def __init__(self,s):self.s=s
 def __hash__(self):return self.s.hashCode()
 def __eq__(self,o):return isinstance(o,Key) and self.s.isSame(o.s)

def edge_uses(s):return collections.Counter(Key(e) for f in s.Faces for w in f.Wires for e in w.OrderedEdges)

def vertex_contacts(s):
 vf=collections.defaultdict(set);ef=collections.defaultdict(set);ve=collections.defaultdict(set);vertices={Key(v):v for v in s.Vertexes}
 for fi,f in enumerate(s.Faces):
  for v in f.Vertexes:vf[Key(v)].add(fi)
  for e in f.Edges:ef[Key(e)].add(fi)
 for e in s.Edges:
  for v in e.Vertexes:ve[Key(v)].add(Key(e))
 result=[]
 for k,v in vertices.items():
  graph={fi:set() for fi in vf[k]}
  for ek in ve[k]:
   for fi in ef[ek]:graph[fi].update(ef[ek]-{fi})
  unseen=set(graph);components=[]
  while unseen:
   seen=set();stack=[next(iter(unseen))]
   while stack:
    n=stack.pop()
    if n in seen:continue
    seen.add(n);stack.extend(graph[n])
   unseen-=seen;components.append(sorted(seen))
  if len(components)>1:result.append(dict(vertex=v,point=list(v.Point),face_star_components=components))
 return result

def build(c):
 R,O,p=c['root'],c['out'],c['params'];side=p['side'];path=p['boolean_helper'];assert path in c['declared'];sp=importlib.util.spec_from_file_location('point_native',R/path);native=importlib.util.module_from_spec(sp);sp.loader.exec_module(native);stock=Part.read(str(R/p['source_brep']));budget=stock.getTolerance(1);assert stock.isValid() and stock.isClosed() and len(stock.Solids)==1 and all(n==2 for n in edge_uses(stock).values());contacts=vertex_contacts(stock);assert len(contacts)==p['expected_point_contacts'];source=A.openDocument(str(R/p['source_native']));frame=source.OriginalFramework.Shape.copy();thumb=source.OriginalThumbs.Shape.copy();A.closeDocument(source.Name);d=A.newDocument(side+'PointClearedSource');base=d.addObject('Part::Feature','DeclaredColdFoundation');base.Shape=stock;base.Visibility=False;base.addProperty('App::PropertyString','DeclaredInput');base.DeclaredInput=p['source_brep'];guards=[]
 for name,shape in [('OriginalFramework',frame),('OriginalThumbs',thumb)]:o=d.addObject('Part::Feature',name);o.Shape=shape;o.Visibility=False;guards.append(o)
 rows=[];half=p['point_clearance_half_width_mm']
 for i,row in enumerate(contacts):
  point=A.Vector(*row['point']);box=Part.makeBox(2*half,2*half,2*half,point-A.Vector(half,half,half));tool=d.addObject('Part::Feature','PointClearanceBox'+str(i));tool.Shape=box;tool.Visibility=False
  for j,guard in enumerate(guards):
   result=native.operation('cut',tool.Shape,[guard.Shape],O,'ProtectedPointTool'+str(i)+'-'+str(j));obj=d.addObject('Part::Cut','ProtectedPointTool'+str(i)+'-'+str(j));obj.Base=tool;obj.Tool=guard;obj.Refine=False;obj.Shape=result;obj.Visibility=False;tool=obj
  assert tool.Shape.Solids;result=native.operation('cut',stock,[tool.Shape],O,'PointClearedStock'+str(i));assert result.isValid() and result.isClosed() and len(result.Solids)==1 and len(result.Shells)==1 and result.getTolerance(1)<=budget+1e-12 and all(n==2 for n in edge_uses(result).values());obj=d.addObject('Part::Cut','PointClearedStock'+str(i));obj.Base=base;obj.Tool=tool;obj.Refine=False;obj.Shape=result;obj.Visibility=False;base=obj;stock=result;rows.append(dict(point=row['point'],source_face_star_components=row['face_star_components'],clearance_tool_volume_mm3=tool.Shape.Volume,maximum_tolerance_mm=stock.getTolerance(1)));(O/'point-clearance-operations.json').write_text(json.dumps(rows,indent=2))
 remaining=vertex_contacts(stock);assert not remaining;stock.exportBrep(str(O/'Stock.brep'));final=d.addObject('Part::Feature','CavityFormedSourceStock');final.Shape=stock;final.addProperty('App::PropertyLink','Base');final.Base=base;final.addProperty('App::PropertyString','Recipe');final.Recipe=p['recipe'];final.Visibility=True
 for obj in d.Objects:obj.purgeTouched()
 d.saveAs(str(O/'SourceStock.FCStd'));A.closeDocument(d.Name);d=A.openDocument(str(O/'SourceStock.FCStd'));s=d.CavityFormedSourceStock.Shape;assert s.isValid() and s.isClosed() and len(s.Solids)==1 and len(s.Shells)==1 and s.getTolerance(1)<=budget+1e-12 and all(n==2 for n in edge_uses(s).values()) and not vertex_contacts(s);A.closeDocument(d.Name);report=dict(native_reopened_checks_passed=True,side=side,source_brep=p['source_brep'],source_native=p['source_native'],source_role='Immutable successful source-contact-lands-r006 foundation, with complete retained producer/code/parameter/input closure.',source_point_contacts=len(contacts),remaining_point_contacts=0,clearance_half_width_mm=half,maximum_distance_from_source_point_mm=math.sqrt(3)*half,maximum_raw_clearance_volume_mm3=len(contacts)*(2*half)**3,operations=rows,faces=len(stock.Faces),maximum_tolerance_mm=stock.getTolerance(1),scope='Source-stage stock clearances protect the complete original framework and thumb bodies. No mesh is edited and no detached body is discarded. Mandatory case-feature and unchanged r007 chamfer replay follow, with all original top-boundary comparisons. This is an incremental regional native recipe from a declared upstream native stage, not a clean complete upstream keyboard rebuild.');(O/'validation.json').write_text(json.dumps(report,indent=2));return report
