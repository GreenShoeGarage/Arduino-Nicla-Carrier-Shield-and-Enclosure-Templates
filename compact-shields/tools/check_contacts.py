"""Check native archived pad positions, local nets and work areas for both compact shields."""
import csv
import json
import sys
from pathlib import Path

family = Path(__file__).resolve().parents[1]
repo = family.parent
sys.path.insert(0, str(repo / 'tools'))
from inspect_boards import collect

shields = {}
for source in sorted((family / 'downloads').glob('*/*-KiCad-Flux.zip')):
    name = source.parent.name
    geometry = collect(source)
    pads = geometry['pads']
    grid = [pad for ref, pad in pads.items() if ref.startswith('G1.')]
    if name.endswith('Prototype'):
        xs = sorted({p['x'] for p in grid})
        ys = sorted({p['y'] for p in grid})
        assert len(xs) == 11 and len(ys) == 8 and len(grid) == 88
        assert all(round(b-a, 2) == 2.54 for series in (xs, ys) for a,b in zip(series, series[1:]))
        assert all(p['dia'] == .9 and not p['net'] for p in grid)
    else:
        assert not grid
        # Features on either face must also clear the declared workspace by 0.25 mm.
        for x0,y0,x1,y1 in geometry['obstacles']:
            assert x1 <= 34.4-.25 or x0 >= 61.6+.25 or y1 <= 45-.25 or y0 >= 65+.25
    expected = {f'{role}{bank}.{i}' for role in ('X','P') for bank,count in ((1,8),(2,9)) for i in range(1,count+1)}
    assert {k for k in pads if not k.startswith('G1.')} == expected
    proof = family / 'verification' / name / 'pad-centres.json'
    proof.write_text(json.dumps({k:v for k,v in geometry.items() if k != 'obstacles'}, indent=2) + '\n')
    shields[name] = pads
assert len(shields) == 2

rows = []
for model in ('Vision','Sense-ME','Voice','Sense-Env'):
    location = repo/'vision-side-headers' if model == 'Vision' else repo/'side-header-carriers'/model.lower()
    board = model + '-Side-Headers'
    carrier = collect(location/'downloads'/board/(board+'-KiCad-Flux.zip'))['pads']
    with (location/'docs/Side-header-pin-map.csv').open() as f:
        channels = list(csv.DictReader(f))
    assert len({c['channel'] for c in channels}) == len(channels) == 17
    for channel in channels:
        contacts = [carrier[channel[k]] for k in ('carrier_pad', 'jumper', 'terminal', 'stack_male')]
        name, signal = channel['channel'], channel['signal']
        assert len({p['net'] for p in contacts}) == 1 and contacts[0]['net'].startswith(name + '_')
        male = contacts[-1]
        for title, pads in shields.items():
            socket = pads[channel['shield_underside']]
            top = pads[channel['shield_top']]
            assert socket['back'] and not top['back'] and not male['back']
            assert (socket['x'],socket['y']) == (male['x'],male['y'])
            assert socket['net'] == top['net'] == name
            rows.append([model,title,name,signal,channel['carrier_pad'],channel['stack_male'],
                         channel['shield_underside'],channel['shield_top'],socket['x'],socket['y']])
with (family/'verification/Carrier-to-shield.csv').open('w', newline='') as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(['Carrier','Shield','Channel','Signal','Nicla socket','Carrier male','Shield underside',
                     'Top solder pad','X mm','Y mm'])
    writer.writerows(rows)
print(len(rows), 'carrier-to-shield connections checked')
