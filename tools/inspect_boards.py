#!/usr/bin/python3
"""Read the archived PCB, recover actual pad centres and audit socket registration and schematic endpoints."""
import tempfile,zipfile,json,csv,re,xml.etree.ElementTree as ET
from pathlib import Path
import pcbnew as k
from layout import ROOT
def mm(v):return round(k.ToMM(v),5)
def collect(f):
    with tempfile.TemporaryDirectory() as d:
        with zipfile.ZipFile(f) as z:z.extractall(d)
        p=next(Path(d).glob('*.kicad_pcb')); b=k.LoadBoard(str(p))
        pads={};edge=[];obstacles=[]
        for fp in b.GetFootprints():
            ref=fp.GetReference()
            for j,a in enumerate(fp.Pads()):
                q=a.GetPosition();diam=a.GetDrillSize().x;net=a.GetNetname().lstrip('/')
                key=ref+'.'+(a.GetNumber() or ('key'+str(j+1) if ref in ('W1','W2') else str(j+1)))
                pads[key]=dict(x=mm(q.x),y=mm(q.y),dia=mm(diam),net=net,back=fp.GetLayer()==k.B_Cu)
                box=a.GetBoundingBox()
                obstacles.append([mm(box.GetLeft()),mm(box.GetTop()),mm(box.GetRight()),mm(box.GetBottom())])
        for a in b.GetDrawings():
            if a.GetLayer()==k.Edge_Cuts:edge.append([[mm(a.GetStart().x),mm(a.GetStart().y)],[mm(a.GetEnd().x),mm(a.GetEnd().y)]])
            if a.GetLayer() in (k.F_SilkS,k.B_SilkS):
                bb=a.GetBoundingBox();obstacles.append([mm(bb.GetLeft()),mm(bb.GetTop()),mm(bb.GetRight()),mm(bb.GetBottom())])
        vias=[]
        for t in b.GetTracks():
            if isinstance(t,k.PCB_VIA):q=t.GetPosition();vias.append([mm(q.x),mm(q.y),mm(t.GetDrillValue())])
            else:
                bb=t.GetBoundingBox();obstacles.append([mm(bb.GetLeft()),mm(bb.GetTop()),mm(bb.GetRight()),mm(bb.GetBottom())])
        return {'pads':pads,'edge':edge,'vias':vias,'obstacles':obstacles}
def max_blank(data):
    # Axis-aligned clearance around bounding boxes of all fabricated pad/track/legend features, both faces.
    rect=(34.4,39.75,103.85,70.25);obs=[(x-.25,y-.25,X+.25,Y+.25) for x,y,X,Y in data['obstacles']]
    xs=sorted({rect[0],rect[2],*[x for box in obs for x in (box[0],box[2]) if rect[0]<x<rect[2]]})
    best=(0,None)
    for j,x in enumerate(xs):
        for X in xs[j+1:]:
            blocks=sorted((max(y,rect[1]),min(Y,rect[3])) for a,y,b,Y in obs if a<X-1e-7 and b>x+1e-7 and y<rect[3] and Y>rect[1])
            y=rect[1]
            for bot,top in blocks+[(rect[3],rect[3])]:
                if (X-x)*(bot-y)>best[0]:best=((X-x)*(bot-y),[x,y,X,bot])
                y=max(y,top)
    return [round(x,4) for x in best[1]]
def main():
    data={p.parent.name:collect(p) for p in sorted((ROOT/'downloads').glob('*/*-KiCad-Flux.zip'))}
    site=ROOT/'verification';shields=['Shield-Prototype','Shield-Blank']
    for board,d in data.items():
        proof=site/board
        (proof/'pad-centres.json').write_text(json.dumps({k:v for k,v in d.items() if k!='obstacles'},separators=(',',':')))
        sch=ET.parse(proof/'netlist.xml')
        for net in sch.findall('.//nets/net'):
            for node in net.findall('node'):
                row=d['pads'][node.get('ref')+'.'+node.get('pin')]
                assert row['net']==net.get('name').lstrip('/'),(board,row,net.attrib)
    for stem,board in [('sense-me','Carrier-Sense-ME'),('vision','Carrier-Vision'),('voice','Carrier-Voice'),('sense-env','Carrier-Sense-Env')]:
        p=data[board]['pads']; checks=[]
        for r in csv.DictReader((ROOT/'docs/pinmaps'/(stem+'.csv')).open()):
            if not r['channel']:continue
            pos=[p[r[c]] for c in ['carrier_pad','jumper','terminal','stack_male']];assert {a['net'] for a in pos}=={r['channel']+'_'+r['signal']}
            b,i=r['channel'][0],int(r['channel'][1:])
            if b in 'AB':
                # Arduino STEP in-plane datum and independently dimensioned 20.32 mm row separation.
                assert (pos[0]['x'],pos[0]['y'])==(7.38 if b=='A' else 27.7,round(64.73-(i-1)*2.54,5))
            for shield in shields:
                sp=data[shield]['pads'];a=sp[r['shield_underside']];z=sp[r['shield_top']]
                assert a['back'] and not z['back'] and a['net']==z['net']==r['channel']
                assert (a['x'],a['y'])==(pos[-1]['x'],pos[-1]['y'])
            checks.append(r['channel']+' '+r['signal']+' '+r['carrier_pad']+' -> '+r['jumper']+' -> '+r['terminal']+' -> '+r['stack_male']+' = '+r['shield_underside']+' -> '+r['shield_top'])
        (site/board/'contact-audit.txt').write_text('Schematic net names, four PCB endpoints, underside face, and XY coordinates of both shield mates verified.\n'+'\n'.join(checks)+'\n')
    box=max_blank(data['Shield-Blank']);print('Blank box:',box,'size',box[2]-box[0],box[3]-box[1])
    (site/'shield-workspace.json').write_text(json.dumps({'blank_mm_top_view':box,'size_mm':[round(box[2]-box[0],4),round(box[3]-box[1],4)],'grid_holes':sum(k.startswith('G1.') for k in data['Shield-Prototype']['pads']),'edge_margin_mm':.5,'feature_margin_mm':.25},indent=2))
if __name__=='__main__':main()
