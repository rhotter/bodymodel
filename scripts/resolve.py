stl_ids = set(open("stl_ids.txt").read().split())

# parse composite_parts.txt: composite_id, composite_name, primitive_id, primitive_name
comp = {}      # composite_id -> list[(pid, pname)]
name = {}
with open("composite_parts.txt") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) < 4: continue
        cid, cname, pid, pname = p[0], p[1], p[2], p[3]
        comp.setdefault(cid, []).append((pid, pname))
        name[pid] = pname; name[cid] = cname

def closure(root):
    seen=set(); out={}
    stack=[root]
    while stack:
        x=stack.pop()
        if x in seen: continue
        seen.add(x)
        for pid,pname in comp.get(x, []):
            out[pid]=pname
            if pid in comp: stack.append(pid)
    return out

skel = closure("FMA23881")          # skeletal system
bone_ids = sorted([i for i in skel if i in stl_ids])

resp = closure("FMA7158")           # respiratory system
AIRKW = ("lung","trachea","bronch","larynx")
air_ids = sorted([i for i in resp if i in stl_ids and any(k in resp[i].lower() for k in AIRKW)])

print("bone meshes:", len(bone_ids))
print("air meshes:", len(air_ids))
print("air names:", sorted(set(resp[i] for i in air_ids)))
open("bone_ids.txt","w").write("\n".join(bone_ids))
open("air_ids.txt","w").write("\n".join(air_ids))
