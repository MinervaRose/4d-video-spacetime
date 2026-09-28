# WO-004 — Tesseract Viewer

**Project:** `4d-video-spacetime`  
**Work order:** `WO-004`  
**Status:** Ready for implementation  
**Purpose:** Build the first interactive browser viewer that proves the project's central visual idea: genuine 4D rotation of synthetic `(x, y, z, t)` data inside a mathematically consistent tesseract-style chamber.

---

## 1. Objective

Implement a minimal but compelling browser viewer that:

- loads canonical synthetic `.4dv` assets;
- reproduces the WO-003 4D mathematics in TypeScript;
- renders the canonical tesseract frame;
- renders the synthetic trajectories;
- supports genuine rotations in all six 4D planes;
- clearly distinguishes ordinary 3D camera movement from 4D rotation;
- makes `XT`, `YT`, and `ZT` visibly meaningful;
- supports orthographic and perspective 4D-to-3D projection;
- provides a simple source-time slice control;
- remains visually restrained and technically inspectable.

This is the project's first major decision checkpoint.

The goal is not polish.

The goal is to answer:

> **Does the core 4D idea work mathematically and visually?**

---

## 2. Canonical documents to read first

Before modifying anything, read in full:

```text
PROJECT-RESEARCH-BIBLE.md
docs/4d-math-spec.md
docs/4d-asset-spec.md
work-orders/WO-001-repository-foundation.md
work-orders/WO-002-synthetic-4d-fixtures.md
work-orders/WO-003-4d-math-engine.md
```

Also inspect:

```text
examples/synthetic/
examples/math-parity/
```

if present.

If the current repository implementation conflicts with the canonical specifications, stop and report the conflict.

Do not silently change coordinate order, projection semantics, rotation signs, or asset format.

---

## 3. Pre-implementation inspection

Before making changes:

1. inspect the repository tree;
2. inspect current branch;
3. inspect `git status`;
4. run the full Python test suite;
5. run Python lint;
6. confirm all WO-002 fixtures validate;
7. confirm all WO-003 math tests pass;
8. inspect the existing viewer shell from WO-001;
9. inspect any current frontend dependencies.

Work on a dedicated development branch.

Recommended branch:

```text
dev/wo-004-tesseract-viewer
```

Do not work directly on `main`.

---

## 4. Scope

WO-004 must implement:

- TypeScript parser for canonical v1 `.4dv` assets;
- TypeScript representation of 4D points;
- TypeScript implementation of the six 4D rotation planes;
- Python/TypeScript parity tests against WO-003 reference cases;
- canonical tesseract geometry;
- 4D-to-3D orthographic projection;
- 4D-to-3D perspective projection;
- simple rendering of tesseract edges;
- simple rendering of synthetic fixture points/trajectories;
- interactive controls for all six 4D rotation planes;
- independent ordinary 3D camera controls;
- basic source-time slicing;
- fixture switching;
- validation-oriented labels/state;
- a minimal clean layout suitable for evaluation.

WO-004 must **not** implement:

- real video reconstruction;
- ML inference;
- point tracking;
- dense splats;
- bloom-heavy hero effects;
- final visual identity;
- cinematic camera choreography;
- social sharing;
- upload flow;
- backend services;
- mobile app;
- final paper figures;
- final Zenodo packaging.

Those belong later.

---

## 5. Frontend stack

Use the viewer workspace created in WO-001.

Preferred stack:

```text
TypeScript
Vite
Three.js
```

Use Three.js for:

- 3D scene management;
- camera;
- line/point rendering;
- interaction.

Do not rely on a third-party 4D library.

The 4D mathematics must be implemented explicitly in the project.

WebGL is acceptable for WO-004.

WebGPU-specific optimization is not required at this stage.

If Three.js `WebGPURenderer` is already configured cleanly and works reliably, it may be retained, but do not make WebGPU support a blocker.

---

## 6. Viewer architecture

Keep the viewer internally separated into three layers:

```text
asset loading
    ↓
4D math
    ↓
3D rendering
```

Recommended conceptual modules:

```text
viewer/src/assets/
viewer/src/math4d/
viewer/src/scene/
viewer/src/ui/
```

Exact folder names may differ.

The viewer's 3D rendering layer must never directly invent or mutate 4D coordinates.

---

## 7. TypeScript asset parser

Implement a v1 `.4dv` parser that follows:

```text
docs/4d-asset-spec.md
```

Required behaviour:

- validate `"4DVS"` magic;
- read major/minor version;
- read record count;
- read record stride;
- read flags;
- reject unsupported major versions;
- reject truncated files;
- parse all canonical v1 fields;
- preserve coordinate order `[x, y, z, t]`.

Also load the paired metadata JSON.

The parser must verify:

```text
binary record count == metadata record_count
```

and reject mismatches clearly.

---

## 8. TypeScript 4D math parity

Implement the six rotations:

```text
XY
XZ
YZ
XT
YT
ZT
```

with the same sign convention as Python.

Implement:

- point rotation;
- matrix composition;
- orthographic projection;
- perspective projection.

Use the deterministic WO-003 parity cases.

The TypeScript outputs must agree with Python within an explicitly documented tolerance.

Recommended:

```text
1e-6
```

for reference cases when practical.

If JavaScript floating-point behaviour requires a slightly different tolerance, document it.

---

## 9. Required parity tests

Add automated frontend/unit tests if the viewer tooling supports them cleanly.

At minimum verify:

- XT quarter turn;
- YT quarter turn;
- ZT quarter turn;
- one composed rotation case;
- orthographic projection case;
- perspective projection case;
- tesseract vertex count;
- tesseract edge count.

If a frontend test framework is not already present, add the smallest reasonable one.

Do not add a heavy testing stack.

---

## 10. Canonical tesseract

Generate the tesseract mathematically in TypeScript from:

```text
(x, y, z, t)
```

where each coordinate is:

```text
-1 or +1
```

Requirements:

```text
16 vertices
32 edges
```

The tesseract frame must undergo the same:

```text
4D rotation
→ 4D-to-3D projection
```

as the synthetic data.

Do not pre-model a fake 3D cube-within-cube approximation.

---

## 11. Initial visual form

Render the tesseract as simple lines.

Use:

- thin lines;
- restrained opacity;
- no excessive glow;
- no decorative textures.

Render synthetic data as:

- points;
- and/or simple connected line trajectories.

The goal is clarity.

Do not spend time on final aesthetics.

---

## 12. Fixture loading

The viewer must load the three canonical synthetic fixtures from WO-002:

```text
stationary-point
constant-velocity-x
constant-acceleration-x
```

Provide a simple fixture selector.

The viewer should identify the currently loaded fixture.

Do not add arbitrary additional examples in this work order.

---

## 13. 4D rotation controls

Provide controls for exactly:

```text
XY
XZ
YZ
XT
YT
ZT
```

Each control should expose an angle.

Recommended range:

```text
-pi to +pi
```

The UI may display degrees for readability, but internal calculations must use radians.

Each rotation must be individually resettable.

A global reset is also recommended.

---

## 14. Rotation composition order

The viewer must use one explicit, documented composition order.

Use the same convention as WO-003.

For example:

```text
XY
→ XZ
→ YZ
→ XT
→ YT
→ ZT
```

if that is the chosen canonical order.

Do not silently reorder based on UI interaction history unless explicitly designed and documented.

The current effective order must be discoverable in code and comments.

---

## 15. Temporal rotations are the centerpiece

The viewer must make the following visibly distinct:

```text
XT
YT
ZT
```

Acceptance depends on the user being able to see that these rotations are not equivalent to ordinary 3D camera motion.

The stationary fixture is particularly important here.

For example, under `XT` rotation:

- a trajectory originally parallel to `t`;
- should visibly rotate into the projected spatial structure.

If temporal rotation produces no meaningful visible change, the work order is not complete.

---

## 16. 3D camera controls

Add independent ordinary 3D camera controls.

Recommended:

- orbit;
- zoom;
- optional pan.

Three.js `OrbitControls` is acceptable.

The UI must distinguish:

```text
3D camera
```

from:

```text
4D rotation
```

Do not label camera orbit as a 4D rotation.

---

## 17. Projection mode

Provide a simple switch between:

```text
Orthographic 4D projection
Perspective 4D projection
```

The orthographic mode is the scientific reference.

Perspective mode uses:

```text
d4 = 3.0
```

by default unless the math spec changes.

The viewer may expose `d4` as a small advanced control.

Do not expose a large number of projection parameters.

---

## 18. Perspective safety

The TypeScript projection layer must enforce:

```text
d4 >= max(t') + margin
```

with the same documented positive safety margin as the Python implementation, comfortably larger than the numerical denominator threshold. Include all projected geometry, including the tesseract, in the rotated maximum and recheck when geometry, rotations, or `d4` change. Merely avoiding a near-zero denominator is insufficient; points violating the margin, including those with `t' >= d4`, are invalid.

Do not silently generate infinities.

If a projected point becomes invalid:

- omit it from rendering; or
- surface a clear diagnostic.

The behaviour must be explicit.

---

## 19. Source-time slicing

Add one minimal temporal slicing control.

Use the canonical pre-rotation source-time rule:

```text
abs(t - tau) <= delta
```

Controls:

```text
tau
delta
```

Recommended defaults:

```text
tau = 0
delta = 1
```

so that the full scene is initially visible.

The slicing UI should be simple.

Do not implement arbitrary hyperplane slicing.

---

## 20. Slice semantics

The UI should make clear that source-time slicing operates on the original normalized `t`.

It is not a rotated-time slice.

Do not conflate:

```text
source time t
```

with:

```text
rotated coordinate t'
```

---

## 21. Trajectory rendering

For fixtures with a valid `track_id`, connect consecutive samples in track order.

Use simple line geometry.

The viewer should support:

- points only;
- trajectory line only;
- both.

A minimal toggle is acceptable.

Do not add worldtube meshes yet.

---

## 22. Color and visual encoding

Keep color deliberately simple.

Acceptable:

- source RGB from asset;
- one neutral tesseract color;
- one neutral trajectory color;
- optional source-time color gradient for inspection.

If time is encoded by color, label it clearly.

Do not use color to imply uncertainty or scientific meaning unless explicitly documented.

---

## 23. Minimal UI

The interface should contain only what is needed to evaluate the idea.

Suggested controls:

```text
Fixture
Projection mode
XY
XZ
YZ
XT
YT
ZT
Slice center tau
Slice half-width delta
Reset
3D camera hint
```

Optional:

```text
show/hide tesseract
show/hide points
show/hide trajectory
```

Avoid:

- menus;
- tabs;
- onboarding flows;
- settings panels;
- elaborate branding.

---

## 24. Default state

Choose a default state that immediately shows the geometry clearly.

Recommended:

- load `constant-velocity-x`;
- show tesseract;
- show trajectory;
- use perspective 4D projection;
- use a neutral 3D camera angle;
- all 4D rotation angles = 0.

Do not pre-rotate the scene so much that the baseline structure is hard to inspect.

---

## 25. Validation mode

Add a small validation/debug mode if useful.

It may display:

```text
fixture name
record count
projection mode
current 4D angles
slice tau/delta
asset spec version
math spec version
```

Do not clutter the main visual.

A compact collapsible panel is acceptable.

---

## 26. Browser asset loading

Prefer static local assets bundled or copied into a public assets directory.

The viewer must work without a backend.

Recommended:

```text
viewer/public/examples/
```

or equivalent.

Do not fetch assets from external URLs.

Do not introduce CORS-dependent infrastructure.

---

## 27. Local development

The viewer must run with:

```text
npm run dev
```

and build with:

```text
npm run build
```

No special local server beyond Vite should be required.

Do not require API keys.

---

## 28. Static deployment compatibility

The built viewer should be compatible with later static hosting.

Examples:

- GitHub Pages;
- Netlify;
- Vercel static deployment.

Do not implement deployment in this work order unless trivial and already configured.

The project must not depend on server-side rendering.

---

## 29. Performance target

The viewer should comfortably render the three 101-sample fixtures and the tesseract.

No large-scale optimization is required.

However:

- rotation updates should feel immediate;
- slider movement should remain smooth;
- no full page reload should occur.

Avoid premature GPU optimization.

---

## 30. No hidden geometry mutation

The viewer must preserve canonical 4D coordinates loaded from the asset.

Every frame should conceptually derive display coordinates as:

```text
canonical 4D point
→ composed 4D rotation
→ 4D-to-3D projection
→ 3D camera
→ screen
```

Do not overwrite the original coordinates during interaction.

---

## 31. Reset behaviour

Provide a reset action that restores:

```text
all six 4D angles = 0
projection mode = default
slice = full scene
camera = default pose
```

This is important for repeatable evaluation.

---

## 32. Recommended implementation sequence

Proceed in this order:

### Step 1

Implement `.4dv` and metadata loading.

### Step 2

Implement TypeScript math and parity tests.

### Step 3

Generate/render canonical tesseract.

### Step 4

Load/render one synthetic fixture.

### Step 5

Add all six 4D rotation controls.

### Step 6

Add independent 3D camera controls.

### Step 7

Add fixture selector.

### Step 8

Add orthographic/perspective switch.

### Step 9

Add source-time slicing.

### Step 10

Perform visual and mathematical review.

Do not begin with styling.

---

## 33. Required manual visual checks

In addition to automated tests, manually verify:

### Stationary fixture

With all angles zero, in canonical coordinates or orthographic 4D projection:

- spatial position remains fixed;
- trajectory extends along the hidden time dimension.

In perspective 4D projection, the time-dependent scale may change projected spatial position even for this stationary fixture.

Under `XT`:

- the projected trajectory visibly changes orientation/extent.

Under `YT` and `ZT`:

- corresponding spatial axes respond.

### Constant velocity fixture

- trajectory appears straight before projection distortion;
- temporal rotations alter its apparent geometry.

### Constant acceleration fixture

- curvature remains mathematically valid in 4D before and after rotation;
- curvature is visible in representative non-degenerate views; a particular 3D projection may legitimately hide or collapse it.

### Tesseract

- 16 vertices and 32 edges are rendered;
- temporal rotations visibly transform the projected inner/outer cube relationship;
- the result is recognizably tesseract-like.

---

## 34. Required screenshots

Capture simple development screenshots for review.

Recommended:

```text
artifacts/wo-004/
```

with at least:

```text
default-view.png
xt-rotation.png
yt-rotation.png
zt-rotation.png
orthographic-view.png
```

These are review artefacts only.

Do not treat them as final promotional assets.

If the repository has a different convention for temporary review artefacts, use it.

---

## 35. Browser support

Target current desktop versions of:

- Chrome;
- Edge;
- Firefox;
- Safari where practical.

Primary development target may be Chromium.

Do not spend significant time on old browser compatibility.

---

## 36. Accessibility basics

Even this prototype should include:

- labels for controls;
- keyboard-focusable form elements;
- readable contrast;
- no interaction dependent only on hover.

Do not implement a complete accessibility audit yet.

---

## 37. README update

Update the root README only enough to reflect that:

- the synthetic 4D viewer now exists;
- real video reconstruction is not yet implemented;
- the viewer is an experimental research instrument;
- all current examples are synthetic.

Do not claim the final project is complete.

---

## 38. Tests

Add or extend tests for:

```text
asset parsing
math parity
projection parity
tesseract geometry
basic state/reset logic
```

Browser end-to-end tests are optional.

Do not introduce a heavy E2E framework solely for WO-004.

---

## 39. Required automated checks

Run and report:

Python:

```text
pytest
ruff check .
```

Viewer:

```text
npm test
```

if a test script exists, plus:

```text
npm run build
```

If the project uses another lightweight frontend test command, report it.

All checks must pass.

---

## 40. Explicit non-goals

WO-004 must not:

- accept user video uploads;
- run ML models;
- infer depth;
- track people or objects;
- render dense point clouds from real footage;
- create Gaussian splats;
- create a cinematic hero sequence;
- add bloom-heavy visual effects;
- implement backend APIs;
- implement accounts;
- build a mobile interface;
- optimize for viral sharing;
- write the paper;
- package Zenodo.

This work order is the **proof-of-idea viewer**, not the final product.

---

## 41. Decision-gate questions

At the end of WO-004, answer these questions explicitly.

### Mathematical

1. Do TypeScript outputs match Python reference cases?
2. Do all six rotations behave as specified?
3. Does the tesseract use the same 4D transform path as the fixture data?

### Visual

4. Is the projected tesseract immediately recognizable as a 4D hypercube-style object?
5. Are `XT`, `YT`, and `ZT` visually distinct from ordinary 3D camera movement?
6. Does at least one synthetic trajectory produce a compelling temporal transformation?
7. Does perspective projection help rather than obscure understanding?

### Architectural

8. Is the `.4dv` contract sufficient for the viewer?
9. Is the current point/trajectory representation fast enough?
10. What information will the real-video reconstruction pipeline actually need to provide?

These answers should inform WO-005 onward.

Do not redesign later work orders before this review.

---

## 42. Deliverables

WO-004 is complete when the repository contains:

- a TypeScript `.4dv` parser;
- TypeScript 4D math matching Python;
- canonical tesseract generation;
- interactive 4D rotation controls;
- independent 3D camera controls;
- orthographic and perspective 4D projection;
- the three synthetic fixtures loadable in the viewer;
- simple point/trajectory rendering;
- source-time slicing;
- reset behaviour;
- automated parity/build tests;
- review screenshots;
- concise README update.

---

## 43. Acceptance criteria

All of the following must be true:

- `.4dv` v1 assets load correctly in the browser;
- metadata is validated;
- Python/TypeScript math parity passes;
- all six 4D rotation planes work;
- `XT`, `YT`, and `ZT` visibly change the projected geometry;
- ordinary 3D camera motion remains separate;
- tesseract geometry is generated from 16 4D vertices and 32 edges;
- the tesseract uses the same transform pipeline as data points;
- all three synthetic fixtures can be selected;
- trajectory rendering works;
- source-time slicing works;
- orthographic projection works;
- perspective projection works safely;
- reset restores a known state;
- Python tests pass;
- lint passes;
- frontend tests pass if configured;
- production viewer build passes;
- no ML or real-video reconstruction code has been introduced.

---

## 44. Hard review checkpoint

After all acceptance criteria pass:

**STOP.**

Do not proceed into WO-005.

Do not add hero polish.

Do not begin real-video reconstruction.

Do not add a new rendering representation.

Do not add more features because they appear visually attractive.

Report:

1. files created or changed;
2. architecture implemented;
3. TypeScript/Python parity results;
4. automated test results;
5. production build result;
6. manual visual-check results;
7. screenshots produced;
8. answers to all decision-gate questions;
9. any limitations or unexpected behaviour;
10. recommendations for WO-005 onward.

Wait for review.

This checkpoint exists because the next work orders should be informed by the first working tesseract rather than by assumptions made before seeing it.

---

## 45. Success condition

WO-004 succeeds when a reviewer can:

1. open the browser viewer;
2. see a canonical tesseract;
3. load a synthetic 4D trajectory;
4. manipulate `XT`, `YT`, and `ZT`;
5. visibly understand that time is participating in the rotation;
6. verify that this is not merely a 3D cube containing stacked frames.

The viewer does not need to be beautiful yet.

It needs to make the project unmistakable.

---

## 46. Guiding rule

**Make the fourth dimension visible before making it spectacular.**

WO-004 is the point where the project must stop being an idea and become an observable, manipulable 4D instrument.
