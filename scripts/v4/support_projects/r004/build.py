"""Current native feature annotations and editable Orca projects, without mesh repair."""
import json,hashlib,zipfile,uuid,xml.etree.ElementTree as E
from pathlib import Path
import numpy as np
import FreeCAD as A,Part
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';P='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';REL='http://schemas.openxmlformats.org/package/2006/relationships'
E.register_namespace('',NS);E.register_namespace('p',P)
BOX=np.array([(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)])
def tag(n):return '{'+NS+'}'+n
def xml(x):return E.tostring(x,encoding='utf-8',xml_declaration=True)
def meta(parent,k,v):E.SubElement(parent,'metadata',{'key':k,'value':str(v)})
def box(low,high):
 x,y,z=low;X,Y,Z=high
 return np.array([[x,y,z],[X,y,z],[X,Y,z],[x,Y,z],[x,y,Z],[X,y,Z],[X,Y,Z],[x,Y,Z]])
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def build(c):
 R,O,p=c['root'],c['out'],c['params'];settings=json.loads((R/p['profile']).read_text());features={};reports={}
 slots=json.loads((R/p['slots_input']).read_text())
 assert sum(len(s) for s in slots.values())==27,'Expected the retained 27 cover locating slots'
 for side,paths in p['cases'].items():
  source=R/paths['brep'];stl=R/paths['stl'];shape=Part.read(str(source));holes=[]
  opened=A.openDocument(str(R/paths['native']));saved=opened.Result.Shape;assert saved.isValid() and saved.isClosed() and len(saved.Solids)==1 and len(saved.Faces)==len(shape.Faces);A.closeDocument(opened.Name)
  for f in shape.Faces:
   surf=f.Surface
   if not isinstance(surf,Part.Cylinder) or surf.Radius>3.1:continue
   u0,u1,v0,v1=f.ParameterRange;pt=f.valueAt((u0+u1)/2,(v0+v1)/2);axis=surf.Axis;center=surf.Center;radial=pt-center-axis*(pt-center).dot(axis)
   if f.normalAt((u0+u1)/2,(v0+v1)/2).dot(radial)>0:continue
   t=[(v.Point-center).dot(axis) for v in f.Vertexes]
   holes.append(dict(center=list(center),axis=list(axis),radius=surf.Radius,tmin=min(t),tmax=max(t)))
  features[side]=dict(holes=holes,slots=slots[side],native_brep=paths['brep'],native_sha256=sha(source))
  raw=np.frombuffer(stl.read_bytes(),dtype=np.dtype([('normal','<f4',3),('v','<f4',(3,3)),('attr','<u2')]),offset=84)
  native,ix=np.unique(raw['v'].reshape(-1,3),axis=0,return_inverse=True);ts=ix.reshape(-1,3);tri=native[ts].astype(float);mid=tri.mean(axis=1);normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-30)
  shift=np.r_[-(native[:,:2].min(axis=0)+native[:,:2].max(axis=0))/2,-native[:,2].min()];vs=native+shift
  assert np.all(vs[:,:2].min(axis=0)+150>0) and np.all(vs[:,:2].max(axis=0)+150<300)
  groups={};volumes=[];regions=[];blocked=np.zeros(len(ts),bool);enforced=np.zeros(len(ts),bool)
  for h in holes:
   axis=np.array(h['axis']);axis=axis if next(v for v in axis if abs(v)>1e-7)>0 else -axis;c0=np.array(h['center']);base=c0-axis*np.dot(c0,axis);groups.setdefault(tuple(np.round(np.r_[axis,base],4)),[]).append(h)
  mount_bases=paths['mount_bases'];mount_axis=np.array(p['mount_axis'])
  for hs in groups.values():
   h=hs[0];c0=np.array(h['center']);axis=np.array(h['axis']);is_mount=abs(abs(c0[0])-31.5)<.01 and abs(axis[2])>.9
   if is_mount:continue
   points=np.array([np.array(g['center'])+np.array(g['axis'])*t for g in hs for t in [g['tmin'],g['tmax']]])
   radius=max(g['radius'] for g in hs);margin=(radius+1.2)*np.sqrt(np.maximum(0,1-axis*axis))+2*abs(axis);low=points.min(axis=0)-margin;high=points.max(axis=0)+margin;low[2]=-3;high[2]=65
   volumes.append((box(low,high),'Screw bore exclusion '+str(len(volumes)+1)))
   mask=np.zeros(len(ts),bool)
   for g in hs:
    c0=np.array(g['center']);axis=np.array(g['axis']);delta=mid-c0;t=delta@axis;rad=np.linalg.norm(delta-t[:,None]*axis,axis=1);mask|=(t>=g['tmin']-.15)&(t<=g['tmax']+.15)&(abs(rad-g['radius'])<.2)
   blocked|=mask;regions.append(dict(kind='bore',bounds=[low.tolist(),high.tolist()],facets=int(mask.sum())))
  for slot in slots[side]:
   pts=np.array(slot['corners']);low=pts.min(axis=0)-[.2,.2,0];high=pts.max(axis=0)+[.2,.2,0];low[2]=-3;high[2]=65;volumes.append((box(low,high),'Cover locator exclusion '+slot['name']));mask=np.all(mid>=pts.min(axis=0)-.25,axis=1)&np.all(mid<=pts.max(axis=0)+.25,axis=1);blocked|=mask;regions.append(dict(kind='cover_locator_slot',name=slot['name'],bounds=[low.tolist(),high.tolist()],facets=int(mask.sum())))
  protected=np.zeros(len(ts),bool)
  for base in mount_bases:
   delta=mid-np.array(base);t=delta@mount_axis;rad=np.linalg.norm(delta-t[:,None]*mount_axis,axis=1);protected|=(rad<12)&(t>-1)&(t<6.6)
   enforced|=(rad<12)&(t>-.2)&(t<6.4)&(normals[:,2]<-.5)
   for corners,label in volumes:
    low,high=corners.min(axis=0),corners.max(axis=0);center=np.array(base)+mount_axis*3.15
    # Conservative mount/rib envelope must be wholly outside every blocker column.
    assert np.any(center[:2]+10<low[:2]) or np.any(center[:2]-10>high[:2]),('blocker approaches mount',side,label)
  blocked&=~(protected|enforced);assert not np.any(blocked&protected)
  model=E.Element(tag('model'),{'unit':'millimeter'});res=E.SubElement(model,tag('resources'));main=E.Element(tag('model'),{'unit':'millimeter','requiredextensions':'p'});E.SubElement(main,tag('metadata'),{'name':'Application'}).text='OrcaSlicer-2.5.0';E.SubElement(main,tag('metadata'),{'name':'BambuStudio:3mfVersion'}).text='1';mres=E.SubElement(main,tag('resources'));obj=E.SubElement(mres,tag('object'),{'id':'1000','type':'model','{'+P+'}UUID':str(uuid.uuid4())});components=E.SubElement(obj,tag('components'));config=E.Element('config');co=E.SubElement(config,'object',{'id':'1000'});meta(co,'name','Case'+side+' V4 peaked dovetail');meta(co,'extruder','1');model_path='3D/Objects/Case'+side+'.model'
  def add(oid,vertices,triangles,label,subtype,paint=False):
   ob=E.SubElement(res,tag('object'),{'id':str(oid),'type':'model'});mesh=E.SubElement(ob,tag('mesh'));verts=E.SubElement(mesh,tag('vertices'));tris=E.SubElement(mesh,tag('triangles'))
   for v in vertices:E.SubElement(verts,tag('vertex'),dict(zip(['x','y','z'],[format(float(x),'.10g') for x in v])))
   for i,t in enumerate(triangles):
    attrs=dict(zip(['v1','v2','v3'],map(str,t)))
    if paint and (blocked[i] or enforced[i]):attrs['paint_supports']='4' if enforced[i] else '8'
    E.SubElement(tris,tag('triangle'),attrs)
   E.SubElement(components,tag('component'),{'{'+P+'}path':'/'+model_path,'objectid':str(oid),'{'+P+'}UUID':str(uuid.uuid4()),'transform':'1 0 0 0 1 0 0 0 1 0 0 0'});part=E.SubElement(co,'part',{'id':str(oid),'subtype':subtype});meta(part,'name',label);meta(part,'matrix','1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1')
   if subtype=='normal_part':meta(part,'source_file',stl.name)
  add(1,vs,ts,stl.name,'normal_part',True)
  for i,(corners,label) in enumerate(volumes,100):add(i,corners+shift,BOX,label,'support_blocker')
  b=E.SubElement(main,tag('build'),{'{'+P+'}UUID':str(uuid.uuid4())});E.SubElement(b,tag('item'),{'objectid':'1000','transform':'1 0 0 0 1 0 0 0 1 150 150 0','printable':'1'});plate=E.SubElement(config,'plate');meta(plate,'plater_id','1');meta(plate,'plater_name','Case'+side+' V4');meta(plate,'locked','false');mi=E.SubElement(plate,'model_instance');meta(mi,'object_id','1000');meta(mi,'instance_id','0');meta(mi,'identify_id','1')
  rel=E.Element('Relationships',{'xmlns':REL});E.SubElement(rel,'Relationship',{'Target':'/3D/3dmodel.model','Id':'rel-1','Type':'http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'});mrel=E.Element('Relationships',{'xmlns':REL});E.SubElement(mrel,'Relationship',{'Target':'/'+model_path,'Id':'rel-1','Type':'http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'});types=E.Element('Types',{'xmlns':'http://schemas.openxmlformats.org/package/2006/content-types'})
  for ext,ctype in [('rels','application/vnd.openxmlformats-package.relationships+xml'),('model','application/vnd.ms-package.3dmanufacturing-3dmodel+xml')]:E.SubElement(types,'Default',{'Extension':ext,'ContentType':ctype})
  path=O/('Case'+side+'-Supports.3mf');blobs={'[Content_Types].xml':xml(types),'_rels/.rels':xml(rel),'3D/3dmodel.model':xml(main),'3D/_rels/3dmodel.model.rels':xml(mrel),model_path:xml(model),'Metadata/model_settings.config':xml(config),'Metadata/project_settings.config':json.dumps(settings,indent=2).encode()}
  with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
   for n,data in blobs.items():z.writestr(n,data)
  with zipfile.ZipFile(path) as z:
   assert z.testzip() is None;back=E.fromstring(z.read(model_path));normal=back.find(tag('resources')).find(tag('object')).find(tag('mesh'));readvs=np.array([[float(v.get(k)) for k in ['x','y','z']] for v in normal.find(tag('vertices'))]);readts=np.array([[int(t.get(k)) for k in ['v1','v2','v3']] for t in normal.find(tag('triangles'))]);assert np.max(abs(readvs-vs))<1e-6 and np.array_equal(readts,ts)
  reports[side]=dict(file=path.name,sha256=sha(path),stl=paths['stl'],stl_sha256=sha(stl),native_brep=paths['brep'],native_sha256=sha(source),triangles=len(ts),support_blockers=len(volumes),blocked_facets=int(blocked.sum()),support_enforced_facets=int(enforced.sum()),panel_mount_blockers=0,panel_mount_blocked_facets=0,native_to_project_translation_mm=(shift+[150,150,0]).tolist(),regions=regions,slicing_verified=False)
  print('SUPPORT PROJECT',side,len(ts),len(volumes),flush=True)
 (O/'native-support-features.json').write_text(json.dumps(features,indent=2));(O/'support-project-audit.json').write_text(json.dumps(reports,indent=2))
 return dict(native_reopened_checks_passed=True,projects=reports,scope='Saved 3MF XML and triangle/coordinate roundtrip verified; slicer open and toolpaths checked separately. No production promotion or physical-fit claim.')

