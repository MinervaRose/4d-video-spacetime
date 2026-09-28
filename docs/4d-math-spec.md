# 4D Math Specification

**Project:** `4d-video-spacetime`  
**Status:** Canonical v1 specification  
**Purpose:** Define the mathematical conventions used by synthetic fixtures, tests, exported 4D assets, and the interactive viewer.

---

## 1. Scope

This document defines the minimum mathematics required for the first research and visual release.

The core representation is a four-dimensional point:

```text
p = (x, y, z, t)
```

where:

- `x`, `y`, `z` are spatial coordinates;
- `t` is normalized time.

The project must support genuine rotations in all six coordinate planes:

```text
XY
XZ
YZ
XT
YT
ZT
```

The `XT`, `YT`, and `ZT` rotations are essential. They are what distinguish the project from a conventional 3D video volume or a stack of frames inside a cube.

---

## 2. Coordinate convention

All 4D vectors use the fixed coordinate order:

```text
[x, y, z, t]
```

Vectors are treated as **column vectors**.

Spatial coordinates use a right-handed Cartesian coordinate system.

For the viewer:

```text
+x = right
+y = up
+z = toward the viewer before the ordinary 3D camera transform
```

The time axis is independent of the three spatial axes.

Positive `t` means later in the source sequence.

No implementation may silently reorder these coordinates.

---

## 3. Normalization

### 3.1 Spatial normalization

Before export to the viewer, a reconstructed scene should be centered around the spatial origin:

```text
mean(x) ≈ 0
mean(y) ≈ 0
mean(z) ≈ 0
```

The scene should then be scaled so that its largest spatial extent fits approximately inside:

```text
[-1, 1]
```

on each spatial axis.

Exact preservation of metric units is not required for the first visual release, but original units and scaling factors should be retained in metadata when known.

The canonical WO-002 synthetic fixtures are already-normalized test data and are exempt from this centering and scaling recommendation. Preserve their defining coordinates without further spatial normalization, even when their spatial means are nonzero.

### 3.2 Time normalization

For a sequence with source time ranging from `time_min` to `time_max`, normalize time to:

```text
t ∈ [-1, 1]
```

using:

```text
t = 2 * (time - time_min) / (time_max - time_min) - 1
```

For a single-time sample where `time_min == time_max`, define:

```text
t = 0
```

The mapping between normalized `t` and original frame/time values must remain recoverable from metadata.

---

## 4. 4D plane rotation

A rotation in a 4D coordinate plane is a standard planar rotation applied to two coordinates while the other two coordinates remain unchanged.

For any ordered coordinate pair `(a, b)` and rotation angle `theta`:

```text
a' = a * cos(theta) - b * sin(theta)
b' = a * sin(theta) + b * cos(theta)
```

All unaffected coordinates remain unchanged.

Angles are expressed internally in **radians**.

Positive angles follow this convention consistently for all six planes.

---

## 5. The six required rotation planes

Given:

```text
p = [x, y, z, t]^T
```

the project must implement the following six rotations.

### 5.1 XY rotation

```text
x' = x*cos(theta) - y*sin(theta)
y' = x*sin(theta) + y*cos(theta)
z' = z
t' = t
```

### 5.2 XZ rotation

```text
x' = x*cos(theta) - z*sin(theta)
z' = x*sin(theta) + z*cos(theta)
y' = y
t' = t
```

### 5.3 YZ rotation

```text
y' = y*cos(theta) - z*sin(theta)
z' = y*sin(theta) + z*cos(theta)
x' = x
t' = t
```

### 5.4 XT rotation

```text
x' = x*cos(theta) - t*sin(theta)
t' = x*sin(theta) + t*cos(theta)
y' = y
z' = z
```

### 5.5 YT rotation

```text
y' = y*cos(theta) - t*sin(theta)
t' = y*sin(theta) + t*cos(theta)
x' = x
z' = z
```

### 5.6 ZT rotation

```text
z' = z*cos(theta) - t*sin(theta)
t' = z*sin(theta) + t*cos(theta)
x' = x
y' = y
```

---

## 6. Rotation matrix convention

Each plane rotation may be implemented as a 4×4 matrix.

For example, `XT(theta)` is:

```text
[ cos(theta)   0   0  -sin(theta) ]
[     0        1   0       0      ]
[     0        0   1       0      ]
[ sin(theta)   0   0   cos(theta) ]
```

and:

```text
p' = R * p
```

Multiple rotations are composed by matrix multiplication.

Order matters.

For example:

```text
p' = R_ZT * R_XT * p
```

means:

1. apply `XT`;
2. then apply `ZT`.

The implementation must not assume that 4D rotations commute.

---

## 7. Mathematical invariants

A valid 4D rotation must preserve Euclidean 4D norm:

```text
||p||² = x² + y² + z² + t²
```

Therefore, for every rotation:

```text
x² + y² + z² + t²
≈
x'² + y'² + z'² + t'²
```

within floating-point tolerance.

A valid rotation matrix must also satisfy:

```text
R^T * R ≈ I
det(R) ≈ 1
```

These invariants must be tested.

---

## 8. 4D to 3D projection

The viewer requires a projection from rotated 4D coordinates:

```text
(x', y', z', t')
```

into a 3D point:

```text
(X, Y, Z)
```

Two projection modes are permitted.

### 8.1 Orthographic 4D projection

This is the canonical mode for tests and scientific validation.

```text
X = x'
Y = y'
Z = z'
```

The rotated time coordinate `t'` is not displayed directly, but may control color, opacity, point size, or other explicitly documented visual encodings.

Orthographic projection is preferred for correctness tests because it introduces no perspective singularity.

### 8.2 4D perspective projection

This is the preferred visual mode for the tesseract-style viewer.

Choose a 4D camera distance:

```text
d4 >= max(t') + margin
```

with a documented positive safety margin, comfortably larger than the numerical denominator threshold. The maximum covers all geometry being projected, including the tesseract, after rotation. This condition must hold whenever geometry, rotations, or `d4` change; merely avoiding a near-zero denominator is insufficient, and points with `t' >= d4` are invalid.

Define:

```text
scale4 = d4 / (d4 - t')
```

Then:

```text
X = x' * scale4
Y = y' * scale4
Z = z' * scale4
```

This causes geometry at different positions along the rotated fourth dimension to change apparent scale, producing the characteristic projected-hypercube behaviour.

The implementation must prevent division by zero or near-zero denominators.

For v1, use a conservative default such as:

```text
d4 = 3.0
```

when normalized coordinates are approximately inside `[-1, 1]`.

The viewer may expose `d4` as an advanced visual parameter, but scientific tests must use a fixed documented value.

---

## 9. Ordinary 3D camera

The 4D-to-3D projection is **not** the final screen projection.

The pipeline is:

```text
4D point
→ 4D rotation
→ 4D-to-3D projection
→ ordinary 3D camera transform
→ 2D screen
```

The 3D camera may orbit, pan, or zoom independently.

A conventional 3D camera movement must never be presented as a 4D rotation.

The interface should visually distinguish:

```text
3D camera controls
```

from:

```text
4D rotation controls
```

---

## 10. Tesseract reference geometry

The viewer should include an optional canonical tesseract frame.

The unrotated tesseract consists of the 16 vertices:

```text
(x, y, z, t) where each coordinate ∈ {-1, +1}
```

Two vertices are connected by an edge if and only if they differ in exactly one coordinate.

Therefore the canonical tesseract has:

```text
16 vertices
32 edges
```

The same 4D rotation and projection pipeline used for video-derived points must also be used for the tesseract frame.

The tesseract is not decorative geometry calculated separately in 3D.

This requirement ensures that the chamber visibly responds correctly to `XT`, `YT`, and `ZT` rotations.

---

## 11. Temporal slicing

### 11.1 Canonical source-time slice

For v1, the scientific temporal slice is defined in the original normalized time coordinate.

Given slice center `tau` and half-width `delta`, retain points satisfying:

```text
abs(t - tau) <= delta
```

This test is applied **before 4D rotation**.

This means a source-time slice always corresponds to an interpretable interval in the original video.

### 11.2 Slice parameters

Use:

```text
tau ∈ [-1, 1]
delta >= 0
```

The UI may express `tau` in source seconds or frame number by converting through metadata.

### 11.3 Future extension

A slice through rotated 4D space may later be added using `t'` or a general 4D hyperplane.

That behaviour is explicitly outside the v1 scientific core unless separately specified.

---

## 12. Trajectories and worldlines

A tracked point observed across time defines a discrete 4D trajectory:

```text
P_i = (x_i, y_i, z_i, t_i)
```

for ordered samples `i = 0 ... n-1`.

The renderer may connect consecutive samples belonging to the same `track_id`.

These connections are referred to as **worldline-like trajectories** for visualization.

The project must avoid implying that reconstructed trajectories are physically exact spacetime worldlines.

---

## 13. Expected synthetic structures

The synthetic fixtures provide known ground truth.

### 13.1 Stationary point

For:

```text
x = x0
y = y0
z = z0
t varies
```

the 4D trajectory is parallel to the `t` axis.

### 13.2 Constant-velocity motion

For motion along `x`:

```text
x(t) = x0 + v*t
y(t) = y0
z(t) = z0
```

the 4D trajectory is a straight line.

### 13.3 Constant acceleration

For motion along `x`:

```text
x(t) = x0 + v0*t + 0.5*a*t²
y(t) = y0
z(t) = z0
```

the 4D trajectory is curved.

The validation suite must verify these structural properties in canonical 4D coordinates and their mathematically valid rotated forms (for example, the stationary line rotates with the time axis, while straightness and curvature are preserved). They need not remain visually identifiable in every 3D projection: projection can hide or collapse structure. Visual checks must use representative non-degenerate views.

---

## 14. Minimum numerical tests

The implementation must include automated tests for at least the following.

### Identity

For every plane:

```text
R(0) * p ≈ p
```

### Full turn

For every plane:

```text
R(2*pi) * p ≈ p
```

### Quarter turn

For `XT(pi/2)`:

```text
(x, y, z, t)
→
(-t, y, z, x)
```

For example:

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

### Norm preservation

For representative random points and angles:

```text
abs(||p|| - ||R*p||) < tolerance
```

### Inverse

For every supported plane:

```text
R(-theta) * R(theta) * p ≈ p
```

### Composition order

Include at least one test demonstrating that two rotations sharing a coordinate do not generally commute.

For example:

```text
R_XT(a) * R_YT(b)
!=
R_YT(b) * R_XT(a)
```

for non-zero representative angles.

---

## 15. Floating-point tolerance

Unless a stricter tolerance is justified by the implementation, use:

```text
absolute tolerance = 1e-6
relative tolerance = 1e-6
```

for CPU-side reference tests using double precision.

GPU shader tests may use a looser tolerance if necessary, but the permitted tolerance must be documented.

---

## 16. Rendering constraints

Visual effects may use:

- color;
- opacity;
- point size;
- glow;
- splats;
- trails;
- depth cues.

They must not alter the underlying 4D coordinates used for scientific validation.

Any aesthetic deformation must be:

1. optional;
2. explicitly separate from the canonical geometry;
3. disabled in validation mode.

---

## 17. Scientific/visual separation

The project must maintain two clearly distinguishable modes.

### Validation mode

Uses:

- canonical normalized coordinates;
- exact 4D rotations;
- orthographic 4D-to-3D projection by default;
- documented fixed parameters;
- no aesthetic deformation.

### Hero visual mode

May use:

- 4D perspective projection;
- translucency;
- trails;
- splat rendering;
- temporal color encoding;
- camera choreography.

Hero visual mode must still use the same underlying 4D coordinates and rotation mathematics.

---

## 18. Non-negotiable correctness rule

A scene is not considered a 4D result merely because it contains temporal traces.

For this project, a valid 4D viewer must:

1. represent points with four coordinates `(x, y, z, t)`;
2. implement genuine rotations mixing time with space;
3. support at least `XT`, `YT`, and `ZT`;
4. project the rotated 4D result into 3D;
5. make the tesseract reference frame undergo the same transformation pipeline.

A conventional 3D cube containing stacked video frames does not satisfy this specification.

---

## 19. Versioning

This document defines:

```text
math_spec_version = "1.0"
```

Any change that alters coordinate order, rotation sign convention, projection equations, normalization, or slicing semantics requires a version update and corresponding migration notes.

---

## 20. Definition of done

The mathematical core is ready for integration when:

- all six plane rotations are implemented;
- invariant tests pass;
- synthetic fixtures behave as expected;
- orthographic 4D projection works;
- perspective 4D projection works without singularities;
- the canonical tesseract rotates through `XT`, `YT`, and `ZT`;
- 3D camera motion is separated from 4D rotation;
- canonical source-time slicing works;
- validation and hero visual modes share the same underlying 4D geometry.
