# 4D Video Spacetime — Project & Research Bible

## 1. Project identity

**Repository:** `4d-video-spacetime`  
**Project title:** *Video as Spacetime*  
**Working research subtitle:** *A Reproducible Pipeline for Interactive 4D Representation of Monocular Video*

## 2. Core idea

Transform a very short monocular video into an explorable four-dimensional representation:

`(x, y, z, t)`

The project should work simultaneously as:

- a striking interactive visual;
- a small reproducible research artefact;
- a short methods paper;
- an open-science release archived on Zenodo.

The project must remain small enough to build solo and fast.

## 3. Non-negotiable visual direction

The visual language is **tesseract-style**.

The final experience must not reduce to a video playing inside a cube, stacked frames, or temporal trails contained in a conventional 3D box.

Instead:

- the scene is represented as `(x, y, z, t)`;
- the interface uses a projected 4D hypercube / tesseract chamber;
- the user can rotate through the six 4D rotation planes:
  - `XY`
  - `XZ`
  - `YZ`
  - `XT`
  - `YT`
  - `ZT`
- rotations involving `T` visibly mix space and time;
- the apparent inner and outer cube relationship changes under projection;
- moving subjects unfold into temporal structures or worldline-like forms;
- temporal slicing reveals different 3D sections of the 4D object.

The intended reaction is:

> **“I am rotating through time.”**

This is the signature of the project.

## 4. Research question

**Can a short monocular video be reproducibly transformed into an interpretable 4D spatiotemporal representation, and how faithfully are simple motion structures preserved?**

## 5. Scientific claim

We are **not** claiming to capture physical spacetime.

We construct a reproducible 4D representation from:

- observed image coordinates;
- inferred depth;
- tracked motion;
- time.

The research contribution concerns:

- representation;
- temporal structure;
- interpretability;
- reconstruction error;
- behaviour under 4D rotation and slicing.

## 6. Minimal research experiment

Use only:

- **3 synthetic motion cases**
- **1 real short video**

Synthetic cases:

1. stationary object;
2. constant-velocity motion;
3. curved or accelerated motion.

The synthetic cases provide known ground truth.

The real video demonstrates practical behaviour and supplies the hero visual.

## 7. Evaluation

Keep evaluation deliberately small.

Measure:

- trajectory error;
- temporal consistency;
- structural distortion;
- sensitivity to depth/reconstruction error.

Expected behaviour should be explicit.

Examples:

- a stationary point should extend approximately along the `t` axis;
- constant-velocity motion should form an approximately linear worldline;
- acceleration should introduce curvature.

Failure cases are findings, not defects to hide.

## 8. Pipeline

```text
short video
    ↓
frame sampling
    ↓
3D / depth reconstruction
    ↓
point or feature tracking
    ↓
construct (x, y, z, t)
    ↓
validate against synthetic ground truth
    ↓
export portable 4D asset
    ↓
interactive tesseract-style viewer
```

## 9. Stack

### Research and preprocessing

- Python
- PyTorch
- OpenCV
- FFmpeg
- NumPy
- a replaceable 3D/depth reconstruction backend
- a replaceable temporal tracker

### Compute

- Google Colab

Colab is the reproducible research and reconstruction workbench.

### Viewer

- TypeScript
- Vite
- Three.js / WebGPU
- custom 4D transformation and projection code

The browser viewer is the public visual experience.

## 10. 4D data model

The core interchange representation should remain simple and model-agnostic.

A sample may contain:

```text
point_id
track_id
x
y
z
t
r
g
b
confidence
```

The viewer should depend on this representation, not on one specific ML model.

## 11. Open-science requirements

The repository must make the work reproducible.

Include:

- source code;
- a Colab notebook;
- synthetic fixtures;
- one openly licensed example video;
- generated 4D example assets;
- parameter/configuration files;
- dependency/environment information;
- provenance;
- validation results;
- known limitations;
- licence information.

A stable release should be archived on Zenodo with a DOI.

The generated 4D assets should be included so that the mathematical and visual results remain reproducible even if a reconstruction model later changes or becomes unavailable.

## 12. Colab target

The reproducible path should be:

```text
Open in Colab
→ select GPU if needed
→ Run all
→ generate the example 4D asset
→ reproduce validation outputs
```

The notebook should stay compact.

Suggested sections:

1. Setup
2. Synthetic or real input
3. Reconstruction / geometry
4. Construct `(x, y, z, t)`
5. Validate
6. Export

## 13. Visual priority

The scientific version must already look excellent.

Prioritize:

- strong depth;
- readable tesseract geometry;
- temporal translucency;
- elegant point or splat rendering;
- visible worldline-like structures;
- fluid 4D rotation;
- temporal slicing;
- one-click transition from familiar scene to spacetime view.

The viral object is the transformation itself, not a complicated interface.

## 14. Explicit exclusions

Do not build:

- accounts;
- a backend platform;
- long-video support;
- live processing;
- custom model training;
- large datasets;
- perfect scene reconstruction;
- a mobile app;
- social features;
- a general-purpose video editor;
- a conventional cube containing stacked video frames.

## 15. Development method

Research decisions stay human-controlled.

Codex is used as the implementation engine.

Preferred sequence:

1. repository foundation and reproducible environment;
2. synthetic `(x, y, z, t)` fixtures;
3. tested 4D rotation and projection engine;
4. minimal tesseract-style viewer;
5. video-to-4D reconstruction pipeline;
6. validation notebook and metrics;
7. hero visual polish;
8. Zenodo and paper packaging.

Codex should first read the repository and identify conflicts or missing information before modifying code.

Work should proceed in small work orders and on a development branch.

## 16. Deliverables

### Interactive piece

A browser-based tesseract-style 4D viewer containing one excellent demonstration.

### Research artefact

A reproducible GitHub repository with Colab notebook, test data, generated 4D assets, validation results, provenance, and Zenodo DOI.

### Short paper

A concise methods paper covering:

- representation;
- mathematics;
- reconstruction;
- 4D rotation and projection;
- validation;
- results;
- limitations;
- reproducibility.

## 17. Success condition

The project is complete when:

1. a short video can become valid `(x, y, z, t)` data;
2. genuine 4D rotations work in all six planes;
3. `XT`, `YT`, and `ZT` rotations visibly differ from ordinary 3D rotation;
4. the three synthetic trajectories behave measurably as expected;
5. one real example produces a compelling tesseract-style visual;
6. another person can reproduce the core experiment from the repository;
7. the release is ready for archival on Zenodo.

Anything beyond this is optional.

## 18. Guiding principle

**The research makes the visual defensible.  
The visual makes the research memorable.**
