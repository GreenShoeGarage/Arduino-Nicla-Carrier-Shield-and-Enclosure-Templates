"""Check service-specific drill-to-foreign-inner-copper distance and copper length budget."""
from pathlib import Path
import json,math,csv
D=Path(__file__).resolve().parents[1]
a=json.loads((D/'verification/Vision-Carrier-D-art.json').read_text())
def segment(p,a,b):
 dx=b[0]-a[0];dy=b[1]-a[1];dd=dx*dx+dy*dy
 t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/dd)) if dd else 0
 return math.dist(p,[a[0]+dx*t,a[1]+dy*t])
minclr=999
for net,ref,pin,pos,size,dia,shape in a['pads']:
 if ref.startswith('M') and not net:continue
 for other,_,__,pt,psz,dr,form in a['pads']:
    if pt==pos or other and other==net:continue
    if form=='rect':
        sep=math.hypot(max(abs(pt[0]-pos[0])-psz[0]/2,0),max(abs(pt[1]-pos[1])-psz[1]/2,0))-dia/2
    else:sep=math.dist(pt,pos)-psz[0]/2-dia/2
    minclr=min(minclr,sep)
 for name,lay,start,end,w in a['paths']:
    if lay.startswith('In') and name!=net:minclr=min(minclr,segment(pos,start,end)-(w+dia)/2)
assert minclr>=.254,minclr
t=json.loads((D/'verification/carrier-paths.json').read_text());rows=[]
for n,(tracks,vias) in t.items():
 outer=sum(math.dist(a,b) for _,l,a,b,_ in tracks if l in (0,1));inner=sum(math.dist(a,b) for _,l,a,b,_ in tracks if l in (2,3))
 # Ohm-mm at room temperature and nominal 35/17.5 micrometres. Excludes connector joints and old bank branches.
 res=.00001724*(outer/(.25*.035)+inner/(.25*.0175))
 rows.append(dict(channel=n,outer_length_mm=round(outer,2),inner_length_mm=round(inner,2),vias=len(vias),estimated_AUX1_to_bank_copper_ohms=round(res,4),drop_mV_at_100mA=round(res*100,2)))
with (D/'verification/Trace-length-and-drop.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
(D/'verification/Inner-clearance.json').write_text(json.dumps({'minimum_mm':round(minclr,5),'OSH_Park_requirement_mm':.254,'result':'PASS','basis':'All plated barrels vs foreign copper on both inner layers. Rectangular pad envelope is conservative for rounded terminals.'},indent=2))
print(minclr,[(r['channel'],r['estimated_AUX1_to_bank_copper_ohms']) for r in rows if 'VBAT' in r['channel'] or 'VESLOV' in r['channel']])
