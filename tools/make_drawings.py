from pathlib import Path
import sys,json,csv,math
from layout import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4,landscape,letter
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
green='#214436';warm='#ab773b';grey='#59665e';bd='#b9c6bb'
def color(c,s):c.setStrokeColor(HexColor(s));c.setFillColor(HexColor(s))
def txt(c,x,y,s,font='Helvetica',size=9,ink=green):
    color(c,ink);c.setFont(font,size);c.drawString(x*mm,y*mm,s)
def line(c,x,y,X,Y,s=green,w=.3,dash=None):
    c.setStrokeColor(HexColor(s));c.setLineWidth(w);c.setDash(dash or []);c.line(x*mm,y*mm,X*mm,Y*mm);c.setDash([])
def circle(c,x,y,r,ink=grey):c.setStrokeColor(HexColor(ink));c.setLineWidth(.3);c.circle(x*mm,y*mm,r*mm)
def poly(c,pts,ink=green,w=.8):
    for a,b in zip(pts,pts[1:]+pts[:1]):line(c,*a,*b,ink,w)
P=ROOT/'docs/drawings'
c=Canvas(str(P/'Full-scale-fit-drawings.pdf'),pagesize=landscape(A4))
def page(n,title,sub):
    txt(c,15,195,'GREEN SHOE GARAGE   /   NICLA BENCH SYSTEM',size=9,font='Helvetica-Bold')
    txt(c,15,182,title,size=22,font='Helvetica-Bold');txt(c,15,173,sub,size=9)
    line(c,15,166,282,166,bd)
    txt(c,15,9,'REV C   /   NOMINAL MILLIMETRES   /   PRINT AT ACTUAL SIZE',size=8);txt(c,276,9,f'{n}/5',size=8)
    line(c,18,25,68,25,green,.9);line(c,18,23,18,27);line(c,68,23,68,27);txt(c,23,28,'Verify this bar measures 50 mm.',size=8)
def notes(rows):
    for i,(h,a) in enumerate(rows):
        yy=149-i*22;txt(c,210,yy,h,font='Helvetica-Bold',size=9)
        for j,v in enumerate(a):txt(c,210,yy-5-j*4.1,v,size=8)
def drawing(board,tx,ty):
    d=json.loads((ROOT/'verification'/board/'pad-centres.json').read_text())
    point=lambda x,y:(tx+x,ty-y)
    for a,b in d['edge']:line(c,*point(*a),*point(*b),green,.9)
    for ref,r in d['pads'].items():
        x,y=point(r['x'],r['y']);circle(c,x,y,r['dia']/2,warm if ref.startswith('M') else grey)
        if ref.endswith('.1') and not ref.startswith(('G','M')):c.rect((x-.94)*mm,(y-.94)*mm,1.88*mm,1.88*mm,stroke=1)
    return point,d
page(1,'Carrier and module fit','Component side. All four carriers share the drilled profile and the same J1/J2 socket locations.')
xy,d=drawing('Carrier-Vision',53,168)
poly(c,[xy(x,y) for x,y in [(6.11,43.14),(28.97,43.14),(28.97,66),(6.11,66)]],warm,.7)
for bank,(n,x,north) in BANKS.items():
    qx,qy=xy(x+(-1 if north else 1)*(n-1)*1.27,30 if north else 80)
    txt(c,qx-3,qy+(7.5 if north else -7.8),'TB '+bank,size=7.5)
x,y=xy(6.11,66);txt(c,x-12,y-8,'Nicla J1/J2',size=7)
notes([('108.80 x 58.00 mm',['Two-layer FR-4, nominal 1.6 mm.','Four 3.20 mm mounting holes.']),('Nicla socket footprint',['2.54 mm pitch, 20.32 mm row centres.','Open slot beneath the module.']),('Orange outline',['22.86 mm square Nicla board.','Vision camera flex extends north.']),('Bench banks',['North: B and E. South: A, C and D.','Square pad denotes pin 1.'])]);c.showPage()
for num,b in [(2,'Shield-Prototype'),(3,'Shield-Blank')]:
 page(num,'Prototyping shield' if num==2 else 'Blank workspace shield','Top face. Socket bodies mount on the underside. Pad numbers refer to their electrical mating positions.')
 xy,d=drawing(b,28,160);bare=json.loads((ROOT/'verification/shield-workspace.json').read_text())['blank_mm_top_view']
 for bank,(n,x,north) in BANKS.items():
    qx,qy=xy(x,41 if north else 69);txt(c,qx-3,qy+(5.1 if north else -6),bank+'1',size=7)
 if num==3:
    x,y,X,Y=bare
    for a,bb in zip([(x,y),(X,y),(X,Y),(x,Y)],[(X,y),(X,Y),(x,Y),(x,y)]):line(c,*xy(*a),*xy(*bb),warm,.55,[3,2])
 notes([('70.45 x 31.50 mm',['Common board outline.','Five asymmetric socket banks.']),('Working field',['27 columns x 8 rows.','216 isolated holes, 0.90 mm drill.'] if num==2 else ['69.45 x 20.00 mm on both faces.','Dashed boundary is drawing only.']),('Numbering',['On turning the PCB over, left','and right reverse. Align pad 1','on each X bank with H pad 1.'])]);c.showPage()
page(4,'Printed base and cable-gate bezel','Actual horizontal sections at z = 1.3 mm above the print bed. Both views are 1:1. Orient the Nicla module over the left opening.')
sections=json.loads((ROOT/'verification/enclosure-sections.json').read_text())
for key,ox,heading in [('base',21,'BASE'),('bezel',161,'REMOVABLE BEZEL')]:
    txt(c,ox-2,151,heading,font='Helvetica-Bold',size=10)
    for edge in sections[key]:
        for a,b in zip(edge,edge[1:]):line(c,ox+a[0],157+a[1],ox+b[0],157+b[1],green,.45)
    for x,y in HOLES if key=='base' else []:
        circle(c,ox+x,157-y,1.72,warm)
    if key=='base':ls=['117.3 x 66.6 x 18.4 mm; four PCB bosses at z = 9.0 mm.','M3 nut traps: 5.75 mm across flats. PCB passages: 3.44 mm.']
    else:ls=['117.3 x 66.6 x 2.8 mm; installed lower face at z = 18.4 mm.','Four 3.50 mm screw passages. South cable gate: 28.0 mm.']
    for j,t in enumerate(ls):txt(c,ox-2,58-j*5,t,size=7.8)
c.showPage()
page(5,'Module orientation and underside fins','Separate 1:1 references. The top and underside views are mirrored about the vertical centreline.')
def module(tx,ty,underside):
    def pos(x,y):return (tx+(22.86-x if underside else x),ty+y)
    poly(c,[pos(0,0),pos(22.86,0),pos(22.86,22.86),pos(0,22.86)])
    for bx,n in [(1.27,8),(21.59,9)]:
        for j in range(n):circle(c,*pos(bx,1.27+j*2.54),.50)
    if underside:
        for i in range(8):
            xx,yy=pos(22.15,2.54+i*2.54);line(c,xx-.55,yy,xx+.55,yy,warm,.7)
        txt(c,tx-8,ty+2,'P1',size=7);txt(c,tx-8,ty+20,'P8',size=7)
    else:
        txt(c,tx-9,ty-4,'J1.1',size=7);txt(c,tx+19,ty-4,'J2.1',size=7)
module(41,98,False);module(108,98,True)
txt(c,38,130,'COMPONENT SIDE',font='Helvetica-Bold',size=8);txt(c,104,130,'UNDERSIDE',font='Helvetica-Bold',size=8)
txt(c,32,84,'Datum edge at the bottom of each view. J2 fins are between consecutive J2 holes.',size=8)
notes([('For J3/J4/J5/PMOD',['Use the model pin map and the','manufacturer pin-1 marking.']),('Vision',['The camera cable protrudes','8.66 mm beyond the north edge.']),('Sense Env',['Airflow slots remain open.','Its J3 is a 12-contact PMOD.']),('Removable module',['Inner rows carry 8 + 9 signals.','Outer rows enforce the SKU code.','See the socket assembly drawing.'])]);c.save()
# Model selection bench cards. Slot IDs are printed on both shields.
c=Canvas(str(P/'Bench-pin-cards.pdf'),pagesize=landscape(A4))
for m in MODELS:
    ls=list(csv.DictReader((ROOT/'docs/pinmaps'/(m+'.csv')).open()))
    txt(c,14,193,'GREEN SHOE GARAGE   /   BENCH PIN CARD',font='Helvetica-Bold',size=10)
    txt(c,14,178,'Nicla '+NAMES[m],font='Helvetica-Bold',size=25);txt(c,14,167,MODELS[m]+'   /   Rev C   /   Channel ID is printed alongside each shield solder pad.',size=10)
    for b_i,b in enumerate(BANKS):
        xx=14+55*b_i;txt(c,xx,150,'BANK '+b,font='Helvetica-Bold',size=12)
        for i,r in enumerate([r for r in ls if r['channel'].startswith(b)]):
            yy=138-i*7.1;line(c,xx,yy-1.3,xx+51,yy-1.3,bd,.3);txt(c,xx,yy,r['channel'],font='Helvetica-Bold',size=8)
            txt(c,xx+8,yy,r['signal'],size=8);txt(c,xx+31,yy,(r['host_connector']+'.'+r['host_pin']).strip('.'),size=7)
    txt(c,14,42,'Mating order',font='Helvetica-Bold',size=10);txt(c,14,35,'Carrier W (host), J (jumper), TB (terminal), H (stack). Shield X (underside) and P (top). Each physical lane is independent.',size=9)
    txt(c,14,23,'Read the CSV for voltage and direction. VOTP and DNP positions stay isolated. Keep probes high impedance on power-sense and test-point lanes.',size=8)
    c.showPage()
c.save()
