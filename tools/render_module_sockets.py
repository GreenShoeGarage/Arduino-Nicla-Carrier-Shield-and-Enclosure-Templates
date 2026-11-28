"""Draw the removable Nicla headers and their receiving sockets from released STEP geometry.

Run in the family repository with CadQuery, NumPy, Pillow, Open Sans and a C++ compiler.
Examples: python tools/render_module_sockets.py voice S1
          python tools/render_module_sockets.py vision D
"""
import argparse
import ctypes
from pathlib import Path
import subprocess
import tempfile

import cadquery as cq
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from read_step_components import components

ROOT = Path(__file__).resolve().parents[1]
MODELS = {'sense-me': 'Sense ME', 'vision': 'Vision', 'voice': 'Voice', 'sense-env': 'Sense Env'}
BACKGROUND = (248, 247, 240)
INK = '#193c36'
SOCKET_INK = '#204f65'
PIN_INK = '#8d5321'
MOVES_WITH_MODULE = {'MOD1', 'MH8', 'MH9', 'Cartridge', 'AUX2'}
FONTS = Path('/usr/share/fonts/truetype/open-sans')
SCALE = 2

def read_board(path, height):
    return {('Board' if 'PCB' in ref else n): s.translate((0, 0, height))
            for n, ref, s in components(path)}

def read_solid(path, height=0):
    return cq.importers.importStep(str(path)).val().translate((0, 0, height))

def assembly(model, revision):
    stem = MODELS[model].replace(' ', '-')
    common = ROOT/'mechanical'
    if revision == 'S1':
        vision = model == 'vision'
        folder = ROOT/'vision-side-headers' if vision else ROOT/'side-header-carriers'/model
        mechanical = folder/'mechanical'
        carrier = mechanical/(stem+'-Side-Headers.step')
        base = mechanical/('Base-shields.step' if vision else stem+'-Shield-Base.step')
        bezel = common/'Open-Bezel.step' if vision else mechanical/(stem+'-Shield-Bezel.step')
        compact_base = mechanical/('Base-compact.step' if vision else stem+'-Compact-Base.step')
        compact_bezel = mechanical/('Bezel-compact.step' if vision else stem+'-Compact-Bezel.step')
        compact = {'SmallBase': read_solid(compact_base), 'SmallBezel': read_solid(compact_bezel, 18.4)}
    else:
        folder = ROOT/'vision-rev-d' if revision == 'D' else ROOT
        carrier = folder/'mechanical/boards/Vision-Carrier-D.step' if revision == 'D' else common/'boards'/('Carrier-'+stem+'.step')
        base = common/'Base.step'
        bezel = folder/'mechanical/Vision-D-open-bezel.step' if revision == 'D' else common/'Open-Bezel.step'
        compact = {}
    host = read_board(carrier, 9)
    assert {'Board','MOD1','MH8','MH9','W1','W2'} <= host.keys(), list(host)
    if revision == 'D':
        cart = read_board(folder/'mechanical/boards/Vision-Cartridge-D.step', 21.75)
        host.update(Cartridge=cart['Board'], AUX2=cart['AUX2'])
        assert 'AUX1' in host
    enclosure = {'Base': read_solid(base), 'Bezel': read_solid(bezel, 18.4)}
    shield = {'Shield_'+k:v for k,v in read_board(common/'boards/Shield-Prototype.step', 21.74).items()}
    dest = folder/'docs' if revision!='C' else ROOT/'docs/previews'
    return host, enclosure, compact, shield, dest

def xyz_limits(shape):
    b = shape.BoundingBox()
    return np.array([b.xmin,b.ymin,b.zmin]), np.array([b.xmax,b.ymax,b.zmax])

def verify_dock(host):
    """Recover the 17 electrical pin axes from the male STEP and probe the carrier socket mouths."""
    tips = {}
    mouths = {}
    for ref,male,count in [('W1','MH8',8),('W2','MH9',9)]:
        socket = host[ref]
        housing = max(socket.Solids(),key=lambda s:s.Volume())
        top = xyz_limits(housing)[1][2]
        posts = []
        for shape in host[male].Solids():
            lo,hi = xyz_limits(shape)
            if np.allclose((hi-lo)[:2], [.64,.64], atol=.002):
                posts.append(((lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]))
        # W1's three longer outboard posts are mechanical keys.
        signal_x = max(p[0] for p in posts)
        signals = sorted((p for p in posts if abs(p[0]-signal_x)<.003),key=lambda p:p[1])
        assert len(signals)==count
        np.testing.assert_allclose(np.diff([p[1] for p in signals]),2.54,atol=.002)
        for x,y,tip in signals:
            for dx,inside in [(0,False),(.42,False),(.55,True)]:
                assert housing.isInside((x+dx,y,top-.14),1e-5)==inside, (ref,x,y,dx)
            assert 3.68<top-tip<6.35
        tips[ref]=np.array(signals)
        mouths[ref]=np.array([(x,y,top) for x,y,_ in signals])
    return tips,mouths

def mesh(ref,shape,model):
    triangles=[]; colors=[]
    for solid in shape.Solids():
        lo,hi=xyz_limits(solid);size=hi-lo
        verts,faces=solid.tessellate(.13,.23)
        if not faces:continue
        tri=np.asarray([v.toTuple() for v in verts],dtype=np.float32)[faces]
        normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        normal/=np.maximum(1.e-10,np.linalg.norm(normal,axis=1))[:,None]
        if ref in ('W1','W2','AUX1'):
            if min(size[:2])>2.2:
                # Open pockets have modeled floors and side walls. Shade those faces darker
                # than the socket rim so a through opening reads clearly in the orthographic view.
                color=np.tile([94.,132.,148.],(len(tri),1))
                mid=tri.mean(1); margin=.035
                interior=((mid[:,0]>lo[0]+margin)&(mid[:,0]<hi[0]-margin)&
                          (mid[:,1]>lo[1]+margin)&(mid[:,1]<hi[1]-margin)&(mid[:,2]<hi[2]-.03))
                color[interior]=[22.,37.,43.]
            elif abs(size[2]-2)<.025 and max(size[:2])<1.05:color=[238.,142.,64.]
            else:color=[179.,155.,103.]
        elif ref in ('MH8','MH9','AUX2'):
            color=[235.,183.,83.] if max(size[:2])<1.3 else [46.,48.,45.]
        elif ref in ('Board','Crop','Shield_Board','Cartridge'):
            color=[40.,106.,81.] if ref!='Cartridge' else [90.,143.,89.]
        elif ref in ('Base','Bezel','SmallBase','SmallBezel'):color=[109.,143.,120.]
        elif ref=='MOD1':
            color=[37.,108.,63.] if model=='sense-env' and min(size[:2])>20 else ([38.,47.,44.] if sum(size[:2])>2 else [173.,161.,127.])
        elif ref.startswith('TB'):
            color=[201.,175.,111.] if min(size[:2])<2 and max(size[:2])<2.8 else [48.,129.,78.]
        else:color=[216.,188.,123.] if max(size[:2])<2.5 else [49.,62.,61.]
        shade=.64+.36*np.maximum(0,normal@np.array([-.36,-.41,.83]))
        paint=np.clip(shade[:,None]*np.asarray(color),0,255).astype(np.uint8)
        triangles.append(tri);colors.append(paint)
    return np.ascontiguousarray(np.concatenate(triangles)),np.ascontiguousarray(np.concatenate(colors))

class Render:
    def __init__(self,lib,parts,direction,spec,width,height,screen_right=None,padding=12):
        forward=np.array(direction,dtype=float);forward/=np.linalg.norm(forward)
        right=np.asarray(screen_right,float) if screen_right is not None else np.cross([0,0,1.],forward)
        right/=np.linalg.norm(right)
        self.basis=np.stack([right,-np.cross(forward,right),forward],axis=1).astype(np.float32)
        projected=[]
        min_xy=np.full(2,np.inf);max_xy=-min_xy
        for name,dz in spec:
            tri,col=parts[name]
            pts=tri@self.basis+np.float32(dz)*self.basis[2]
            xy=pts[:,:,:2].reshape(-1,2)
            min_xy=np.minimum(min_xy,xy.min(0));max_xy=np.maximum(max_xy,xy.max(0))
            projected.append((pts,col))
        self.scale=min((width-2*padding)/(max_xy[0]-min_xy[0]),(height-2*padding)/(max_xy[1]-min_xy[1]))
        self.offset=np.array([width/2,height/2])-(min_xy+max_xy)/2*self.scale
        rgb=np.full((height*SCALE,width*SCALE,3),BACKGROUND,np.uint8)
        z=np.full(rgb.shape[:2],-1.e9,np.float32)
        ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
        for pts,color in projected:
            pts[:,:,:2]=(pts[:,:,:2]*self.scale+self.offset)*SCALE
            pts=np.ascontiguousarray(pts,np.float32)
            lib.draw(width*SCALE,height*SCALE,len(pts),ptr(pts),ptr(color),ptr(z),ptr(rgb))
        self.image=Image.fromarray(rgb).resize((width,height),Image.Resampling.LANCZOS)
    def pixel(self,point,origin):
        return tuple(np.rint((np.asarray(point)@self.basis)[:2]*self.scale+self.offset+origin).astype(int))

def text(d,xy,s,sz,bold=False,ink=INK,anchor=None):
    face=FONTS/('OpenSans-'+('Bold' if bold else 'Regular')+'.ttf')
    d.text(xy,s,font=ImageFont.truetype(str(face),sz),fill=ink,anchor=anchor)

def leader(d,point,side,label,color,section=(810,1753),dy=12):
    x,y=point; margin=section[0] if side=='left' else section[1]
    direction=1 if side=='left' else -1
    w=78 if label=='AUX1' else 61
    l,r=(margin,margin+w) if side=='left' else (margin-w,margin)
    yc=y+dy;end=r if side=='left' else l
    d.line([(end,yc),(end+direction*15,yc),(x,y)],fill=color,width=2)
    d.ellipse((x-4,y-4,x+4,y+4),fill=color,outline=BACKGROUND,width=1)
    d.rounded_rectangle((l,yc-17,r,yc+17),radius=4,fill=BACKGROUND,outline=color,width=2)
    text(d,((l+r)//2,yc),label,21,True,color,'mm')

def build(model,revision):
    host,enclosure,compact,shield,folder=assembly(model,revision)
    tips,mouths=verify_dock(host)
    clip=cq.Solid.makeBox(36.7,47,5,cq.Vector(-3.8,-76.5,8))
    crop=host['Board'].intersect(clip)
    assert crop.Volume()>20
    parts={n:mesh(n,s,model) for n,s in (host|enclosure|compact|shield|{'Crop':crop}).items()}
    moving=[n for n in host if n in MOVES_WITH_MODULE]
    fixed=[n for n in host if n not in MOVES_WITH_MODULE]
    detail=['Crop','W1','W2']+(['AUX1'] if revision=='D' else [])+moving
    with tempfile.TemporaryDirectory() as tmp:
        so=Path(tmp)/'raster.so'
        subprocess.run(['c++','-O3','-shared','-fPIC',str(ROOT/'vision-rev-d/tools/render_mesh.cpp'),'-o',str(so)],check=True)
        lib=ctypes.CDLL(str(so))
        sheet=Image.new('RGB',(1800,1175),BACKGROUND);d=ImageDraw.Draw(sheet)
        text(d,(39,19),'GREEN SHOE GARAGE   /   ARDUINO NICLA '+MODELS[model].upper(),22,True)
        text(d,(1761,20),'S1   /   SIDE HEADERS' if revision=='S1' else 'REV '+revision+'   /   AUXILIARY CARRIER',21,True,anchor='ra')
        d.line((39,61,1761,61),fill='#a7b8a9',width=2)
        text(d,(37,74),'How the Nicla plugs into the carrier',46,True)
        text(d,(38,157),'Exploded shield stack',29,True)
        text(d,(812,157),'Module and receiving sockets',29,True)
        text(d,(813,202),'The blue socket bodies stay soldered to the carrier PCB.',23)
        d.line((770,162,770,1122),fill='#cfd9cb',width=2)
        spec=[('Base',0)]+[(n,20) for n in fixed]+[(n,60 if revision=='D' else 53) for n in moving]+[(n,73) for n in shield]+[('Bezel',123)]
        ports=Render(lib,parts,[-.64,-1.00,.87],spec,707,610)
        sheet.paste(ports.image,(35,198))
        # Plate and sockets move together in the exploded stack. Display housing designators
        # independently of the shield header rows.
        for ref,side,dy in [('W1','left',-9),('W2','right',22)]:
            point=mouths[ref][0].copy();point[2]+=20
            leader(d,ports.pixel(point,np.array([35,198])),side,ref,SOCKET_INK,(47,730),dy)
        text(d,(41,819),'Base, carrier, removable Nicla, shield and bezel.',22)
        d.line((40,862,734,862),fill='#becabd',width=2)
        seated=[(n,0) for n in host]
        seated += [(n,0) for n in compact] if compact else [(n,0) for n in enclosure|shield]
        pic=Render(lib,parts,[-.80,-1.,.93],seated,332,213)
        sheet.paste(pic.image,(37,884))
        text(d,(391,923),'Fully seated',26,True)
        text(d,(391,968),'Male pins engage both',22)
        text(d,(391,999),'carrier socket rows.',22)
        lift=42. if revision=='D' else 29.
        spec=[(n,lift if n in moving else 0) for n in detail]
        close=Render(lib,parts,[-.47,-1.,.88],spec,705,492,padding=12)
        origin=np.array([927,247])
        sheet.paste(close.image,tuple(origin))
        for ref,side in [('W1','left'),('W2','right')]:
            q=mouths[ref][0].copy()
            leader(d,close.pixel(q,origin),side,ref,SOCKET_INK,dy=26 if ref=='W2' else 8)
            p=tips[ref][0].copy();p[2]+=lift+.4
            leader(d,close.pixel(p,origin),side,'J1' if ref=='W1' else 'J2',PIN_INK,dy=-15 if ref=='W1' else -29)
        if revision=='D':
            lo,hi=xyz_limits(host['AUX1'])
            leader(d,close.pixel([lo[0]+1.2,lo[1]+1.,hi[2]],origin),'left','AUX1',SOCKET_INK,dy=7)
        text(d,(814,753),'J1 and J2 are the male pins fitted to the Nicla underside.',22)
        text(d,(814,787),'The Rev D cartridge also mates to AUX1.' if revision=='D' else 'Only the module bay is shown in this enlarged view.',21)
        d.line((812,845,1757,845),fill='#becabd',width=2)
        text(d,(812,865),'Looking into the carrier sockets',26,True)
        for ref,n,x,width in [('W1',8,812,415),('W2',9,1280,468)]:
            face=Render(lib,parts,[0.,0.,1.],[(ref,0)],width,102,screen_right=[0.,1.,0.],padding=4)
            oy=924
            sheet.paste(face.image,(x,oy))
            # Pin 1 marks the first cavity of the inner electrical row, identified from male STEP.
            q=face.pixel(mouths[ref][0],np.array([x,oy]))
            dx,dy=q
            ring=9
            d.ellipse((dx-ring,dy-ring,dx+ring,dy+ring),outline='#f9f5df',width=2)
            text(d,(x,1040),ref+'   /   '+str(n)+' electrical positions',20,True,SOCKET_INK)
        text(d,(813,1091),'Ring = pin 1.  Amber = blocked key cavity.',20)
        d.line((39,1130,1761,1130),fill='#a7b8a9',width=2)
        text(d,(39,1140),'Geometry from the released STEP models. Exploded spacing is illustrative. Fasteners and wiring omitted.',17)
        filename=(MODELS[model].replace(' ','-')+'-Rev-C-socket-stack.png') if revision=='C' else 'Module-socket-stack.png'
        dest=folder/filename
        sheet.save(dest,optimize=True)
        # Keep earlier README links and downloaded update packages pointing at the corrected figures.
        if revision=='S1' and model!='vision':
            (folder/'Seated-and-exploded.png').write_bytes(dest.read_bytes())
        elif revision=='D':
            (folder/'Vision-D-seated-and-lifted.png').write_bytes(dest.read_bytes())
        elif revision=='C' and model=='vision':
            for filename in ('nicla-rev-c-removable-module.png','module-socket-detail.png'):
                (folder/filename).write_bytes(dest.read_bytes())
            for filename in ('nicla-rev-c-stack-exploded.jpg','stack-exploded.jpg'):
                sheet.save(folder/filename,quality=95,subsampling=0,optimize=True)
        print(revision,model,'W1=8 W2=9 registered STEP pin axes;',dest.name,flush=True)
        return dest

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model',choices=MODELS)
    parser.add_argument('revision',choices=['S1','C','D'])
    args=parser.parse_args()
    if args.revision=='D' and args.model!='vision':parser.error('Rev D is the Vision carrier.')
    build(args.model,args.revision)
