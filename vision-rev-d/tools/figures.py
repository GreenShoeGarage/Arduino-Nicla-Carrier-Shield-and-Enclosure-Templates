from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,math
D=Path(__file__).resolve().parents[1];doc=D/'docs'
ink='#153b31';muted='#446358';page='#f7f6ef';board='#142c2a';gold='#edc578'
colors={'F.Cu':'#ff9878','In1.Cu':'#c499e6','In2.Cu':'#77d6a0','B.Cu':'#74b7ff'}
def font(sz,bold=False):return ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-'+('Bold' if bold else 'Regular')+'.ttf',sz)
def txt(p,xy,s,size,bold=False,fill=ink,anchor='la'):p.text(xy,s,font=font(size,bold),fill=fill,anchor=anchor)
def plot(n,layer=None,focus=None,underside=False):
 data=json.loads((D/'verification'/(n+'-art.json')).read_text());car=n=='Vision-Carrier-D'
 w=2160 if car else 1400;mx=75;top=181;edge=data['edges'][0];xs,ys=zip(*edge);x0,x1=min(xs),max(xs);y0,y1=min(ys),max(ys);scale=min((w-2*mx)/(x1-x0),25)
 if not car:w=round((x1-x0)*scale+2*mx+435)
 h=round(top+(y1-y0)*scale+120)
 im=Image.new('RGB',(w,h),page);p=ImageDraw.Draw(im)
 def xy(x,y):return (int(mx+((x1-x) if underside else (x-x0))*scale),int(top+(y-y0)*scale))
 def drawpath(coords,col,lw):p.line([xy(*a) for a in coords],fill=col,width=lw,joint='curve')
 txt(p,(mx,25),'GREEN SHOE GARAGE   /   NICLA VISION',24,True,muted)
 txt(p,(w-mx,25),'REV D',24,True,muted,'ra');p.line((mx,70,w-mx,70),fill='#b1bcb0',width=2)
 lab='C3 from dock to breakout' if focus else ('Carrier copper routing' if car else 'Module cartridge')
 if layer:lab+=f'   /   {layer}'
 txt(p,(mx-3,83),lab,51,True);txt(p,(w-mx,107),'SOLDER SIDE' if underside else 'COMPONENT SIDE',23,True,muted,'ra')
 for i,e in enumerate(data['edges']):p.polygon([xy(*v) for v in e],fill=board if i==0 else page,outline='#789688',width=2)
 for l in ['B.Cu','In2.Cu','In1.Cu','F.Cu']:
    if layer and l!=layer:continue
    for net,ly,a,b,width in data['paths']:
        if ly!=l or focus and net!=focus:continue
        drawpath([a,b],colors[l],max(2,round(scale*(.4 if focus else width))))
 for net,ref,pin,pt,size,dr,shape in data['pads']:
    x,y=xy(*pt);rx,ry=[max(1,int(scale*v/2)) for v in size];radius=max(1,int(scale*dr/2))
    cond=not focus or net==focus
    col=gold if cond else '#4a6157'
    if ref.startswith('M') and not net:col=page
    (p.rectangle if shape=='rect' else p.ellipse)((x-rx,y-ry,x+rx,y+ry),fill=col)
    p.ellipse((x-radius,y-radius,x+radius,y+radius),fill=page if ref.startswith('M') and not net else board)
 if car:
    if not underside:
        for x,y,t in [(14.5,26.2,'AUX1 · 18 contacts'),(16.4,52.5,'W1'),(18.7,60.3,'W2')]:
            txt(p,xy(x,y),t,22,True,ink,'mm')
        for row in ['W1','W2']:
            pin=next(pad for pad in data['pads'] if pad[1]==row and pad[2]=='1')[3]
            x,y=pin
            drawpath([(x+(1 if row=='W1' else -1),y),(x+(2.2 if row=='W1' else -2),y),(14.9 if row=='W1' else 20.0,53.8 if row=='W1' else 61.6)],'#699589',2)
    if focus:
        source=next(pad for pad in data['pads'] if pad[1]=='AUX1' and pad[2]=='3')[3]
        drawpath([source,(source[0]+3,source[1]+4.3),(source[0]+5.5,source[1]+4.3)],'#c3dbc8',2)
        txt(p,xy(source[0]+5.7,source[1]+4.3),'AUX1.3',21,True,'#ffffff','lm')
        for ref,pin,anchor,xoff,yoff in [('W3','3','lm',4,-.8),('H3','3','lm',4,-1),('J3','3','lm',4,1.25),('TB3','3','lm',4,-.75)]:
            for net,r,i,pt,*_ in data['pads']:
                if r==ref and i==pin:
                    x,y=pt;drawpath([(x+.9,y),(x+xoff-.2,y+yoff)],'#bbd9c7',2)
                    txt(p,xy(x+xoff,y+yoff),ref+'.'+pin,19,True,'#ffffff',anchor)
 else:
    right=xy(x1,y0)[0]+30
    for i,t in enumerate(['L1 · module leads','AUX2 · underside plug','CL1 · Nicla J2 posts']):
        txt(p,(right,top+45+i*55),t,23,True)
 legendy=h-59;x=mx
 for l,col in colors.items():
    if (layer and layer!=l) or (not car and l.startswith('In')):continue
    p.rounded_rectangle((x,legendy,x+42,legendy+16),3,fill=board);p.line((x+5,legendy+8,x+37,legendy+8),fill=col,width=5)
    txt(p,(x+52,legendy-9),l,24,True);x+=170
 if focus:txt(p,(w-mx,legendy-9),'SWDIO   /   J2 fin P3 → cartridge L1.3 → AUX2.3 / AUX1.3 → bank C3',23,False,muted,'ra')
 elif car:txt(p,(w-mx,legendy-9),'108.8 × 58.0 mm   /   gold marks plated contacts',23,False,muted,'ra')
 out=n+('-C3' if focus else ('-'+layer.replace('.','-') if layer else '-all'))+('-bottom' if underside else '')
 im.save(doc/(out+'.png'),optimize=True)
for lay in [None,'F.Cu','In1.Cu','In2.Cu','B.Cu']:plot('Vision-Carrier-D',lay,underside=lay=='B.Cu')
plot('Vision-Carrier-D',focus='C3_SWDIO');plot('Vision-Cartridge-D');plot('Vision-Cartridge-D','B.Cu',underside=True)
