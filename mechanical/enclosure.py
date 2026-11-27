"""Nicla compact Rev B chassis, nominal millimetres. PCB drawing +Y is south; STEP +Y is north."""
from pathlib import Path
import math
import cadquery as cq

HERE=Path(__file__).resolve().parent
PCB_FIXINGS=((15.5,-81),(29.6,-31.4),(98,-39.5),(93,-51))
# Columns nest in the west sensor pocket and the three perimeter cutbacks of the carrier.
RIM_FIXINGS=((0,-38),(100.0,-28.4),(0,-84),(107.8,-48.1))
PCB_BOTTOM=9.0
PCB_THICKNESS=1.6
RIM_HEIGHT=18.4
RIM_THICKNESS=2.8
NUT_AF=5.75
# Coordinates of the actual profile in PCB top-view millimetres.
OUTLINE=[(-5.3,34.0),(6.9,21.8),(102.0,21.8),(109.5,29.3),(109.5,40.8),(112.0,43.3),(112.0,52.9),(109.5,55.4),(109.5,84.2),(105.3,88.4),(-3.9,88.4),(-5.3,87.0)]
INNER=[(-1.9,35.5),(8.4,25.2),(100.5,25.2),(106.1,30.8),(106.1,82.75),(103.85,85.0),(.7,85.0),(-1.9,82.4)]
def box(x,y,z,dx,dy,dz):return cq.Solid.makeBox(dx,dy,dz,cq.Vector(x,y,z))
def cylinder(x,y,z,r,h):return cq.Solid.makeCylinder(r,h,cq.Vector(x,y,z))
def hexagon(x,y,z,af,depth):
    return cq.Workplane('XY').workplane(offset=z).center(x,y).polygon(6,2*af/math.sqrt(3)).extrude(depth).val()
def profile(vertices,z,h):
    return cq.Workplane('XY').workplane(offset=z).polyline([(x,-y) for x,y in vertices]).close().extrude(h).val()
def rim(z,h):
    return profile(OUTLINE,z,h).cut(profile(INNER,z-.1,h+.2))
def span(a,b,r,h):
    # Two circular ends and their tangent-sided web. Boss diameter also sets rib width.
    ax,ay=a;bx,by=b;dx,dy=bx-ax,by-ay;mag=math.hypot(dx,dy)
    nx,ny=-dy*r/mag,dx*r/mag
    quad=[(ax+nx,ay+ny),(bx+nx,by+ny),(bx-nx,by-ny),(ax-nx,ay-ny)]
    web=cq.Workplane('XY').polyline(quad).close().extrude(h).val()
    return web.fuse(cylinder(ax,ay,0,r,h),cylinder(bx,by,0,r,h))
def build():
    base=rim(0,2.6)
    bezel=rim(0,RIM_THICKNESS)
    # The south slot leaves a direct exit for Micro-B, ESLOV, PMOD and microphone flex.
    bezel=bezel.cut(box(5,-90,-.1,28.0,10,RIM_THICKNESS+.2))
    # Rectangular frames waste corner space. Short webs carry the bezel into the PCB cutbacks.
    anchors=((-3.3,-38),(100.0,-23.5),(-2.5,-84),(107.7,-48.1))
    for (x,y),anchor in zip(RIM_FIXINGS,anchors):
        base=base.fuse(span((x,y),anchor,2.1,2.6),cylinder(x,y,0,4.05,RIM_HEIGHT))
        bezel=bezel.fuse(span((x,y),anchor,2.1,RIM_THICKNESS),cylinder(x,y,0,4.05,RIM_THICKNESS))
        base=base.cut(cylinder(x,y,RIM_HEIGHT-9,1.75,10),hexagon(x,y,RIM_HEIGHT-2.65,NUT_AF,2.85))
        bezel=bezel.cut(cylinder(x,y,-.1,1.75,RIM_THICKNESS+.2))
    support_ends=((15.5,-86.5),(29.6,-23.5),(103,-31),(107.5,-55))
    for (x,y),end in zip(PCB_FIXINGS,support_ends):
        base=base.fuse(span((x,y),end,2.35,2.6),cylinder(x,y,0,4.25,PCB_BOTTOM))
        base=base.cut(cylinder(x,y,-.1,1.72,PCB_BOTTOM+.2),hexagon(x,y,-.1,NUT_AF,2.75))
    clip=profile(OUTLINE,-.2,RIM_HEIGHT+1)
    return base.intersect(clip).clean(),bezel.intersect(clip).clean()
if __name__=='__main__':
    for name,s in zip(('Base','Open-Bezel'),build()):
        assert len(s.Solids())==1 and s.isValid(),name
        for ext in ('step','stl'):cq.exporters.export(s,str(HERE/(name+'.'+ext)),tolerance=.035,angularTolerance=.11)
