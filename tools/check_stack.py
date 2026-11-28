"""Compare assembled KiCad STEP components to the enclosure and access volumes.
Usage: python tools/check_stack.py <directory-with-six-board-STEPs>
"""
import sys,json,math
from pathlib import Path
import cadquery as cq
from read_step_components import components
from layout import ROOT,MODELS,NAMES,HOLES,BANKS,lane
sys.path.insert(0,str(ROOT/'mechanical'))
from enclosure import build,box,cylinder,PCB_BOTTOM,RIM_HEIGHT,RIM_FIXINGS,RIM_THICKNESS
def bounds(s):
    b=s.BoundingBox();return [getattr(b,v) for v in 'xmin ymin zmin xmax ymax zmax'.split()]
def bb_overlap(a,b,tol=1e-4):return all(min(a[i+3],b[i+3])-max(a[i],b[i])>tol for i in range(3))
def part(n,s):return (n,s,bounds(s))
def conflicts(X,Y):
    out=[]
    for n,a,ab in X:
        for m,b,bb in Y:
            if not bb_overlap(ab,bb):continue
            if any(s.Volume()>1e-4 for s in a.intersect(b).Solids()):out.append(n+'/'+m)
    return out
def main():
    directory=Path(sys.argv[1]);base,bezel=build();enclosure=[part('base',base),part('bezel',bezel.translate((0,0,RIM_HEIGHT)))]
    env=json.loads((ROOT/'reference/arduino-step-envelopes-mm.json').read_text())
    fast=[]
    for i,(x,y) in enumerate(HOLES):
        fast+= [part('PCB screw '+str(i),cylinder(x,-y,.60,1.5,10).fuse(cylinder(x,-y,10.60,2.75,3)))]
    for i,(x,y) in enumerate(RIM_FIXINGS):
        fast.append(part('bezel screw '+str(i),cylinder(x,y,RIM_HEIGHT+RIM_THICKNESS-8,1.5,8).fuse(cylinder(x,y,RIM_HEIGHT+RIM_THICKNESS,2.75,3))))
    shd={}
    for name in ('Prototype','Blank'):
        shd[name]=[(i if not i.startswith('=>') else 'shield PCB',s) for i,_,s in components(directory/('Shield-'+name+'.step'))]
    acts=[]
    for m in MODELS:
        src='Carrier-'+NAMES[m].replace(' ','-')
        carrier=[part(i if not i.startswith('=>') else 'carrier PCB',s.translate((0,0,PCB_BOTTOM))) for i,_,s in components(directory/(src+'.step'))]
        mfg=next(a for a in carrier if a[0]=='MOD1')
        # KiCad exports socket bodies relative to the board copper stack. Seat at collar face.
        pmax=next(a[2][5] for a in carrier if a[0]=='H1');collar=pmax-5.84
        access=[]
        for b,(n,x,north) in BANKS.items():
            for i in range(1,n+1):
                px=lane(b,i);cy=-30 if north else -80
                access.append(part('driver '+b+str(i),cylinder(px,cy,19.1,1.8,25)))
                access.append(part('wire '+b+str(i),box(px-.85,cy+3.1 if north else cy-35.1,11.3,1.7,32,3)))
        # Installed owner-supplied leads are variable; stated rectangular envelopes can be gauged.
        # Plug overmoulds are positioned outside receptacle bodies and sweep along the insertion direction.
        ox,oy,oz=6.11,-66,10.595+13.37-env[m]["Board"][2]
        def world(ref):
            a=env[m][ref];return [a[0]+ox,a[1]+oy,a[2]+oz,a[3]+ox,a[4]+oy,a[5]+oz]
        def sweep(ref,w,h,length,direct='south'):
            a=world(ref);x=(a[0]+a[3])/2;z=(a[2]+a[5])/2
            if direct=='south':return box(x-w/2,a[1]-length,z-h/2,w,length,h)
            return box(x-w/2,a[1],a[2]-h,w,length,h)
        plugs=[part('ESLOV plug',sweep('J5',7.8,4.1,26))]
        if m!='sense-env':
            plugs+= [part('micro USB plug',sweep('J7',10.0,6.8,27)),part('ACH battery plug',sweep('J4',5,3,5.5,'down'))]
        ac=[part('reset probe',cylinder((world('PB1')[0]+world('PB1')[3])/2,(world('PB1')[1]+world('PB1')[4])/2,world('PB1')[5],1.1,25))]
        if m=='vision':
            # 120 degree full-angle guard cone truncated above all system obstructions.
            for k,u in [('camera','M1'),('ToF','U4')]:
                a=world(u);x=(a[0]+a[3])/2;y=(world('U4')[1]+world('U4')[4])/2+4.8 if u=='M1' else (a[1]+a[4])/2;z=a[5];h=max(1,32-z)
                ac.append(part(k,cq.Solid.makeCone(2,2+math.tan(math.radians(60))*h,h,cq.Vector(x,y,z))))
            a=world('J6');ac.append(part('U.FL snap access',cylinder((a[0]+a[3])/2,(a[1]+a[4])/2,a[5],3.0,20)))
            ac.append(part('Vision microphone',cylinder(10.05,-50.3,oz+1.3,1.6,20)))
        if m=='voice':
            a=world('U2');ac.append(part('Voice microphone top bore',cylinder((a[0]+a[3])/2,(a[1]+a[4])/2,oz,1.7,20)))
            a=world('U2');ac.append(part('Voice microphone underside',cylinder((a[0]+a[3])/2,(a[1]+a[4])/2,-.5,1.7,a[2]+.5)))
            a=world('J6');ac.append(part('PDM FFC insertion',box(a[0]-.3,a[1]-23,a[2],a[3]-a[0]+.6,23,2.0)))
        if m=='sense-env':
            for u in ('U1','U2','U3'):
                a=world(u);ac.append(part('air column '+u,box(a[0]-1,a[1]-1,a[5],a[3]-a[0]+2,a[4]-a[1]+2,23)))
            ac.append(part('PMOD envelope',box(7.4,-86,oz+1,21.7,20,6.5)))
        if m=='sense-me':
            # The official STEP omits named U3/U6. Guard the complete upper face instead.
            ac.append(part('whole-board upper airspace',box(ox,oy,oz+2,22.86,22.86,18)))
        if m in ('sense-me','voice'):
            a=world('MD1');ac.append(part('ANNA surrounding volume',box(a[0]-3,a[1]-3,a[2]-3,a[3]-a[0]+6,a[4]-a[1]+6,a[5]-a[2]+6)))
        # A module and its two solder rows are the intended interface. Also check plugs against its posts.
        fixed=[x for x in carrier if x[0]!='MOD1']
        for sn,items in shd.items():
            socket_z=min(bounds(s)[2] for i,s in items if i=='X1')
            delta=collar-socket_z+.01
            shields=[part(i,s.translate((0,0,delta))) for i,s in items]
            a=conflicts(carrier,enclosure)+conflicts(shields,enclosure)+conflicts(carrier,shields)
            tol=conflicts(fast,shields)+conflicts(fast,carrier)
            access_ob=conflicts(access,enclosure+shields+fast)
            plug_ob=conflicts(plugs,enclosure+shields+fixed+fast)
            field_ob=conflicts(ac,enclosure+shields+fast+fixed)
            plug_pairs=[j for q,pg in enumerate(plugs) for j in conflicts([pg],plugs[q+1:])]
            auxiliary_pairs=conflicts([p for p in ac if p[0] in ('PDM FFC insertion','PMOD envelope')],plugs)
            ray=conflicts([mfg],shields)
            rec=dict(model=m,shield=sn,top_step_translation_z_mm=round(delta,4),socket_insertion_mm=5.83,
                     fixed_interference=a,fastener_interference=tol,terminal_access_obstructions=access_ob,
                     cable_gauge_interference=plug_ob,simultaneous_plug_interference=plug_pairs,auxiliary_cable_interference=auxiliary_pairs,sensor_access_obstructions=field_ob,module_shield_interference=ray,
                     driver_checks=47,wire_entry_checks=47,plug_gauge_count=len(plugs))
            print(m,sn,'overlaps',a,tol,access_ob,plug_ob,field_ob,flush=True);acts.append(rec)
    (ROOT/'verification/stack-fit.json').write_text(json.dumps(acts,indent=2))
if __name__=='__main__':main()
