"""Pack separate exact coupon meshes into an editable owner-profile 3MF."""
import json,zipfile,uuid,hashlib,xml.etree.ElementTree as E
import numpy as np
NS='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';PROD='http://schemas.microsoft.com/3dmanufacturing/production/2015/06';REL='http://schemas.openxmlformats.org/package/2006/relationships'
E.register_namespace('',NS);E.register_namespace('p',PROD)
def tag(n):return '{'+NS+'}'+n
def xml(e):return E.tostring(e,encoding='utf-8',xml_declaration=True)
def meta(parent,k,v):E.SubElement(parent,'metadata',{'key':k,'value':str(v)})
def write(c,rows):
 R,O,p=c['root'],c['out'],c['params'];main=E.Element(tag('model'),{'unit':'millimeter','requiredextensions':'p'});E.SubElement(main,tag('metadata'),{'name':'Application'}).text='OrcaSlicer-2.5.0';E.SubElement(main,tag('metadata'),{'name':'BambuStudio:3mfVersion'}).text='1'
 resources=E.SubElement(main,tag('resources'));build=E.SubElement(main,tag('build'));config=E.Element('config');blobs={};records=[];x=118.;y=144.;height=0.
 for i,row in enumerate(rows):
  path=O/(row['name']+'.stl');raw=np.frombuffer(path.read_bytes(),dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),offset=84);vs,ix=np.unique(raw['v'].reshape(-1,3),axis=0,return_inverse=True);triangles=ix.reshape(-1,3);vs=vs.astype(float);low=vs.min(axis=0);size=vs.max(axis=0)-low
  if x+size[0]>290:x=10.;y+=height+10.;height=0.
  shift=np.r_[150.-size[0]/2,150.-size[1]/2,0.]-low;placed=vs+shift;assert placed[:,0].max()<300 and placed[:,1].max()<300 and abs(placed[:,2].min())<1e-8
  x+=size[0]+10.;height=max(height,float(size[1]));oid=1000+i;mp='3D/Objects/'+row['name']+'.model';root=E.Element(tag('model'),{'unit':'millimeter'});res=E.SubElement(root,tag('resources'));ob=E.SubElement(res,tag('object'),{'id':str(i+1),'type':'model'});mesh=E.SubElement(ob,tag('mesh'));vertices=E.SubElement(mesh,tag('vertices'));ts=E.SubElement(mesh,tag('triangles'))
  for v in placed:E.SubElement(vertices,tag('vertex'),dict(zip(['x','y','z'],[format(float(q),'.12g') for q in v])))
  normals=np.cross(placed[triangles[:,1]]-placed[triangles[:,0]],placed[triangles[:,2]]-placed[triangles[:,0]]);normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-30);enforced=0
  for k,t in enumerate(triangles):
   attrs=dict(zip(['v1','v2','v3'],map(str,t)))
   if row['name'] in ['01-Panel-front-case','03-Panel-rear-case'] and normals[k,2]<-.5:attrs['paint_supports']='4';enforced+=1
   E.SubElement(ts,tag('triangle'),attrs)
  top=E.SubElement(resources,tag('object'),{'id':str(oid),'type':'model','{'+PROD+'}UUID':str(uuid.uuid4())});comp=E.SubElement(top,tag('components'));E.SubElement(comp,tag('component'),{'{'+PROD+'}path':'/'+mp,'objectid':str(i+1),'{'+PROD+'}UUID':str(uuid.uuid4()),'transform':'1 0 0 0 1 0 0 0 1 0 0 0'});E.SubElement(build,tag('item'),{'objectid':str(oid),'transform':'1 0 0 0 1 0 0 0 1 0 0 0','printable':'1'})
  co=E.SubElement(config,'object',{'id':str(oid)});meta(co,'name',row['name']);meta(co,'extruder','1');part=E.SubElement(co,'part',{'id':str(i+1),'subtype':'normal_part'});meta(part,'name',row['name']);meta(part,'matrix','1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1');meta(part,'source_file',path.name)
  blobs[mp]=xml(root);records.append(dict(name=row['name'],mesh_id=i+1,root_object_id=oid,model_path=mp,triangles=len(triangles),stl_to_plate_translation_mm=shift.tolist(),support_blockers=0,support_enforced_facets=enforced,stl_sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
  row['plate_translation_mm']=shift.tolist()
 plate=E.SubElement(config,'plate');meta(plate,'plater_id','1');meta(plate,'plater_name','40 degree cover chamfer test');meta(plate,'locked','false')
 for i in range(len(rows)):
  instance=E.SubElement(plate,'model_instance');meta(instance,'object_id',1000+i);meta(instance,'instance_id','0');meta(instance,'identify_id',i+1)
 rel=E.Element('Relationships',{'xmlns':REL});E.SubElement(rel,'Relationship',{'Target':'/3D/3dmodel.model','Id':'rel-1','Type':'http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'})
 mrel=E.Element('Relationships',{'xmlns':REL})
 for i,record in enumerate(records):E.SubElement(mrel,'Relationship',{'Target':'/'+record['model_path'],'Id':'rel-'+str(i+1),'Type':'http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel'})
 types=E.Element('Types',{'xmlns':'http://schemas.openxmlformats.org/package/2006/content-types'})
 for ext,ctype in [('rels','application/vnd.openxmlformats-package.relationships+xml'),('model','application/vnd.ms-package.3dmanufacturing-3dmodel+xml')]:E.SubElement(types,'Default',{'Extension':ext,'ContentType':ctype})
 blobs.update({'[Content_Types].xml':xml(types),'_rels/.rels':xml(rel),'3D/3dmodel.model':xml(main),'3D/_rels/3dmodel.model.rels':xml(mrel),'Metadata/model_settings.config':xml(config),'Metadata/project_settings.config':(R/p['profile']).read_bytes()})
 output=O/'CoverChamferCoupon.3mf'
 with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as z:
  for name,data in blobs.items():z.writestr(name,data)
 with zipfile.ZipFile(output) as z:
  assert z.testzip() is None
  for record in records:
   source=O/(record['name']+'.stl');raw=np.frombuffer(source.read_bytes(),dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),offset=84);root=E.fromstring(z.read(record['model_path']));mesh=root.find(tag('resources')).find(tag('object')).find(tag('mesh'));vs=np.array([[float(v.get(k)) for k in ['x','y','z']] for v in mesh.find(tag('vertices'))]);ts=np.array([[int(t.get(k)) for k in ['v1','v2','v3']] for t in mesh.find(tag('triangles'))]);back=vs[ts]-record['stl_to_plate_translation_mm'];assert back.shape==raw['v'].shape and float(np.max(abs(back-raw['v'])))<1e-6
 (O/'project-audit.json').write_text(json.dumps(dict(parts=records,profile=p['profile'],no_panel_mount_blockers=True,slicing_verified=False,triangle_roundtrip_verified=True),indent=2))
 return records

