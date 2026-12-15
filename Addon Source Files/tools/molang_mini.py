"""Tiny Molang subset interpreter with float32 arithmetic, for testing my own expressions.
Not the game's engine - only proves the arithmetic logic and float32 exactness."""
import re, math
import numpy as np
F=np.float32
TOK=re.compile(r"\s*(?:(\d+\.?\d*(?:e[+-]?\d+)?)|([A-Za-z_][A-Za-z_0-9\.]*)|(&&|\|\||==|!=|<=|>=|[-+*/<>?:!(),;{}=]))")
def tokenize(s):
    out=[];i=0
    while i<len(s):
        m=TOK.match(s,i)
        if not m:
            if s[i:].strip()=="" : break
            raise SyntaxError("bad token at "+s[i:i+30])
        i=m.end()
        out.append(("n",float(m.group(1))) if m.group(1) else (("id",m.group(2)) if m.group(2) else ("op",m.group(3))))
    return out
class Run:
    def __init__(s,code,env=None):
        s.t=tokenize(code); s.p=0; s.v=env if env is not None else {}; s.ops=0
    def peek(s): return s.t[s.p] if s.p<len(s.t) else (None,None)
    def eat(s,val=None):
        k,v=s.peek()
        if val is not None and v!=val: raise SyntaxError(f"expected {val} got {v} at {s.p}")
        s.p+=1; return v
    # parse+execute in one pass using skip mode for loops: we pre-parse into AST instead
    def parse_program(s):
        stmts=[]
        while s.p<len(s.t) and s.peek()[1]!="}":
            stmts.append(s.stmt())
        return stmts
    def stmt(s):
        k,v=s.peek()
        if k=="id" and v=="loop":
            s.eat(); s.eat("("); n=s.expr(); s.eat(","); s.eat("{"); body=s.parse_program(); s.eat("}"); s.eat(")"); s.eat(";")
            return ("loop",n,body)
        name=s.eat(); s.eat("="); e=s.expr(); s.eat(";")
        return ("set",name,e)
    def expr(s): return s.tern()
    def tern(s):
        c=s.orr()
        if s.peek()[1]=="?":
            s.eat(); a=s.tern(); s.eat(":"); b=s.tern(); return ("?",c,a,b)
        return c
    def orr(s):
        a=s.andd()
        while s.peek()[1]=="||": s.eat(); a=("||",a,s.andd())
        return a
    def andd(s):
        a=s.eq()
        while s.peek()[1]=="&&": s.eat(); a=("&&",a,s.eq())
        return a
    def eq(s):
        a=s.rel()
        while s.peek()[1] in ("==","!="): o=s.eat(); a=(o,a,s.rel())
        return a
    def rel(s):
        a=s.add()
        while s.peek()[1] in ("<",">","<=",">="): o=s.eat(); a=(o,a,s.add())
        return a
    def add(s):
        a=s.mul()
        while s.peek()[1] in ("+","-"): o=s.eat(); a=(o,a,s.mul())
        return a
    def mul(s):
        a=s.un()
        while s.peek()[1] in ("*","/"): o=s.eat(); a=(o,a,s.un())
        return a
    def un(s):
        if s.peek()[1]=="-": s.eat(); return ("neg",s.un())
        if s.peek()[1]=="!": s.eat(); return ("!",s.un())
        return s.atom()
    def atom(s):
        k,v=s.peek()
        if k=="n": s.eat(); return ("num",F(v))
        if v=="(": s.eat(); e=s.expr(); s.eat(")"); return e
        if k=="id":
            s.eat()
            if s.peek()[1]=="(":
                s.eat(); args=[]
                if s.peek()[1]!=")":
                    args.append(s.expr())
                    while s.peek()[1]==",": s.eat(); args.append(s.expr())
                s.eat(")"); return ("call",v,args)
            return ("var",v)
        raise SyntaxError(f"unexpected {v}")
    def ev(s,n):
        s.ops+=1
        t=n[0]
        if t=="num": return n[1]
        if t=="var":
            name=n[1].replace("variable.","v.").replace("temp.","t.").replace("t.","v.t_") if False else n[1].replace("variable.","v.")
            return s.v.get(name,F(0))
        if t=="neg": return F(-s.ev(n[1]))
        if t=="!": return F(0) if s.ev(n[1])!=0 else F(1)
        if t=="?": return s.ev(n[2]) if s.ev(n[1])!=0 else s.ev(n[3])
        if t=="||": return F(1) if (s.ev(n[1])!=0 or s.ev(n[2])!=0) else F(0)
        if t=="&&": return F(1) if (s.ev(n[1])!=0 and s.ev(n[2])!=0) else F(0)
        if t in ("==","!=","<",">","<=",">="):
            a,b=s.ev(n[1]),s.ev(n[2]); r={"==":a==b,"!=":a!=b,"<":a<b,">":a>b,"<=":a<=b,">=":a>=b}[t]; return F(1 if r else 0)
        if t in "+-*/":
            a,b=s.ev(n[1]),s.ev(n[2])
            with np.errstate(all="ignore"):
                return {"+":F(a+b),"-":F(a-b),"*":F(a*b),"/":F(a/b)}[t]
        if t=="call":
            name,args=n[1],[s.ev(a) for a in n[2]]
            if name=="math.floor": return F(math.floor(args[0]))
            if name=="math.mod": return F(math.fmod(float(args[0]),float(args[1])))
            if name=="math.abs": return F(abs(args[0]))
            if name=="math.sin": return F(math.sin(math.radians(float(args[0]))))
            if name=="math.cos": return F(math.cos(math.radians(float(args[0]))))
            raise NameError(name)
        raise ValueError(t)
    def exec(s,stmts):
        for st in stmts:
            if st[0]=="set":
                s.v[st[1].replace("variable.","v.")]=s.ev(st[2])
            else:
                for _ in range(int(s.ev(st[1]))): s.exec(st[2])
def run(code,env=None):
    r=Run(code,env); prog=r.parse_program(); r.exec(prog); return r
