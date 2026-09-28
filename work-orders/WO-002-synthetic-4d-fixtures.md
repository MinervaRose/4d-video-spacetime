# WO-002 — Synthetic 4D Fixtures

**Project:** `4d-video-spacetime`  
**Work order:** `WO-002`  
**Status:** Ready for implementation  
**Purpose:** Create the deterministic synthetic 4D datasets that will serve as ground truth for the mathematical engine, interoperability tests, validation experiments, and later viewer development.

---

## 1. Objective

Implement a small synthetic-data layer that generates known trajectories in:

```text
(x, y, z, t)
```

and exports them in the canonical v1 asset format defined by:

```text
docs/4d-asset-spec.md
```

The first release must include exactly three core synthetic motion cases:

1. stationary point;
2. constant-velocity motion;
3. constant-acceleration motion.

These fixtures are not visual demos.

They are controlled scientific ground truth.

---

## 2. Canonical documents to read first

Before modifying anything, read in full:

```text
PROJECT-RESEARCH-BIBLE.md
docs/4d-math-spec.md
docs/4d-asset-spec.md
work-orders/WO-001-repository-foundation.md
```

Also inspect the current repository state produced by WO-001.

If the repository deviates materially from the expected foundation, report the discrepancy before implementation.

Do not modify canonical specifications unless explicitly instructed.

---

## 3. Pre-implementation inspection

Before making changes:

1. inspect the repository tree;
2. inspect current branch;
3. inspect `git status`;
4. run the existing Python tests;
5. run the existing lint checks;
6. confirm the Python package layout;
7. confirm the asset-spec version currently documented.

Work on a dedicated development branch.

Recommended branch name:

```text
dev/wo-002-synthetic-4d-fixtures
```

Do not work directly on `main`.

---

## 4. Scope

WO-002 must implement:

- synthetic trajectory generation;
- deterministic fixture definitions;
- canonical normalization;
- v1 `.4dv` serialization for synthetic fixtures;
- metadata generation;
- optional CSV export;
- asset validation;
- automated tests;
- reproducible example outputs.

WO-002 must **not** implement:

- 4D rotations;
- 4D projection;
- tesseract geometry;
- Three.js;
- WebGPU;
- real video reconstruction;
- tracking models;
- Colab notebook;
- hero rendering;
- temporal slicing UI.

Those belong to later work orders.

---

## 5. Required fixture set

Create exactly these three canonical fixture types.

### 5.1 Stationary point

Definition:

```text
x(t) = x0
y(t) = y0
z(t) = z0
```

with normalized:

```text
t ∈ [-1, 1]
```

Recommended default parameters:

```text
x0 = 0.25
y0 = -0.20
z0 = 0.10
```

Purpose:

- verify that a stationary object forms a trajectory parallel to the time axis;
- provide a simple sanity check for later `XT`, `YT`, and `ZT` rotations.

### 5.2 Constant velocity along X

Definition:

```text
x(t) = x0 + v*t
y(t) = y0
z(t) = z0
```

Recommended default parameters:

```text
x0 = 0.0
y0 = 0.15
z0 = -0.10
v = 0.60
```

Purpose:

- create a straight 4D trajectory;
- provide known geometry for later rotation and projection tests.

### 5.3 Constant acceleration along X

Definition:

```text
x(t) = x0 + v0*t + 0.5*a*t^2
y(t) = y0
z(t) = z0
```

Recommended default parameters:

```text
x0 = -0.10
y0 = -0.15
z0 = 0.20
v0 = 0.15
a = 0.55
```

Purpose:

- create a curved 4D trajectory;
- provide a known nonlinear structure for later validation.

---

## 6. Number of samples

Use a default of:

```text
101 samples
```

per canonical fixture.

This gives:

```text
t = linspace(-1, 1, 101)
```

The odd sample count guarantees an exact sample at:

```text
t = 0
```

Fixture-generation functions may support a configurable sample count, but canonical examples must use 101 unless the specification is intentionally revised later.

---

## 7. Ground-truth semantics

Synthetic coordinates are the ground truth.

They are not reconstructed.

Therefore:

```text
confidence = 1.0
```

for every canonical synthetic sample.

Each trajectory should use a stable:

```text
track_id = 0
```

unless future fixtures deliberately contain multiple tracks.

Each sample should have a deterministic:

```text
point_id
```

Recommended:

```text
point_id = sample index
```

starting at zero.

---

## 8. Time fields

For synthetic fixtures:

```text
t
```

is already canonical normalized time.

Set:

```text
source_time_seconds
```

to a deterministic synthetic source-time mapping.

Recommended mapping:

```text
source_time_seconds = t + 1
```

giving:

```text
0..2 seconds
```

for:

```text
t ∈ [-1, 1]
```

This is intentionally simple and reversible.

Metadata must state this mapping.

---

## 9. Frame indices

Assign deterministic frame indices:

```text
frame_index = sample index
```

for the canonical fixture assets.

The fixture metadata should record:

```text
sample_count = 101
```

and the synthetic source-time mapping.

---

## 10. Appearance fields

Canonical synthetic assets should use simple fixed appearance values.

Recommended defaults:

```text
r = 255
g = 255
b = 255
a = 255
```

Do not encode trajectory type in color at the data layer.

Any color differentiation belongs to the viewer or plotting layer.

---

## 11. Fixture API

Create a small, explicit Python API.

Suggested module location:

```text
src/fourd_video/synthetic.py
```

Recommended public functions:

```text
generate_stationary(...)
generate_constant_velocity(...)
generate_constant_acceleration(...)
```

Each function should return a clearly typed in-memory representation.

A shared dataclass or structured type is acceptable if it remains simple.

Avoid large abstractions.

Do not build a general physics engine.

---

## 12. In-memory representation

Use a representation that maps cleanly onto the canonical asset fields.

Acceptable approaches include:

- dataclass containing NumPy arrays;
- structured NumPy arrays;
- small typed record container.

Prefer a layout that supports:

- deterministic serialization;
- vectorized validation;
- easy CSV export;
- later use by WO-003.

Do not introduce pandas as a hard dependency unless there is a clear need.

---

## 13. Asset serializer

Implement the minimal v1 serializer required by `docs/4d-asset-spec.md`.

Suggested module:

```text
src/fourd_video/assets.py
```

It must support writing:

```text
scene.4dv
scene_metadata.json
```

for the synthetic fixtures.

The serializer must follow:

```text
magic = "4DVS"
version_major = 1
version_minor = 0
record_stride_bytes = 40
little-endian encoding
```

Do not rely on language-native struct padding.

Write fields explicitly in the canonical order.

---

## 14. Asset parser

WO-002 should also include a minimal Python parser for the v1 format.

The parser is needed to test that exported assets can be read back correctly.

Required capabilities:

- read and validate header;
- reject invalid magic;
- reject unsupported major version;
- read all records;
- expose metadata;
- detect truncated payloads.

Do not implement TypeScript parsing yet unless it already exists from WO-001.

TypeScript interoperability belongs primarily to WO-003 or WO-004, but Python round-trip support is required now.

---

## 15. Metadata generation

Each synthetic fixture must generate metadata matching the asset specification.

Required fields include:

```text
asset_spec_version
scene_id
record_count
coordinate_order
coordinate_system
normalization
source
provenance
fields
created_utc
ground_truth
```

For synthetic fixtures:

```text
source.type = "synthetic"
```

Use descriptive fixture names such as:

```text
stationary-point
constant-velocity-x
constant-acceleration-x
```

---

## 16. Ground-truth metadata

Each asset must describe its exact synthetic equations and parameters.

Example intent:

```json
{
  "ground_truth": {
    "trajectory_type": "constant_velocity",
    "equations": {
      "x": "x0 + v*t",
      "y": "y0",
      "z": "z0"
    },
    "parameters": {
      "x0": 0.0,
      "y0": 0.15,
      "z0": -0.10,
      "v": 0.60
    }
  }
}
```

Do not generate symbolic algebra dynamically.

The metadata is descriptive and should stay human-readable.

---

## 17. Provenance

Synthetic assets should include reproducibility metadata.

At minimum:

```text
pipeline_version
git_commit
generator_version
random_seed
```

Canonical fixtures should not require randomness.

Therefore:

```text
random_seed = null
```

unless randomness is intentionally introduced later.

Do not invent a Git commit if it cannot be resolved at runtime.

Use `null` or an empty value when unavailable.

---

## 18. Normalization

Canonical synthetic fixture equations should directly produce values inside a safe range.

The canonical fixtures are already-normalized test data, exempt from the general spatial-centering recommendation for reconstructed scenes. Do not recenter or rescale them; preserve their defining equations and coordinates, including nonzero spatial means.

Metadata should state clearly whether spatial normalization was applied.

Preferred:

```text
spatial.applied = false
```

for the three canonical fixtures, because their parameters are already chosen to remain within a compact normalized domain.

Time normalization is intrinsic:

```text
t ∈ [-1, 1]
```

and should be documented.

---

## 19. Spatial range checks

For canonical fixtures, assert that all spatial coordinates remain within:

```text
[-1, 1]
```

with tolerance.

If a user provides custom parameters that exceed this range, the generator may still support them, but canonical fixture generation should fail clearly if expected normalized bounds are violated.

Do not silently clamp values.

---

## 20. Deterministic ordering

Records must be emitted deterministically.

For canonical fixtures, use:

```text
frame_index ascending
```

which will also correspond to:

```text
t ascending
point_id ascending
```

The same inputs must produce the same record ordering every time.

---

## 21. Example asset outputs

Generate committed canonical fixture packages under:

```text
examples/synthetic/stationary-point/
examples/synthetic/constant-velocity-x/
examples/synthetic/constant-acceleration-x/
```

Each should contain at least:

```text
scene.4dv
scene_metadata.json
scene.csv
```

Optional but recommended:

```text
checksums.sha256
```

Do not add rendered preview images in this work order.

---

## 22. CSV export

Implement a lightweight CSV exporter for inspection.

Column order must follow the asset specification:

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
a
confidence
frame_index
source_time_seconds
```

The CSV must represent the same samples as the binary asset.

Float formatting should be stable and sufficiently precise for validation.

---

## 23. Checksums

Generate SHA-256 checksums for canonical fixture files.

At minimum include:

```text
scene.4dv
scene_metadata.json
scene.csv
```

The checksum file must be deterministic except where metadata contains intentionally varying timestamps.

Because `created_utc` can prevent stable file hashes across regenerations, choose one of these approaches:

1. allow canonical fixture generation to accept a fixed timestamp; or
2. exclude volatile timestamps from committed canonical outputs; or
3. document that metadata hashes are not bit-for-bit stable.

Preferred for canonical fixtures:

use a fixed, explicit fixture timestamp such as:

```text
2026-09-27T00:00:00Z
```

only for committed reference assets.

Do not use that fixed timestamp for ordinary runtime exports.

---

## 24. Validation module

Create a small validator.

Suggested function:

```text
validate_asset(...)
```

It must check at least:

- valid header magic;
- supported version;
- record stride;
- record count;
- file length;
- metadata count agreement;
- coordinate order;
- finite `x`, `y`, `z`, `t`;
- normalized `t` range;
- binary flag / metadata agreement.

Return clear diagnostics.

Do not silently repair malformed assets.

---

## 25. Required mathematical fixture tests

Add tests verifying the exact defining equations.

### Stationary

For all samples:

```text
x == x0
y == y0
z == z0
```

within tolerance.

### Constant velocity

Verify:

```text
x == x0 + v*t
```

within tolerance.

Also verify that discrete second differences are approximately zero.

### Constant acceleration

Verify:

```text
x == x0 + v0*t + 0.5*a*t^2
```

within tolerance.

Verify that the trajectory is not linear when:

```text
a != 0
```

---

## 26. Required asset tests

Add automated tests for:

1. Python write → read round trip;
2. record count preservation;
3. field-value preservation within tolerance;
4. valid metadata generation;
5. deterministic record ordering;
6. invalid magic rejection;
7. unsupported major version rejection;
8. truncated payload rejection;
9. non-finite required-coordinate rejection;
10. metadata/header count mismatch rejection.

---

## 27. Determinism test

For the same fixture parameters and fixed metadata timestamp:

generate the same fixture twice.

Verify that:

```text
scene.4dv
scene_metadata.json
scene.csv
```

are bit-for-bit identical.

If metadata serialization causes ordering instability, fix the serializer rather than weakening the test.

Use deterministic JSON key ordering for canonical fixture outputs.

---

## 28. Numerical tolerance

Use the tolerance defined by the math specification unless there is a strong reason not to:

```text
absolute tolerance = 1e-6
relative tolerance = 1e-6
```

Document any deviation.

---

## 29. CLI helper

A small fixture-generation CLI is encouraged if it remains lightweight.

Example intent:

```text
python -m fourd_video.synthetic --all --output examples/synthetic
```

or equivalent.

The exact syntax is not prescribed.

The CLI should be deterministic and should not require interactive input.

Do not build a large command framework.

---

## 30. Documentation

Add a concise:

```text
examples/synthetic/README.md
```

It should explain:

- why the fixtures exist;
- what each trajectory represents;
- that they are mathematical ground truth;
- that they will be used to validate the 4D engine;
- how to regenerate them.

Do not turn it into a tutorial.

---

## 31. Open-science requirement

The synthetic fixtures must be suitable for inclusion in:

- GitHub;
- Zenodo;
- the methods paper;
- automated tests.

They must not depend on:

- proprietary data;
- external downloads;
- hidden state;
- private credentials;
- model checkpoints.

A fresh clone should be able to regenerate them offline after installing the project dependencies.

---

## 32. Performance constraint

Fixture generation should complete essentially instantly on CPU.

Do not introduce:

- PyTorch;
- GPU dependencies;
- OpenCV;
- FFmpeg;
- ML libraries;

solely for WO-002.

NumPy is sufficient unless the repository already has an equally lightweight alternative.

---

## 33. Explicit non-goals

WO-002 must not:

- implement 4D rotation matrices;
- project 4D into 3D;
- render trajectories;
- generate a tesseract;
- add Three.js;
- add WebGPU;
- create video inputs;
- infer depth;
- run point tracking;
- implement temporal slicing;
- add viewer styling;
- build the Colab workflow.

Do not drift into WO-003 or WO-004.

---

## 34. Required checks before completion

Run and report:

```text
pytest
ruff check .
```

Regenerate the canonical fixtures from the implemented generator.

Then verify:

- validator passes all three assets;
- deterministic regeneration passes;
- checksums match the committed reference outputs.

Also run any existing viewer build check from WO-001 to ensure WO-002 did not break the frontend foundation:

```text
cd viewer
npm run build
```

or the repository's equivalent command.

---

## 35. Deliverables

WO-002 is complete when the repository contains:

```text
src/fourd_video/synthetic.py
src/fourd_video/assets.py
```

or equivalent clearly named modules, plus:

```text
examples/synthetic/
├── README.md
├── stationary-point/
│   ├── scene.4dv
│   ├── scene_metadata.json
│   ├── scene.csv
│   └── checksums.sha256
├── constant-velocity-x/
│   ├── scene.4dv
│   ├── scene_metadata.json
│   ├── scene.csv
│   └── checksums.sha256
└── constant-acceleration-x/
    ├── scene.4dv
    ├── scene_metadata.json
    ├── scene.csv
    └── checksums.sha256
```

and automated tests covering generation, validation, serialization, and determinism.

---

## 36. Acceptance criteria

All of the following must be true:

- exactly three canonical fixture types exist;
- each contains 101 ordered samples;
- each uses valid `(x, y, z, t)` coordinates;
- stationary fixture is constant in space;
- constant-velocity fixture is linear in `t`;
- accelerated fixture is nonlinear in `t`;
- all canonical coordinates stay within expected bounds;
- confidence is `1.0`;
- `track_id = 0`;
- point IDs and frame indices are deterministic;
- `.4dv` export conforms to asset spec v1;
- metadata conforms to asset spec v1;
- Python round-trip tests pass;
- malformed assets fail clearly;
- canonical fixtures regenerate deterministically;
- all Python tests pass;
- lint passes;
- existing viewer build still passes;
- no 4D rendering or rotation code has been introduced.

---

## 37. Stop condition

After all acceptance criteria pass:

**STOP.**

Do not proceed into WO-003.

Do not implement 4D matrices.

Do not project the fixtures.

Do not render the trajectories.

Report:

1. files created or changed;
2. fixture parameters used;
3. commands run;
4. test results;
5. validation results;
6. checksum/determinism results;
7. any deviations from the work order;
8. anything that should be considered before WO-003.

Wait for review before continuing.

---

## 38. Guiding rule

**Make the truth simple before making the picture beautiful.**

WO-002 exists to give the project exact, reproducible 4D ground truth that every later layer can be tested against.
