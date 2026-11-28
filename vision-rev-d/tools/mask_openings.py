"""Read flash commands in the actual two solder mask films and compare to the native pad centres."""
import json
from cam import decode
from matplotlib.path import Path as Polygon
from pathlib import Path
from zipfile import ZipFile
D=Path(__file__).resolve().parents[1]
result={}
for board in ('Vision-Carrier-D','Vision-Cartridge-D'):
    geom=json.loads((D/'verification'/(board+'-geometry.json')).read_text())
    pads={tuple(p['xy']) for p in geom['pads'].values()}
    with ZipFile(D/'downloads'/board/(board+'-OSH-Park.zip')) as z:
        films={}
        for name in z.namelist():
            if not name.endswith(('.gts','.gbs')):continue
            film=decode(z.read(name))
            flash={op[2] for op in film if op[0]=='flash'}
            regions=[Polygon(op[1]) for op in film if op[0]=='poly']
            assert all(op[0] in ('poly','flash') for op in film)
            missing=[(x,y) for x,y in pads if (x,-y) not in flash and not any(g.contains_point((x,-y)) for g in regions)]
            assert not missing,(board,name,missing)
            films[Path(name).suffix]={'all_PCB_pad_centres_open':True,'pad_centres':len(pads),'total_openings':len(flash)+len(regions)}
    result[board]=films
(D/'verification/Mask-openings.json').write_text(json.dumps(result,indent=2)+'\n')
print(result)
