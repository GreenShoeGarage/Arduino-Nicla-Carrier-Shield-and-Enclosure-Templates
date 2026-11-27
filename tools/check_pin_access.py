"""Sweep jumper-housing and soldering-tip envelopes above the actual PCB pad coordinates."""
import json
from pathlib import Path
from check_stack import part, conflicts, components, box, cylinder, build
from layout import ROOT, MODELS, NAMES, BANKS, HOLES
from enclosure import RIM_FIXINGS, RIM_HEIGHT, RIM_THICKNESS
base, bezel = build()
frame = [part('base',base),part('bezel',bezel.translate((0,0,RIM_HEIGHT)))]
for positions,head_z in [(RIM_FIXINGS,RIM_HEIGHT+RIM_THICKNESS), ([(x,-y) for x,y in HOLES],10.6)]:
    for i,(x,y) in enumerate(positions):
        frame.append(part('screw head '+str(i),cylinder(x,y,head_z,2.75,3)))
def load_board(name,dz):
    solids=[part(i if not i.startswith('=>') else 'PCB',s.translate((0,0,dz))) for i,_,s in components(ROOT/'mechanical/boards'/(name+'.step'))]
    pads=json.loads((ROOT/'verification'/name/'pad-centres.json').read_text())['pads']
    return solids,pads
def gauges(pads,prefix,heights,radius):
    out=[]
    for i,(name,(n,_,_)) in enumerate(BANKS.items(),1):
        for j in range(1,n+1):
            a=pads[f'{prefix}{i}.{j}']
            out.append(part(name+str(j),cylinder(a['x'],-a['y'],heights[i-1]+0.01,radius,32)))
    return out
checks=[]
for model in MODELS:
    c,cp=load_board('Carrier-'+NAMES[model].replace(' ','-'),9)
    # Single-pin housing side-to-side 2.54 mm square clears the 2.54 mm array.
    # Use a circumscribed round gauge so its four corners are included.
    h=[next(o[2][5] for o in c if o[0]=='J'+str(i)) for i in range(1,6)]
    jg=gauges(cp,'J',h,1.80)
    for shield in ['Blank','Prototype']:
        sh,sp=load_board('Shield-'+shield,21.74)
        z=next(s[2][5] for s in sh if s[0]=='PCB')
        pg=gauges(sp,'P',[z]*5,0.85)
        j_obs=conflicts(jg,frame+sh+c)
        p_obs=conflicts(pg,frame+c+sh)
        checks.append(dict(model=model,shield=shield,vertical_jumper_gauges=len(jg),vertical_solder_pad_gauges=len(pg),jumper_obstructions=j_obs,shield_pad_obstructions=p_obs))
        print(model,shield,j_obs,p_obs,flush=True)
assert all(not c['jumper_obstructions'] and not c['shield_pad_obstructions'] for c in checks)
(ROOT/'verification/pin-access.json').write_text(json.dumps(checks,indent=2))
