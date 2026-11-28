"""Reconstruct each plated network from both archived Gerbers and the Excellon hits.
Requires gerbonara, shapely and matplotlib. Run inspect_boards.py first.
"""
from pathlib import Path
from collections import defaultdict
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import math,json,sys,warnings
import numpy as np
import shapely as sh
from shapely.geometry import Point,Polygon,LineString,box
from shapely.affinity import rotate
from shapely.ops import unary_union
from gerbonara import GerberFile,ExcellonFile,graphic_primitives as gp
from gerbonara.utils import MM
from layout import ROOT
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
warnings.filterwarnings('ignore',message='.*G90 header statement.*')
def geo(a):
    if isinstance(a,gp.Line):return LineString([(a.x1,a.y1),(a.x2,a.y2)]).buffer(a.width/2,quad_segs=8)
    if isinstance(a,gp.Circle):return Point(a.x,a.y).buffer(a.r,quad_segs=12)
    if isinstance(a,gp.Rectangle):return rotate(box(a.x-a.w/2,a.y-a.h/2,a.x+a.w/2,a.y+a.h/2),math.degrees(a.rotation),origin=(a.x,a.y))
    if isinstance(a,gp.ArcPoly):return Polygon(a.approximate_arcs(.004).outline)
    raise ValueError(type(a))
def film(f):
    # Respect negative polarity anywhere in the photoplot, including mask compensation on silk.
    dark=None;run=[];layer=Polygon()
    for ob in f.objects:
        for a in ob.to_primitives(unit=MM):
            if a.polarity_dark!=dark and run:
                z=unary_union(run);layer=layer.union(z) if dark else layer.difference(z);run=[]
            dark=a.polarity_dark;run.append(geo(a))
    if run:
        z=unary_union(run);layer=layer.union(z) if dark else layer.difference(z)
    return layer
def polygons(g):return list(g.geoms) if g.geom_type=='MultiPolygon' else ([] if g.is_empty else [g])
def check(f):
    title=f.parent.name;proof=f.parents[2]/'verification'/title
    board=json.loads((proof/'pad-centres.json').read_text());pads=board['pads']
    with TemporaryDirectory() as d:
        with ZipFile(f) as z:z.extractall(d)
        layers={p.suffix:GerberFile.open(p) for p in Path(d).glob('*') if p.suffix!='.drl'}
        edges=layers['.gm1'].objects
        points=lambda x,y:(round(x,4),round(y,4))
        camedges={frozenset((points(o.x1,-o.y1),points(o.x2,-o.y2))) for o in edges}
        assert camedges=={frozenset(tuple(x) for x in e) for e in board['edge']}
        drilled={}
        for p in Path(d).glob('*.drl'):
            for o in ExcellonFile.open(p).objects:
                a=list(o.to_primitives(unit=MM))[0];drilled[points(a.x,-a.y)]=(round(a.r*2,4),'NPTH' not in p.name)
        exp={(r['x'],r['y']):(r['dia'],not k.startswith('M')) for k,r in pads.items()}
        exp.update({(x,y):(dia,True) for x,y,dia in board['vias']})
        assert drilled==exp,(set(drilled.items())^set(exp.items()))
        films={s:film(l) for s,l in layers.items() if s!='.gm1'}
    cu=[polygons(films[s]) for s in ['.gtl','.gbl']]
    trees=[sh.STRtree(l) for l in cu];parent={}
    def root(n):
        parent.setdefault(n,n)
        if parent[n]!=n:parent[n]=root(parent[n])
        return parent[n]
    def group(x,y):
        q=Point(x,-y);a,b=[t.query(q,predicate='intersects') for t in trees]
        assert len(a)==len(b)==1,(title,x,y,len(a),len(b))
        return (0,int(a[0])),(1,int(b[0]))
    for (x,y),(dia,plated) in drilled.items():
        if plated:
            a,b=group(x,y);parent[root(a)]=root(b)
    groups=defaultdict(set);netgroups=defaultdict(set)
    for k,r in pads.items():
        if k.startswith('M'):continue
        a,_=group(r['x'],r['y']);island=root(a);net=r['net'] or k
        netgroups[net].add(island);groups[island].add(net)
        q=Point(r['x'],-r['y']);assert all(films[s].covers(q) for s in ['.gts','.gbs'])
    assert all(len(n)==1 for n in groups.values()),[n for n in groups.values() if len(n)>1]
    assert all(len(n)==1 for n in netgroups.values()),[n for n in netgroups.values() if len(n)>1]
    for mask,silk in [('.gts','.gto'),('.gbs','.gbo')]:
        overlap=films[mask].intersection(films[silk]).area
        assert overlap<.075,(title,mask,overlap)
    fig,axes=plt.subplots(2,1,figsize=(9,10),layout='constrained')
    for ax,cu_s,si in zip(axes,['.gtl','.gbl'],['.gto','.gbo']):
        ax.set_facecolor('#163629')
        for s,col in [(cu_s,'#d7ab6b'),(si,'#f7f0d6')]:
            for poly in polygons(films[s]):ax.fill(*poly.exterior.xy,color=col,lw=0)
        for (x,y),(dia,_) in drilled.items():ax.add_patch(patches.Circle((x,-y),dia/2,color='#091710',lw=0))
        for a,b in board['edge']:ax.plot([a[0],b[0]],[-a[1],-b[1]],lw=.7,color='#b5dbad')
        if cu_s=='.gbl':ax.invert_xaxis()
        ax.set_aspect('equal');ax.set_title('Component side' if cu_s=='.gtl' else 'Underside, viewed from below',loc='left',fontsize=10);ax.tick_params(labelsize=7)
    fig.suptitle(title+'  /  fabrication artwork',fontweight='bold');fig.savefig(proof/'CAM-overlay.png',dpi=135);plt.close(fig)
    summary=dict(archive=f.name,closed_outline_segments=len(edges),copper_islands_by_layer=[len(a) for a in cu],plated_drills=sum(v[1] for v in drilled.values()),nonplated_drills=sum(not v[1] for v in drilled.values()),distinct_electrical_channels=sum(bool(v['net']) for v in pads.values()) and len({v['net'] for v in pads.values() if v['net']}),isolated_grid_holes=sum(k.startswith('G1.') for k in pads),result='PASS',method='Connected components of Gerber copper, united across plated drill coordinates; against native pad and net list. Full drill positions, sizes, plating and outline segments match. Mask openings at all contact centres and silk/mask overlap checked.')
    (proof/'CAM-check.json').write_text(json.dumps(summary,indent=2));print(title,'CAM PASS',flush=True)
if __name__=='__main__':
    for f in sorted((ROOT/'downloads').glob('*/*-OSH-Park.zip')):check(f)
