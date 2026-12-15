# Reference Bedrock slime chunk test + limb-arithmetic model that mirrors the planned Molang
import math
M32=0xFFFFFFFF
def mt_first(seed):
    mt=[0]*624; mt[0]=seed&M32
    for i in range(1,624):
        p=mt[i-1]^(mt[i-1]>>30)
        mt[i]=(1812433253*p+i)&M32
    y=(mt[0]&0x80000000)|(mt[1]&0x7fffffff)
    v=mt[397]^(y>>1)^(0x9908b0df if y&1 else 0)
    v^=v>>11; v^=(v<<7)&0x9d2c5680; v^=(v<<15)&0xefc60000; v^=v>>18
    return v&M32
def is_slime(cx,cz):
    seed=((cx*522133279)&M32)^(cz&M32)
    return mt_first(seed)%10==0
if __name__=="__main__":
    # known positives from community tables: (0,0)? print a small map
    for z in range(-3,4):
        print("".join("S" if is_slime(x,z) else "." for x in range(-3,4)))
