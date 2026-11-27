from pathlib import Path
import cadquery as c,json
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.XCAFDoc import XCAFDoc_DocumentTool as DT, XCAFDoc_ShapeTool as ST
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString as S
from OCP.TDF import TDF_LabelSequence,TDF_Label
from OCP.TDataStd import TDataStd_Name
def name(l):
 a=TDataStd_Name()
 return a.Get().ToExtString() if l.FindAttribute(a.GetID_s(),a) else ''
def bbox(s):
 b=s.BoundingBox();return [round(getattr(b,v),4) for v in 'xmin ymin zmin xmax ymax zmax'.split()]
def inspect(f):
 doc=TDocStd_Document(S('BinXCAF'));r=STEPCAFControl_Reader();r.ReadFile(str(f));r.Transfer(doc)
 t=DT.ShapeTool_s(doc.Main()); seq=TDF_LabelSequence();t.GetFreeShapes(seq); root=seq.Value(1)
 data={}; parts=TDF_LabelSequence();ST.GetComponents_s(root,parts)
 for i in range(1,parts.Length()+1):
  lab=parts.Value(i);ref=TDF_Label();ST.GetReferredShape_s(lab,ref);k=name(ref);s=c.Shape.cast(ST.GetShape_s(lab))
  if s.isNull():continue
  data[k]=bbox(s)
  if k=='Board':
   holes=set()
   for e in s.Edges():
    if e.geomType()=='CIRCLE' and .44<e.radius()<.54:
     o=e.arcCenter();holes.add((round(o.x,3),round(o.y,3)))
   print('holes',sorted(holes))
 print(f, {k:v for k,v in data.items() if k=='Board' or k.startswith(('J','ANT','M1','PB','MD','UFL'))},flush=True)
 return data
if __name__=='__main__':
 from layout import ROOT,MODELS,NAMES
 data={}
 for model,sku in MODELS.items():
  board='Carrier-'+NAMES[model].replace(' ','-')
  data[model]=inspect(ROOT/'hardware'/board/'models'/('Nicla-'+sku+'.step'))
 (ROOT/'reference/arduino-step-envelopes-mm.json').write_text(json.dumps(data,indent=1))
