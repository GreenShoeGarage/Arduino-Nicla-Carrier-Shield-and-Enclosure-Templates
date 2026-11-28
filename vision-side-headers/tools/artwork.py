"""Plot both faces from the fabrication ZIP and check soldermask and silkscreen polarity."""
from pathlib import Path
import json,math,sys
from zipfile import ZipFile
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageOps
S=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(S.parent/'vision-rev-d/tools'))
from cam import decode,drills
N='Vision-Side-Headers';ss=32
def font(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-'+('Bold' if bold else 'Regular')+'.ttf',size)
with ZipFile(S/'downloads'/N/(N+'-OSH-Park.zip')) as z:
    raw={Path(n).suffix:z.read(n) for n in z.namelist() if not n.endswith('.drl')}
    hits={}
    for n in z.namelist():
        if n.endswith('.drl'):hits.update(drills(z.read(n)))
geom=json.loads((S/'verification'/(N+'-geometry.json')).read_text())
outline=json.loads((S/'verification/Profile.json').read_text())['profile']
xmin,ymin=-4.6,24.5
sz=(round(69.6*ss),round(61*ss))
def pos(q):
    return round((q[0]-xmin)*ss),round((-q[1]-ymin)*ss)
def layer(ext):
    seed=raw[ext].decode()
    pre,sep,remaining=seed.partition('%LPC*%')
    aperture='\n'.join(i for i in seed.splitlines() if i.startswith('%ADD'))
    img=Image.new('L',sz);dr=ImageDraw.Draw(img)
    def paint(film,colour):
        for typ,*args in decode(film.encode()):
            if typ=='poly':dr.polygon([pos(q) for q in args[0]],fill=colour);continue
            ap,*pt=args
            if typ=='flash':
                x,y=pos(pt[0]);rx=ap[1]*ss/2;ry=ap[-1]*ss/2
                (dr.rectangle if ap[0]=='R' else dr.ellipse)((x-rx,y-ry,x+rx,y+ry),fill=colour)
            else:
                assert ap[0]=='C'
                w=ap[1]*ss;a,b=map(pos,pt)
                dr.line((a,b),fill=colour,width=max(1,round(w)))
                for x,y in (a,b):dr.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=colour)
    paint(pre,255)
    if sep:
        clear,again,tail=remaining.partition('%LPD*%')
        assert again and not any(l.startswith(('X','Y')) for l in tail.splitlines())
        paint(aperture+'\n'+clear,0)
    return img
outline_mask=Image.new('L',sz);ImageDraw.Draw(outline_mask).polygon([pos((x,-y)) for x,y in outline],fill=255)
cups={s:layer(s) for s in ['.gtl','.gbl','.gts','.gbs','.gto','.gbo']}
results={}
for side,copper,mask,silk in [('top','.gtl','.gts','.gto'),('bottom','.gbl','.gbs','.gbo')]:
    assert all(cups[mask].getpixel(pos((v['xy'][0],-v['xy'][1])))>0 for v in geom['pads'].values())
    overlap=ImageChops.multiply(cups[mask],cups[silk]).getbbox();assert overlap is None,overlap
    canvas=Image.new('RGB',sz,'#f7f5ec');canvas.paste('#1b3932',mask=outline_mask)
    canvas.paste('#f4a584' if side=='top' else '#8ac6ed',mask=cups[copper])
    canvas.paste('#f0cc80',mask=ImageChops.multiply(cups[copper],cups[mask]))
    canvas.paste('#f0f1e6',mask=cups[silk])
    paint=ImageDraw.Draw(canvas)
    for (x,y),v in hits.items():
        cx,cy=pos((x,-y));rad=v*ss/2
        paint.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),fill='#f7f5ec' if v==3.2 else '#182b28')
    if side=='bottom':canvas=ImageOps.mirror(canvas)
    canvas.thumbnail((1250,1060),Image.Resampling.LANCZOS)
    sheet=Image.new('RGB',(1400,canvas.height+233),'#f7f5ec');draw=ImageDraw.Draw(sheet)
    def text(x,y,t,n,b=False):draw.text((x,y),t,fill='#1d4437',font=font(n,b))
    text(60,26,'GREEN SHOE GARAGE   /   NICLA VISION',22,True)
    text(1225,26,'S1   /   2L',22,True);draw.line((60,70,1340,70),fill='#a9b7a5',width=2)
    text(58,82,'Side-header carrier',55,True)
    text(864,105,'Component side' if side=='top' else 'Underside · viewed from below',25)
    sheet.paste(canvas,((1400-canvas.width)//2,170))
    text(65,183+canvas.height,'66.6 × 58.0 mm     •     Gerber copper, mask and legend with Excellon drills',22)
    sheet.save(S/'docs'/('Layout-'+side+'.png'),optimize=True)
    results[side]={'all_pad_centres_open':len(geom['pads']),'silkscreen_on_open_mask_pixels':0,'resolution_mm':1/ss}
(S/'verification/Mask-and-silk.json').write_text(json.dumps(results,indent=2)+'\n')
