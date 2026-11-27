"""Draw a carrier-side socket-population reference for the four SKUs."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import landscape,A4
from reportlab.lib.colors import HexColor
from layout import ROOT,MODELS,NAMES
from module_dock import keys,LATCH_COUNTS
p=ROOT/'docs/drawings/Nicla-socket-key-card.pdf';w,h=landscape(A4);c=Canvas(str(p),pagesize=(w,h));c.setTitle('Nicla socket population – Rev C')
green='#244b39';grey='#56645b';orange='#de874f'
def text(x,y,t,sz=10,bold=False,ink=green):
    c.setFont('Helvetica-Bold' if bold else 'Helvetica',sz);c.setFillColor(HexColor(ink));c.drawString(x,y,t)
text(34,h-47,'Nicla socket key card',25,True)
text(35,h-69,'REV C    /    LOOKING DOWN INTO THE CARRIER SOCKETS    /    MODULE REMOVED',10,True,grey)
text(35,h-96,'South is the native USB, ESLOV or PMOD edge. Position 1 is at the bottom in all four diagrams.',11)
for k,m in enumerate(MODELS):
    x=38+k*199
    text(x,h-141,NAMES[m],16,True)
    text(x,h-160,MODELS[m]+'    /    AUX '+str(LATCH_COUNTS[m])+' way',10,False,grey)
    for off,label in [(19,'W1'),(96,'W2')]:text(x+off,h-188,label,11,True)
    for j,count in enumerate([8,8,9,9]):
        X=x+[22,41,100,119][j]
        for i in range(1,count+1):
            Y=189+(i-1)*20
            if j<2 and j==0:text(x+1,Y-2,str(i),7)
            if j==3:text(x+131,Y-2,str(i),7)
            block=(j==0 and i not in keys(m)) or j==3
            c.setLineWidth(1.15);c.setStrokeColor(HexColor(green));c.setFillColor(HexColor(orange if block else '#ffffff'))
            c.roundRect(X-5.5,Y-5.5,11,11,1.1,stroke=1,fill=1)
            if j==0 and not block:c.setFillColor(HexColor(green));c.circle(X,Y,2.25,fill=1,stroke=0)
    text(x,159,'J1 west',9,True);text(x+85,159,'J2 east',9,True)
    text(x,138,'Retain west keys '+', '.join(str(i) for i in sorted(keys(m))),9)
text(35,100,'Orange = blocked socket.   Dot = open key socket.   Empty white = open electrical socket.',11,True)
text(35,77,'The Nicla has 8 + 9 inner signal pins. Male guide pins go only in the three dotted positions on the west row.',10)
text(35,57,'Check both mating halves against the moulded pin-1 orientation before first power. Diagram enlarged for legibility.',10,False,grey)
c.save()
