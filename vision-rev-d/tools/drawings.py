from pathlib import Path
import csv,json,math
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
D=Path(__file__).resolve().parents[1];out=D/'docs/Vision-D-wiring-and-fit.pdf'
for n,fn in [('OS','Regular'),('OSB','Bold')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/open-sans/OpenSans-'+fn+'.ttf'))
c=canvas.Canvas(str(out),pagesize=letter);W,H=letter
ink='#19392e';muted='#4e685b';line='#a9b8aa'
def text(x,y,s,size=10,bold=False,col=ink):
 c.setFillColor(HexColor(col));c.setFont('OSB' if bold else 'OS',size);c.drawString(x,y,s)
def head(title,sub,p):
 text(34,753,'GREEN SHOE GARAGE  /  NICLA VISION',9,True,muted);text(510,753,f'REV D   /   {p}',9,True,muted)
 c.setStrokeColor(HexColor(line));c.line(34,741,578,741)
 text(32,706,title,24,True);text(34,682,sub,10)
def foot():
 c.setStrokeColor(HexColor(line));c.line(34,48,578,48);text(34,32,'Green Shoe Garage  •  ABX00051  •  component side unless a view is marked underside',8,False,muted)
head('Permanent module wiring','Use the contact numbers moulded into each native connector. L1 is on the cartridge.',1)
xs=[36,102,216,303,374,451];labs=['Bank','Nicla contact','Signal','Land','Plug / socket','Test land']
for x,s in zip(xs,labs):text(x,643,s,9,True)
rows=list(csv.DictReader((D/'docs/Cartridge-wiring.csv').open()))
for i,r in enumerate(rows):
 y=620-i*23
 if i in (0,7,9,12,17):c.setStrokeColor(HexColor(line));c.line(34,y+14,578,y+14)
 for x,s in zip(xs,[r['channel'],r['native_connector']+' / '+r['native_contact'],r['signal'],r['wire_termination'],r['male_plug'].split('.')[1]+' / '+r['female_socket'].split('.')[1],r['carrier_test_land']]):text(x,y,s,10,bold=x==36)
text(34,189,'Follow C3 through the stack',14,True)
text(34,165,'Nicla J2 fin P3 → L1.3 → AUX2.3 → AUX1.3 → W3.3.',10)
text(34,144,'W3.3 shares copper with H3.3, J3.3 and TB3.3. The shield mates at X3.3 and exposes P3.3.',9)
text(34,112,'C8 is factory VOTP. Leave its module contact open. E2–E12 have no Vision source.',9,True)
foot();c.showPage()
def outline(title,aname,X,Y,side=False):
 d=json.loads((D/'verification'/(aname+'-art.json')).read_text());x0=min(x for x,y in d['edges'][0]);x1=max(x for x,y in d['edges'][0]);y0=min(y for x,y in d['edges'][0]);y1=max(y for x,y in d['edges'][0])
 def xy(p):return X+((x1-p[0]) if side else (p[0]-x0))*mm,Y-(p[1]-y0)*mm
 text(X,Y+11,title,10,True)
 c.setStrokeColor(HexColor(ink));c.setLineWidth(.55)
 for e in d['edges']:
    path=c.beginPath();path.moveTo(*xy(e[0]))
    for p in e[1:]:path.lineTo(*xy(p))
    path.close();c.drawPath(path)
 c.setLineWidth(.30)
 for net,ref,pin,p,size,dr,sh in d['pads']:
    if ref=='via':continue
    x,y=xy(p);c.circle(x,y,dr*mm/2)
    if ref in ('AUX1','AUX2','L1') and pin=='1':c.rect(x-size[0]*mm/2,y-size[1]*mm/2,size[0]*mm,size[1]*mm)
 return x1-x0,y1-y0
head('Full-scale mating patterns','Print at 100% on US Letter. Measure the 50 mm line before comparing a physical board.',2)
outline('Carrier · 108.80 × 58.00 mm', 'Vision-Carrier-D',58,618)
outline('Cartridge · component side','Vision-Cartridge-D',65,378)
outline('Cartridge · underside','Vision-Cartridge-D',288,378,True)
text(58,207,'The square marks pin 1 of AUX1, AUX2 and L1. Keep the socket and plug square while soldering.',9)
text(58,183,'Mount the cartridge on the nine Nicla J2 posts. Each plated capture island stays independent.',9)
c.setLineWidth(.7);c.setStrokeColor(HexColor(ink));c.line(62,123,62+50*mm,123)
for x in [62,62+50*mm]:c.line(x,119,x,127)
text(63,101,'Calibration length 50.00 mm',9,True);foot();c.showPage();c.save()
