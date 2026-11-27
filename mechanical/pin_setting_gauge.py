"""Depth setter for prepared module headers. Print flat on base, then check depth using a pin and caliper."""
from pathlib import Path
import cadquery as cq
HERE=Path(__file__).resolve().parent
PITCH=2.54
GAUGE_HEIGHT=6.50
PIN_DEPTH=4.50
def build():
    # Nine blind holes and eight through-clearances for longer model-code pins.
    q=cq.Workplane('XY').box(28,9,GAUGE_HEIGHT,centered=(True,True,False))
    for row,count,z in [(0,9,GAUGE_HEIGHT-PIN_DEPTH),(2.54,8,-.1)]:
        for i in range(count):
            x=-10.16+i*PITCH
            bore=cq.Solid.makeCylinder(.71,GAUGE_HEIGHT-z+.2,cq.Vector(x,row-.65,z))
            q=q.cut(bore)
    # Clip the left, back corner to mark the pin-1 end of both rows.
    notch=cq.Workplane('XY').polyline([(-14.1,4.6),(-11.6,4.6),(-14.1,2.1)]).close().extrude(GAUGE_HEIGHT+1)
    return q.cut(notch).val()
if __name__=='__main__':
    s=build();assert s.isValid()
    for ext in ('step','stl'):cq.exporters.export(s,str(HERE/('Pin-setting-gauge.'+ext)),tolerance=.02,angularTolerance=.12)
