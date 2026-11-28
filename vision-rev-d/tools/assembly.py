"""Build and inspect assembled Rev D STEP from the final KiCad solids, units mm."""
from pathlib import Path
import sys,json,math
import cadquery as cq
D=Path(__file__).resolve().parents[1];R=D.parent
sys.path[:0]=[str(R/'tools'),str(R/'mechanical')]
from read_step_components import components
from enclosure import PCB_FIXINGS,RIM_FIXINGS,cylinder,hexagon,RIM_HEIGHT,RIM_THICKNESS,box
def bb(s):
 b=s.BoundingBox();return [round(getattr(b,v),5) for v in ('xmin','ymin','zmin','xmax','ymax','zmax')]
def overlap(a,b):
 va,vb=bb(a),bb(b)
 if any(min(va[i+3],vb[i+3])<=max(va[i],vb[i])+1e-5 for i in range(3)):return 0
 return a.intersect(b).Volume()
def get(path,z):
 out={}
 for name,ref,s in components(path):
    if 'PCB' in ref:name='FR4'
    out[name]=s.translate((0,0,z))
 return out
def toolcut():return box(2.4,-35,17.5,24.8,6.85,5.5)
base=cq.importers.importStep(str(R/'mechanical/Base.step')).val()
oldbez=cq.importers.importStep(str(R/'mechanical/Open-Bezel.step')).val().translate((0,0,18.4))
# Relieve only the inside corner traversed by the removable cartridge and its socket.
bezel=oldbez.cut(toolcut()).clean()
assert len(bezel.Solids())==1 and bezel.isValid()
for ext in ['stl','step']:cq.exporters.export(bezel.translate((0,0,-18.4)),str(D/'mechanical'/('Vision-D-open-bezel.'+ext)),tolerance=.035,angularTolerance=.11)
c=get(D/'mechanical/boards/Vision-Carrier-D.step',9)
a=get(D/'mechanical/boards/Vision-Cartridge-D.step',21.75)
fixed={k:v for k,v in c.items() if k not in ('MH8','MH9','MOD1')}
moving={k:c[k] for k in ('MH8','MH9','MOD1')};moving.update({'Cartridge':a['FR4'],'AUX2':a['AUX2']})
bay={'Base':base,'Bezel':bezel}
for prefix,f,z,length,nz in [('PCB',PCB_FIXINGS,10.6,10,.25),('Rim',RIM_FIXINGS,RIM_HEIGHT+RIM_THICKNESS,8,RIM_HEIGHT-2.65)]:
 for j,(x,y) in enumerate(f):
    bay[prefix+'Screw'+str(j)]=cylinder(x,y,z-length,1.5,length).fuse(cylinder(x,y,z,2.75,3)).cut(hexagon(x,y,z+1.65,2.5,2))
    bay[prefix+'Nut'+str(j)]=hexagon(x,y,nz,5.5,2.4).cut(cylinder(x,y,nz-.1,1.5,2.6))
keys={}
for ref in ['AUX1','AUX2']:
 shape=(fixed|moving)[ref]
 metal=[bb(s) for s in shape.Solids() if bb(s)[3]-bb(s)[0]<.7 and bb(s)[4]-bb(s)[1]<.7]
 assert len(metal)==18,(ref,len(metal))
 keys[ref]={(round((p[0]+p[3])/2,3),round((p[1]+p[4])/2,3)):p for p in metal}
assert set(keys['AUX1'])==set(keys['AUX2'])
depth=round(bb(fixed['AUX1'])[5]-min(v[2] for v in keys['AUX2'].values()),3)
assert abs(depth-4.48)<.011,depth
# The western J2 capture edge is adjacent to parts on the board underside. Test complete exported shapes.
hits={}
for name,shape,other in [('cartridge vs Nicla',a['FR4'],c['MOD1']),('AUX2 vs Nicla',a['AUX2'],c['MOD1']),('cartridge vs MH9',a['FR4'],c['MH9']),('cartridge vs AUX2',a['FR4'],a['AUX2'])]:
 hits[name]=round(overlap(shape,other),5)
for n in ['AUX1','FR4']:
 for label,sh in bay.items():
    # Native mounting items intersect the corresponding designed PCB fastener lands by construction.
    if label.startswith(('PCB','Rim')) and n=='FR4':continue
    vol=overlap(fixed[n],sh)
    if vol>1e-4:hits[n+' vs '+label]=round(vol,5)
results={}
for sn in ['Blank','Prototype']:
 shield=get(R/'mechanical/boards'/('Shield-'+sn+'.step'),21.74)
 static=dict(fixed,**{'encl_'+k:v for k,v in bay.items()},**{'shield_'+k:v for k,v in shield.items()})
 # Full swept solids for cartridge PCB and AUX2. The plug sweeps through its same 18 socket cavities.
 for n in ['Cartridge','AUX2']:
    shape=moving[n]
    if n=='Cartridge':
        scan=cq.Solid.extrudeLinear(max([f for f in shape.Faces() if f.geomType()=='PLANE'],key=lambda f:f.Area()).outerWire(),[],cq.Vector(0,0,21.7))
        # Use exact PCB plus the vertical sweep of its precise 2-D exterior.
        scan=scan.translate((0,0,bb(shape)[2]-bb(scan)[2]))
    else:
        scan=cq.Compound.makeCompound([box(b[0],b[1],b[2],b[3]-b[0],b[4]-b[1],b[5]-b[2]+20) for b in map(bb,shape.Solids())])
    for k,v in static.items():
        vol=overlap(scan,v)
        if vol>.0002:hits[f'{sn} lift {n} vs {k}']=round(vol,5)
 # New socket vs existing removable Nicla parts and either shield.
 for k,v in dict(shield,**{k:c[k] for k in ('MOD1','MH8','MH9')}).items():
    vol=overlap(fixed['AUX1'],v)
    if vol>.0002:hits[sn+' AUX1 vs '+k]=round(vol,5)
 results[sn]='checked'
 if sn=='Prototype':
    asm=cq.Assembly(name='Vision-Rev-D')
    for n,v in (static|moving).items():
        color=(.24,.43,.30) if 'FR4' in n or n=='Cartridge' else ((.71,.61,.42) if 'Screw' in n or 'Nut' in n else (.24,.30,.26))
        asm.add(v,name=n,color=cq.Color(*color))
    asm.save(str(D/'mechanical/Vision-D-assembled.step'))
report={'nominal_AUX_contacts':18,'AUX_registration_mm':0.0,'nominal_AUX_signal_insertion_mm':depth,'cartridge_STEP_Z_from_carrier_PCB_origin_mm':12.75,'shield_variants':results,'additional_lift_mm':20,'bezel_material_removed_mm3':round(oldbez.Volume()-bezel.Volume(),3),'volumetric_intersections_mm3':hits,'flexible_wires_and_solder_fillets':'not modeled; physical fit required'}
(D/'verification/Mechanical.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
assert all(v < .0002 for v in hits.values()),hits
