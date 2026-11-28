#!/usr/bin/python3
"""Generate the six native KiCad projects. Requires KiCad 9 pcbnew and standard footprints."""
import pcbnew as k
import hashlib,uuid,json,shutil,sys,csv,math,re
from pathlib import Path
from layout import *
from contacts import contacts,csvout
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'gsg/nicla/revC/'+s))
def form(s):return str(round(s,5))
def vec(x,y):return k.VECTOR2I(k.FromMM(x),k.FromMM(y))
def effects(sz=1.27,hide=False):
    return f'(effects (font (size {sz} {sz}))'+(' (hide yes)' if hide else '')+')'
def symdef(n,embedded):
    name='Row'+str(n)
    title='GSG:'+name if embedded else name
    pins='\n'.join(f'(pin passive line (at 5.08 {-2.54*i:.2f} 180) (length 2.54) (name "~" {effects(1)}) (number "{i+1}" {effects(1)}))' for i in range(n))
    return f'''(symbol "{title}" (pin_names (offset 0) hide) (in_bom yes)(on_board yes)
        (property "Reference" "J" (at 0 5.08 0) {effects()})
        (property "Value" "{name}" (at 0 2.54 0) {effects()})
        (symbol "{name}_0_1"(rectangle (start -2.54 1.27)(end 2.54 {-2.54*(n-1)-1.27:.2f})(stroke(width 0.254)(type default))(fill(type background))))
        (symbol "{name}_1_1" {pins}))'''
def make_mod(folder,kind,n):
    name=f'{kind}_{n:02}';f=folder/(name+'.kicad_mod')
    if f.exists():return name
    if kind=='Terminal':
        src=next(Path('/usr/share/kicad/footprints/TerminalBlock_Phoenix.pretty').glob(f'*MPT-0,5-{n}-2.54*'))
        t=src.read_text().replace('(footprint "'+src.stem+'"','(footprint "'+name+'"',1)
        # Local envelope STEP is generated with the project, one source per footprint.
        t=re.sub(r'\$\{KICAD9_3DMODEL_DIR\}/[^"]+\.step',r'${KIPRJMOD}/models/'+name+'.step',t)
        f.write_text(t);return name
    if kind=='Dock':
        # The electrical row is numbered in Nicla order; isolated outer tails are unnumbered.
        off=-2.54 if n==8 else 2.54
        coords=[(2.54*i,0,str(i+1)) for i in range(n)]+[(2.54*i,off,'') for i in range(n)]
    elif kind=='Grid':
        coords=[(x-GRID_ORIGIN[0],y-GRID_ORIGIN[1],'') for x,y in grid(n // GRID_ROWS)]
    elif kind=='Mount':coords=[(0,0,'')]
    else:coords=[(2.54*i,0,str(i+1)) for i in range(n)]
    pads=[];art=[]
    for x,y,i in coords:
        drill=3.2 if kind=='Mount' else (0.9 if kind in ('Grid','Land','Wire') else 1)
        dia=3.2 if kind=='Mount' else (1.6 if kind in ('Grid','Land','Wire') else 1.7)
        shape='rect' if i=='1' else 'circle'
        pads.append(f'(pad "{i}" {"np_thru_hole" if kind=="Mount" else "thru_hole"} {shape} (at {form(x)} {form(y)}) (size {dia} {dia}) (drill {drill}) (layers "*.Cu" "*.Mask"))')
    if kind in ('Male','Socket','Post','Dock'):
        for layer,half,lw in [('F.Fab',1.27,.1),('F.CrtYd',1.52,.05)]:
            lo=min(0,off) if kind=='Dock' else 0;hi=max(0,off) if kind=='Dock' else 0
            art.append(f'(fp_rect (start {-half} {lo-half})(end {form((n-1)*2.54+half)} {hi+half})(stroke(width {lw})(type default))(fill none)(layer "{layer}"))')
        art.append(f'(model "${{KIPRJMOD}}/models/{name}.step"(offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 0)))')
    else:
        # Define a courtyard around the pads (one contiguous field for the grid).
        x0=min(c[0] for c in coords);x1=max(c[0] for c in coords);y0=min(c[1] for c in coords);y1=max(c[1] for c in coords);m=1.85 if kind=='Mount' else .99
        art.append(f'(fp_rect(start {form(x0-m)} {form(y0-m)})(end {form(x1+m)} {form(y1+m)})(stroke(width 0.05)(type default))(fill none)(layer "F.CrtYd"))')
    f.write_text(f'''(footprint "{name}" (version 20241229)(generator "pcbnew")(layer "F.Cu")
        (property "Reference" "REF**"(at 0 -2.6)(layer "F.SilkS"){effects(1,True)})
        (property "Value" "{name}"(at 0 2.6)(layer "F.Fab"){effects(1,True)})
        (attr {"board_only exclude_from_pos_files exclude_from_bom" if kind in ('Grid','Mount') else 'through_hole'})
        {' '.join(art)} {' '.join(pads)})''');return name
def board(model):
    compact = model in ('s1-prototype', 's1-blank')
    if compact:
        model = model.removeprefix('s1-')
    shield=model in ('prototype','blank')
    title=('Shield-'+model.title()) if shield else 'Carrier-'+NAMES[model].replace(' ','-')
    project_root = ROOT
    if compact:
        title = 'S1-' + title
        project_root = ROOT / 'compact-shields'
    path=project_root/'hardware'/title;fpdir=path/'GSG.pretty';fpdir.mkdir(parents=True,exist_ok=True)
    path.joinpath('models').mkdir(exist_ok=True)
    b=k.BOARD(); ids={};info=[];root=uid(title);nets={}
    def silk(txt,x,y,size=.85,angle=0,layer=k.F_SilkS):
        t=k.PCB_TEXT(b);t.SetText(txt);t.SetTextSize(vec(size,size));t.SetTextThickness(k.FromMM(.15));t.SetTextAngle(k.EDA_ANGLE(angle,k.DEGREES_T));t.SetPosition(vec(x,y));t.SetLayer(layer);t.SetMirrored(layer==k.B_SilkS);b.Add(t)
    def piece(ref,kind,n,xy,angle,chs=None,back=False,value=None):
        name=make_mod(fpdir,kind,n)
        fp=k.FootprintLoad(str(fpdir),name);fp.SetFPID(k.LIB_ID('GSG',name));fp.SetReference(ref);fp.SetValue(value or name);fp.Reference().SetVisible(False);fp.Value().SetVisible(False)
        fp.SetPosition(vec(*xy))
        b.Add(fp)
        if back:fp.Flip(vec(*xy),k.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(angle)
        if chs is not None:
            fp.SetPath(k.KIID_PATH('/'+uid(title+'/'+ref)))
            for p in fp.Pads():
                if not p.GetNumber():continue
                ch=chs[int(p.GetNumber())-1]
                if ch not in nets:
                    net=k.NETINFO_ITEM(b,'/'+ch);b.Add(net);nets[ch]=net
                p.SetNet(nets[ch])
            info.append((ref,kind,n,chs,name,value or name))
        return {int(p.GetNumber()):tuple(k.ToMM(q) for q in (p.GetPosition().x,p.GetPosition().y)) for p in fp.Pads() if p.GetNumber()}
    def trace(ch,a,z,layer):
        if vec(*a)==vec(*z):return
        tr=k.PCB_TRACK(b);tr.SetStart(vec(*a));tr.SetEnd(vec(*z));tr.SetWidth(k.FromMM(.25));tr.SetLayer(layer);tr.SetNet(nets[ch]);b.Add(tr)
    def via(ch,x,y):
        v=k.PCB_VIA(b);v.SetPosition(vec(x,y));v.SetWidth(k.F_Cu,k.FromMM(.65));v.SetDrill(k.FromMM(.30));v.SetNet(nets[ch]);b.Add(v)
    outline=SHIELD if shield else CARRIER
    if compact:
        # The common S1 carrier's east edge is at x=63.50 mm.
        outline = [(33.90,39.25),(62.10,39.25),(62.10,70.75),(33.90,70.75)]
    for a,z in zip(outline,outline[1:]+outline[:1]):
        e=k.PCB_SHAPE();e.SetShape(k.SHAPE_T_SEGMENT);e.SetStart(vec(*a));e.SetEnd(vec(*z));e.SetWidth(k.FromMM(.05));e.SetLayer(k.Edge_Cuts);b.Add(e)
    rows=contacts(model) if not shield else []
    banks = {b: BANKS[b] for b in ('A', 'B')} if compact else BANKS
    for idx,(bank,(n,x0,north)) in enumerate(banks.items(),1):
        channels=[bank+str(i) for i in range(1,n+1)]
        cs=channels if shield else [ch+'_'+next(r['signal'] for r in rows if r['channel']==ch) for ch in channels]
        o=180 if north else 0;sy=41 if north else 69
        if shield:
            # Flip exchanges local X. KiCad resets the footprint angle in SetOrientationDegrees.
            sx=piece('X'+str(idx),'Socket',n,(x0,sy),o,cs,True,value='SSW underside')
            py=43.95 if north else 66.05
            pp=piece('P'+str(idx),'Land',n,(x0,py),o,cs,value='Top solder pads')
            for i,ch in enumerate(cs,1):
                assert abs(sx[i][0]-lane(bank,i))<1e-4,(sx[i],bank,i)
                trace(ch,sx[i],pp[i],k.F_Cu);silk(ch,lane(bank,i),42.45 if north else 67.55,.84)
        else:
            ty=30 if north else 80; jy=36.7 if north else 72.65
            tp=piece('TB'+str(idx),'Terminal',n,(x0,ty),o,cs,value='MPT screw terminal')
            jp=piece('J'+str(idx),'Male',n,(x0,jy),o,cs,value='Male jumper')
            hp=piece('H'+str(idx),'Male',n,(x0,sy),o,cs,value='Shield male')
            if bank in 'AB':
                xx=7.38 if bank=='A' else 27.7
                wp=piece('W'+str(idx),'Dock',n,(xx,post(1)),90,cs,value='W1 keyed female Nicla J1' if bank=='A' else 'W2 female Nicla J2')
            else:wp=piece('W'+str(idx),'Wire',n,(x0,53.30 if north else 55.84),o,cs,value='Harness solder lands')
            for i,ch in enumerate(cs,1):
                xx=lane(bank,i);yy=post(i);assert all(abs(v[i][0]-xx)<1e-4 for v in [tp,jp,hp])
                trace(ch,tp[i],jp[i],k.F_Cu);trace(ch,jp[i],hp[i],k.F_Cu)
                if bank=='A':
                    spine=-2.05+.70*(i-1);cy=78.70-.66*(i-1)
                    trace(ch,wp[i],(6.11,yy+1.27),k.F_Cu);trace(ch,(6.11,yy+1.27),(spine,yy+1.27),k.F_Cu);via(ch,spine,yy+1.27)
                    trace(ch,(spine,yy+1.27),(spine,cy),k.B_Cu);trace(ch,(spine,cy),(xx,cy),k.B_Cu)
                    via(ch,xx,cy);trace(ch,(xx,cy),hp[i],k.F_Cu)
                elif bank=='B':
                    trace(ch,wp[i],(28.97,yy+1.27),k.B_Cu);trace(ch,(28.97,yy+1.27),(31.51,yy+1.27),k.B_Cu);trace(ch,(31.51,yy+1.27),(32.78,yy),k.B_Cu);trace(ch,(32.78,yy),(xx,yy),k.B_Cu);via(ch,xx,yy);trace(ch,(xx,yy),hp[i],k.F_Cu)
                else:trace(ch,wp[i],hp[i],k.F_Cu)
                sig=ch.split('_',1)[1]
                # The outside edge ID serves the terminal and the ID between H/J serves the jumper.
                silk(bank+str(i),xx,34.55 if north else 75.45,.82)
                silk(bank+str(i),xx,38.80 if north else 71.20,.82)
                silk(sig,xx,47.3 if north else 61.25,.82,90,k.B_SilkS)
    if shield:
        if compact:
            silk('S1', 59.4, 41.0, .9)
            for n in (8, 9):
                filename = f'Socket_{n:02}.step'
                shutil.copyfile(ROOT/'hardware'/'Shield-Blank'/'models'/filename, path/'models'/filename)
        else:
            silk('NICLA / C',96.4,41.3,.92)
        columns = 11 if compact else GRID_COLS
        if model=='prototype':piece('G1','Grid',columns*GRID_ROWS,GRID_ORIGIN,0)
    else:
        module_model='Nicla-'+MODELS[model]
        shell=json.loads((ROOT/'reference/arduino-step-envelopes-mm.json').read_text());mount_z=13.37-shell[model]['Board'][2]
        md=f'''(footprint "{module_model}"(version 20241229)(generator "pcbnew")(layer "F.Cu")(attr board_only exclude_from_pos_files exclude_from_bom)
            (property "Reference" "MOD**"(at 0 0)(layer "F.SilkS"){effects(1,True)})
            (property "Value" "{module_model}"(at 0 0)(layer "F.Fab"){effects(1,True)})
            (model "${{KIPRJMOD}}/models/{module_model}.step"(offset(xyz 0 0 {mount_z:.5f}))(scale(xyz 1 1 1))(rotate(xyz 0 0 0))))'''
        (fpdir/(module_model+'.kicad_mod')).write_text(md)
        f=k.FootprintLoad(str(fpdir),module_model);f.SetFPID(k.LIB_ID('GSG',module_model));f.SetReference('MOD1');f.SetPosition(vec(*MODULE));f.Reference().SetVisible(False);b.Add(f)
        for number in (8,9):
            # Separate removable bodies make the module/connector assembly explicit in STEP.
            name=f'ModuleMale_{number:02}'
            mod=f'(footprint "{name}"(version 20241229)(generator "pcbnew")(layer "F.Cu")(attr board_only exclude_from_pos_files exclude_from_bom)(model "${{KIPRJMOD}}/models/{name}.step"(offset(xyz 0 0 8.53))(scale(xyz 1 1 1))(rotate(xyz 0 0 0))))'
            (fpdir/(name+'.kicad_mod')).write_text(mod)
            part=k.FootprintLoad(str(fpdir),name);part.SetFPID(k.LIB_ID('GSG',name));part.SetReference('MH'+str(number));part.SetPosition(vec(*MODULE));part.Reference().SetVisible(False);part.Value().SetVisible(False);b.Add(part)
        for j,xy in enumerate(HOLES):piece('M'+str(j+1),'Mount',1,xy,0)
        silk('NICLA '+NAMES[model].upper(),20.8,73.6,1.05)
        silk(MODELS[model]+' / REV C',20.8,76.0,.85)
        silk('GREEN SHOE GARAGE',44.5,58,.85)
        silk('J2.1',33.15,post(1),.81);silk('J2.9',33.15,post(9),.81)
        silk('J1.1',5.4,68,.81)
    k.SaveBoard(str(path/(title+'.kicad_pcb')),b)
    # Logical design. All long parallel pin rows use explicitly named one-contact nets.
    ns=sorted({x[2] for x in info});(path/'GSG.kicad_sym').write_text('(kicad_symbol_lib(version 20241209)(generator kicad_symbol_editor)\n'+'\n'.join(symdef(n,False) for n in ns)+')')
    (path/'fp-lib-table').write_text('(fp_lib_table(version 7)(lib(name "GSG")(type "KiCad")(uri "${KIPRJMOD}/GSG.pretty")(options "")(descr "Project footprints")))\n')
    (path/'sym-lib-table').write_text('(sym_lib_table(version 7)(lib(name "GSG")(type "KiCad")(uri "${KIPRJMOD}/GSG.kicad_sym")(options "")(descr "Passive interfaces")))\n')
    revision = 'S1.0' if compact else 'C'
    sch=[f'(kicad_sch(version 20250114)(generator eeschema)(uuid {root})(paper "A3")(title_block(title "{title}")(rev "{revision}")(company "Green Shoe Garage"))(lib_symbols '+''.join(symdef(n,True) for n in ns)+')']
    def annotation(txt,x,y,size):return f'(text "{txt}"(at {x} {y} 0)(effects(font(size {size} {size}))(justify left))(uuid {uid(title+txt)}))'
    sch.append(annotation('GREEN SHOE GARAGE  /  '+title,18,18,3.8));sch.append(annotation('Independent physical contacts. Read the model pin map before applying power.',18,26,1.6))
    for ref,kind,n,cs,foot,value in info:
        group=int(re.search(r'\d+',ref).group());role=re.match(r'[A-Z]+',ref).group()
        x=25.4+({'W':0,'J':1,'TB':2,'H':3,'X':0,'P':1}[role])*88.9
        y=43.18+(group-1)*41.91
        props=''.join(f'(property "{p}" "{v}" (at {form(x)} {form(y+off)} 0){effects(1.22,hidden)})' for p,v,off,hidden in [('Reference',ref,-5.08,False),('Value',value,-2.54,False),('Footprint','GSG:'+foot,0,True)])
        pins=''.join(f'(pin "{i+1}"(uuid {uid(title+ref+str(i))}))' for i in range(n))
        sch.append(f'(symbol(lib_id "GSG:Row{n}")(at {form(x)} {form(y)} 0)(unit 1)(in_bom yes)(on_board yes)(dnp no)(uuid {uid(title+"/"+ref)}){props}{pins}(instances(project "{title}"(path "/{root}"(reference "{ref}")(unit 1)))))')
        for i,ch in enumerate(cs):
            yy=form(y+i*2.54);x1=form(x+5.08);x2=form(x+12.7)
            sch.append(f'(wire(pts(xy {x1} {yy})(xy {x2} {yy}))(stroke(width 0)(type default))(uuid {uid(title+ref+ch+"wire")}))')
            sch.append(f'(label "{ch}"(at {x2} {yy} 0)(effects(font(size 1.30 1.30))(justify left bottom))(uuid {uid(title+ref+ch+"label")}))')
    sch.append('(sheet_instances(path "/"(page "1"))))');(path/(title+'.kicad_sch')).write_text('\n'.join(sch))
    pro=json.loads(Path('/usr/share/kicad/template/kicad.kicad_pro').read_text());pro['meta']['filename']=title+'.kicad_pro';pro['sheets']=[[root,'Root']]
    pro['board']['design_settings']['rules'].update(min_clearance=.18,min_track_width=.25,min_through_hole_diameter=.3,min_via_annular_width=.15,min_copper_edge_clearance=.45,min_hole_to_hole=.25,min_text_height=.8,min_text_thickness=.12,min_silk_clearance=.1)
    (path/(title+'.kicad_pro')).write_text(json.dumps(pro,indent=2))
    bom=[]
    for ref,kind,n,cs,foot,value in info:
        mpn={'Dock':f'SSW-1{n:02}-01-G-D','Male':f'TSW-1{n:02}-07-G-S','Socket':f'SSW-1{n:02}-01-G-S','Terminal':{8:'1725711',9:'1725724',10:'1725737',12:'1725753'}[n],'Post':'8021','Wire':'integral plated hole','Land':'integral plated hole'}[kind]
        bom.append(dict(ref=ref,qty=n if kind=='Post' else 1,part=mpn,manufacturer='Samtec' if kind in ('Dock','Socket','Male') else ('Phoenix Contact' if kind=='Terminal' else ('Belden' if kind=='Post' else '')),description=value,side='bottom' if kind=='Socket' else 'top',footprint=foot))
    if not shield:bom.append(dict(ref='MOD1',qty=1,part=MODELS[model],manufacturer='Arduino',description='Nicla '+NAMES[model],side='top',footprint='Removable Nicla with MH8 and MH9 mating headers'))
    if not shield:
        for ref,qty,mpn,detail in [('MH8',1,'TSW-108-07-G-D','Module J1 plus outer mechanical code row'),('MH9',1,'TSW-109-07-G-S','Module J2'),('PK',3,'PK-01-06','Six polarizers per wheel; install fourteen keys in W1 and W2')]:
            bom.append(dict(ref=ref,qty=qty,part=mpn,manufacturer='Samtec',description=detail,side='module underside' if ref!='PK' else 'carrier top',footprint='See Socket-Assembly.md'))
    csvout(path/'BOM.csv',bom)
    if compact:
        bom_path = path/'BOM.csv'
        bom_path.write_bytes(bom_path.read_bytes().replace(b'\r\n', b'\n'))
    print(title,flush=True)
if __name__=='__main__':
    for model in sys.argv[1:] or [*MODELS,'prototype','blank']:board(model)
