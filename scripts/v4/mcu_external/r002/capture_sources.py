"""Retain current native accessory inputs for the reversed mounting prototype."""
from pathlib import Path
import hashlib,json
import FreeCAD as A
R=Path(__file__).resolve().parents[4];O=R/'cad/v4/inputs/mcu-external-r001';O.mkdir(exist_ok=False)
catalog=json.loads((R/'cad/v4/inputs/current-case-source-r001/catalog.json').read_text());row=next(x for x in catalog['sources'] if x['path']=='cad/v4/build/internal-mcu-r001-cold-01/mcu-tools/InternalMCUTools.FCStd');source=R/row['source'];assert hashlib.sha256(source.read_bytes()).hexdigest()==row['sha256']
printed=next(x for x in catalog['print_files'] if x['path']=='print/parts/InternalMCUHolder.stl') if 'print_files' in catalog else None
# The retained source catalog also records the unchanged released holder mesh.
assert hashlib.sha256((R/'print/parts/InternalMCUHolder.stl').read_bytes()).hexdigest()=='9c5041993a9fec03bfc026e982e47cf7d049d4b0d83477dbafae058b9dd5b80e'
d=A.openDocument(str(source));names=['LoweredBaseReference','InternalHolder','PullingVCap','MCUBoardEnvelopeReference','SuperMiniUSBMeasuredFlushReference','SuperMiniEndComponentReference','USBCableOvermoldAllowanceReference','SuperMiniBatteryWireLeftReference','SuperMiniBatteryWireRightReference','SuperMiniRowWiresLeftReference','SuperMiniRowWiresRightReference','SuperMiniTopRowWiresLeftReference','SuperMiniTopRowWiresRightReference']
for name in names:
 obj=d.getObject(name);assert obj is not None;obj.Shape.exportBrep(str(O/(name+'.brep')))
A.closeDocument(d.Name)
(O/'provenance.json').write_text(json.dumps(dict(source=row,original_graph_role='Current retained native MCU holder and unchanged electronics references. Exported as independent native construction inputs; no old file edited.',current_print_holder_sha256=hashlib.sha256((R/'print/parts/InternalMCUHolder.stl').read_bytes()).hexdigest(),files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in O.glob('*.brep')}),indent=2));print('RETAINED CURRENT MCU ACCESSORY SOURCES')
