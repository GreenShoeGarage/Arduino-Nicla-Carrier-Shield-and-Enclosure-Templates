"""Compare each module's populated vendor STEP against its two attached male headers."""
from pathlib import Path
import json
import cadquery as cq
from read_step_components import components
from layout import ROOT,MODELS,NAMES
from module_dock import COLLAR,WIRE_CLEARANCE,thickness
from check_stack import part,conflicts
report={}
for m,sku in MODELS.items():
    folder=ROOT/'hardware'/('Carrier-'+NAMES[m].replace(' ','-'))/'models'
    headers=[]
    for n in (8,9):
        male=cq.importers.importStep(str(folder/f'ModuleMale_{n:02}.step')).val()
        headers.append(part('MH'+str(n),male.translate((0,0,-COLLAR-WIRE_CLEARANCE-thickness(m)))))
    population=[part(ref,s) for _,ref,s in components(folder/('Nicla-'+sku+'.step')) if ref!='Board']
    hit=conflicts(headers,population)
    report[m]=dict(checked_named_components=len(population),header_to_native_component_interference=hit)
    print(m,hit,flush=True)
    assert not hit
(ROOT/'verification/native-component-clearance.json').write_text(json.dumps(report,indent=2)+'\n')
