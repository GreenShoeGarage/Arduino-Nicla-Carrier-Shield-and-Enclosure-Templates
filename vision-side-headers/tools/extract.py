"""Measure the actual PCB reopened from the portable project ZIP."""
from pathlib import Path
from zipfile import ZipFile
import json, tempfile
import pcbnew as k
S=Path(__file__).resolve().parents[1]
name='Vision-Side-Headers'
def xy(p):
    return [round(p.x/1e6,5),round(p.y/1e6,5)]
with tempfile.TemporaryDirectory() as tmp:
    with ZipFile(S/'downloads'/name/(name+'-KiCad-Flux.zip')) as z:z.extractall(tmp)
    b=k.LoadBoard(str(Path(tmp)/(name+'.kicad_pcb')))
    assert b.GetCopperLayerCount()==2
    data={'pads':{},'vias':[],'edge':[]}
    for fp in b.GetFootprints():
        for idx,p in enumerate(fp.Pads()):
            key=fp.GetReference()+'.'+(p.GetNumber() or 'island'+str(idx))
            data['pads'][key]={'xy':xy(p.GetPosition()),'net':p.GetNetname().lstrip('/'),'drill':p.GetDrillSize().x/1e6,'plated':p.GetAttribute()!=k.PAD_ATTRIB_NPTH}
    for t in b.GetTracks():
        if isinstance(t,k.PCB_VIA):data['vias'].append([*xy(t.GetPosition()),t.GetDrillValue()/1e6])
        else:assert t.GetLayer() in (k.F_Cu,k.B_Cu)
    data['edge']=[[xy(a.GetStart()),xy(a.GetEnd())] for a in b.GetDrawings() if a.GetLayer()==k.Edge_Cuts]
    refs={fp.GetReference() for fp in b.GetFootprints()}
    assert refs==set('W1 W2 J1 J2 TB1 TB2 H1 H2 M1 M2 M3 M4 MH8 MH9 MOD1'.split())
    (S/'verification'/(name+'-geometry.json')).write_text(json.dumps(data,separators=(',',':')))
    # For each terminal-to-module path, estimate room-temperature resistance in 1 oz copper.
    # Barrel, contact and solder resistance are excluded. A plated land connects the two films.
    from collections import defaultdict
    from heapq import heappush,heappop
    import math,csv
    graph=defaultdict(list)
    def add(a,b,r,length):
        graph[a].append((b,r,length));graph[b].append((a,r,length))
    def node(p,layer):
        return (p.x,p.y,layer)
    for t in b.GetTracks():
        if isinstance(t,k.PCB_VIA):add(node(t.GetPosition(),k.F_Cu),node(t.GetPosition(),k.B_Cu),0,0)
        else:
            a=t.GetStart();c=t.GetEnd();length=math.hypot((a.x-c.x)/1e6,(a.y-c.y)/1e6)
            add(node(a,t.GetLayer()),node(c,t.GetLayer()),.00001724*length/(.035*t.GetWidth()/1e6),length)
    fps={f.GetReference():f for f in b.GetFootprints()}
    for f in fps.values():
        for p in f.Pads():
            if p.GetNetname():add(node(p.GetPosition(),k.F_Cu),node(p.GetPosition(),k.B_Cu),0,0)
    def route(a,c):
        pq=[(0.,0.,a)];visited=set()
        while pq:
            res,length,at=heappop(pq)
            if at==c:return res,length
            if at in visited:continue
            visited.add(at)
            for dst,rr,ll in graph[at]:
                if dst not in visited:heappush(pq,(res+rr,length+ll,dst))
        raise ValueError((a,c))
    sheet=[]
    for g,count in [(1,8),(2,9)]:
        for pin in range(1,count+1):
            p=fps['W'+str(g)].FindPadByNumber(str(pin))
            t=fps['TB'+str(g)].FindPadByNumber(str(pin))
            r,length=route(node(p.GetPosition(),k.F_Cu),node(t.GetPosition(),k.F_Cu))
            sheet.append([p.GetNetname().lstrip('/'),round(length,2),round(r,4)])
    with (S/'verification/Copper-path-estimates.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['channel','shortest_copper_path_mm','estimated_socket_to_terminal_ohm']);w.writerows(sheet)
