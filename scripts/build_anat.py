import numpy as np, trimesh, glob, os
import fast_simplification as fs

bone_ids = open("bone_ids.txt").read().split()
air_ids  = open("air_ids.txt").read().split()

def load_group(ids):
    parts=[]
    for i in ids:
        p=f"stl/{i}.stl"
        if not os.path.exists(p): continue
        m=trimesh.load(p, force='mesh')
        if m.vertices.shape[0]: parts.append(m)
    return trimesh.util.concatenate(parts)

bone = load_group(bone_ids)
air  = load_group(air_ids)
print("raw bone faces", len(bone.faces), "air faces", len(air.faces))

def decimate(m, target):
    if len(m.faces) <= target: return m.vertices, m.faces
    v,f = fs.simplify(m.vertices.astype(np.float32), m.faces.astype(np.int32),
                      target_count=target)
    return v,f

bv,bf = decimate(bone, 350000)
av,af = decimate(air, 60000)
print("decim bone faces", len(bf), "air faces", len(af))

# orientation: tallest axis -> up(Y); remap other axes to X,Z
allv = np.vstack([bv, av])
ext = allv.max(0)-allv.min(0)
up_ax = int(np.argmax(ext))
others = [a for a in range(3) if a!=up_ax]
def remap(v):
    return np.column_stack([v[:,others[0]], v[:,up_ax], v[:,others[1]]])
bv2, av2 = remap(bv), remap(av)
# head up: lungs (air) should sit above skeleton centroid along Y
if av2[:,1].mean() < bv2[:,1].mean():
    bv2[:,1]*=-1; av2[:,1]*=-1
# center
allv2=np.vstack([bv2,av2]); c=(allv2.min(0)+allv2.max(0))/2
bv2-=c; av2-=c

bone_m = trimesh.Trimesh(bv2, bf, process=False)
air_m  = trimesh.Trimesh(av2, af, process=False)
bone_m.visual = trimesh.visual.ColorVisuals(bone_m, vertex_colors=[230,225,210,255])
air_m.visual  = trimesh.visual.ColorVisuals(air_m,  vertex_colors=[80,160,255,255])
sc=trimesh.Scene()
sc.add_geometry(bone_m, geom_name="bone")
sc.add_geometry(air_m,  geom_name="air")
glb=sc.export(file_type="glb")
open("body_full.glb","wb").write(glb)
print("wrote body_full.glb", round(len(glb)/1e6,1), "MB")
print("height extent (Y):", round(float(bv2[:,1].max()-bv2[:,1].min()),1))
