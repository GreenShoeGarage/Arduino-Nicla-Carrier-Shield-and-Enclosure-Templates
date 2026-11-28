"""Place the KiCad board STEP exports with the printed frame. Run in CadQuery 2.7."""
import argparse,sys
from pathlib import Path
import cadquery as cq
from enclosure import PCB_FIXINGS,RIM_FIXINGS,cylinder,hexagon,RIM_HEIGHT,RIM_THICKNESS
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'tools'))
from read_step_components import components
def stack(model,shield):
    assy=cq.Assembly(name='Nicla-bench')
    def add(path,name,height,col):
        shape=cq.importers.importStep(str(path)).val()
        assy.add(shape,name=name,loc=cq.Location(cq.Vector(0,0,height)),color=cq.Color(*col))
    add(HERE/'Base.step','PETG-base',0,(.23,.35,.27))
    fixed=[];removable=[]
    for name,_,shape in components(HERE/'boards'/('Carrier-'+model+'.step')):
        (removable if name in ('MOD1','MH8','MH9') else fixed).append(shape)
    assert len(removable)==3
    for name,items in [('Carrier-with-female-sockets',fixed),('Nicla-with-male-headers',removable)]:
        assy.add(cq.Compound.makeCompound(items),name=name,loc=cq.Location(cq.Vector(0,0,9)),color=cq.Color(.22,.38,.29))
    add(HERE/'boards'/('Shield-'+shield+'.step'),'Shield',21.74,(.29,.45,.32))
    add(HERE/'Open-Bezel.step','PETG-bezel',RIM_HEIGHT,(.34,.45,.37))
    for prefix,fix,z,length,nutz in [('PCB',PCB_FIXINGS,10.6,10,.25),('Rim',RIM_FIXINGS,RIM_HEIGHT+RIM_THICKNESS,8,RIM_HEIGHT-2.65)]:
        for i,(x,y) in enumerate(fix,1):
            screw=cylinder(x,y,z-length,1.5,length).fuse(cylinder(x,y,z,2.75,3)).cut(hexagon(x,y,z+1.65,2.5,2))
            nut=hexagon(x,y,nutz,5.5,2.4).cut(cylinder(x,y,nutz-.1,1.5,2.6))
            assy.add(screw,name=f'{prefix}-screw-{i}',color=cq.Color(.43,.46,.45))
            assy.add(nut,name=f'{prefix}-nut-{i}',color=cq.Color(.54,.55,.51))
    return assy
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('model',choices=['Sense-ME','Vision','Voice','Sense-Env']);p.add_argument('shield',choices=['Prototype','Blank']);p.add_argument('output',type=Path)
    a=p.parse_args();stack(a.model,a.shield).save(str(a.output))
