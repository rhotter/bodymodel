import numpy as np
from scipy import ndimage as ndi
from skimage import measure
import trimesh

d = np.load("ct.npz")
vol = d["vol"].astype(np.float32)        # (z,y,x)
sz, sy, sx = [float(v) for v in d["spacing"]]
spacing = (sz, sy, sx)
print("vol", vol.shape, "spacing", spacing)

# --- masks -----------------------------------------------------------------
bone = vol > 300

body = vol > -500
# largest connected component = the patient (drops table/air pockets outside)
lbl, n = ndi.label(body)
if n > 1:
    sizes = ndi.sum(np.ones_like(lbl), lbl, range(1, n + 1))
    body = lbl == (np.argmax(sizes) + 1)
body_solid = ndi.binary_fill_holes(body)         # fills lungs/gut as interior
air_in_body = body_solid & (vol < -400)
# clean tiny specks
air_in_body = ndi.binary_opening(air_in_body, iterations=1)

print("bone voxels", int(bone.sum()), "air voxels", int(air_in_body.sum()))

# head-up check: more bone (skull) should sit at the superior end
ztop = bone[int(vol.shape[0]*0.85):].sum()
zbot = bone[:int(vol.shape[0]*0.15)].sum()
flip_z = zbot > ztop   # put the skull-heavy end up (largest Y)
print("bone top/bot", int(ztop), int(zbot), "flip_z", flip_z)

def to_mesh(mask, level_smooth=1.0, step=1):
    m = ndi.gaussian_filter(mask.astype(np.float32), sigma=level_smooth)
    verts, faces, normals, _ = measure.marching_cubes(
        m, level=0.5, spacing=spacing, step_size=step)
    # verts are (z,y,x). Build Three.js coords: X=x, Y=up(=z or -z), Z=y
    z, y, x = verts[:,0], verts[:,1], verts[:,2]
    up = z if not flip_z else (z.max() - z)
    V = np.column_stack([x, up, y])
    mesh = trimesh.Trimesh(vertices=V, faces=faces, process=True)
    return mesh

bone_mesh = to_mesh(bone, level_smooth=0.8, step=1)
air_mesh  = to_mesh(air_in_body, level_smooth=1.0, step=1)
print("bone mesh", bone_mesh.vertices.shape, bone_mesh.faces.shape)
print("air mesh ", air_mesh.vertices.shape, air_mesh.faces.shape)

# center on origin (use bone bounds as the whole body extent reference)
all_v = np.vstack([bone_mesh.vertices, air_mesh.vertices])
center = (all_v.min(0) + all_v.max(0)) / 2
for m in (bone_mesh, air_mesh):
    m.apply_translation(-center)

# materials / colors
bone_mesh.visual = trimesh.visual.TextureVisuals()
bone_mesh.visual = trimesh.visual.ColorVisuals(bone_mesh, vertex_colors=[230,225,210,255])
air_mesh.visual  = trimesh.visual.ColorVisuals(air_mesh,  vertex_colors=[80,160,255,140])

scene = trimesh.Scene()
scene.add_geometry(bone_mesh, geom_name="bone")
scene.add_geometry(air_mesh,  geom_name="air")
glb = scene.export(file_type="glb")
with open("body.glb", "wb") as f:
    f.write(glb)
print("wrote body.glb", len(glb), "bytes")
