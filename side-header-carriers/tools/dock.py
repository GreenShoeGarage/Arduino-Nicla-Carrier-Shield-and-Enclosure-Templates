"""Inspect actual keyed sockets, male contacts and module registration in each carrier's STEP."""
import sys,json
from config import S,R,model,name
sys.path.insert(0,str(R/'tools'))
from check_stack import bounds,components
from module_dock import keys
obj={}
for n,ref,s in components(S/'mechanical'/(name+'.step')):
    shape=s.translate((0,0,9));obj[n]=(shape,bounds(shape))
zface=obj['W1'][1][5]
# Individual metal pins from the actual module-side header STEP. Dimension-based identification.
positions={}
for ref in ['MH8','MH9']:
    pins=[s for s in obj[ref][0].Solids() if .639<s.BoundingBox().xlen<.641 and .639<s.BoundingBox().ylen<.641]
    positions[ref]=sorted([(round((b[0]+b[3])/2,4),round((b[1]+b[4])/2,4),round(zface-b[2],4)) for b in map(bounds,pins)])
sig=[p for p in positions['MH8']+positions['MH9'] if p[0] in (7.38,27.70)]
key=[p for p in positions['MH8'] if p[0]==4.84]
assert len(sig)==17 and len(key)==3 and all(3.68<=p[2]<=6.35 for p in sig)
# Sample material at the opening of each coded cavity and confirm all 14 polarizers from geometry.
def blocked(ref,x,n):
    sh=obj[ref][0];sb=sh.BoundingBox()
    return {i for i in range(1,n+1) if sh.isInside((x,-64.73+(i-1)*2.54,sb.zmax-.10),1e-5)}
keyed={i for i in range(1,9) if any(abs(p[1]-(-64.73+(i-1)*2.54))<.002 for p in key)}
west=blocked('W1',4.84,8);east=blocked('W2',30.24,9)
assert keyed==keys(model) and west==set(range(1,9))-keyed and east==set(range(1,10))
assert not blocked('W1',7.38,8) and not blocked('W2',27.70,9)

# Eight/Nine actual Nicla board holes, as circles in the exported manufacturer STEP.
host_shape=obj['MOD1'][0]
candidates=[s for s in host_shape.Solids() if abs(s.BoundingBox().xlen-22.86)<.005 and abs(s.BoundingBox().ylen-22.86)<.005]
sub=next(s for s in candidates if .75<s.BoundingBox().zlen<1.15)
holes=set()
for e in sub.Edges():
    if e.geomType()=='CIRCLE' and .43<e.radius()<.56:
        q=e.arcCenter();holes.add((round(q.x,3),round(q.y,3)))
if model=='sense-env':
    # Arduino's STEP fills these holes. Use the dimensioned header drawing and its 1 mm drill.
    drawing={(round(7.38 if n==8 else 27.7,3),round(-64.73+j*2.54,3)) for n in (8,9) for j in range(n)}
    assert {(round(x,3),round(y,3)) for x,y,_ in sig}==drawing
    hole_basis='Arduino dimension drawing and 1.00 mm published hole only; supplied STEP omits the bores. Gauge physical board.'
else:
    assert all(any(abs(a-x)<.015 and abs(b-y)<.015 for a,b in holes) for x,y,_ in sig),(model,sig,holes)
    hole_basis='17 cylindrical bores recovered from the imported Arduino STEP'


tests=[]
for host in ['sense-me','vision','voice','sense-env']:
    for reverse in (False,True):
        for shift in (-1,0,1):
            shifted={((9-i if reverse else i)+shift) for i in keys(host)}
            blocked=sorted(shifted & (east if reverse else west))
            assert bool(blocked)==(host!=model or reverse or shift!=0)
            tests.append(dict(host=host,reversed=reverse,offset=shift,blocked_at=blocked))
result=dict(contacts=len(sig),insertion_mm=[min(j[2] for j in sig),max(j[2] for j in sig)],
            retained_keys=sorted(keyed),key_lead_mm=round(key[0][2]-sig[0][2],2),basis=hole_basis,mating_tests=tests)
(S/'verification/Socket-mating.json').write_text(json.dumps(result,indent=2)+'\n')
print(model,result['basis'],result['retained_keys'],result['insertion_mm'],flush=True)
