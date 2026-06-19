import numpy as np
from pyvista import examples

print("downloading whole-body CT (TotalSegmentator s1397)...")
data = examples.download_whole_body_ct_male()
print("blocks:", list(data.keys()))
ct = data["ct"]
print("ct type:", type(ct).__name__, "dims:", ct.dimensions, "spacing:", ct.spacing)
# vtk ImageData -> numpy. point_data scalar
arr = ct.point_data[ct.point_data.keys()[0]]
nx, ny, nz = ct.dimensions
vol = arr.reshape(nz, ny, nx)  # vtk is x-fastest
sx, sy, sz = ct.spacing
print("vol shape (z,y,x):", vol.shape, "dtype:", vol.dtype)
print("HU range:", float(vol.min()), float(vol.max()))
np.savez_compressed("ct.npz", vol=vol.astype(np.int16), spacing=np.array([sz,sy,sx], dtype=np.float32))
print("saved ct.npz")
