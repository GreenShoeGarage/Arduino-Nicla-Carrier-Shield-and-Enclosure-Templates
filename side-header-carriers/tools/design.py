"""Build each model-specific two-layer side-header carrier with the family's checked A/B routing."""
from pathlib import Path
import csv
import json
import shutil
import sys
import tempfile
import pcbnew as k

from config import S as VARIANT, R as FAMILY, name as TITLE, model, sku, stem, display
OLD='Carrier-'+stem
PROFILE = [(25.2,26),(62.5,26),(63.5,27),(63.5,83),(62.5,84),(7,84),
           (7,79.65),(-3.1,79.65),(-3.1,43.5),(9.2,43.5),(9.2,70.6),(25.2,70.6)]
MOUNTS = [(15.5,81),(29.6,31.4),(60,48),(60,64.5)]
sys.path.insert(0,str(FAMILY/'tools'))
import build_boards as family_board
from layout import lane

def side_schematic(raw):
    raw = raw.replace(OLD, TITLE).replace('(rev "C")','(rev "S1")')
    raw = raw.replace('(paper "A3")','(paper "A4")')
    # Place the original pin-centred symbols, wires and labels on a compact A4 sheet.
    import re
    # Preserve all symbol-library local coordinates. Only schematic instances use sheet coordinates.
    start=raw.index('(text "GREEN SHOE GARAGE')
    a,b=raw[:start],raw[start:]
    def adjust(m):
        x,y=map(float,(m[2],m[3]))
        col=min(range(4),key=lambda i:abs(x-(25.4+88.9*i)))
        return '('+m[1]+' '+format(x-col*25.4,'.3f')+' '+format(y+(22.86 if y>=79.0 else 0),'.3f')
    b=re.sub(r'\((at|xy) (-?[\d.]+) (-?[\d.]+)',adjust,b)
    b=b.replace('Independent physical contacts. Read the model pin map before applying power.',
                'J1 and J2 side rows only. W = Nicla socket, J = jumper, TB = screw terminal, H = shield header.')
    return a+b

def build():
    src=FAMILY/'hardware'/OLD
    dst=VARIANT/'hardware'/TITLE
    dst.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        stage=Path(tmp)
        (stage/'reference').mkdir()
        shutil.copyfile(FAMILY/'reference/arduino-step-envelopes-mm.json',stage/'reference/arduino-step-envelopes-mm.json')
        family_board.ROOT=stage
        family_board.BANKS={b:v for b,v in family_board.BANKS.items() if b in ('A','B')}
        family_board.HOLES=MOUNTS
        family_board.CARRIER=PROFILE
        family_board.board(model)
        output=stage/'hardware'/OLD
        b=k.LoadBoard(str(output/(OLD+'.kicad_pcb')))
        for obj in b.GetDrawings():
            if obj.GetClass()=='PCB_TEXT' and obj.GetText()==sku+' / REV C':
                obj.SetText(sku+' / S1')
        def label(text,x,y,size=.84,angle=0):
            obj=k.PCB_TEXT(b);obj.SetText(text);obj.SetTextSize(family_board.vec(size,size))
            obj.SetTextThickness(k.FromMM(.14));obj.SetPosition(family_board.vec(x,y))
            obj.SetTextAngle(k.EDA_ANGLE(angle,k.DEGREES_T));obj.SetLayer(k.F_SilkS);b.Add(obj)
        env=model=='sense-env'
        a_signals=('P201 P012 P103 P101 P100 P102 P013 P014' if env else 'LPIO0 NC CS COPI CIPO SCLK ADC2 ADC1').split()
        b_signals=('P101 P100 TX RX RST GND 3V3 NC IN' if env else 'SDA SCL TX RX LPIO3 GND VIO NC VIN').split()
        for bank,signals in [('A',a_signals),('B',b_signals)]:
            for i,signal in enumerate(signals,1):label(signal,lane(bank,i),64.2 if bank=='A' else 45.1,.84,90)
        label('SIDE HEADERS',44.5,55)
        tb=k.TITLE_BLOCK();tb.SetTitle('Nicla '+display+' | side headers');tb.SetRevision('S1');tb.SetCompany('Green Shoe Garage');b.SetTitleBlock(tb)
        k.SaveBoard(str(dst/(TITLE+'.kicad_pcb')),b)
        pro=json.loads((output/(OLD+'.kicad_pro')).read_text())
        pro['meta']['filename']=TITLE+'.kicad_pro'
        (dst/(TITLE+'.kicad_pro')).write_text(json.dumps(pro,indent=2)+'\n')
        (dst/(TITLE+'.kicad_sch')).write_text(side_schematic((output/(OLD+'.kicad_sch')).read_text()))
        for name in ['BOM.csv','fp-lib-table','sym-lib-table','GSG.kicad_sym']:shutil.copyfile(output/name,dst/name)
        shutil.copytree(output/'GSG.pretty',dst/'GSG.pretty',dirs_exist_ok=True)
        (dst/'models').mkdir(exist_ok=True)
        for fp in (dst/'GSG.pretty').glob('*.kicad_mod'):
            import re
            for model_file in re.findall(r'models/([^"]+\.step)',fp.read_text()):
                shutil.copyfile(src/'models'/model_file,dst/'models'/model_file)
        shutil.copyfile(src/'KiCad-Library-License.txt',dst/'KiCad-Library-License.txt')
    with (FAMILY/'docs/pinmaps'/(model+'.csv')).open() as f:
        rows=[r for r in csv.DictReader(f) if r['channel'] and r['channel'][0] in 'AB']
    assert len(rows)==17
    with (VARIANT/'docs/Side-header-pin-map.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
    (VARIANT/'verification/Profile.json').write_text(json.dumps({'profile':PROFILE,'mounts':MOUNTS},indent=2)+'\n')

if __name__=='__main__':build()
