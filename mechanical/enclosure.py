"""Build the matched open frame in CadQuery 2.7. Dimensions in mm.
Global X right, Y north and Z up. PCB drawings use KiCad's downward Y.
The bezel STL is translated to the print bed; its installed bottom is at z=24.
"""
from pathlib import Path
import cadquery as cq
import math
HERE=Path(__file__).resolve().parent
PCB_FIXINGS=((32,-11),(32,-99),(142,-99),(144,-18))
RIM_FIXINGS=((-6,5),(153,5),(-6,-115),(153,-115))
PCB_BOTTOM=9.0
PCB_THICKNESS=1.6
RIM_HEIGHT=24.0
RIM_THICKNESS=3.2
NUT_AF=5.75
def box(x,y,z,dx,dy,dz):return cq.Solid.makeBox(dx,dy,dz,cq.Vector(x,y,z))
def cylinder(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,cq.Vector(x,y,z))
def hexagon(x,y,z,af,depth):
    return cq.Workplane('XY').workplane(offset=z).center(x,y).polygon(6,2*af/math.sqrt(3)).extrude(depth).val()
def rim(z,t):
    return box(-11,-120,z,169,130,t).cut(box(-3,-112,z-1,153,114,t+2))
def build():
    base=rim(0,3)
    # Four ribs join the PCB fixing bosses to the perimeter, leaving
    # through-ventilation beneath the module and room for cut harness tails.
    for x,y in PCB_FIXINGS:
        near=5 if y>-50 else -115
        base=base.fuse(box(x-4.5,min(y,near)-1,0,9,abs(y-near)+2,3),cylinder(x,y,0,4.6,PCB_BOTTOM))
    for x,y in RIM_FIXINGS:base=base.fuse(cylinder(x,y,0,4.7,RIM_HEIGHT))
    bezel=rim(0,RIM_THICKNESS)
    for x,y in PCB_FIXINGS:
        base=base.cut(cylinder(x,y,-.1,1.72,PCB_BOTTOM+1),hexagon(x,y,-.1,NUT_AF,2.75))
    for x,y in RIM_FIXINGS:
        base=base.cut(cylinder(x,y,RIM_HEIGHT-9,1.75,10),hexagon(x,y,RIM_HEIGHT-2.65,NUT_AF,2.85))
        bezel=bezel.cut(cylinder(x,y,-.1,1.75,RIM_THICKNESS+.2))
    return base.clean(),bezel.clean()
if __name__=='__main__':
    for name,s in zip(('Base','Open-Bezel'),build()):
        assert len(s.Solids())==1 and s.isValid()
        for ext in ('step','stl'):cq.exporters.export(s,str(HERE/(name+'.'+ext)),tolerance=.035,angularTolerance=.11)
