from build import *
def csvw(path,rows):
    with path.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
d=D/'docs'
full=list(csv.DictReader((ROOT/'docs/pinmaps/vision.csv').open()));lines=[];leads=[]
for r in full:
 ch=r['channel'];i=CHANNELS.index(ch)+1 if ch in CHANNELS else None
 r['aux_carrier_socket']=f'AUX1.{i}' if i else '';r['cartridge_plug']=f'AUX2.{i}' if i else '';r['cartridge_landing']=f'L1.{i}' if i else ''
 if i:
    if ch.startswith('C'):lead='Permanent 30 AWG lead from underside J2 fin'
    elif ch in ('D1','D2'):lead='Permanent 30 AWG lead from battery edge pad'
    elif ch in ('D3','D4','D5'):lead='JST ACHR-03V-S, native battery plug'
    elif ch=='E1':lead='Permanent 30 AWG sense lead from +3V3 test pad'
    else:lead='JST SHR-05V-S-B, native ESLOV plug'
    r['host_connection']=lead+f' to cartridge L1.{i}; plated route to underside AUX2.{i}; mates on insertion to carrier AUX1.{i} and copper to '+r['carrier_pad']
    leads.append({'channel':ch,'signal':r['signal'],'native_connector':r['host_connector'],'native_contact':r['host_pin'],'wire_termination':f'L1.{i}','male_plug':f'AUX2.{i}','female_socket':f'AUX1.{i}','carrier_test_land':r['carrier_pad'],'carrier_jumper':r['jumper'],'carrier_terminal':r['terminal'],'shield_pad':r['shield_top'],'method':lead})
 lines.append(r)
csvw(d/'Vision-Rev-D-pin-map.csv',lines);csvw(d/'Cartridge-wiring.csv',leads)
carrier=list(csv.DictReader((SRC/'BOM.csv').open()))
for r in carrier:
 if r['ref'] in ['W3','W4','W5']:r['description']='Integral bank test lands. Active positions have onboard routes to AUX1.'
 if r['ref']=='MOD1':r['description']='Vision ABX00051 fitted to permanent Rev D cartridge'
def item(ref,part,man,desc,side,fp):return dict(ref=ref,qty=1,part=part,manufacturer=man,description=desc,side=side,footprint=fp)
carrier.append(item('AUX1','SSW-109-01-G-D','Samtec','18-contact socket for removable cartridge','top','VisionAuxSocket'))
csvw(D/'hardware'/CARRIER/'BOM.csv',carrier)
parts=[item('AUX2','TSW-109-07-G-D','Samtec','18-pin plug, set post projection to 4.50 mm before soldering','bottom','VisionAuxPlug'),item('L1','integral plated lands','','18 numbered module wire terminations','top','ModuleBondLands'),item('CL1','integral plated lands','','Nine separate capture holes for the existing Vision J2 posts','top','VisionJ2Anchor')]
csvw(D/'hardware'/SHOE/'BOM.csv',parts)
supplies=[('1','JST','SHR-05V-S-B','Vision J5 ESLOV plug for D6–D10'),('5','JST','ASSHSSH28K152','28 AWG precrimped SH leads; cut and dress to the cartridge'),('1','JST','ACHR-03V-S','Vision J4 battery plug for D3–D5'),('3','JST','ASACHSACH28W152','28 AWG precrimped ACH leads for the cartridge'),('as needed','Jonard Tools','R30W-0100','10 fine insulated leads for the J2 fins, J3 edge pads and +3V3 test point'),('as needed','3M','5413','Polyimide electrical insulation and lead retention')]
csvw(d/'Module-side-cables-BOM.csv',[dict(qty=q,manufacturer=m,part=p,description=t) for q,m,p,t in supplies])
