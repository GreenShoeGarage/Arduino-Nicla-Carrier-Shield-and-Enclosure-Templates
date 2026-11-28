"""Extract actual routed copper, plated pads and profile for orientation drawings."""
from build import *
from collections import Counter
def pos(v):return [round(v.x/1e6,5),round(v.y/1e6,5)]
for n in [CARRIER,SHOE]:
 b=k.LoadBoard(str(D/'hardware'/n/(n+'.kicad_pcb')));paths=[];pads=[];layer=lambda t:b.GetLayerName(t.GetLayer())
 for t in b.GetTracks():
    net=t.GetNetname().lstrip('/')
    if isinstance(t,k.PCB_VIA):pads.append([net,'via','',pos(t.GetPosition()),pos(vec(t.GetWidth(k.F_Cu)/1e6,t.GetWidth(k.F_Cu)/1e6)),t.GetDrillValue()/1e6,'circle'])
    else:paths.append([net,layer(t),pos(t.GetStart()),pos(t.GetEnd()),t.GetWidth()/1e6])
 for fp in b.GetFootprints():
    for p in fp.Pads():pads.append([p.GetNetname().lstrip('/'),fp.GetReference(),p.GetNumber(),pos(p.GetPosition()),pos(p.GetSize()),p.GetDrillSize().x/1e6,'rect' if p.GetShape()==k.PAD_SHAPE_RECT else 'circle'])
 (D/'verification'/(n+'-art.json')).write_text(json.dumps(dict(paths=paths,pads=pads,edges=CARRIER_EDGES if n==CARRIER else SHOE_EDGES),separators=(',',':')))
