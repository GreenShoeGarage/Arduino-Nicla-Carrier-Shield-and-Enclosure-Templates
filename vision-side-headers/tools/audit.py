"""Connect actual Gerber copper through plated drill hits and independently test all 17 mappings."""
from pathlib import Path
import sys, json, csv
S=Path(__file__).resolve().parents[1];R=S.parent
sys.path.insert(0,str(R/'vision-rev-d/tools'))
import cam
name='Vision-Side-Headers'
cam.D=S
result,groups=cam.verify(name)
proof=S/'verification'
(proof/name/'CAM.json').write_text(json.dumps(result,indent=2)+'\n')
assert result['physical_nets_with_names']==17
rows=list(csv.DictReader((S/'docs/Side-header-pin-map.csv').open()))
native={'A':('J1',7.38,['D0','A2','SS','COPI','CIPO','SCK','A1','A0']),'B':('J2',27.70,['SDA','SCL','LPIO1-TX','LPIO2-RX','LPIO3','GND','VDDIO','NC','VIN'])}
pads=json.loads((proof/(name+'-geometry.json')).read_text())['pads']
shields=[json.loads((R/'vision-rev-d/verification'/('Shield-'+s+'-geometry.json')).read_text())['pads'] for s in ('Blank','Prototype')]
report=[]
allgroups=set()
for bank,(native_ref,x,names) in native.items():
    group=1 if bank=='A' else 2
    for i,signal in enumerate(names,1):
        ch=bank+str(i);tail=str(group)+'.'+str(i)
        row=next(r for r in rows if r['channel']==ch)
        assert (native_ref,str(i),signal)==(row['host_connector'],row['host_pin'],row['signal'])
        j,t,h,w=['J'+tail,'TB'+tail,'H'+tail,'W'+tail]
        assert (row['carrier_pad'],row['jumper'],row['terminal'],row['stack_male'])==(w,j,t,h)
        assert pads[w]['xy']==[x,round(64.73-2.54*(i-1),4)]
        assert groups[w]==groups[j]==groups[t]==groups[h] and groups[w] not in allgroups
        allgroups.add(groups[w])
        for sh in shields:
            assert sh['X'+tail]['xy']==pads[h]['xy'] and sh['X'+tail]['net']==sh['P'+tail]['net']==ch
        report.append(dict(channel=ch,signal=signal,module=native_ref+'.'+str(i),socket=w,jumper=j,terminal=t,shield_male=h,shield_underside='X'+tail,shield_pad='P'+tail,check='PASS'))
assert len(report)==len(rows)==17
with (proof/'17-checked-contacts.csv').open('w',newline='') as f:
    out=csv.DictWriter(f,report[0]);out.writeheader();out.writerows(report)
print(result)
