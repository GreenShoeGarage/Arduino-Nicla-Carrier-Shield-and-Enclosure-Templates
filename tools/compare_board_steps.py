"""Re-export all boards to temporary STEP files and check the published assembly geometry."""
import json,tempfile,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from read_step_components import components
r=Path(__file__).resolve().parents[1]
def descriptor(i,s):
 b=s.BoundingBox()
 return (len(s.Solids()),*[round(getattr(b,k),4) for k in ['xmin','ymin','zmin','xmax','ymax','zmax']],round(s.Volume(),3))
def features(f):
 d={}
 for i,k,s in components(f):
  key=i if not i.startswith('=>') else 'PCB'
  d[key]=descriptor(key,s)
 return d
def compare(src):
 board=src.stem
 with tempfile.TemporaryDirectory() as tmp:
  out=Path(tmp)/(board+'.step')
  cmd=['kicad-cli','pcb','export','step','--force','--user-origin','0x0mm','-o',str(out),str(src)]
  subprocess.run(cmd,check=True,capture_output=True)
  a=features(out);b=features(r/'mechanical/boards'/out.name)
  assert a==b,(board,[(k,a[k],b.get(k)) for k in a if a[k]!=b.get(k)])
  (r/'verification'/board/'final-STEP-comparison.json').write_text(json.dumps(dict(project=board,matching_components=len(a),matched='Final native board STEP re-export and packaged STEP match by component designator, solid count, XYZ minima/maxima to 0.0001 mm and solid volume to 0.001 cubic mm.'),indent=2)+'\n')
  print(board,len(a),flush=True)
with ThreadPoolExecutor(2) as ex:list(ex.map(compare,sorted((r/'hardware').glob('*/*.kicad_pcb'))))
