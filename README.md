# Body model — bone & air in a whole-body CT

Interactive 3D viewer showing where **bone** and **air** are in the human body — built to reason about
ultrasound, where bone and gas are the two structures that block/reflect the beam.

**Live:** https://bodymodel.vercel.app

- **Bone** (white) — the skeleton, from [TotalSegmentator](https://github.com/wasserth/TotalSegmentator) labels
- **Air** (blue) — every air-density voxel inside the body (HU < −400) unioned with the lung labels:
  lungs, trachea/bronchi, paranasal sinuses, and bowel/gut gas

The CT is TotalSegmentator subject **s1397** (head → mid-thigh, 3 mm voxels), distributed via PyVista.

## Repo layout

```
web/                  Next.js app (the deployed viewer)
  app/Viewer.js         three.js scene: loads body.glb, bone+air materials, OrbitControls, legend
  public/body.glb       the mesh that the app renders
scripts/build_model.py  regenerates body.glb from the CT
requirements.txt
```

## Run the viewer locally

```bash
cd web
npm install
npm run dev      # http://localhost:3000
```

## Regenerate the model

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python scripts/build_model.py    # downloads the CT (via pyvista) and writes body.glb
cp body.glb web/public/body.glb
```

## Method (air segmentation)

The air mesh is defined as **all air-density voxels (HU < −400) inside the body**, unioned with the
TotalSegmentator lung labels (to keep the lungs solid through their internal vessels). This captures
~5.8 L of air — lungs (including the apices and costophrenic recesses), trachea/bronchi, paranasal
sinuses, and bowel gas. Surfaces are produced with marching cubes + light Gaussian smoothing.

## Data source & licensing

CT and bone/lung labels: TotalSegmentator subject s1397, via PyVista example data. CC BY 4.0.
Wasserthal et al., *TotalSegmentator: Robust Segmentation of 104 Anatomic Structures in CT Images*,
Radiology, 2023.

This is a visualization aid, **not a medical device** and not for clinical use.
