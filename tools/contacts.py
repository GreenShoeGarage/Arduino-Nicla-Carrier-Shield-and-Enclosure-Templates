"""Physical-contact records, in manufacturer connector order. Duplicate aliases stay separate."""
from layout import *
import csv
def contacts(m):
    env=m=='sense-env'; vision=m=='vision'; voice=m=='voice'
    ext='0..3.3 V' if env else '0..VDDIO_EXT (1.8..3.3 V)'
    adc='0..3.3 V' if env else '0..1.8 V working range'
    a=('P201 P012 P103 P101 P100 P102 P013 P014' if env else ('D0 A2 SS COPI CIPO SCK A1 A0' if vision else 'LPIO0 NC CS COPI CIPO SCLK ADC2 ADC1')).split()
    b=('P101 P100 P109-TX P110-RX RST_EXT GND VCC3V3 NC IN' if env else 'SDA SCL LPIO1-TX LPIO2-RX LPIO3 GND VDDIO NC VIN').split()
    c=('NC NC P108-SWDIO P300-CLK RESET NC NC NC' if env else ('SDA-PMIC SCL-PMIC SWDIO SWCLK NRST SWO 1V8 VOTP' if vision else ('DNP-OTP DNP-1V1 ANNA-DIO ANNA-CLK RESET D11-DIO 1V8 D11-CLK' if voice else 'BHI-DIO BHI-CLK ANNA-DIO ANNA-CLK RESET D11-DIO 1V8 D11-CLK'))).split()
    d=('SPARE SPARE SPARE SPARE SPARE VESLOV P112 P100 P101 GND' if env else 'NTC VBAT VBAT NTC GND VESLOV INT SCL SDA GND').split()
    e=('P103 RST_EXT P100 P101 GND VCC3V3 P914 P012 P013 P201 GND VCC3V3' if env else ' '.join(['SPARE']*12)).split()
    if not env:e[0]="3V3-TP"
    if m=="sense-me":e[1]="BHI-INT"
    ret=[]
    for bank,signals in zip('ABCDE',(a,b,c,d,e)):
        for i,s in enumerate(signals,1):
            ci='';p=str(i);v=ext;direction='I/O';method='';note=''
            if bank in 'AB':
                ci='J1' if bank=='A' else 'J2';method='removable module male signal pin into carrier female socket, inner row'
                if bank=='A' and (i in (7,8) or (i==2 and (env or vision))):
                    v=adc;direction='analog input / alternate GPIO per model'
                    if env:note='330 ohm series resistor on J1 analog connection'
                if bank=='B' and i==3:direction='TX output / alternate GPIO'
                if bank=='B' and i==4:direction='RX input / alternate GPIO'
                if bank=='B' and i==5 and env:direction='reset input, assert low'
            if bank=='C':
                ci='J2';p='P'+str(i);method='insulated 30 AWG lead soldered to underside fin before module installation'
                v='0..3.3 V' if env else '0..1.8 V'
                if not env and not vision and i in (6,8):
                    v='0..3.3 V (SAMD11)';note='Datasheet P6=SWDIO, P8=SWCLK. Pinout MCU pad aliases conflict. Trace PA31/PA30 on received revision before driving.';direction='debug; meter first'
                if voice and i in (1,2):method='no host wire (DNP links on module)';v='no drive';direction='reserved';note='Connector schematic R47/R39 DNP and full pinout NC; datasheet calls these BMI debug.'
                if vision and i==8:method='no host wire; isolated numbered position';v='no drive';direction='factory reserved';note='VOTP_PMIC must stay disconnected.'
                if not env and i==7:direction='reference output, sense only';v='1.8 V';note='No rail injection or external load'
                if i==5:direction='reset input; assert low only'
                if not env and not vision and i==5:v='1.8 V logic; open drain only'
                if vision and i==6:direction='SWO output'
            if bank=='D':
                if i<3:ci='J3';method='insulated lead to battery castellated pad'
                elif i<6:ci='J4';p=str(i-2);method='ACHR-03V-S three-contact pigtail'
                else:ci='J5';p=str(i-5);method='SHR-05V-S-B five-contact pigtail'
                if not env and i in (9,8,7):note='Measure idle high on host with intended supply; shared translated bus. Open drain on SDA/SCL; avoid additional pullups until measured.'
            if bank=='E':
                ci='J3';method='individual 30 AWG lead to numbered PMOD land; header unpopulated'
                if not env and s!='SPARE':
                    ci='TP';p='+3V3' if i==1 else 'BHI INT';method='30 AWG insulated sense lead to documented test pad; strain-relieve on removable module harness'
                    v='3.3 V when present' if i==1 else '0..1.8 V';direction='sense-only output'
                    note='See official full pinout test-point picture; do not inject power or drive this node.'
                if i in (8,9) and env:v=adc;direction='analog input / GPIO'
                if env and i==2:direction='reset input, assert low'
            if s=='SPARE':ci='';p='';direction='unused';v='no drive';method='unpopulated source';note='Independent parked shield lane'
            if s=='NC':direction='NC';v='no drive';note='Preserved physical position; no user signal.'
            if s=='GND':direction='return';v='0 V'
            if s=='NTC':direction='thermistor sense';v='passive thermistor only'
            if s=='VBAT':direction='cell input and charger output';v='1S rechargeable Li-ion/LiPo, 3.7 V nominal'
            if s in ('VIN','IN'):direction='input';v='2.3..6.5 V' if env else '3.5..5.5 V'
            if s=='VDDIO':direction='output by default; external reference only after disabling internal regulator';v='1.8..3.3 V'
            if s=='VCC3V3':direction='regulated output or external 3.3 V bypass input, single source';v='3.3 V'
            if s=='VESLOV':direction='input';v='5 V nominal';note='Same net as J2.9 on Env' if env else 'External 5 V input'
            if m=='sense-me' and ((bank=='B' and i in (1,2)) or (bank=='D' and i in (8,9))):note='Sense ME schematic sheet 2 shows 10k pullups R36/R37 to VESLOV. Check idle level before attaching any external I2C device, especially when ESLOV supplies 5 V.'
            if env and s=='RST_EXT':note='R5 0 ohm option to RESET; check fitted board.'
            idx='ABCDE'.index(bank)+1;chan=bank+str(i)
            ret.append(dict(model=m,host_connector=ci,host_pin=p,signal=s,channel=chan,host_connection=method,carrier_pad=f'W{idx}.{i}',jumper=f'J{idx}.{i}',terminal=f'TB{idx}.{i}',stack_male=f'H{idx}.{i}',shield_underside=f'X{idx}.{i}',shield_top=f'P{idx}.{i}',voltage=v,direction=direction,notes=note))
    # Both halves of the detachable auxiliary harness use the same moulded cavity number.
    groups={'sense-me':12,'vision':10,'voice':14,'sense-env':20}
    cavity=0
    for rec in ret:
        ch=rec['channel']
        if ch.startswith('C') or ch in ('D1','D2') or ch.startswith('E'):
            if rec['host_connector'] and not rec['host_connection'].startswith(('no host wire','unpopulated')):
                cavity+=1
                rec['host_connection']+=f" via detachable {groups[m]}-way AUX cavity {cavity}"
    assert cavity<=(groups[m])
    return ret
def native(m):
    r=[]
    def add(c,p,s,v,d,what):r.append(dict(model=m,host_connector=c,host_pin=str(p),signal=s,channel='',host_connection='native only',carrier_pad='',jumper='',terminal='',stack_male='',shield_underside='',shield_top='',voltage=v,direction=d,notes=what))
    if m!='sense-env':
        for i,(s,v,d) in enumerate([('VBUS','4.8..5.5 V','input'),('D-','USB differential','bidirectional'),('D+','USB differential','bidirectional'),('ID','USB ID','native'),('GND','0 V','return')],1):add('J7',i,s,v,d,'Native Micro-USB receptacle; no branch on USB pair.')
        add('J7','shell','USB shell','native shield','shield','Connector shell and mechanical tabs remain on the module.')
    if m=='voice':
        for i,(s,v,d) in enumerate([('1V8_MIC','1.8 V','output'),('GND','0 V','return'),('PDMDIN1','0..1.8 V','input'),('PDMCLK1','0..1.8 V','output')],1):add('J6',i,s,v,d,'Native Hirose FH33J-4S-0.5SH(99) microphone flex; dedicated PDM interface.')
    if m=='vision':
        add('J6','center','RF','50 ohm RF','bidirectional','Native U.FL and included external antenna.');add('J6','shell','RF_GND','0 V','return','Native RF connector.')
        for i,sig in enumerate('AGND AVDD GND NC VSYNC HREF SCL SDA NC DGND IOVDD DVDD DGND MCLK DGND PCLK D0 D1 D2 D3 D4 D5 D6 D7'.split(),1):
            v='0 V' if 'GND' in sig else ('2.8 V' if sig=='AVDD' else ('no drive' if sig=='NC' else '1.8 V'))
            direct='return' if 'GND' in sig else ('unused' if sig=='NC' else ('to camera' if sig in ('MCLK','AVDD','IOVDD','DVDD','SCL') else ('bidirectional' if sig=='SDA' else 'from camera')))
            add('J8',i,sig,v,direct,'Native Molex 505550-2420 camera flex; see connectors on schematic sheet 7.')
        for j in range(1,5):add('J8','M'+str(j),'SHIELD','0 V','return','Camera connector mechanical ground tab.')
    if m!='sense-env':
        tps={'vision':'3V3 D_P D_N','voice':'CLK_32k768 SCLK0 CIPO0 COPI0 CS0 CIPO_SENSOR COPI_SENSOR CS1_SENSOR SCLK_SENSOR 3V3 D- D+','sense-me':'BHI_INT BMP_SCLK BMP_SDI BMP_CS BMP_SDO BME_CS FLASH_CLK FLASH_D0 FLASH_D3 FLASH_D2 FLASH_D1 FLASH_CS 3V3 D_P D_N'}[m]
        for s in (s for s in tps.split() if s not in ('3V3','BHI_INT')):
            usb=s in ('D_P','D_N','D-','D+')
            domain='USB differential, no external drive' if usb else '1.8 V internal domain; high-impedance probe only'
            add('TP',s,s,domain,'native bus, observation only','Factory/internal test pad located in official full pinout; no permanent stub.')
    return r
def csvout(path,rows):
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':
    for m in MODELS:csvout(ROOT/'docs/pinmaps'/f'{m}.csv',contacts(m)+native(m))
