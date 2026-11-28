"""Millimetres in PCB top-view coordinates. The module STEP uses y pointing north."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
MODELS={'sense-me':'ABX00050','vision':'ABX00051','voice':'ABX00061','sense-env':'ABX00089'}
NAMES={'sense-me':'Sense ME','vision':'Vision','voice':'Voice','sense-env':'Sense Env'}
# Each bank runs parallel to its own outside-facing Phoenix terminal block.
BANKS={'A':(8,35.70,False),'B':(9,56.02,True),'C':(8,57.70,False),'D':(10,79.70,False),'E':(12,88.90,True)}
MODULE=(6.11,66)
HOLES=[(15.5,81),(29.6,31.4),(98,39.5),(93,51)]
# Dedicated cutouts leave the sensor bay open and nest the removable bezel columns in the outline.
CARRIER=[(25.2,26),(94.3,26),(94.3,35.1),(102,35.1),(105.7,37.9),(105.7,43.0),
         (100.45,43.0),(100.45,53.2),(105.7,53.2),(105.7,83.3),(105,84),
         (7.0,84),(7.0,79.65),(-3.1,79.65),(-3.1,43.5),(9.2,43.5),(9.2,70.6),(25.2,70.6)]
SHIELD=[(33.9,39.25),(104.35,39.25),(104.35,70.75),(33.9,70.75)]
GRID_ORIGIN=(35.35,46.10)
GRID_COLS,GRID_ROWS=27,8
def lane(bank,i):
    n,x,north=BANKS[bank];return round(x+(-1 if north else 1)*2.54*(i-1),4)
def post(i):return round(MODULE[1]-1.27-2.54*(i-1),4)
def grid(columns=GRID_COLS):return [(round(GRID_ORIGIN[0]+2.54*c,4),round(GRID_ORIGIN[1]+2.54*r,4)) for r in range(GRID_ROWS) for c in range(columns)]
