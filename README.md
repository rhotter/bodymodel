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
web/            Next.js app (the deployed viewer)
  app/Viewer.js   three.js scene: loads body.glb, bone+air materials, OrbitControls, legend
  public/body.glb the mesh that the app renders
scripts/        Python pipeline that produces body.glb from the CT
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

python scripts/build_air2.py     # downloads the CT (via pyvista) and writes body.glb
cp body.glb web/public/body.glb
```

`scripts/` also contains the earlier steps for reference: `fetch_ct.py` (save raw HU volume),
`build_seg.py` (label-based air), `build_anat.py`/`resolve.py` (a head-to-toe BodyParts3D skeleton),
and `make_html.py` (a single self-contained `viewer.html`).

## Method (air segmentation)

The air mesh is defined as **all air-density voxels (HU < −400) inside the body**, unioned with the
TotalSegmentator lung labels (to keep the lungs solid through their internal vessels). This captures
~5.8 L of air and, versus a label-only approach, additionally picks up the lung apices, costophrenic
recesses, paranasal sinuses, and bowel gas. Surfaces are produced with marching cubes + light Gaussian
smoothing.

## Data sources & licensing

- **CT + organ/bone labels:** TotalSegmentator subject s1397, via PyVista example data.
  CC BY 4.0. Wasserthal et al., *TotalSegmentator: Robust Segmentation of 104 Anatomic Structures in
  CT Images*, Radiology, 2023.
- **(optional) head-to-toe skeleton:** [BodyParts3D](https://dbarchive.biosciencedbc.jp/en/bodyparts3d/),
  © The Database Center for Life Science, licensed under **CC Attribution-Share Alike 2.1 Japan**.

This is a visualization aid, **not a medical device** and not for clinical use.
