import json,sys
from build import *
path=D/'hardware'/CARRIER/(CARRIER+'.kicad_pcb');b=k.LoadBoard(str(path))
def pos(v):return [round(v.x/1e6,5),round(v.y/1e6,5)]
if sys.argv[1]=='export':
    data=dict(edges=CARRIER_EDGES,pads=[],tracks=[],vias=[],pairs={});fpts={f.GetReference():f for f in b.GetFootprints()}
    for f in fpts.values():
        for p in f.Pads():
            data['pads'].append([p.GetNetname()[1:],*pos(p.GetPosition()),*pos(p.GetSize()),'circle' if p.GetShape()==k.PAD_SHAPE_CIRCLE else 'other'])
    for t in b.GetTracks():
        net=t.GetNetname()[1:]
        if isinstance(t,k.PCB_VIA):data['vias'].append([net,pos(t.GetPosition()),t.GetWidth(k.F_Cu)/1e6])
        else:data['tracks'].append([net,0 if t.GetLayer()==k.F_Cu else 1,pos(t.GetStart()),pos(t.GetEnd()),t.GetWidth()/1e6])
    for i,ch in enumerate(CHANNELS):
        ref,pin=ROWS[ch]['carrier_pad'].split('.')
        data['pairs'][NETS[i]]=[pos(fpts['AUX1'].FindPadByNumber(str(i+1)).GetPosition()),pos(fpts[ref].FindPadByNumber(pin).GetPosition())]
    Path(sys.argv[2]).write_text(json.dumps(data));sys.exit()
for net,(ts,vs) in json.loads(Path(sys.argv[2]).read_text()).items():
    for _,ly,a,c,w in ts:
        tr=k.PCB_TRACK(b);tr.SetStart(vec(*a));tr.SetEnd(vec(*c));tr.SetWidth(k.FromMM(w));tr.SetLayer([k.F_Cu,k.B_Cu,k.In1_Cu,k.In2_Cu][ly]);tr.SetNet(b.FindNet('/'+net));b.Add(tr)
    for _,xy,dia in vs:
        v=k.PCB_VIA(b);v.SetPosition(vec(*xy));v.SetWidth(k.F_Cu,k.FromMM(dia));v.SetDrill(k.FromMM(.32));v.SetNet(b.FindNet('/'+net));b.Add(v)
k.SaveBoard(str(path),b)
