"""Generate Rev D Vision projects from the checked-in Rev C family carrier. KiCad 9 pcbnew."""
from pathlib import Path
import sys,shutil,re,uuid,json,csv
import pcbnew as k
D=Path(__file__).resolve().parents[1];ROOT=D.parent
sys.path.insert(0,str(ROOT/'tools'))
from build_boards import symdef,effects,vec,form
SRC=ROOT/'hardware/Carrier-Vision'
CARRIER='Vision-Carrier-D';SHOE='Vision-Cartridge-D'
ROWS=list(csv.DictReader((ROOT/'docs/pinmaps/vision.csv').open()))
ROWS={r['channel']:r for r in ROWS if r['channel']}
# Alternate the two header rows as viewed from above; both fully assembled boards share this XY datum.
CHANNELS=['C1','C2','C3','C4','C5','C6','C7','D1','D2','D3','D4','D5','D6','D7','D8','D9','D10','E1']
NETS=[ch+'_'+ROWS[ch]['signal'] for ch in CHANNELS]
ORIGIN=(4.55,30.45)
CARRIER_EDGES=[[(25.2,26),(94.3,26),(94.3,35.1),(102,35.1),(105.7,37.9),(105.7,43),(100.45,43),(100.45,53.2),(105.7,53.2),(105.7,83.3),(105,84),(7,84),(7,79.65),(-3.1,79.65),(-3.1,43.5),(4.90,43.5),(4.90,36.0),(2.55,34.3),(2.55,28.6),(25.2,28.6)],[(9.2,40.8),(25.2,40.8),(25.2,70.6),(9.2,70.6)]]
SHOE_EDGES=[[(2.25,24.4),(31.2,24.4),(31.2,66.2),(26.50,66.2),(26.50,34.5),(2.25,34.5)]]
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'gsg/nicla/vision-d/'+s))
def pads_for(ref):
    return [(i+1,round((i//2)*2.54,4),(2.30 if ref=='L1' else 2.54)*(i%2)) for i in range(18)]
def outline(b,loops):
    assert not any(d.GetLayer()==k.Edge_Cuts for d in b.GetDrawings())
    for loop in loops:
        for a,e in zip(loop,loop[1:]+loop[:1]):
            p=k.PCB_SHAPE(b);p.SetShape(k.SHAPE_T_SEGMENT);p.SetStart(vec(*a));p.SetEnd(vec(*e));p.SetWidth(k.FromMM(.05));p.SetLayer(k.Edge_Cuts);b.Add(p)
def silk(b,t,x,y,sz=.78,back=False,a=0):
    p=k.PCB_TEXT(b);p.SetText(t);p.SetTextSize(vec(sz,sz));p.SetTextThickness(k.FromMM(.14));p.SetTextAngle(k.EDA_ANGLE(a,k.DEGREES_T));p.SetPosition(vec(x,y));p.SetLayer(k.B_SilkS if back else k.F_SilkS);p.SetMirrored(back);b.Add(p)
def library_fp(src,board,ref,foot,points,origin,name,side='front',model=None,no_id=False):
    fpdir=src/'GSG.pretty';fpdir.mkdir(exist_ok=True)
    pads=[]
    for num,x,y in points:
        # Local x reverses on the underside. Both drawings therefore agree in final assembly XY.
        xx=-x if side=='back' else x
        size=1.35 if ref=='CL1' else (1.4 if ref=='L1' else 1.66);drill=.80 if ref=='L1' else 1.00
        shape='rect' if num==1 else 'circle'
        pads.append(f'(pad "{num or ""}" thru_hole {shape} (at {xx:.4f} {y:.4f}) (size {size} {size}) (drill {drill}) (layers "*.Cu" "*.Mask"))')
    extras=''
    if ref in ('AUX1','AUX2'):
        left,right=(-21.84,1.52) if side=='back' else (-1.52,21.84)
        for layer,t in [('F.Fab',.10),('F.CrtYd',.05)]:
            m=.19 if layer=='F.CrtYd' else 0
            extras+=f'(fp_rect (start {left-m} {-1.27-m}) (end {right+m} {3.81+m})(stroke(width {t})(type default))(fill none)(layer "{layer}"))'
    modeltext='(model "${KIPRJMOD}/models/'+model+'.step"(offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 0)))' if model else ''
    f=fpdir/(foot+'.kicad_mod')
    f.write_text(f'(footprint "{foot}"(version 20241229)(generator "pcbnew")(layer "F.Cu")(attr '+('board_only exclude_from_pos_files exclude_from_bom' if no_id else 'through_hole')+')'+extras+'\n'.join(pads)+modeltext+')')
    fp=k.FootprintLoad(str(fpdir),foot);fp.SetFPID(k.LIB_ID('GSG',foot));fp.SetReference(ref);fp.SetValue(name);fp.Reference().SetVisible(False);fp.Value().SetVisible(False);fp.SetPosition(vec(*origin));board.Add(fp)
    if side=='back':
        fp.Flip(vec(*origin),k.FLIP_DIRECTION_LEFT_RIGHT)
        # Normalize local axes so exported pad 1 and sequential positions register with the socket.
        if len(list(fp.Pads()))>1:
            first=fp.FindPadByNumber('3');desired=vec(origin[0]+2.54,origin[1])
            if first and first.GetPosition()!=desired:fp.SetOrientationDegrees(fp.GetOrientationDegrees()+180)
    if not no_id:fp.SetPath(k.KIID_PATH('/'+uid(src.name+'/'+ref)))
    return fp
def link(b,f):
    for p in f.Pads():
        n=int(p.GetNumber());label='/'+NETS[n-1];net=b.FindNet(label)
        if not net:net=k.NETINFO_ITEM(b,label);b.Add(net)
        p.SetNet(net)
def symbol(title,ref,foot,name,x,y,root):
    props=''.join(f'(property "{q}" "{v}"(at {form(x)} {form(y+off)} 0){effects(1.15,h)})' for q,v,off,h in [('Reference',ref,-5.08,False),('Value',name,-2.54,False),('Footprint','GSG:'+foot,0,True)])
    pins=''.join(f'(pin "{i}" (uuid {uid(title+ref+str(i))}))' for i in range(1,19))
    sym=f'(symbol(lib_id "GSG:Row18")(at {form(x)} {form(y)} 0)(unit 1)(in_bom yes)(on_board yes)(dnp no)(uuid {uid(title+"/"+ref)}){props}{pins}(instances(project "{title}"(path "/{root}"(reference "{ref}")(unit 1)))))'
    for i,name in enumerate(NETS):
        Y=form(y+i*2.54);x1=form(x+5.08);x2=form(x+12.7)
        sym+=f'(wire(pts(xy {x1} {Y})(xy {x2} {Y}))(stroke(width 0)(type default))(uuid {uid(title+ref+name+"w")}))(label "{name}"(at {x2} {Y} 0)(effects(font(size 1.25 1.25))(justify left bottom))(uuid {uid(title+ref+name+"l")}))'
    return sym
def file_set(title):
    src=D/'hardware'/title;src.mkdir(exist_ok=True);(src/'models').mkdir(exist_ok=True)
    for n in ['fp-lib-table','sym-lib-table','KiCad-Library-License.txt']:shutil.copyfile(SRC/n,src/n)
    p=json.loads((SRC/'Carrier-Vision.kicad_pro').read_text());p['meta']['filename']=title+'.kicad_pro'
    if title==CARRIER:p['board']['design_settings']['rules']['min_copper_edge_clearance']=.45
    if title==SHOE:p['sheets']=[[uid(title),'Root']]
    (src/(title+'.kicad_pro')).write_text(json.dumps(p,indent=2))
    return src
def build():
    src=file_set(CARRIER)
    shutil.copytree(SRC/'GSG.pretty',src/'GSG.pretty',dirs_exist_ok=True);shutil.copytree(SRC/'models',src/'models',dirs_exist_ok=True)
    lib=(SRC/'GSG.kicad_sym').read_text().rstrip();(src/'GSG.kicad_sym').write_text(lib[:-1]+symdef(18,False)+')')
    template=(SRC/'Carrier-Vision.kicad_pcb').read_text()
    template=re.sub(r'\n\t\(gr_line\n(?:(?!\n\t\)).)*?\(layer "Edge.Cuts"\)(?:(?!\n\t\)).)*?\n\t\)', '', template,flags=re.S)
    base=src/(CARRIER+'.kicad_pcb');base.write_text(template)
    b=k.LoadBoard(str(base));outline(b,CARRIER_EDGES);b.SetCopperLayerCount(4)
    for item in b.GetDrawings():
        if item.GetClass()=='PCB_TEXT' and 'REV C' in item.GetText():item.SetText(item.GetText().replace('REV C','REV D'))
    for ref in ['W3','W4','W5']:next(f for f in b.GetFootprints() if f.GetReference()==ref).SetValue('Auxiliary bank test lands')
    name='SSW-109-01-G-D';foot='VisionAuxSocket'
    f=library_fp(src,b,'AUX1',foot,pads_for('AUX1'),ORIGIN,name,model='AuxSocket18');link(b,f)
    silk(b,'AUX1',15.0,35.88,.86);silk(b,'1',3.15,30.45,.82);silk(b,'18',24.87,35.45,.82)
    sch=(SRC/'Carrier-Vision.kicad_sch').read_text().replace('(lib_symbols ','(lib_symbols '+symdef(18,True),1).replace('(project "Carrier-Vision"','(project "'+CARRIER+'"').replace('(rev "C")','(rev "D")').replace('"Harness solder lands"','"Auxiliary bank test lands"').replace('(title "Carrier-Vision")','(title "Vision-Carrier-D")')
    root=re.search(r'\(uuid ([^)]*)\)',sch).group(1)
    sch=sch.replace('(sheet_instances',symbol(CARRIER,'AUX1',foot,name,345.44,43.18,root)+'(sheet_instances')
    (src/(CARRIER+'.kicad_sch')).write_text(sch);k.SaveBoard(str(src/(CARRIER+'.kicad_pcb')),b)
    src=file_set(SHOE);bb=k.BOARD();outline(bb,SHOE_EDGES)
    (src/'GSG.kicad_sym').write_text('(kicad_symbol_lib(version 20241209)(generator kicad_symbol_editor)'+symdef(18,False)+')')
    male=library_fp(src,bb,'AUX2','VisionAuxPlug',pads_for('AUX2'),ORIGIN,'TSW-109-07-G-D',side='back',model='AuxPlug18');link(bb,male)
    term=library_fp(src,bb,'L1','ModuleBondLands',pads_for('L1'),(4.55,25.65),'Permanent module lead terminations');link(bb,term)
    for p in male.Pads():
        i=int(p.GetNumber())-1;x,y=p.GetPosition();sx,sy=ORIGIN;assert abs(k.ToMM(x)-(sx+i//2*2.54))<1e-5 and abs(k.ToMM(y)-(sy+i%2*2.54))<1e-5,(i,k.ToMM(x),k.ToMM(y))
    library_fp(src,bb,'CL1','VisionJ2Anchor',[(None,0,-i*2.54) for i in range(9)],(27.70,64.73),'J2 signal-post capture lands',no_id=True)
    # These plated islands solder to their own J2 posts. No two posts are joined on the cartridge.
    for i in range(18):
        pin=i+1;ch=NETS[i];x=ORIGIN[0]+i//2*2.54;y=ORIGIN[1]+i%2*2.54;desty=25.65+i%2*2.3
        # Escape to a lane between adjacent columns before passing any other contact.
        offset=1.27
        pts=[(x,y),(x+offset,y-offset),(x+offset,desty+offset),(x,desty)]
        for a,c in zip(pts,pts[1:]):
            t=k.PCB_TRACK(bb);t.SetStart(vec(*a));t.SetEnd(vec(*c));t.SetWidth(k.FromMM(.25));t.SetNet(bb.FindNet('/'+ch));t.SetLayer(k.B_Cu if i%2 else k.F_Cu);bb.Add(t)
    silk(bb,'VISION D',29.65,50,.82,False,90)
    for t,x,y in [('1',3.03,25.52),('2',3.03,27.95),('17',26.6,25.65),('18',26.6,27.95)]:silk(bb,t,x,y,.83)
    root=uid(SHOE)
    sch=f'(kicad_sch(version 20250114)(generator eeschema)(uuid {root})(paper "A4")(title_block(title "Vision auxiliary cartridge")(rev "D")(company "Green Shoe Garage"))(lib_symbols '+symdef(18,True)+')'
    sch+=symbol(SHOE,'AUX2','VisionAuxPlug','TSW-109-07-G-D',132.08,43.18,root)+symbol(SHOE,'L1','ModuleBondLands','Permanent module lead terminations',45.72,43.18,root)+'(sheet_instances(path "/"(page "1"))))'
    (src/(SHOE+'.kicad_sch')).write_text(sch);k.SaveBoard(str(src/(SHOE+'.kicad_pcb')),bb)
if __name__=='__main__':build()
