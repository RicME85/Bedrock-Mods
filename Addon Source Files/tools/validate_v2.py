import json,re,glob,os,sys,collections
import os; S=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,S)
import molang_mini as mm
P=sys.argv[1]
probs=[]
def bad(m): probs.append(m)
# 1 json
files=[f for f in glob.glob(P+"/**/*",recursive=True) if os.path.isfile(f)]
J={}
for f in files:
    if f.endswith((".json",".material")):
        try: J[f]=json.load(open(f))
        except Exception as e: bad(f"JSON {f}: {e}")
ent=J[P+"/entity/armor_stand.entity.json"]["minecraft:client_entity"]["description"]
# 2 cross refs
geo_ids={}; 
for f,j in J.items():
    if "/models/entity/" in f:
        for g in j["minecraft:geometry"]: geo_ids[g["description"]["identifier"]]=g
anim_ids={}; ctl_ids=set()
for f,j in J.items():
    if "/animations/" in f: anim_ids.update(j["animations"])
    if "/animation_controllers/" in f: ctl_ids|=set(j["animation_controllers"])
rc_ids={}
for f,j in J.items():
    if "/render_controllers/" in f: rc_ids.update(j["render_controllers"])
vanilla_anims=lambda v: v.startswith("animation.armor_stand") or v.startswith("controller.animation.armor_stand")
for k,v in ent["animations"].items():
    if vanilla_anims(v): continue
    if v not in anim_ids and v not in ctl_ids: bad(f"animation {k}->{v} not defined")
for k,v in ent["geometry"].items():
    if v!="geometry.armor_stand" and v not in geo_ids: bad(f"geometry {k}->{v} missing")
for k,v in ent["textures"].items():
    if not os.path.exists(f"{P}/{v}.png") and v!="textures/entity/armor_stand": bad(f"texture {k}->{v} missing")
for r in ent["render_controllers"]:
    i=r if isinstance(r,str) else list(r)[0]
    if i not in rc_ids and i!="controller.render.armor_stand": bad(f"render controller {i} not defined")
for i,rc in rc_ids.items():
    s=json.dumps(rc)
    for g in re.findall(r"Geometry\.(\w+)",s):
        if g not in ent["geometry"]: bad(f"{i}: Geometry.{g} missing in entity")
    for t in re.findall(r"Texture\.(\w+)",s):
        if t not in ent["textures"]: bad(f"{i}: Texture.{t} missing in entity")
    for m in re.findall(r"Material\.(\w+)",s):
        if m not in ent["materials"]: bad(f"{i}: Material.{m} missing in entity")
for a in ent["scripts"]["animate"]:
    n=a if isinstance(a,str) else list(a)[0]
    if n not in ent["animations"]: bad(f"animate {n} not in animations")
# 3 bone check for animations
key_of={v:k for k,v in ent["geometry"].items()}
for aid,a in anim_ids.items():
    if aid not in ent["animations"].values(): continue
    short=aid.split("animation.asm.")[-1]
    cand=[g for gid,g in geo_ids.items() if gid.endswith("."+short)]
    if not cand: continue   # e.g. screen/sphere share geometries; check by names below
    names={b["name"] for b in cand[0]["bones"]}
    for b in a.get("bones",{}):
        if b not in names: bad(f"{aid}: bone {b} not in geometry {short}")
# 4 molang parse check
def parse_check(code,where):
    try:
        r=mm.Run(code); r.parse_program()
    except Exception as e: bad(f"Molang parse {where}: {e} :: {code[:90]}")
mm.TOK=re.compile(r"\s*(?:(\d+\.?\d*(?:e[+-]?\d+)?)|('[^']*')|([A-Za-z_][A-Za-z_0-9\.]*)|(&&|\|\||==|!=|<=|>=|[-+*/<>?:!(),;{}=]))")
def tokenize(s):
    out=[];i=0
    while i<len(s):
        m=mm.TOK.match(s,i)
        if not m:
            if s[i:].strip()=="": break
            raise SyntaxError("bad token at "+s[i:i+30])
        i=m.end()
        if m.group(1): out.append(("n",float(m.group(1))))
        elif m.group(2): out.append(("s",m.group(2)))
        elif m.group(3): out.append(("id",m.group(3)))
        else: out.append(("op",m.group(4)))
    return out
mm.tokenize=tokenize
_atom=mm.Run.atom
def atom(s):
    k,v=s.peek()
    if k=="s": s.eat(); return ("str",v)
    return _atom(s)
mm.Run.atom=atom
for sec in ("initialize","pre_animation"):
    for l in ent["scripts"][sec]: parse_check(l,sec)
for f,j in J.items():
    if "/animation_controllers/" in f:
        for c in j["animation_controllers"].values():
            for sn,st in c["states"].items():
                for e in st.get("on_entry",[]): parse_check(e,"on_entry "+sn)
# 5 queries inventory + forbidden
allq=collections.Counter()
for f in files:
    if f.endswith((".json",".material")):
        for q in re.findall(r"\b(?:query|q)\.[a-z_0-9]+",open(f).read()): allq[q]+=1
print("queries used:",dict(allq))
for f in files:
    if f.endswith(".json") and "biome_has_any_tag" in open(f).read(): bad("forbidden biome_has_any_tag in "+f)
# 6 sizes
print("files",len(files),"entity pre_animation lines",len(ent["scripts"]["pre_animation"]))
print("PROBLEMS:",len(probs)); [print(" -",p) for p in probs[:40]]
