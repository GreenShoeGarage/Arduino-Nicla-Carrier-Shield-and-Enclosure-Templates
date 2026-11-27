"""Reopen carrier, shield and enclosure STEP files. Test the moving assembly and wrong-model keying."""
import csv,json,itertools
from pathlib import Path
import cadquery as cq
from check_stack import components,part,conflicts,box,bounds
from layout import ROOT,MODELS,NAMES,HOLES
from module_dock import keys
from enclosure import RIM_FIXINGS,RIM_HEIGHT,RIM_THICKNESS,cylinder
board_dir=ROOT/'mechanical/boards'
def board(name,z):
    return [part(n if not n.startswith('=>') else 'PCB',s.translate((0,0,z))) for n,_,s in components(board_dir/(name+'.step'))]
def rectangle(a,x,y,z):
    # Square rectangular envelope to the highest checked withdrawal point.
    X,Y,Z=a[3:]
    return box(x,y,z,X-x,Y-y,Z-z+20.0)
frame=[part('base',cq.importers.importStep(str(ROOT/'mechanical/Base.step')).val()),
       part('bezel',cq.importers.importStep(str(ROOT/'mechanical/Open-Bezel.step')).val().translate((0,0,RIM_HEIGHT)))]
for items,z in [([(x,-y) for x,y in HOLES],10.6),(RIM_FIXINGS,RIM_HEIGHT+RIM_THICKNESS)]:
    for i,(x,y) in enumerate(items):
        frame.append(part('screw'+str(i),cylinder(x,y,z,2.75,3)))
shields={s:board('Shield-'+s,21.74) for s in ['Blank','Prototype']}
records=[];geometry={};coded={}
for m in MODELS:
    name='Carrier-'+NAMES[m].replace(' ','-')
    parts=board(name,9)
    moving=[p for p in parts if p[0] in ('MOD1','MH8','MH9')]
    fixed=[p for p in parts if p[0] not in ('MOD1','MH8','MH9')]
    assert len(moving)==3
    obj={name:(shape,bounds_) for name,shape,bounds_ in parts}
    zface=obj['W1'][1][5]
    # Individual metal pins from the actual module-side header STEP. Dimension-based identification.
    positions={}
    for ref in ['MH8','MH9']:
        pins=[s for s in obj[ref][0].Solids() if .639<s.BoundingBox().xlen<.641 and .639<s.BoundingBox().ylen<.641]
        positions[ref]=sorted([(round((b[0]+b[3])/2,4),round((b[1]+b[4])/2,4),round(zface-b[2],4)) for b in map(bounds,pins)])
    sig=[p for p in positions['MH8']+positions['MH9'] if p[0] in (7.38,27.70)]
    key=[p for p in positions['MH8'] if p[0]==4.84]
    assert len(sig)==17 and len(key)==3 and all(3.68<=p[2]<=6.35 for p in sig)
    # Sample material at the opening of each coded cavity and confirm all 14 polarizers from geometry.
    def blocked(ref,x,n):
        sh=obj[ref][0];sb=sh.BoundingBox()
        return {i for i in range(1,n+1) if sh.isInside((x,-64.73+(i-1)*2.54,sb.zmax-.10),1e-5)}
    keyed={i for i in range(1,9) if any(abs(p[1]-(-64.73+(i-1)*2.54))<.002 for p in key)}
    west=blocked('W1',4.84,8);east=blocked('W2',30.24,9)
    assert keyed==keys(m) and west==set(range(1,9))-keyed and east==set(range(1,10))
    assert not blocked('W1',7.38,8) and not blocked('W2',27.70,9)
    coded[m]=(keyed,west,east)
    # Eight/Nine actual Nicla board holes, as circles in the exported manufacturer STEP.
    host_shape=obj['MOD1'][0]
    candidates=[s for s in host_shape.Solids() if abs(s.BoundingBox().xlen-22.86)<.005 and abs(s.BoundingBox().ylen-22.86)<.005]
    sub=next(s for s in candidates if .75<s.BoundingBox().zlen<1.15)
    holes=set()
    for e in sub.Edges():
        if e.geomType()=='CIRCLE' and .43<e.radius()<.56:
            q=e.arcCenter();holes.add((round(q.x,3),round(q.y,3)))
    if m=='sense-env':
        # Arduino's STEP fills these holes. Use the dimensioned header drawing and its 1 mm drill.
        drawing={(round(7.38 if n==8 else 27.7,3),round(-64.73+j*2.54,3)) for n in (8,9) for j in range(n)}
        assert {(round(x,3),round(y,3)) for x,y,_ in sig}==drawing
        hole_basis='Arduino dimension drawing and 1.00 mm published hole only; supplied STEP omits the bores. Gauge physical board.'
    else:
        assert all(any(abs(a-x)<.015 and abs(b-y)<.015 for a,b in holes) for x,y,_ in sig),(m,sig,holes)
        hole_basis='17 cylindrical bores recovered from the imported Arduino STEP'

    # Imported solder lands and metal plating in Arduino's model can coincide with
    # a solder tail by design. Test header-to-native component bodies separately.
    module_vs_docks=conflicts([next(p for p in moving if p[0]=='MOD1')],fixed)
    hdr=[p for p in moving if p[0]!='MOD1']
    h_hits=conflicts(hdr,fixed)
    assert not module_vs_docks+h_hits,(m,module_vs_docks,h_hits)
    sweeps=[]
    for n,s,_ in moving:
        solids=[s] if n=='MOD1' else s.Solids()
        for i,solid in enumerate(solids):
            b=bounds(solid);sweeps.append(part(n+'-'+str(i),rectangle(b,*b[:3])))
    for label,sh in shields.items():
        blocked_by=conflicts(sweeps,frame+sh+fixed)
        assert not blocked_by,(m,label,blocked_by)
        records.append(dict(model=m,shield=label,vertical_lift_checked_mm=20.0,interference=blocked_by,
                            electrical_pin_count=17,minimum_insertion_mm=min(v[2] for v in sig),
                            maximum_insertion_mm=max(v[2] for v in sig),mechanical_key_count=3,
                            key_lead_over_signal_mm=round(key[0][2]-sig[0][2],3),registered_positions=17,manufacturer_geometry_basis=hole_basis))
    print(m,'mechanical checks passed',flush=True)
result=[]
for plug,(pins,_,_) in coded.items():
    for carrier,(_,west,east) in coded.items():
        for reversed_ in (False,True):
            for offset in (-1,0,1):
                tested={((9-i if reversed_ else i)+offset) for i in pins}
                refusals=sorted(tested & (east if reversed_ else west))
                assert bool(refusals)==(reversed_ or offset!=0 or plug!=carrier)
                result.append(dict(module=plug,carrier=carrier,orientation='reverse' if reversed_ else 'normal',row_offset_pitches=offset,blocked_at=refusals))
(ROOT/'verification/removable-dock.json').write_text(json.dumps({'straight_lift':records,'key_tests':result},indent=2)+'\n')
print(len(records),'straight lift tests,',len(result),'key tests passed')
