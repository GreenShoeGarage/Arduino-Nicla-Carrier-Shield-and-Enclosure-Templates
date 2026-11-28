"""PETG pin-positioning gauge. Millimetres; validate the blind depth on a printed test."""
from pathlib import Path
import cadquery as cq
D=Path(__file__).resolve().parents[1]
g=cq.Workplane('XY').box(29,10,6.5,centered=(True,True,False))
pts=[((i-4)*2.54,y) for i in range(9) for y in [-1.27,1.27]]
# Flat-bottom square pockets preserve the original tapered ends of the Samtec pins.
g=g.faces('>Z').workplane().pushPoints(pts).rect(1.16,1.16).cutBlind(-4.5)
for ext in ['stl','step']:cq.exporters.export(g,str(D/'mechanical'/('AUX-18-pin-setting-gauge.'+ext)),tolerance=.035,angularTolerance=.11)
