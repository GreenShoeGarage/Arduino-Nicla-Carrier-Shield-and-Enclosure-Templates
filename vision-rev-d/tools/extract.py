"""Read pad positions and drill sizes from the extracted native projects."""
import sys,json,zipfile,tempfile
from pathlib import Path
import pcbnew as k
D=Path(__file__).resolve().parents[1]
def pos(v):return [round(v.x/1e6,5),round(v.y/1e6,5)]
for title in ['Vision-Carrier-D','Vision-Cartridge-D','Shield-Blank','Shield-Prototype']:
    root=D.parent if title.startswith('Shield') else D
    with tempfile.TemporaryDirectory() as d:
        z=zipfile.ZipFile(root/'downloads'/title/(title+'-KiCad-Flux.zip'));z.extractall(d);b=k.LoadBoard(str(Path(d)/(title+'.kicad_pcb')))
        data={'pads':{},'vias':[],'edge':[]}
        for f in b.GetFootprints():
            for j,p in enumerate(f.Pads()):
                key=f.GetReference()+'.'+(p.GetNumber() or 'island'+str(j))
                data['pads'][key]={'xy':pos(p.GetPosition()),'net':p.GetNetname().lstrip('/'),'drill':p.GetDrillSize().x/1e6,'plated':p.GetAttribute()!=k.PAD_ATTRIB_NPTH}
        for t in b.GetTracks():
            if isinstance(t,k.PCB_VIA):data['vias'].append([*pos(t.GetPosition()),t.GetDrillValue()/1e6])
        for e in b.GetDrawings():
            if e.GetLayer()==k.Edge_Cuts:data['edge'].append([pos(e.GetStart()),pos(e.GetEnd())])
    (D/'verification'/(title+'-geometry.json')).write_text(json.dumps(data,separators=(',',':')))
