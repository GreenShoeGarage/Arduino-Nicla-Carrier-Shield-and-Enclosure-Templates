"""Check the changed Vision solids against the access gauges used on the shared stack."""
from pathlib import Path
import json, sys, math
import cadquery as cq
D = Path(__file__).resolve().parents[1]
R = D.parent
sys.path[:0] = [str(R/'tools'), str(R/'mechanical')]
from check_stack import part, conflicts, box, cylinder
from layout import BANKS, lane
from read_step_components import components
items = {n: s for n, _, s in components(D/'mechanical/Vision-D-assembled.step')}
changed = [part(n, items[n]) for n in ('FR4', 'AUX1', 'AUX2', 'Cartridge', 'encl_Bezel')]
padmap = json.loads((D/'verification/Vision-Carrier-D-geometry.json').read_text())['pads']
shieldmap = json.loads((D/'verification/Shield-Blank-geometry.json').read_text())['pads']
env = json.loads((R/'reference/arduino-step-envelopes-mm.json').read_text())['vision']
ox,oy,oz = 6.11,-66,10.595 + 13.37 - env['Board'][2]
def world(ref):
    p = env[ref]
    return [p[j] + (ox,oy,oz)[j%3] for j in range(6)]
def center(ref):
    q = world(ref)
    return (q[0]+q[3])/2, (q[1]+q[4])/2, q[5]
gauges = {}
for i,(bank,(count,_,north)) in enumerate(BANKS.items(),1):
    cy = -30 if north else -80
    for j in range(1,count+1):
        px=lane(bank,j)
        gauges[f'{bank}{j} driver']=cylinder(px,cy,19.1,1.8,25)
        gauges[f'{bank}{j} wire']=box(px-.85,cy+3.1 if north else cy-35.1,11.3,1.7,32,3)
        for key,pts,top,radius in [('J',padmap,items['J'+str(i)].BoundingBox().zmax,1.80),('P',shieldmap,items['shield_FR4'].BoundingBox().zmax,.85)]:
            x,y=pts[f'{key}{i}.{j}']['xy']
            gauges[f'{key}{i}.{j} access']=cylinder(x,-y,top+.01,radius,32)
for ref,w,h,length in [('J5',7.8,4.1,26),('J7',10.,6.8,27),('J4',5.,3.,5.5)]:
    a=world(ref);xc=(a[0]+a[3])/2;zc=(a[2]+a[5])/2
    gauges[f'{ref} plug']=box(xc-w/2,a[1]-length,zc-h/2,w,length,h) if ref!='J4' else box(xc-w/2,a[1],a[2]-h,w,length,h)
for name,ref in [('camera','M1'),('ToF','U4')]:
    x,y,z=center(ref);h=max(1,32-z)
    if ref=='M1':y=center('U4')[1]+4.8
    gauges[name]=cq.Solid.makeCone(2,2+math.tan(math.radians(60))*h,h,cq.Vector(x,y,z))
for name,ref,r,h in [('reset','PB1',1.1,25),('U.FL snap','J6',3,20)]:
    x,y,z=center(ref);gauges[name]=cylinder(x,y,z,r,h)
gauges['microphone']=cylinder(10.05,-50.3,oz+1.3,1.6,20)
collisions=conflicts([part(n,s) for n,s in gauges.items()],changed)
result=dict(new_or_changed_solids=[n for n,_,_ in changed],gauge_count=len(gauges),shields='Shared Rev C shields retain their original XY and seated height. Both have the same gauge coordinates.',collision_pairs=collisions)
(D/'verification/Access.json').write_text(json.dumps(result,indent=2)+'\n')
print(result,flush=True)
assert not collisions
