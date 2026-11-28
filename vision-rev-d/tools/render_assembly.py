from pathlib import Path
import sys,numpy as np,ctypes,tempfile,subprocess
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D.parent/'tools'))
from read_step_components import components
parts=[]
def col(n,b):
 if n=='Cartridge':return (.37,.59,.37)
 if n=='FR4' or n=='shield_FR4':return (.17,.38,.28)
 if n.startswith('encl_'):return (.52,.57,.52) if ('Screw' in n or 'Nut' in n) else (.26,.39,.32)
 if n=='MOD1':
    if b.xlen>21 and b.ylen>21:return (.16,.24,.20)
    if b.zmax<24:return (.65,.67,.65)
    return (.14,.15,.15) if b.xlen+b.ylen>2 else (.65,.64,.53)
 if n.startswith(('TB','AUX','W','H','J','MH','shield_X')):
    if b.xlen<2.1 and b.ylen<2.5:return (.81,.69,.43)
    return (.16,.44,.27) if n.startswith('TB') else (.11,.16,.17)
 return (.36,.43,.33)

tmp=tempfile.TemporaryDirectory()
renderer=Path(tmp.name)/'raster.so'
subprocess.run(['c++','-O3','-shared','-fPIC',str(Path(__file__).with_name('render_mesh.cpp')),'-o',str(renderer)],check=True)
lib=ctypes.CDLL(str(renderer))
ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
bg=(247,246,239)
def render(w,h,dz,direct):
 direct=np.array(direct);direct/=np.linalg.norm(direct);right=np.cross([0,0,1.],direct);right/=np.linalg.norm(right);up=np.cross(direct,right);basis=np.stack([right,-up,direct],1)
 p=[]
 for n,c,t in parts:
    move=dz if n in ('MOD1','MH8','MH9','Cartridge','AUX2') else 0
    p.append((n,c,t,(t+[0,0,move])@basis))
 lo=np.min([v.reshape(-1,3).min(0)[:2] for n,c,t,v in p],0);hi=np.max([v.reshape(-1,3).max(0)[:2] for n,c,t,v in p],0)
 scale=min((w-24)/(hi[0]-lo[0]),(h-24)/(hi[1]-lo[1]))
 out=np.full((h*2,w*2,3),bg,np.uint8);depth=np.full((h*2,w*2),-1e9,np.float32)
 for n,c,t,v in p:
    v[:,:,:2]=2*((v[:,:,:2]-(lo+hi)/2)*scale+np.array([w/2,h/2]))
    dirn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);dirn/=np.maximum(1.e-9,np.linalg.norm(dirn,axis=1))[:,None];shade=.65+.35*np.maximum(0,dirn@[-.45,-.40,.82])
    rgb=np.ascontiguousarray(np.clip(shade[:,None]*np.array(c)*255,0,255).astype(np.uint8))
    v=np.ascontiguousarray(v.astype(np.float32));lib.draw(w*2,h*2,len(t),ptr(v),ptr(rgb),ptr(depth),ptr(out))
 return Image.fromarray(out).resize((w,h),Image.Resampling.LANCZOS)
im=Image.new('RGB',(1750,740),bg);d=ImageDraw.Draw(im)
def label(x,y,t,sz,b=False):d.text((x,y),t,font=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-'+('Bold' if b else 'Regular')+'.ttf',sz),fill='#193c30')
label(42,22,'GREEN SHOE GARAGE   /   NICLA VISION',20,True);label(1580,22,'REV D',21,True);d.line((42,64,1708,64),fill='#adc0ad',width=2)
label(40,80,'Vision and cartridge plug in together',48,True)
for i,(dz,title) in enumerate([(0,'Fully seated'),(20,'Lifted 20 mm')]):
 offset=34+i*857
 im.paste(render(825,420,dz,[-.76,.68,.73]),(offset,175))
 label(offset+8,607,title,31,True)
 label(offset+8,658,'Two main socket rows and one 18-contact auxiliary socket.' if not dz else 'The module-side wiring travels with the cartridge.',21)
label(42,704,'Nominal STEP assembly. Flexible leads and solder fillets are omitted.',17)
im.save(D/'docs/Vision-D-seated-and-lifted.png',optimize=True)
