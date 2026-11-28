from pathlib import Path
from collections import Counter
import struct,json
import numpy as np
D=Path(__file__).resolve().parents[1];rows=[]
for p in (D/'mechanical').glob('*.stl'):
 data=p.read_bytes();n=struct.unpack_from('<I',data,80)[0];assert len(data)==84+50*n
 d=np.dtype([('normal','<f4',(3,)),('vertices','<f4',(3,3)),('tag','<u2')]);tris=np.frombuffer(data,offset=84,dtype=d)['vertices'].astype(np.float64)
 pts,ind=np.unique(np.round(tris.reshape(-1,3),5),axis=0,return_inverse=True);ind=ind.reshape(-1,3)
 edges=Counter(tuple(sorted([int(t[i]),int(t[(i+1)%3])])) for t in ind for i in range(3))
 assert all(v==2 for v in edges.values())
 orient=Counter((int(t[i]),int(t[(i+1)%3])) for t in ind for i in range(3));assert all(orient[a,b]==orient[b,a] for a,b in edges)
 vol=float(np.einsum('ij,ij->i',tris[:,0],np.cross(tris[:,1],tris[:,2])).sum()/6)
 assert vol>0
 rows.append(dict(file=p.name,mm_extent=(pts.max(0)-pts.min(0)).round(3).tolist(),watertight=True,consistent_winding=True,volume_mm3=round(vol,3),triangles=n))
(D/'verification/Print-meshes.json').write_text(json.dumps(rows,indent=2));print(rows)
