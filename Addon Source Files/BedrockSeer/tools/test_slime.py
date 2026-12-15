import sys,random,time
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ref import is_slime
from molang_mini import run,F,Run
from slime_molang import cell_code, full_code
# 1) single-cell test
cc=cell_code(); r0=Run(cc); prog=r0.parse_program()
rng=random.Random(5); bad=0; n=0
tests=[(0,0),(1,0),(-1,-1),(-3,5),(1875000,-1875000),(-1875000,1875000),(12345,-6789),(4194304,1),(-4194305,-4194305)]
tests+= [(rng.randint(-1875000,1875000),rng.randint(-1875000,1875000)) for _ in range(150)]
tests+= [(x,z) for x in range(-6,7) for z in range(-6,7)]
t0=time.time()
for cx,cz in tests:
    r=Run(cc); r.v={"v.sl_ci":F(cx),"v.sl_ck":F(cz)}; r.exec(prog)
    got=int(r.v["v.sl_r"]); exp=int(is_slime(cx,cz)); n+=1
    if got!=exp: bad+=1; print("MISMATCH",cx,cz,got,exp) if bad<8 else None
print("cells tested",n,"mismatches",bad,"s",round(time.time()-t0,1),"ops/cell",r.ops)
# 2) full grid test
fc=full_code(); R=Run(fc); P=R.parse_program()
for (ccx,ccz) in [(0,0),(-10,25),(123456,-654321)]:
    R=Run(fc); R.v={"v.sl_ccx":F(ccx),"v.sl_ccz":F(ccz)}; R.exec(P)
    ok=True
    for nn in range(49):
        ci=ccx+nn%7-3; ck=ccz+nn//7-3
        m=int(R.v["v.sl_m0"]) if nn<17 else (int(R.v["v.sl_m1"]) if nn<34 else int(R.v["v.sl_m2"]))
        bit=(m>>(nn%17))&1
        if bit!=int(is_slime(ci,ck)): ok=False; print("grid mismatch",ccx,ccz,nn)
    print("grid",ccx,ccz,"ok" if ok else "BAD", "masks",R.v["v.sl_m0"],R.v["v.sl_m1"],R.v["v.sl_m2"],"ops",R.ops)
