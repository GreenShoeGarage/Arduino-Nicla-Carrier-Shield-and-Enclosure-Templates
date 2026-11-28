"""Independently flood-fill exported copper at 32 pixels/mm and unite islands only at plated Excellon hits."""
from pathlib import Path
from zipfile import ZipFile
from collections import Counter,defaultdict
from PIL import Image,ImageDraw
import re,json,math,csv
import numpy as np
from scipy.ndimage import label
from xml.etree import ElementTree as ET
D=Path(__file__).resolve().parents[1];scale=32
def decode(raw):
    aps={};ap=None;mode=1;reg=None;cursor=(0.,0.);features=[]
    for ln in raw.decode().splitlines():
        if ln.startswith('%ADD'):
            m=re.fullmatch(r'%ADD(\d+)([CR]),([\d.X]+)\*%',ln);assert m,ln
            aps[int(m[1])]=(m[2],*[float(v) for v in m[3].split('X')]);continue
        if ln in ['G01*','G02*','G03*']:mode=int(ln[1:3]);continue
        if ln=='G36*':reg=[];continue
        if ln=='G37*':assert reg;features.append(('poly',reg));reg=None;continue
        if ln.startswith('D') and ln[1:-1].isdigit():ap=int(ln[1:-1]);continue
        if ln.startswith('%LP'):assert ln=='%LPD*%',ln
        if not ln.startswith(('X','Y','I','J')):continue
        m=re.search(r'D0([123])\*$',ln);assert m,ln
        fields={k:int(v)/1e6 for k,v in re.findall(r'([XYIJ])(-?\d+)',ln)}
        target=(fields.get('X',cursor[0]),fields.get('Y',cursor[1]));d=m[1]
        if d=='2':
            if reg is not None:reg.append(target)
        elif d=='3':features.append(('flash',aps[ap],target))
        elif mode==1:
            if reg is None:features.append(('line',aps[ap],cursor,target))
            else:reg.append(target)
        else:
            assert reg is not None
            cx=cursor[0]+fields.get('I',0);cy=cursor[1]+fields.get('J',0)
            start=math.atan2(cursor[1]-cy,cursor[0]-cx);end=math.atan2(target[1]-cy,target[0]-cx);r=math.dist((cx,cy),cursor)
            sweep=-((start-end)%(2*math.pi)) if mode==2 else ((end-start)%(2*math.pi))
            reg.extend([(cx+r*math.cos(t),cy+r*math.sin(t)) for t in np.linspace(start,start+sweep,12)[1:]])
        cursor=target
    return features
def drills(content):
    sizes={};tool=None;out={}
    for line in content.decode().splitlines():
        q=re.fullmatch(r'T(\d+)C([\d.]+)',line)
        if q:sizes[int(q[1])]=float(q[2])
        q=re.fullmatch(r'T(\d+)',line)
        if q:tool=int(q[1])
        q=re.fullmatch(r'X([-\d.]+)Y([-\d.]+)',line)
        if q:out[round(float(q[1]),4),round(-float(q[2]),4)]=sizes[tool]
    return out
def verify(n):
    root=D;zpath=root/'downloads'/n/(n+'-OSH-Park.zip')
    data=json.loads((D/'verification'/(n+'-geometry.json')).read_text());pads=data['pads']
    allxy=np.array([pt for seg in data['edge'] for pt in seg]);lo=allxy.min(0)-2;hi=allxy.max(0)+2
    w,h=np.ceil((hi-lo)*scale).astype(int)
    def pixel(x,y):return round((x-lo[0])*scale),round((y-lo[1])*scale)
    def pt(xy):return pixel(xy[0],-xy[1])
    bitmaps=[];parent={}
    def group(a):
        b=a
        while b in parent:b=parent[b]
        if a!=b:parent[a]=b
        return b
    with ZipFile(zpath) as z:
        assert z.testzip() is None;byext={Path(p).suffix:p for p in z.namelist()}
        layers=['.gtl','.g1','.g2','.gbl'] if n=='Vision-Carrier-D' else ['.gtl','.gbl']
        for ext in layers:
            geom=decode(z.read(byext[ext])); im=Image.new('1',(w,h));p=ImageDraw.Draw(im)
            for op,*args in geom:
                if op=='poly':p.polygon([pt(a) for a in args[0]],fill=1);continue
                ap,*pts=args
                if op=='flash':
                    x,y=pt(pts[0]);rw=ap[1]/2*scale;rh=ap[-1]/2*scale
                    (p.ellipse if ap[0]=='C' else p.rectangle)((x-rw,y-rh,x+rw,y+rh),fill=1)
                else:
                    assert ap[0]=='C';a,b=map(pt,pts);size=ap[1]*scale;p.line((a,b),fill=1,width=round(size))
                    for x,y in [a,b]:p.ellipse((x-size/2,y-size/2,x+size/2,y+size/2),fill=1)
            bitmaps.append(label(np.asarray(im))[0])
        a={};hits={}
        for name in z.namelist():
            if not name.endswith('.drl'):continue
            for xy,dia in drills(z.read(name)).items():hits[xy]=(round(dia,4),'NPTH' not in name)
        expected={tuple(p['xy']):(p['drill'],p['plated']) for p in pads.values()}
        expected.update({(x,y):(d,True) for x,y,d in data['vias']})
        assert hits==expected,(n,set(hits.items())^set(expected.items()))
        def aligned(x,y):
            px,py=pixel(x,y)
            return [(i,int(f[py,px])) for i,f in enumerate(bitmaps) if f[py,px]>0]
        for xy,(_,plated) in hits.items():
            if not plated:continue
            ids=aligned(*xy);assert {a[0] for a in ids}==set(range(len(layers))),(xy,ids)
            for other in ids[1:]:
                a=group(other);b=group(ids[0])
                if a!=b:parent[a]=b
        expected_nets=defaultdict(set);recovered=defaultdict(set)
        bypad={}
        for k,pad in pads.items():
            if not pad['plated']:continue
            root=group(aligned(*pad['xy'])[0]);net=pad['net'] or k
            expected_nets[net].add(root);recovered[root].add(net);bypad[k]=root
        assert all(len(v)==1 for v in recovered.values()),[v for v in recovered.values() if len(v)>1]
        assert all(len(v)==1 for v in expected_nets.values()),[k for k,v in expected_nets.items() if len(v)>1]
        edge=[it for it in decode(z.read(byext['.gm1'])) if it[0]=='line']
        canon=lambda pair:frozenset((round(x,4),round(y,4)) for x,y in pair)
        assert {canon(((a[0],-a[1]),(b[0],-b[1]))) for _,_,a,b in edge}=={canon(e) for e in data['edge']}
        schematic=ET.parse(D/'verification'/n/'netlist.xml')
        actual={p:k['net'] for p,k in pads.items() if k['net']}
        expected_sch={node.get('ref')+'.'+node.get('pin'):net.get('name').lstrip('/') for net in schematic.findall('.//nets/net') for node in net.findall('node')}
        assert actual==expected_sch
    return {'board':n,'physical_nets_with_names':len(set(actual.values())),'plated_drills':sum(x[1] for x in hits.values()),'nonplated_drills':sum(not x[1] for x in hits.values()),'checked_copper_layers':layers,'resolution_mm':1/scale,'result':'PASS'},bypad
def check_all():
    r={};matrix=[]
    for n in ['Vision-Carrier-D','Vision-Cartridge-D']:
     status,r[n]=verify(n);(D/'verification'/n/'CAM.json').write_text(json.dumps(status,indent=2));print(status,flush=True)
    # This list is intentionally independent of the placement generator. It lists the 18 physical module pickups in socket order.
    native=[('J2','P'+str(i)) for i in range(1,8)]+[('J3','1'),('J3','2')]+[('J4',str(i)) for i in range(1,4)]+[('J5',str(i)) for i in range(1,6)]+[('TP','+3V3')]
    bankcols=['C'+str(i) for i in range(1,8)]+['D'+str(i) for i in range(1,11)]+['E1']
    shoe,carrier=[json.loads((D/'verification'/(n+'-geometry.json')).read_text())['pads'] for n in ['Vision-Cartridge-D','Vision-Carrier-D']]
    shields=[json.loads((D/'verification'/(s+'-geometry.json')).read_text())['pads'] for s in ['Shield-Blank','Shield-Prototype']]
    for row in csv.DictReader((D/'docs/Vision-Rev-D-pin-map.csv').open()):
     ch=row['channel']
     if not ch:continue
     c=r['Vision-Carrier-D'];s=r['Vision-Cartridge-D']
     endpoints=[row[q] for q in ['carrier_pad','jumper','terminal','stack_male']]
     if ch in bankcols:
        i=bankcols.index(ch)+1;assert (row['host_connector'],row['host_pin'])==native[i-1]
        a='AUX1.'+str(i);b='AUX2.'+str(i);l='L1.'+str(i)
        assert carrier[a]['xy']==shoe[b]['xy'] and s[b]==s[l];endpoints.append(a)
        assert row['aux_carrier_socket']==a and row['cartridge_plug']==b and row['cartridge_landing']==l
        typ='AUX on cartridge'
     elif ch[0] in 'AB':typ='main socket (NC)' if row['signal']=='NC' else 'main socket'
     else:
        typ='reserved, no module pickup' if ch=='C8' else 'spare, no module pickup'
        assert not any(c.get('AUX1.'+str(i))==c[endpoints[0]] for i in range(1,19))
     assert len({c[p] for p in endpoints})==1 and carrier[endpoints[0]]['net']==ch+'_'+row['signal']
     for sh in shields:
        u,v=sh[row['shield_underside']],sh[row['shield_top']]
        assert u['net']==v['net']==ch and u['xy']==carrier[row['stack_male']]['xy']
     matrix.append(dict(bank=ch,signal=row['signal'],source=typ,module_contact=row['host_connector']+'.'+row['host_pin'],carrier=' / '.join(endpoints),shield=row['shield_top'],status='PASS'))
    with (D/'verification/End-to-end.csv').open('w',newline='') as f:
     w=csv.DictWriter(f,fieldnames=matrix[0]);w.writeheader();w.writerows(matrix)
    print('Verified',len(matrix),'physical bank positions, including',len(native),'auxiliary positions.')

if __name__=='__main__':
    check_all()
