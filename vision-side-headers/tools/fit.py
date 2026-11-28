"""Check both PETG assemblies against the reopened STEP solids and native access envelopes."""
import json, math, sys
from pathlib import Path
import cadquery as cq
from frame import S,R,MOUNTS,SUPPORTS,COMPACT_POSTS
sys.path.insert(0,str(R/'tools'))
from check_stack import part,conflicts
from read_step_components import components
import enclosure as e
from enclosure import box,cylinder
def read(p):
    return cq.importers.importStep(str(p)).val()
def solid(board,dz):
    return {('laminate' if 'PCB' in ref else name):shape.translate((0,0,dz)) for name,ref,shape in components(board)}
def as_parts(items):
    return [part(name,s) for name,s in items.items()]
m=S/'mechanical'
host=solid(m/'Vision-Side-Headers.step',9)
assert set('MOD1 W1 W2 MH8 MH9 H1 H2 TB1 TB2 J1 J2 laminate'.split())==set(host)
pads=json.loads((S/'verification/Vision-Side-Headers-geometry.json').read_text())['pads']
env=json.loads((R/'reference/arduino-step-envelopes-mm.json').read_text())['vision']
ox,oy,oz=6.11,-66,10.595+13.37-env['Board'][2]
def world(ref):
    q=env[ref];return [v+(ox,oy,oz)[i%3] for i,v in enumerate(q)]
def centre(ref):
    a=world(ref);return (a[0]+a[3])/2,(a[1]+a[4])/2,a[5]
ng={}
for ref,w,h,l in [('J7',10,6.8,27),('J5',7.8,4.1,26),('J4',5,3,5.5)]:
    a=world(ref);x=(a[0]+a[3])/2;z=(a[2]+a[5])/2
    ng[ref+' cable']=box(x-w/2,a[1]-l,z-h/2,w,l,h) if ref!='J4' else box(x-w/2,a[1],a[2]-h,w,l,h)
for nm,ref in [('camera','M1'),('ToF','U4')]:
    x,y,z=centre(ref);h=max(1,32-z)
    if ref=='M1':y=centre('U4')[1]+4.8
    ng[nm]=cq.Solid.makeCone(2,2+math.tan(math.radians(60))*h,h,cq.Vector(x,y,z))
for nm,ref,r,h in [('reset','PB1',1.1,25),('U.FL','J6',3,20)]:
    ng[nm]=cylinder(*centre(ref),r,h)
ng['microphone']=cylinder(10.05,-50.3,oz+1.3,1.6,20)
tg={};jg={}
for n,count in [(1,8),(2,9)]:
    cy=-80 if n==1 else -30
    for i in range(1,count+1):
        pin=f'{n}.{i}';x,y=pads['J'+pin]['xy']
        tg['driver '+pin]=cylinder(x,cy,19.1,1.8,25)
        tg['wire '+pin]=box(x-.85,cy-35.1 if n==1 else cy+3.1,11.3,1.7,32,3)
        jg['jumper '+pin]=cylinder(x,-y,host['J'+str(n)].BoundingBox().zmax+.01,1.80,32)
report=[]
for mode in ('compact','Blank','Prototype'):
    compact=mode=='compact'
    base=read(m/('Base-compact.step' if compact else 'Base-shields.step'))
    bezel=read(m/'Bezel-compact.step' if compact else R/'mechanical/Open-Bezel.step').translate((0,0,18.4))
    enclosure={'base':base,'bezel':bezel}
    screws={}
    for group,positions,z,length in [('pcb',MOUNTS,10.6,10),('rim',COMPACT_POSTS if compact else e.RIM_FIXINGS,21.2,8)]:
        for i,(x,y) in enumerate(positions,1):
            screws[group+str(i)]=cylinder(x,y,z-length,1.5,length).fuse(cylinder(x,y,z,2.75,3))
    shield={} if compact else solid(R/'mechanical/boards'/('Shield-'+mode+'.step'),21.74)
    obstacles=as_parts(enclosure)+as_parts(shield)+as_parts(screws)
    collision=conflicts(as_parts(host),as_parts(enclosure)+as_parts(screws)+as_parts(shield))+conflicts(as_parts(shield),as_parts(enclosure)+as_parts(screws))
    hands=conflicts(as_parts(tg),obstacles)+conflicts(as_parts(jg),obstacles+as_parts(host))
    hardware={n:v for n,v in host.items() if n!='MOD1'}
    native=conflicts(as_parts(ng),obstacles+as_parts(hardware))
    rests=[]
    if shield:
        for (x,y),ref in zip(SUPPORTS,['X4','X5']):
            # Test a broad patch on the actual plastic underside at the top of each rest.
            contact=shield[ref].intersect(cylinder(x,y,13,2.7,1))
            assert contact.Volume()>5
            gap=round(contact.BoundingBox().zmin-13,3);assert 0<=gap<.3;rests.append(gap)
        sp=json.loads((R/'vision-rev-d/verification'/('Shield-'+mode+'-geometry.json')).read_text())['pads']
        sg={}
        for key,p in sp.items():
            if key.startswith(('P1.','P2.')):
                x,y=p['xy'];sg[key]=cylinder(x,-y,shield['laminate'].BoundingBox().zmax+.01,.85,30)
        assert len(sg)==17
        hands+=conflicts(as_parts(sg),obstacles+as_parts(host))
    # The full upper envelope of the removable module sweeps vertically with no side movement.
    # Test against new frame, fasteners and optional shield. Original W1/W2 are intended mates.
    a=host['MOD1'].BoundingBox()
    sweep=box(a.xmin,a.ymin,a.zmin,a.xlen,a.ylen,a.zlen+20)
    lift=conflicts([part('Vision sweep',sweep)],obstacles)
    row=dict(assembly=mode,rigid_intersections=collision,native_access_conflicts=native,
             driver_wire_jumper_and_shield_pad_conflicts=hands,module_lift_20mm=lift,
             support_clearance_mm=rests,terminal_driver_count=17,wire_entries=17,jumper_count=17,shield_pads=0 if compact else 17,
             native_gauges=list(ng))
    print(row,flush=True);report.append(row)
    if compact:
        asm=cq.Assembly(name='Vision-Side-Headers-compact')
        for n,s in (host|enclosure|screws).items():asm.add(s,name=n)
        asm.save(str(m/'Compact-stack.step'))
(S/'verification/Stack-fit.json').write_text(json.dumps(report,indent=2)+'\n')
assert all(not any(r[k] for k in ['rigid_intersections','native_access_conflicts','driver_wire_jumper_and_shield_pad_conflicts','module_lift_20mm']) for r in report)
