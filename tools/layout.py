"""Millimetres in PCB top-view coordinates. The module STEP uses y pointing north."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
MODELS={'sense-me':'ABX00050','vision':'ABX00051','voice':'ABX00061','sense-env':'ABX00089'}
NAMES={'sense-me':'Sense ME','vision':'Vision','voice':'Voice','sense-env':'Sense Env'}
BANKS={'A':(8,73,True),'B':(9,104,True),'C':(8,116,False),'D':(10,85,False),'E':(12,140,True)}
CARRIER=[(26,4),(148,4),(148,106),(26,106),(26,82),(-.7,82),(-.7,43.5),(9.2,43.5),(9.2,71.5),(26,71.5)]
SHIELD=[(50,27),(144,27),(144,83),(50,83)]
HOLES=[(32,11),(32,99),(142,99),(144,18)]
MODULE=(6.11,66)
def lane(bank,i):
    n,x,north=BANKS[bank];return round(x+(-1 if north else 1)*2.54*(i-1),4)
def post(i):return round(66-1.27-2.54*(i-1),4)
def grid():return [(round(51.28+2.54*c,4),round(37.22+2.54*r,4)) for r in range(15) for c in range(37)]
