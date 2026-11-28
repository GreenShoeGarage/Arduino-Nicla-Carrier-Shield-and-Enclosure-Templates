"""Inspect a physical cross-section through each delivered vented STL, in millimetres."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from config import S, model, stem, display

# Sample airflow centre lines from free space outside the rail into the module bay.
if model == 'sense-me':
    paths=[((x,-20.0),(x,-28.5)) for x in (13.425,17.425,21.425,25.425)]
    view=(7,-31,31,-18)
    caption='North rail    /    four 2.45 mm air intakes'
elif model == 'voice':
    paths=[((-6.8,-56.9),(1.2,-56.9))]
    view=(-9,-65,6,-49)
    caption='West rail    /    8.00 mm acoustic inlet'
else:
    paths=[((-6.8,y),(1.2,y)) for y in (-54.65,-49.65,-44.65)]
    view=(-9,-61,6,-40)
    caption='West rail    /    three 2.70 mm air intakes'

def section(file,z):
    dtype=np.dtype([('normal','<f4',(3,)),('triangle','<f4',(3,3)),('attribute','<u2')])
    triangles=np.frombuffer(file.read_bytes(),offset=84,dtype=dtype)['triangle'].astype(float)
    crosses=(triangles[:,:,2].min(1)<z)&(triangles[:,:,2].max(1)>z)
    segments=[]
    for triangle in triangles[crosses]:
        points=[]
        for a,b in zip(triangle,np.roll(triangle,-1,axis=0)):
            if (a[2]<z)!=(b[2]<z):
                points.append(np.round((a+(b-a)*((z-a[2])/(b[2]-a[2])))[:2],4))
        if len(points)==2 and not np.array_equal(*points):
            segments.append(points)
    assert segments
    return np.array(segments)

def material_runs(edges,ordinate):
    a,b=edges[:,0],edges[:,1]
    cross=(a[:,1]>ordinate)!=(b[:,1]>ordinate)
    a,b=a[cross],b[cross]
    hits=np.sort(a[:,0]+(ordinate-a[:,1])*(b[:,0]-a[:,0])/(b[:,1]-a[:,1]))
    assert len(hits)%2==0
    return hits.reshape((-1,2))

def clear(edges,path):
    (start,end)=path
    if start[0]==end[0]:
        edges=edges[:,:,::-1]
        start,end=start[::-1],end[::-1]
    assert start[1]==end[1]
    lower,upper=sorted([start[0],end[0]])
    return all(hi<lower or lo>upper for lo,hi in material_runs(edges,start[1]))

def font(size,bold=False):
    weight='Bold' if bold else 'Regular'
    return ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-'+weight+'.ttf',size)

def draw(section):
    image=Image.new('RGB',(1060,455),'#f7f6ef')
    pen=ImageDraw.Draw(image)
    pen.text((34,17),'GREEN SHOE GARAGE  /  NICLA '+display.upper(),font=font(20,True),fill='#42624f')
    pen.line((34,53,1026,53),fill='#a7b8aa',width=2)
    pen.text((32,66),caption,font=font(32,True),fill='#183a31')
    xmin,ymin,xmax,ymax=view
    scale=min(584/(xmax-xmin),287/(ymax-ymin))
    def xy(point):
        x,y=point
        return (59+(x-xmin)*scale,128+(ymax-y)*scale)
    for i in range(round((ymax-ymin)*scale)):
        y=ymax-(i+.5)/scale
        for lo,hi in material_runs(section,y):
            lo=max(xmin,lo);hi=min(xmax,hi)
            if hi>lo:pen.line([xy((lo,y)),xy((hi,y))],fill='#52735f')
    for pts in paths:
        start,end=map(xy,pts)
        pen.line([start,end],fill='#c56c34',width=4)
        x,y=end;dx=end[0]-start[0];dy=end[1]-start[1];d=(dx*dx+dy*dy)**.5
        ux,uy=dx/d,dy/d
        pen.polygon([(x,y),(x-10*ux-5*uy,y-10*uy+5*ux),(x-10*ux+5*uy,y-10*uy-5*ux)],fill='#c56c34')
    for y,line in enumerate(('Horizontal section','0.75 mm above the bench.','','Green is printed PETG.','Arrows pass from outside','through the rail into the bay.')):
        pen.text((627,148+y*31),line,font=font(20,y==0),fill='#244c3e')
    image.save(S/'docs/Enclosure-vent-detail.png',optimize=True)

report=[]
for cfg in ('Compact','Shield'):
    file=S/'mechanical'/f'{stem}-{cfg}-Base.stl'
    for z in (.55,.75,1.15):
        profile=section(file,z)
        for p in paths:assert clear(profile,p),(file.name,z,p)
        report.append(dict(mesh=file.name,section_above_bench_mm=z,clear_paths=len(paths)))
        if cfg=='Compact' and z==.75:draw(profile)
(S/'verification/Vent-sections.json').write_text(json.dumps(report,indent=2)+'\n')
