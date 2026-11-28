"""Seated-state envelope models for the actual 2x9 contacts and removable assembly."""
from pathlib import Path
import sys
import cadquery as cq
D=Path(__file__).resolve().parents[1];root=D.parent
sys.path.insert(0,str(root/'mechanical'))
from enclosure import box
carrier=D/'hardware/Vision-Carrier-D/models';shoe=D/'hardware/Vision-Cartridge-D/models'
# Front part: positive local PCB y is negative STEP y. Native KiCad front coordinates.
s=cq.Assembly(name='SSW-109-01-G-D')
body=box(-1.525,-3.745,0,23.37,4.95,8.51)
for col in range(9):
 for row in range(2):
    x=col*2.54;y=-row*2.54
    body=body.cut(box(x-.51,y-.51,1.48,1.02,1.02,7.1))
    s.add(box(x-.24,y-.32,-2.64,.48,.64,2.64),color=cq.Color(.8,.70,.42))
s.add(body,color=cq.Color(.15,.18,.17));s.save(str(carrier/'AuxSocket18.step'))
# Back part footprint local X is negative; KiCad applies its back-side transform.
p=cq.Assembly(name='TSW-109-07-G-D')
p.add(box(-21.59,-3.81,0,22.86,5.08,2.54),color=cq.Color(.17,.18,.17))
for col in range(9):
 for row in range(2):
    x=-col*2.54;y=-row*2.54
    p.add(box(x-.32,y-.32,-2.4,.64,.64,2.40+2.54+4.50),color=cq.Color(.85,.71,.41))
p.save(str(shoe/'AuxPlug18.step'))
