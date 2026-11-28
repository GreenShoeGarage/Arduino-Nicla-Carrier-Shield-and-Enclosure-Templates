"""Customize the side-header frame around each module's native interfaces. All dimensions in mm."""
import importlib.util, json,sys
from pathlib import Path
import cadquery as cq
from config import S,R,stem,model
spec=importlib.util.spec_from_file_location('side_frame',R/'vision-side-headers/tools/frame.py')
common=importlib.util.module_from_spec(spec)
spec.loader.exec_module(common)
from enclosure import box

def notch(part,x,y,z,width,depth,height):
    cut=box(x,y,z,width,depth,height)
    before=part.Volume()
    result=part.cut(cut).clean()
    removed=before-result.Volume()
    assert removed>0.2,(model,x,y,removed)
    return result

def engraved(part,height):
    mark={'sense-me':'ME','voice':'VOICE','sense-env':'ENV'}[model]
    glyphs=cq.Workplane('XY').text(mark,2.25,.60,font='Liberation Sans',kind='bold',combine=True).val()
    return part.cut(glyphs.translate((48,-23.5,height-.40))).clean()

def make(compact):
    base,bezel=common.make(compact)
    if model=='sense-me':
        # Four bottom-open feeds through the north perimeter facing the sensor end.
        for x in (12.2,16.2,20.2,24.2):base=notch(base,x,-27,-.10,2.45,7,1.45)
        # A lowered lip at the north edge maintains a continuous retaining rail.
        bezel=notch(bezel,9.2,-26.5,1.55,18.2,6,1.50)
    elif model=='voice':
        # Side-entry sound opening aligned to the centre of U2, including on a flat tabletop.
        base=notch(base,-6.0,-60.9,-.1,5.5,8.0,1.65)
        # Additional flex clearance at the right end of the open cable gate.
        bezel=notch(bezel,32.95,-89,-.1,2.55,7.5,3.1)
    else:
        # A lateral comb feeds ambient air through the west rail near the U1/U2/U3 area.
        for y in (-56.,-51.,-46.):base=notch(base,-6.0,y,-.1,5.5,2.7,1.6)
        # Wider PMOD gate plus a lowered inner rim adjacent to the sensor island.
        bezel=notch(bezel,32.95,-89,-.1,4.05,7.5,3.1)
        bezel=notch(bezel,-3.90,-55.5,1.4,2.65,14.0,1.60)
    base=engraved(base,2.6)
    bezel=engraved(bezel,2.8)
    for solid in (base,bezel):assert solid.isValid() and len(solid.Solids())==1
    return base,bezel

if __name__=='__main__':
    for compact,cfg in [(True,'Compact'),(False,'Shield')]:
        for item,part in zip(['Base','Bezel'],make(compact)):
            for ext in ('step','stl'):
                cq.exporters.export(part,str(S/'mechanical'/f'{stem}-{cfg}-{item}.{ext}'),tolerance=.035,angularTolerance=.10)
