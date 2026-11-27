"""Extract horizontal reference curves from both exported STEP parts for the 1:1 drawing."""
import json
from pathlib import Path
import cadquery as cq
r=Path(__file__).resolve().parents[1]
base,rim=[cq.importers.importStep(str(r/"mechanical"/(name+".step"))).val() for name in ("Base","Open-Bezel")]
def section(s,z):
 prof=cq.Workplane('XY').newObject([s]).section(z).val()
 import math
 return [[[round(pnt.x,4),round(pnt.y,4)] for pnt in e.positions([j/n for j in range(n+1)])] for e in prof.Edges() for n in [1 if e.geomType()=='LINE' else max(6,math.ceil(e.Length()/.32))]]
(r/'verification/enclosure-sections.json').write_text(json.dumps({'bezel':section(rim,1.3),'base':section(base,1.3)},separators=(',',':'))+'\n')
