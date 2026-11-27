"""Independent transcription of the Arduino connector sheets. Compare it with the finished contact CSVs."""
from pathlib import Path
import csv
root=Path(__file__).resolve().parents[1]
a={'sense-me':'LPIO0 NC CS COPI CIPO SCLK ADC2 ADC1','vision':'D0 A2 SS COPI CIPO SCK A1 A0','voice':'LPIO0 NC CS COPI CIPO SCLK ADC2 ADC1','sense-env':'P201 P012 P103 P101 P100 P102 P013 P014'}
f={'sense-me':'BHI-DIO BHI-CLK ANNA-DIO ANNA-CLK RESET D11-DIO 1V8 D11-CLK','vision':'SDA-PMIC SCL-PMIC SWDIO SWCLK NRST SWO 1V8 VOTP','voice':'DNP-OTP DNP-1V1 ANNA-DIO ANNA-CLK RESET D11-DIO 1V8 D11-CLK','sense-env':'NC NC P108-SWDIO P300-CLK RESET NC NC NC'}
for m in a:
 srcs={'J1':a[m],'J2':('P101 P100 P109-TX P110-RX RST_EXT GND VCC3V3 NC IN' if m=='sense-env' else 'SDA SCL LPIO1-TX LPIO2-RX LPIO3 GND VDDIO NC VIN'),'J2.fin':f[m],'J5':('VESLOV P112 P100 P101 GND' if m=='sense-env' else 'VESLOV INT SCL SDA GND')}
 if m=='sense-env':srcs['J3']='P103 RST_EXT P100 P101 GND VCC3V3 P914 P012 P013 P201 GND VCC3V3'
 else:srcs.update(J3='NTC VBAT',J4='VBAT NTC GND')
 rows=list(csv.DictReader((root/'docs/pinmaps'/(m+'.csv')).open()));report=[]
 for con,ss in srcs.items():
  for i,s in enumerate(ss.split(),1):
   c=con.split('.')[0];pin=('P' if '.' in con else '')+str(i)
   matching=[r for r in rows if r['host_connector']==c and r['host_pin']==pin]
   assert len(matching)==1 and matching[0]['signal']==s,(m,c,pin,s)
   report.append([c,pin,s,matching[0]['channel'],matching[0]['carrier_pad']])
 with (root/'verification'/('Carrier-'+{'sense-me':'Sense-ME','sense-env':'Sense-Env','voice':'Voice','vision':'Vision'}[m])/'source-pin-review.csv').open('w') as out:
  wr=csv.writer(out);wr.writerow(['manufacturer_reference','pin','reviewed_signal','verified_channel','verified_carrier_pad']);wr.writerows(report)
