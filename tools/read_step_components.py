import sys
import cadquery as c
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.XCAFDoc import XCAFDoc_DocumentTool as DT, XCAFDoc_ShapeTool as ST
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString as S
from OCP.TDF import TDF_LabelSequence,TDF_Label
from OCP.TDataStd import TDataStd_Name
def nm(l):
 a=TDataStd_Name()
 return a.Get().ToExtString() if l.FindAttribute(a.GetID_s(),a) else ''
def components(f):
 doc=TDocStd_Document(S('BinXCAF'));r=STEPCAFControl_Reader();r.ReadFile(str(f));r.Transfer(doc);t=DT.ShapeTool_s(doc.Main());q=TDF_LabelSequence();t.GetFreeShapes(q);root=q.Value(1)
 q=TDF_LabelSequence();ST.GetComponents_s(root,q)
 for i in range(1,q.Length()+1):
  inst=q.Value(i);ref=TDF_Label();ST.GetReferredShape_s(inst,ref)
  yield nm(inst),nm(ref),c.Shape.cast(ST.GetShape_s(inst))
if __name__=='__main__':
 for f in sys.argv[1:]:
  for i,r,s in components(f):
   b=s.BoundingBox();print(i,r,[round(getattr(b,v),3) for v in 'xmin ymin zmin xmax ymax zmax'.split()])
