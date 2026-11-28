"""Print-scale fabrication drawing and bench wiring card for the side-header carrier."""
from pathlib import Path
import csv,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from config import S,name,display,sku,model
for face in ['Regular','Bold']:
    pdfmetrics.registerFont(TTFont(face,'/usr/share/fonts/truetype/open-sans/OpenSans-'+face+'.ttf'))
n=name;c=Canvas(str(S/'docs/Fit-and-pin-card.pdf'),pagesize=letter)
ink='#193e31';muted='#4c665a'
def text(x,y,t,size=10,bold=False,col=ink):
    c.setFont('Bold' if bold else 'Regular',size);c.setFillColor(HexColor(col));c.drawString(x,y,t)
def rule(y):
    c.setStrokeColor(HexColor('#aabaa9'));c.setLineWidth(.6);c.line(35,y,575,y)
def head(title,subtitle,page):
    text(35,753,'GREEN SHOE GARAGE  /  NICLA '+display.upper(),10,True)
    text(521,753,'S1  /  '+str(page),10,True);rule(738)
    text(34,698,title,27,True);text(35,672,subtitle,10)
def footer():
    rule(55);text(35,35,sku+'  •  SI units  •  nominal CAD',9,col=muted)
geom=json.loads((S/'verification'/(n+'-geometry.json')).read_text())
profile=json.loads((S/'verification/Profile.json').read_text())
head('Carrier fit drawing','Print US Letter at 100%. Both board views are at 1:1 scale.',1)
for xstart,mirror,caption in [(48,False,'Component side'),(342,True,'Solder side')]:
    text(xstart,628,caption,13,True)
    def pos(p):return xstart+((63.5-p[0]) if mirror else (p[0]+3.1))*mm,608-(p[1]-26)*mm
    path=c.beginPath();path.moveTo(*pos(profile['profile'][0]))
    for p in profile['profile'][1:]:path.lineTo(*pos(p))
    path.close();c.setStrokeColor(HexColor(ink));c.drawPath(path)
    for key,p in geom['pads'].items():
        x,y=pos(p['xy']);c.circle(x,y,p['drill']*.5*mm)
        if key in ('W1.1','W2.1','J1.1','J2.1','H1.1','H2.1','TB1.1','TB2.1'):c.rect(x-1.95,y-1.95,3.9,3.9)
text(36,413,'66.60 mm wide × 58.00 mm deep. Four Ø3.20 mm non-plated mounting holes.',11,True)
text(36,389,'The square marks identify the first signal position on each functional row.',10)
text(36,355,'Mount centres and datum',15,True)
text(36,333,'Component-side coordinates in mm, from the upper left of the profile bounding box.',10)
text(36,315,'X increases to the right. Y increases downward. Datum is offset from the open corner.',10)
for i,(x,y) in enumerate(profile['mounts']):
    text(38+134*i,282,'M'+str(i+1),11,True)
    text(38+134*i,263,f'X {x+3.1:.2f}',10)
    text(38+134*i,246,f'Y {y-26:.2f}',10)
text(36,201,'Board construction',15,True)
text(36,180,'Two-layer FR-4, nominal 1.6 mm, 1 oz copper. Use the OSH Park two-layer package.',10)
text(36,161,'Native J1/J2 inner rows are 20.32 mm apart. Pitch along both headers is 2.54 mm.',10)
c.setLineWidth(1);c.line(36,108,36+50*mm,108)
for x in [36,36+50*mm]:c.line(x,103,x,113)
text(36,84,'50.00 mm calibration line',9,True);footer();c.showPage()
head('Side-header bench card','The Nicla plugs into W1 / W2. Pin 1 of both module rows is at the native connector edge.',2)
rows=list(csv.DictReader((S/'docs/Side-header-pin-map.csv').open()))
cols=[36,99,166,259,333,407,485]
for x,t in zip(cols,['Bank','Nicla','Signal','Socket','Jumper','Terminal','Shield pad']):text(x,634,t,10,True)
for i,r in enumerate(rows):
    y=611-20*i
    if i in (0,8):rule(y+14)
    for x,t in zip(cols,[r['channel'],r['host_connector']+'.'+r['host_pin'],r['signal'],r['carrier_pad'],r['jumper'],r['terminal'],r['shield_top']]):text(x,y,t,10,bold=x==36)
text(36,242,'Bench power and logic',15,True)
if model=='sense-env':
    power=['B6 is ground. B9 (IN) takes 2.3–6.5 V. Use one source. There is no native USB port.',
           'B7 is the 3.3 V regulated rail. Avoid feeding it while IN or ESLOV is powered.',
           'Logic is 3.3 V. B5 is external reset; check the R5 option on the fitted board.',
           'A4/B1 and A5/B2 meet on the module. Meter the unpopulated carrier first.',
           'Leave B8 undriven. Native PMOD and ESLOV stay on the module.']
else:
    power=['B6 is ground. B9 (VIN) takes 3.5–5.5 V. Begin with USB alone.',
           'B7 is VDDIO_EXT (1.8–3.3 V). Measure it before applying digital signals.',
           'A7 (ADC2) and A8 (ADC1) use a 0–1.8 V analog working range.',
           'A2 and B8 are native NC positions. Leave both undriven.',
           'The shared shield connects through A/B only.']
for i,line in enumerate(power):
    text(36,216-21*i,line,10)
footer();c.showPage();c.save()
