"""Check the two populated shields against each released compact S1 stack STEP."""
import json
import sys
from pathlib import Path

from cadquery import Solid, Vector

family = Path(__file__).resolve().parents[1]
repo = family.parent
sys.path.insert(0, str(repo / 'tools'))
from check_stack import conflicts, part
from read_step_components import components

# The carrier sits at Z=9.00 and the shield at Z=21.74 in the family STEP datum.
seated_z = 21.74
shields = {}
for step in sorted((family / 'mechanical').glob('S1-Shield-*.step')):
    shapes = []
    for name, reference, solid in components(step):
        label = 'PCB' if reference.endswith('_PCB') else name
        shapes.append(part(label, solid.translate((0, 0, seated_z))))
    assert {name for name, _, _ in shapes} == {'PCB', 'X1', 'X2'}
    shields[step.stem] = shapes
assert len(shields) == 2

rows = []
for model in ('Vision', 'Sense-ME', 'Voice', 'Sense-Env'):
    if model == 'Vision':
        step = repo / 'vision-side-headers/mechanical/Compact-stack.step'
    else:
        step = repo / 'side-header-carriers' / model.lower() / 'mechanical' / (model + '-Compact-stack.step')
    stack = {name: solid for name, _, solid in components(step)}
    required = {'base', 'bezel', 'MOD1', 'laminate', 'H1', 'H2', 'J1', 'J2', 'TB1', 'TB2'}
    assert required <= stack.keys(), (model, stack.keys())
    assert len([n for n in stack if n.startswith(('pcb', 'rim'))]) == 8
    obstacles = [part(n, s) for n, s in stack.items()]
    module = stack['MOD1'].BoundingBox()
    lift = Solid.makeBox(module.xlen, module.ylen, module.zlen + 20, Vector(module.xmin, module.ymin, module.zmin))
    for title, shapes in shields.items():
        assert not conflicts(shapes, obstacles), (model, title, 'solid interference')
        assert not conflicts(shapes, [part('module lift', lift)]), (model, title, 'module lift')
        # Above the rim a board could clear the solid while still overhanging the case.
        # The compact board rectangle lies in the solid eastern part of the carrier plan.
        x0,y0,_,x1,y1,_ = next(b for n,_,b in shapes if n == 'PCB')
        pcb = stack['laminate'].BoundingBox()
        assert x0 > module.xmax and x1 < pcb.xmax and pcb.ymin < y0 < y1 < pcb.ymax
        rows.append(dict(carrier=model, shield=title, stack=step.relative_to(repo).as_posix(),
                         rigid_intersections=0, screw_count=8, module_lift_mm=20,
                         east_edge_inset_mm=round(pcb.xmax-x1, 3)))
    print(model, 'both shields fit', flush=True)
(family / 'verification/Compact-stack-fit.json').write_text(json.dumps(rows, indent=2) + '\n')
