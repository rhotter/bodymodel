import numpy as np
from scipy import ndimage as ndi
from skimage import measure
import trimesh
from pyvista import examples

data = examples.download_whole_body_ct_male()
ct = data["ct"]; segs = data["segmentations"]
nx,ny,nz = ct.dimensions; sx,sy,sz = ct.spacing
spacing=(sz,sy,sx); shape=(nz,ny,nx); vox_ml=sx*sy*sz/1000.0
ctv = ct.point_data[ct.point_data.keys()[0]].reshape(shape).astype(np.float32)
def m(name):
    b=segs[name]; return b.point_data[b.point_data.keys()[0]].reshape(shape)>0
names=list(segs.keys())

# --- bone: unchanged (skeletal labels) ---
BONE=("skull","vertebrae_","rib_","sacrum","sternum","clavicula_","scapula_","humerus_","hip_","femur_")
bone=np.zeros(shape,bool)
for n in names:
    if n.startswith(BONE): bone|=m(n)

# --- air: ALL air-density voxels inside body, unioned with lung label ---
body=ctv>-500
lbl,k=ndi.label(body); s=ndi.sum(np.ones_like(lbl),lbl,range(1,k+1))
body=lbl==(np.argmax(s)+1); body_solid=ndi.binary_fill_holes(body)
hu_air = body_solid & (ctv < -400)
lung=np.zeros(shape,bool)
for n in names:
    if n.startswith("lung_"): lung|=m(n)
air = hu_air | lung

def despeckle(mask,minv=20):
    l,kk=ndi.label(mask)
    if kk==0: return mask
    sz=np.bincount(l.ravel()); sz[0]=0
    return np.isin(l, np.where(sz>=minv)[0])
bone=despeckle(bone,30)
air =despeckle(air,20)
print(f"bone {bone.sum()*vox_ml:.0f} mL | air {air.sum()*vox_ml:.0f} mL")

flip_z=False  # verified orientation
def to_mesh(mask,sigma,step=1):
    g=ndi.gaussian_filter(mask.astype(np.float32),sigma=sigma)
    v,f,_,_=measure.marching_cubes(g,level=0.5,spacing=spacing,step_size=step)
    z,y,x=v[:,0],v[:,1],v[:,2]
    up=z if not flip_z else z.max()-z
    return trimesh.Trimesh(vertices=np.column_stack([x,up,y]),faces=f,process=True)
bm=to_mesh(bone,0.6); am=to_mesh(air,0.8)
print("bone faces",len(bm.faces),"air faces",len(am.faces))
allv=np.vstack([bm.vertices,am.vertices]); c=(allv.min(0)+allv.max(0))/2
for x in (bm,am): x.apply_translation(-c)
bm.visual=trimesh.visual.ColorVisuals(bm,vertex_colors=[230,225,210,255])
am.visual=trimesh.visual.ColorVisuals(am,vertex_colors=[80,160,255,255])
sc=trimesh.Scene(); sc.add_geometry(bm,geom_name="bone"); sc.add_geometry(am,geom_name="air")
glb=sc.export(file_type="glb"); open("body.glb","wb").write(glb)
print("wrote body.glb",round(len(glb)/1e6,1),"MB")
