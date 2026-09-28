# WO-003 — 4D Math Engine

**Project:** `4d-video-spacetime`  
**Work order:** `WO-003`  
**Status:** Ready for implementation  
**Purpose:** Implement and validate the canonical 4D mathematics used by the project before any tesseract viewer or visual styling is introduced.

---

## 1. Objective

Implement the mathematical core defined in:

```text
docs/4d-math-spec.md
```

using the synthetic assets created in WO-002 as controlled ground truth.

The engine must support:

- all six 4D rotation planes;
- rotation composition;
- norm-preserving transforms;
- orthographic 4D-to-3D projection;
- perspective 4D-to-3D projection;
- canonical tesseract geometry;
- source-time slicing helpers;
- exact, reproducible numerical tests.

This work order proves the mathematics.

It does **not** build the public viewer.

---

## 2. Canonical documents to read first

Before modifying anything, read in full:

```text
PROJECT-RESEARCH-BIBLE.md
docs/4d-math-spec.md
docs/4d-asset-spec.md
work-orders/WO-001-repository-foundation.md
work-orders/WO-002-synthetic-4d-fixtures.md
```

Also inspect the synthetic fixture outputs under:

```text
examples/synthetic/
```

If any current implementation contradicts the math specification, report the conflict before continuing.

Do not silently reinterpret coordinate order, rotation signs, projection equations, or slicing semantics.

---

## 3. Pre-implementation inspection

Before making changes:

1. inspect the repository tree;
2. inspect current branch;
3. inspect `git status`;
4. run the full Python test suite;
5. run lint checks;
6. confirm WO-002 synthetic fixtures validate;
7. inspect existing asset-reading utilities;
8. confirm there is no already-implemented conflicting 4D math layer.

Work on a dedicated development branch.

Recommended branch:

```text
dev/wo-003-4d-math-engine
```

Do not work directly on `main`.

---

## 4. Scope

WO-003 must implement:

- 4D vector and matrix utilities;
- six canonical rotation matrices;
- composition of rotations;
- orthographic 4D-to-3D projection;
- perspective 4D-to-3D projection;
- projection safety checks;
- canonical tesseract vertex and edge generation;
- source-time slicing utilities;
- Python reference tests;
- fixture-based mathematical validation;
- required deterministic parity reference cases for WO-004;
- optional export of derived validation data for later viewer use.

WO-003 must **not** implement:

- Three.js scene rendering;
- WebGPU shaders;
- browser interaction;
- visual styling;
- glow, bloom, trails, splats;
- real video reconstruction;
- point tracking;
- hero animation;
- camera choreography;
- final UI.

Those belong to later work orders.

---

## 5. Recommended module layout

Suggested files:

```text
src/fourd_video/math4d.py
src/fourd_video/tesseract.py
```

Optional:

```text
src/fourd_video/projection.py
```

if separation improves clarity.

Keep the API small.

Do not create a large geometry framework.

---

## 6. Vector convention

All 4D vectors must use:

```text
[x, y, z, t]
```

in exactly that order.

Use column-vector semantics conceptually:

```text
p' = R @ p
```

or the equivalent vectorized NumPy form.

Do not introduce row-vector-specific formulas that reverse multiplication order without explicit handling.

---

## 7. Rotation matrix functions

Implement exactly six canonical constructors:

```text
rotation_xy(theta)
rotation_xz(theta)
rotation_yz(theta)
rotation_xt(theta)
rotation_yt(theta)
rotation_zt(theta)
```

Each must return a 4×4 rotation matrix matching `docs/4d-math-spec.md`.

Angles are expressed in:

```text
radians
```

The sign convention must match the specification exactly.

---

## 8. Required matrix properties

For every rotation matrix `R`:

```text
R.T @ R ≈ I
det(R) ≈ 1
```

Tests must verify both.

Use the canonical tolerance unless a stronger reason exists:

```text
atol = 1e-6
rtol = 1e-6
```

---

## 9. Rotation application API

Provide a function capable of rotating:

- one 4D point;
- an array of 4D points.

Suggested API:

```text
apply_rotation(points, matrix)
```

where:

```text
points.shape == (..., 4)
```

Avoid loops when vectorized NumPy operations are clearer.

Return a new array by default.

Do not mutate input arrays unless explicitly documented.

---

## 10. Rotation composition

Implement a small helper for composing multiple rotations.

Suggested intent:

```text
compose_rotations([R1, R2, R3])
```

The function must define and document execution order unambiguously.

Preferred semantics:

```text
compose_rotations([R_xt, R_zt])
```

means:

1. apply `R_xt`;
2. then apply `R_zt`.

Therefore the composed matrix is:

```text
R_zt @ R_xt
```

Tests must verify this behaviour.

---

## 11. Non-commutativity test

Add at least one explicit test demonstrating that rotations sharing a coordinate do not generally commute.

Example:

```text
R_xt(a) @ R_yt(b)
!=
R_yt(b) @ R_xt(a)
```

for representative non-zero angles.

The purpose is to prevent later UI or shader code from treating rotation sliders as order-independent.

---

## 12. Required identity tests

For every rotation plane:

### Zero angle

```text
R(0) @ p ≈ p
```

### Full turn

```text
R(2*pi) @ p ≈ p
```

### Inverse

```text
R(-theta) @ R(theta) @ p ≈ p
```

### Norm preservation

```text
||R @ p|| ≈ ||p||
```

Test representative deterministic points and seeded random points.

---

## 13. Required XT quarter-turn test

The exact sign convention must be locked.

For:

```text
theta = pi/2
```

verify:

```text
(1, 0, 0, 0)
→
(0, 0, 0, 1)
```

and:

```text
(0, 0, 0, 1)
→
(-1, 0, 0, 0)
```

within tolerance.

Equivalent quarter-turn tests should be added for `YT` and `ZT`.

---

## 14. Orthographic 4D-to-3D projection

Implement the canonical orthographic projection:

```text
(x, y, z, t)
→
(x, y, z)
```

after any requested 4D rotation.

Suggested API:

```text
project_orthographic(points4d)
```

Input:

```text
(..., 4)
```

Output:

```text
(..., 3)
```

Do not alter the 4D input.

This is the reference projection for scientific tests.

---

## 15. Perspective 4D-to-3D projection

Implement:

```text
scale4 = d4 / (d4 - t)
X = x * scale4
Y = y * scale4
Z = z * scale4
```

Suggested API:

```text
project_perspective(points4d, d4=3.0, epsilon=...)
```

Default:

```text
d4 = 3.0
```

for normalized coordinates.

Here `t` denotes the rotated coordinate `t'` supplied to projection. Valid projection requires:

```text
d4 >= max(t') + margin
```

Use a documented positive safety margin, comfortably larger than `epsilon`, over all geometry being projected, as specified in `docs/4d-math-spec.md`. Reject or clearly mark points violating the margin, including those with `t' >= d4`; a nonzero denominator alone is insufficient. Do not allow silent infinities or explosive undefined values.

---

## 16. Projection safety

Choose a small documented denominator threshold.

Suggested:

```text
epsilon = 1e-6
```

If any point falls within the unsafe region:

- raise a clear exception; or
- return a documented validity mask.

For the reference engine, prefer explicit failure over silent clipping.

Do not clamp perspective denominators without documentation.

---

## 17. Projection tests

Add tests verifying:

### Orthographic identity

For unrotated points:

```text
project_orthographic([x, y, z, t])
==
[x, y, z]
```

### Perspective at t = 0

When:

```text
t = 0
```

then:

```text
scale4 = 1
```

and:

```text
(X, Y, Z) = (x, y, z)
```

### Relative scaling

For fixed `(x, y, z)` and larger valid `t` closer to `d4`, projected magnitude should increase.

### Singularity protection

Cases violating the documented safety margin, including near-zero and negative denominators, must be rejected clearly.

---

## 18. Canonical tesseract geometry

Implement canonical tesseract generation.

The tesseract vertices are all combinations:

```text
(x, y, z, t)
```

where each coordinate is:

```text
-1 or +1
```

Therefore:

```text
vertex_count = 16
```

Generate edges by connecting vertices that differ in exactly one coordinate.

Therefore:

```text
edge_count = 32
```

Suggested API:

```text
generate_tesseract()
```

returning:

```text
vertices4d
edges
```

where `edges` contains pairs of vertex indices.

---

## 19. Tesseract correctness tests

Verify:

```text
len(vertices) == 16
len(edges) == 32
```

Every vertex must:

- contain exactly four coordinates;
- use only `-1` and `+1`.

Every edge must connect two vertices differing in exactly one coordinate.

No duplicate undirected edges are allowed.

---

## 20. Tesseract transformation pipeline

Add a reference helper or test demonstrating:

```text
tesseract vertices
→ 4D rotation
→ 4D-to-3D projection
```

Do not render the result.

The purpose is to verify that the same math pipeline later used for video-derived points also works for the tesseract chamber.

---

## 21. Source-time slicing helper

Implement canonical v1 source-time slicing:

```text
abs(t - tau) <= delta
```

before any 4D rotation.

Suggested API:

```text
slice_by_source_time(points4d, tau, delta)
```

or a mask-returning equivalent.

Requirements:

```text
tau ∈ [-1, 1]
delta >= 0
```

Do not implement rotated-time or arbitrary 4D hyperplane slicing in WO-003.

---

## 22. Slice tests

Test at least:

- `delta = 0` selects exact matching samples where present;
- central slice around `tau = 0`;
- boundary slices near `-1` and `+1`;
- negative `delta` is rejected.

Use WO-002 fixtures where useful.

---

## 23. Fixture-based structural validation

Use the three canonical synthetic fixtures.

### Stationary fixture

Before rotation:

```text
x, y, z remain constant
t varies
```

Confirm exact fixture properties remain true when loaded through the asset parser.

After a non-zero `XT` rotation:

- `x'` must vary with original `t`;
- the transformation must remain norm-preserving.

### Constant velocity fixture

Confirm its unrotated 4D points lie on a straight affine line.

A simple numerical criterion is acceptable, for example:

- second finite differences approximately zero;
- or rank/linear residual below tolerance.

### Constant acceleration fixture

Confirm it is not linear in the same sense.

Do not overcomplicate with advanced differential geometry.

---

## 24. Optional derived validation outputs

It is acceptable to export small machine-readable validation outputs such as:

```text
validation/math-engine-summary.json
```

containing:

- spec version;
- tested planes;
- tolerance;
- fixture names;
- pass/fail summaries.

Do not export visual screenshots yet.

---

## 25. Python reference implementation

Python is the canonical reference implementation for WO-003.

Use:

```text
NumPy
```

unless a lighter existing dependency already satisfies the need.

Do not introduce PyTorch solely for this work order.

The math should remain CPU-fast and easy to inspect.

---

## 26. TypeScript parity preparation

The browser implementation arrives in WO-004.

WO-003 must prepare parity reference cases for WO-004 by:

- documenting matrix layout;
- documenting multiplication order;
- exposing deterministic test vectors;
- exporting a tiny deterministic JSON parity fixture with known inputs and expected outputs.

Recommended:

```text
examples/math-parity/reference-cases.json
```

with a few known inputs and expected outputs.

Required cases include:

- XT quarter turn;
- YT quarter turn;
- ZT quarter turn;
- composed XT→ZT transform;
- orthographic projection;
- perspective projection.

Do not implement the TypeScript math engine unless needed for a minimal interoperability proof.

---

## 27. Reference parity fixture

The required fixture must use a small deterministic schema such as:

```json
{
  "math_spec_version": "1.0",
  "cases": [
    {
      "name": "xt-quarter-turn",
      "input": [1.0, 0.0, 0.0, 0.0],
      "operations": [
        {"rotation": "XT", "theta": 1.5707963267948966}
      ],
      "expected4d": [0.0, 0.0, 0.0, 1.0]
    }
  ]
}
```

Keep it small.

This will later allow the TypeScript viewer engine to prove it matches Python.

---

## 28. Numerical precision

Use double precision for Python reference calculations:

```text
float64
```

unless data loaded from `.4dv` arrives as `float32`.

When testing exported fixture data, account for float32 serialization tolerance.

Do not weaken core matrix tests merely because asset files use float32.

---

## 29. Separation from rendering

The math engine must not know about:

- canvas;
- screen pixels;
- camera orbit controls;
- colors;
- opacity;
- point size;
- lighting;
- shaders;
- Three.js.

It may output 3D coordinates.

Nothing more.

This separation is essential for research reproducibility.

---

## 30. No aesthetic deformation

Do not add:

- easing;
- nonlinear warping;
- temporal exaggeration;
- custom perspective hacks;
- clipping-based visual tricks.

WO-003 is the canonical geometry layer.

Hero-mode aesthetics belong later and must sit on top of this layer.

---

## 31. Documentation

Add a concise developer-facing document if useful, for example:

```text
docs/math-engine-implementation-notes.md
```

Only create it if it adds information not already present in `4d-math-spec.md`.

Do not duplicate the full specification.

A short API note or parity explanation is sufficient.

---

## 32. Test organization

Suggested test files:

```text
tests/test_rotations.py
tests/test_projection.py
tests/test_tesseract.py
tests/test_slicing.py
tests/test_fixture_geometry.py
```

Exact names may differ.

Keep tests explicit and readable.

Avoid large parameterized abstractions if they obscure intent.

---

## 33. Required automated tests

At minimum include:

1. six rotation constructors return 4×4 matrices;
2. zero-angle identity;
3. full-turn identity;
4. inverse rotation;
5. norm preservation;
6. orthogonality;
7. determinant ≈ 1;
8. XT quarter-turn sign convention;
9. YT quarter-turn sign convention;
10. ZT quarter-turn sign convention;
11. composition order;
12. non-commutativity example;
13. orthographic projection;
14. perspective projection at `t = 0`;
15. perspective relative scaling;
16. singularity protection;
17. 16 tesseract vertices;
18. 32 tesseract edges;
19. edge Hamming-distance correctness;
20. source-time slicing;
21. stationary fixture structural check;
22. constant-velocity linearity;
23. accelerated fixture nonlinearity.

---

## 34. Performance expectation

All WO-003 tests should run quickly on CPU.

No GPU is required.

The reference math engine should handle at least:

```text
100,000 points
```

with vectorized operations without pathological slowdown.

Do not prematurely optimize beyond straightforward NumPy vectorization.

No benchmark suite is required unless performance is unexpectedly poor.

---

## 35. Explicit non-goals

WO-003 must not:

- create a Three.js scene;
- create browser controls;
- render the tesseract;
- animate rotations;
- implement WebGPU;
- add glow or splats;
- reconstruct video;
- infer depth;
- track motion;
- introduce ML models;
- create the hero demo;
- create the main Colab notebook.

Do not drift into WO-004.

---

## 36. Required checks before completion

Run and report:

```text
pytest
ruff check .
```

Regenerate or revalidate WO-002 fixtures if needed.

Run any math-specific test selection as useful.

Also confirm the existing viewer shell from WO-001 still builds:

```text
cd viewer
npm run build
```

or repository equivalent.

All checks must pass.

---

## 37. Deliverables

WO-003 is complete when the repository contains a tested reference implementation equivalent to:

```text
src/fourd_video/math4d.py
src/fourd_video/tesseract.py
```

plus tests for:

```text
rotations
composition
projection
tesseract geometry
slicing
fixture geometry
```

and the required parity reference fixture, recommended at:

```text
examples/math-parity/reference-cases.json
```

for later Python/TypeScript parity validation.

---

## 38. Acceptance criteria

All of the following must be true:

- all six rotation planes are implemented;
- coordinate order is exactly `[x, y, z, t]`;
- sign conventions match the math spec;
- rotations preserve 4D norm;
- rotation matrices are orthogonal;
- determinants are approximately 1;
- inverse rotations recover original points;
- composition order is explicit and tested;
- non-commutativity is demonstrated;
- orthographic 4D-to-3D projection works;
- perspective 4D-to-3D projection works;
- perspective singularities are handled explicitly;
- deterministic parity reference cases are exported for WO-004;
- canonical tesseract has 16 vertices and 32 valid edges;
- source-time slicing works;
- all three WO-002 fixtures behave structurally as expected;
- Python tests pass;
- lint passes;
- viewer foundation still builds;
- no browser rendering or ML code has been introduced.

---

## 39. Stop condition

After all acceptance criteria pass:

**STOP.**

Do not proceed into WO-004.

Do not render the tesseract.

Do not implement interactive controls.

Do not add Three.js.

Report:

1. files created or changed;
2. public math API implemented;
3. test cases added;
4. commands run;
5. test/lint/build results;
6. fixture-validation results;
7. any deviations from the work order;
8. any numerical or architectural issue that should be considered before WO-004.

Wait for review before continuing.

---

## 40. Guiding rule

**Prove the fourth dimension numerically before trying to make it beautiful.**

WO-003 exists to ensure that every later visual effect rests on one small, explicit, tested mathematical engine.
