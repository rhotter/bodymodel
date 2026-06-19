import numpy as np
from scipy import ndimage as ndi
from skimage import measure
import trimesh
from pyvista import examples

data = examples.download_whole_body_ct_male()
ct = data["ct"]
segs = data["segmentations"]
nx, ny, nz = ct.dimensions
sx, sy, sz = ct.spacing
spacing = (sz, sy, sx)
shape = (nz, ny, nx)

ctvol = ct.point_data[ct.point_data.keys()[0]].reshape(shape).astype(np.float32)

def mask_of(name):
    blk = segs[name]
    a = blk.point_data[blk.point_data.keys()[0]]
    return a.reshape(shape) > 0

names = list(segs.keys())
BONE_KEYS = ("skull","vertebrae_","rib_","sacrum","sternum","clavicula_",
             "scapula_","humerus_","hip_","femur_")
bone = np.zeros(shape, bool)
for n in names:
    if n.startswith(BONE_KEYS):
        bone |= mask_of(n)

# air: lungs + trachea (clean labels)
AIR_KEYS = ("lung_","trachea")
air = np.zeros(shape, bool)
for n in names:
    if n.startswith(AIR_KEYS):
        air |= mask_of(n)
# + real gas pockets inside GI organs (only the very-low-HU voxels)
gi = np.zeros(shape, bool)
for n in ("colon","small_bowel","stomach","duodenum"):
    if n in names: gi |= mask_of(n)
air |= (gi & (ctvol < -200))

# tidy: drop tiny specks
def despeckle(m, min_vox=20):
    lbl, k = ndi.label(m)
    if k == 0: return m
    sizes = np.bincount(lbl.ravel()); sizes[0] = 0
    keep = np.isin(lbl, np.where(sizes >= min_vox)[0])
    return keep
bone = despeckle(bone, 30)
air  = despeckle(air, 30)
print("bone vox", int(bone.sum()), "air vox", int(air.sum()))

# head up: skull at the higher z index here, so keep up = z (no flip)
ztop = bone[int(nz*0.85):].sum(); zbot = bone[:int(nz*0.15)].sum()
flip_z = False  # verified: skull is at high z for this dataset
print("flip_z", flip_z)

def to_mesh(mask, sigma=0.7, step=1):
    m = ndi.gaussian_filter(mask.astype(np.float32), sigma=sigma)
    v, f, _, _ = measure.marching_cubes(m, level=0.5, spacing=spacing, step_size=step)
    z, y, x = v[:,0], v[:,1], v[:,2]
    up = z if not flip_z else (z.max()-z)
    return trimesh.Trimesh(vertices=np.column_stack([x, up, y]), faces=f, process=True)

bone_mesh = to_mesh(bone, 0.6)
air_mesh  = to_mesh(air, 0.8)
print("bone", bone_mesh.faces.shape, "air", air_mesh.faces.shape)

allv = np.vstack([bone_mesh.vertices, air_mesh.vertices])
c = (allv.min(0)+allv.max(0))/2
for m in (bone_mesh, air_mesh): m.apply_translation(-c)

bone_mesh.visual = trimesh.visual.ColorVisuals(bone_mesh, vertex_colors=[230,225,210,255])
air_mesh.visual  = trimesh.visual.ColorVisuals(air_mesh,  vertex_colors=[80,160,255,140])
sc = trimesh.Scene()
sc.add_geometry(bone_mesh, geom_name="bone")
sc.add_geometry(air_mesh,  geom_name="air")
open("body.glb","wb").write(sc.export(file_type="glb"))
print("wrote body.glb")
