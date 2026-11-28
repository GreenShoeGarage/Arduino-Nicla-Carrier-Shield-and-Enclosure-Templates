"""Render the delivered STL meshes with the compact and shield bezels lifted for inspection."""
from pathlib import Path
import ctypes,subprocess,tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from config import R,S,stem,display
root=S/'mechanical'
camera=np.array([-.80,1.05,.83]);camera/=np.linalg.norm(camera)
right=np.cross([0.,0.,1.],camera);right/=np.linalg.norm(right)
up=np.cross(camera,right);basis=np.stack([right,-up,camera],axis=1)
bg=(247,246,239)
def render(cfg,drawer):
    layers=[]
    for item,dz,color in [('Base',0,[.22,.45,.36]),('Bezel',38,[.42,.61,.47])]:
        file=root/f'{stem}-{cfg}-{item}.stl';data=file.read_bytes()
        dt=np.dtype([('norm','<f4',(3,)),('vertices','<f4',(3,3)),('tag','<u2')])
        rec=np.frombuffer(data,offset=84,dtype=dt)
        tris=rec['vertices']+[0,0,dz]
        brightness=.74+.26*np.maximum(0,rec['norm']@[-.55,.41,.70])
        colors=np.ascontiguousarray(np.clip(brightness[:,None]*np.array(color)*255,0,255).astype(np.uint8))
        layers.append((tris@basis,colors))
    w,h=730,505
    lo=np.min([v.reshape(-1,3).min(0)[:2] for v,_ in layers],axis=0)
    hi=np.max([v.reshape(-1,3).max(0)[:2] for v,_ in layers],axis=0)
    scale=min((w-40)/(hi[0]-lo[0]),(h-24)/(hi[1]-lo[1]))
    img=np.full((2*h,2*w,3),bg,np.uint8);depth=np.full((2*h,2*w),-1e9,np.float32)
    ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
    for v,c in layers:
        v[:,:,:2]=2*((v[:,:,:2]-(lo+hi)/2)*scale+[w/2,h/2])
        v=np.ascontiguousarray(v.astype(np.float32))
        drawer(2*w,2*h,len(v),ptr(v),ptr(c),ptr(depth),ptr(img))
    return Image.fromarray(img).resize((w,h),Image.Resampling.LANCZOS)
with tempfile.TemporaryDirectory() as td:
    so=Path(td)/'raster.so'
    subprocess.run(['c++','-O3','-shared','-fPIC',str(R/'vision-rev-d/tools/render_mesh.cpp'),'-o',str(so)],check=True)
    draw=ctypes.CDLL(str(so)).draw
    im=Image.new('RGB',(1560,705),bg);p=ImageDraw.Draw(im)
    def text(x,y,t,sz,b=False):
        f=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-'+('Bold' if b else 'Regular')+'.ttf',sz)
        p.text((x,y),t,fill='#214534',font=f)
    text(40,18,'GREEN SHOE GARAGE   /   NICLA '+display.upper(),22,True);text(1400,18,'S1   /   PETG',20,True)
    p.line((40,55,1520,55),fill='#a3b4a2',width=2);text(40,68,'Printable base and removable bezel',40,True)
    for i,(cfg,t) in enumerate([('Compact','Compact carrier enclosure'),('Shield','Enclosure for either shared shield')]):
        x=30+765*i
        im.paste(render(cfg,draw),(x,128));text(x+10,639,t,27,True)
    im.save(S/'docs/Printable-enclosures.png',optimize=True)
