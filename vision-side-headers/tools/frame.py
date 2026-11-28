"""Parametric PETG bases, compact bezel and shield housing supports, dimensions in mm."""
from pathlib import Path
import json,sys
S=Path(__file__).resolve().parents[1];R=S.parent
sys.path.insert(0,str(R/'mechanical'))
import enclosure as e
from enclosure import box, cylinder, hexagon, span, profile
MOUNTS=((15.5,-81),(29.6,-31.4),(60,-48),(60,-64.5))
COMPACT_OUT=[(-5.3,34),(6.9,21.8),(66.3,21.8),(73.3,28.8),(73.3,82.7),(67.6,88.4),(-3.9,88.4),(-5.3,87)]
COMPACT_IN=[(-1.9,35.5),(8.4,25.2),(64.8,25.2),(69.9,30.3),(69.9,81.2),(66.1,85),(.7,85),(-1.9,82.4)]
COMPACT_POSTS=((0,-38),(68.8,-29.7),(0,-84),(68.8,-79.2))
SUPPORTS=((98,-69),(86,-41))
def make(compact):
    outer,inner=(COMPACT_OUT,COMPACT_IN) if compact else (e.OUTLINE,e.INNER)
    rim=e.RIM_THICKNESS
    posts=COMPACT_POSTS if compact else e.RIM_FIXINGS
    anchors=((-3.3,-38),(70.9,-28.4),(-2.5,-84),(71.4,-79.2)) if compact else ((-3.3,-38),(100,-23.5),(-2.5,-84),(107.7,-48.1))
    base=profile(outer,0,2.6).cut(profile(inner,-.1,2.8))
    bezel=profile(outer,0,rim).cut(profile(inner,-.1,rim+.2),box(5,-90,-.1,28,10,rim+.2))
    for (x,y),anchor in zip(posts,anchors):
        base=base.fuse(span((x,y),anchor,2.1,2.6),cylinder(x,y,0,4.05,e.RIM_HEIGHT))
        bezel=bezel.fuse(span((x,y),anchor,2.1,rim),cylinder(x,y,0,4.05,rim))
        base=base.cut(cylinder(x,y,e.RIM_HEIGHT-9,1.75,10),hexagon(x,y,e.RIM_HEIGHT-2.65,e.NUT_AF,2.85))
        bezel=bezel.cut(cylinder(x,y,-.1,1.75,rim+.2))
    ends=((15.5,-86.5),(29.6,-23.5),(60,-23.5),(60,-86.5))
    for (x,y),end in zip(MOUNTS,ends):
        base=base.fuse(span((x,y),end,2.35,2.6),cylinder(x,y,0,4.25,e.PCB_BOTTOM))
        base=base.cut(cylinder(x,y,-.1,1.72,e.PCB_BOTTOM+.2),hexagon(x,y,-.1,e.NUT_AF,2.75))
    if not compact:
        # The two flat insulating rests sit 0.145 mm below the unused X4/X5 socket bodies.
        for (x,y),end in zip(SUPPORTS,[(98,-86.5),(86,-23.5)]):
            base=base.fuse(span((x,y),end,2.35,2.6),cylinder(x,y,0,2.7,13.0))
    clip=profile(outer,-.2,e.RIM_HEIGHT+1)
    return base.intersect(clip).clean(),bezel.intersect(clip).clean()
def save():
    import cadquery as cq
    for compact in (True,False):
        base,bezel=make(compact)
        parts={'Base-compact':base,'Bezel-compact':bezel} if compact else {'Base-shields':base}
        for n,s in parts.items():
            assert s.isValid() and len(s.Solids())==1
            for ext in ['step','stl']:
                cq.exporters.export(s,str(S/'mechanical'/(n+'.'+ext)),tolerance=.035,angularTolerance=.1)
if __name__=='__main__':save()
