"""Check the actual printed solids, nut insertion and terminal-to-bezel distances."""
import json
from pathlib import Path
import sys
import cadquery as cq
from layout import ROOT
from read_step_components import components
sys.path.insert(0,str(ROOT/'mechanical'))
from enclosure import RIM_HEIGHT, RIM_THICKNESS, PCB_FIXINGS, RIM_FIXINGS, cylinder, hexagon

base, bezel=[cq.importers.importStep(str(ROOT/'mechanical'/(n+'.step'))).val() for n in ('Base','Open-Bezel')]
bezel=bezel.translate((0,0,RIM_HEIGHT))
def box_vol(a,b):
    return sum(s.Volume() for s in a.intersect(b).Solids())
def dims(s):
    b=s.BoundingBox()
    return [round(getattr(b,k),4) for k in ('xmin','ymin','zmin','xmax','ymax','zmax')]
result={}
for group,fixings,top,length,nut_z in [('carrier',PCB_FIXINGS,10.6,10,.25),('bezel',RIM_FIXINGS,RIM_HEIGHT+RIM_THICKNESS,8,RIM_HEIGHT-2.65)]:
    for i,(x,y) in enumerate(fixings):
        nut=hexagon(x,y,nut_z,5.5,2.4)
        screw=cylinder(x,y,top-length,1.5,length).fuse(cylinder(x,y,top,2.75,3))
        # Lower nuts enter from below, upper nuts from above before installing the bezel.
        sweep=hexagon(x,y,-2.5 if group=='carrier' else nut_z,5.5,nut_z+4.9 if group=='carrier' else RIM_HEIGHT+4-nut_z)
        measurements=[box_vol(nut,base),box_vol(screw,base),box_vol(screw,bezel),box_vol(sweep,base)]
        assert max(measurements)<1e-4,(group,i,measurements)
        result[group+'_'+str(i+1)]={'plastic_intersection_mm3':[round(v,6) for v in measurements],
                                      'thread_overlap_with_nut_mm':round(min(top,nut_z+2.4)-max(top-length,nut_z),3)}
t={}
for key,ref,s in components(ROOT/'mechanical/boards/Carrier-Sense-Env.step'):
    if key.startswith('TB'):
        t[key]=round(s.translate((0,0,9)).distance(bezel),3)
assert len(t)==5 and min(t.values())>.4,t
result['terminal_body_to_installed_bezel_mm']=t
result['method']='Nominal exported BReps. Each row checks seated nut/base, screw/base, screw/bezel, nut insertion envelope/base, then axial thread overlap. All four carriers share terminal hardware placement.'
(ROOT/'verification/frame-hardware.json').write_text(json.dumps(result,indent=2)+'\n')
print(t,flush=True)
