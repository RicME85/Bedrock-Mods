"""Generate my own Molang for the Bedrock slime-chunk test (limb arithmetic, 11/11/10-bit limbs).
Algorithm: seed=(cx*522133279)^cz (32-bit), MT19937 first output, %10==0.  Written from the algorithm,
not copied from any pack."""
M32=0xFFFFFFFF
def limbs(c): return (c&2047,(c>>11)&2047,(c>>22)&1023)
MASK1=limbs(0x9d2c5680); MASK2=limbs(0xefc60000); MAT=limbs(0x9908b0df)
def xor3(dst,a,b):
    """dst limbs = a ^ b (limb expressions are strings)"""
    s=[]
    s.append("v.sl_bt=1;"+"".join(f"v.{dst[i]}=0;" for i in range(3)))
    body="".join(f"v.{dst[i]}=v.{dst[i]}+math.mod(math.floor({a[i]}/v.sl_bt)+math.floor({b[i]}/v.sl_bt),2)*v.sl_bt;" for i in range(3))
    s.append("loop(11,{"+body+"v.sl_bt=v.sl_bt*2;});")
    return "".join(s)
def and_const(dst,a,m):
    s="v.sl_bt=1;"+"".join(f"v.{dst[i]}=0;" for i in range(3))
    body="".join(f"v.{dst[i]}=v.{dst[i]}+math.mod(math.floor({a[i]}/v.sl_bt),2)*math.mod(math.floor({m[i]}/v.sl_bt),2)*v.sl_bt;" for i in range(3))
    return s+"loop(11,{"+body+"v.sl_bt=v.sl_bt*2;});"
def V(*n): return [f"v.{x}" for x in n]
def cell_code():
    """Computes v.sl_r (0/1) for chunk (v.sl_ci, v.sl_ck)."""
    c=[]
    # two's complement limbs of x and z
    for nm,src in (("x","v.sl_ci"),("z","v.sl_ck")):
        c.append(f"v.sl_{nm}0=math.mod(math.mod({src},2048)+2048,2048);"
                 f"v.sl_{nm}1=math.mod(math.mod(math.floor({src}/2048),2048)+2048,2048);"
                 f"v.sl_{nm}2=math.mod(math.mod(math.floor({src}/4194304),1024)+1024,1024);")
    # a = x*522133279 mod 2^32  (limbs 1823, 995, 124)
    c.append("v.sl_p=v.sl_x0*1823;v.sl_a0=math.mod(v.sl_p,2048);"
             "v.sl_p=math.floor(v.sl_p/2048)+v.sl_x1*1823+v.sl_x0*995;v.sl_a1=math.mod(v.sl_p,2048);"
             "v.sl_p=math.floor(v.sl_p/2048)+v.sl_x2*1823+v.sl_x1*995+v.sl_x0*124;v.sl_a2=math.mod(v.sl_p,1024);")
    c.append(xor3(["sl_s0","sl_s1","sl_s2"],V("sl_a0","sl_a1","sl_a2"),V("sl_z0","sl_z1","sl_z2")))
    # keep mt[0]
    c.append("v.sl_f2=v.sl_s2;v.sl_i=1;")
    step=("v.sl_lo=math.mod(v.sl_s0,4);v.sl_hi=math.floor(v.sl_s2/256);"
          "v.sl_u0=v.sl_s0-v.sl_lo+math.mod(v.sl_lo+v.sl_hi,2)+math.mod(math.floor(v.sl_lo/2)+math.floor(v.sl_hi/2),2)*2;"
          "v.sl_p=v.sl_u0*357+v.sl_i;v.sl_t0=math.mod(v.sl_p,2048);"
          "v.sl_p=math.floor(v.sl_p/2048)+v.sl_s1*357+v.sl_u0*241;v.sl_t1=math.mod(v.sl_p,2048);"
          "v.sl_p=math.floor(v.sl_p/2048)+v.sl_s2*357+v.sl_s1*241+v.sl_u0*432;v.sl_t2=math.mod(v.sl_p,1024);"
          "v.sl_s0=v.sl_t0;v.sl_s1=v.sl_t1;v.sl_s2=v.sl_t2;")
    # i=1 -> mt[1]
    c.append(step)
    c.append("v.sl_g0=v.sl_s0;v.sl_g1=v.sl_s1;v.sl_g2=v.sl_s2;")
    c.append("loop(396,{v.sl_i=v.sl_i+1;"+step+"});")   # i=2..397 -> mt[397] in s
    # y = (mt0 & 0x80000000)|(mt1 & 0x7fffffff); y limbs
    c.append("v.sl_y0=v.sl_g0;v.sl_y1=v.sl_g1;v.sl_y2=math.mod(v.sl_g2,512)+math.floor(v.sl_f2/512)*512;"
             "v.sl_odd=math.mod(v.sl_y0,2);"
             "v.sl_h0=math.floor(v.sl_y0/2)+math.mod(v.sl_y1,2)*1024;v.sl_h1=math.floor(v.sl_y1/2)+math.mod(v.sl_y2,2)*1024;v.sl_h2=math.floor(v.sl_y2/2);")
    c.append("v.sl_k0=v.sl_odd*%d;v.sl_k1=v.sl_odd*%d;v.sl_k2=v.sl_odd*%d;"%MAT)
    c.append(xor3(["sl_w0","sl_w1","sl_w2"],V("sl_s0","sl_s1","sl_s2"),V("sl_h0","sl_h1","sl_h2")))
    c.append(xor3(["sl_v0","sl_v1","sl_v2"],V("sl_w0","sl_w1","sl_w2"),V("sl_k0","sl_k1","sl_k2")))
    # temper 1: v ^= v>>11  -> (v1, v2, 0)
    c.append(xor3(["sl_w0","sl_w1","sl_w2"],V("sl_v0","sl_v1","sl_v2"),["v.sl_v1","v.sl_v2","0"]))
    # temper 2: v ^= (v<<7)&0x9d2c5680
    c.append("v.sl_q0=math.mod(v.sl_w0*128,2048);v.sl_q1=math.mod(math.floor(v.sl_w0/16)+v.sl_w1*128,2048);v.sl_q2=math.mod(math.floor(v.sl_w1/16)+v.sl_w2*128,1024);")
    c.append(and_const(["sl_r0","sl_r1","sl_r2"],V("sl_q0","sl_q1","sl_q2"),MASK1))
    c.append(xor3(["sl_v0","sl_v1","sl_v2"],V("sl_w0","sl_w1","sl_w2"),V("sl_r0","sl_r1","sl_r2")))
    # temper 3: v ^= (v<<15)&0xefc60000   (<<15 = <<11 then <<4)
    c.append("v.sl_q0=0;v.sl_q1=math.mod(v.sl_v0*16,2048);v.sl_q2=math.mod(math.floor(v.sl_v0/128)+v.sl_v1*16,1024);")
    c.append(and_const(["sl_r0","sl_r1","sl_r2"],V("sl_q0","sl_q1","sl_q2"),MASK2))
    c.append(xor3(["sl_w0","sl_w1","sl_w2"],V("sl_v0","sl_v1","sl_v2"),V("sl_r0","sl_r1","sl_r2")))
    # temper 4: v ^= v>>18 -> l0=floor(v1/128)+mod(v2,128)*16 ; l1=floor(v2/128)
    c.append("v.sl_q0=math.floor(v.sl_w1/128)+math.mod(v.sl_w2,128)*16;v.sl_q1=math.floor(v.sl_w2/128);")
    c.append(xor3(["sl_v0","sl_v1","sl_v2"],V("sl_w0","sl_w1","sl_w2"),["v.sl_q0","v.sl_q1","0"]))
    # v mod 10 == 0 ?
    c.append("v.sl_r=(math.mod(math.mod(v.sl_v2*4,10)+math.mod(v.sl_v1*8,10)+v.sl_v0,10)==0)?1:0;")
    return "".join(c)
def full_code():
    return ("v.sl_cx=v.sl_ccx;v.sl_cz=v.sl_ccz;v.sl_m0=0;v.sl_m1=0;v.sl_m2=0;v.sl_n=0;v.sl_pw=1;"
            "loop(49,{v.sl_ci=v.sl_cx+math.mod(v.sl_n,7)-3;v.sl_ck=v.sl_cz+math.floor(v.sl_n/7)-3;"
            +cell_code()+
            "v.sl_pw=(math.mod(v.sl_n,17)==0)?1:v.sl_pw;"
            "v.sl_m0=v.sl_m0+((v.sl_n<17)?v.sl_r*v.sl_pw:0);"
            "v.sl_m1=v.sl_m1+((v.sl_n>16&&v.sl_n<34)?v.sl_r*v.sl_pw:0);"
            "v.sl_m2=v.sl_m2+((v.sl_n>33)?v.sl_r*v.sl_pw:0);"
            "v.sl_pw=v.sl_pw*2;v.sl_n=v.sl_n+1;});v.sl_done=1;")
if __name__=="__main__":
    c=full_code(); print(len(c))

def start_code():
    return "v.sl_cx=v.sl_ccx;v.sl_cz=v.sl_ccz;v.sl_n=0;v.sl_pw=1;v.sl_n0=0;v.sl_n1=0;v.sl_n2=0;"
def step_code():
    """One cell per call; accumulates into v.sl_n0/n1/n2 (next masks); bit index = cell number"""
    return ("v.sl_ci=v.sl_cx+math.mod(v.sl_n,7)-3;v.sl_ck=v.sl_cz+math.floor(v.sl_n/7)-3;"
            +cell_code()+
            "v.sl_pw=(math.mod(v.sl_n,17)==0)?1:v.sl_pw;"
            "v.sl_n0=v.sl_n0+((v.sl_n<17)?v.sl_r*v.sl_pw:0);"
            "v.sl_n1=v.sl_n1+((v.sl_n>16&&v.sl_n<34)?v.sl_r*v.sl_pw:0);"
            "v.sl_n2=v.sl_n2+((v.sl_n>33)?v.sl_r*v.sl_pw:0);"
            "v.sl_pw=v.sl_pw*2;v.sl_n=v.sl_n+1;")
def finish_code():
    return "v.sl_m0=v.sl_n0;v.sl_m1=v.sl_n1;v.sl_m2=v.sl_n2;v.sl_done=1;"
