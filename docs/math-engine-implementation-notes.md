# Python reference API (WO-003)

`fourd_video.math4d` accepts array-like points of shape `(..., 4)` and returns
new NumPy float64 arrays. Matrices use `[row, column]` indexing and column-vector
semantics. `apply_rotation(points, R)` uses `points @ R.T` only to accommodate
the last-axis point storage; it still computes `R @ p` for each point.
`compose_rotations([R1, R2])` returns `R2 @ R1`; an empty list returns identity.
Use `rotation_xy/xz/yz/xt/yt/zt(theta)` with radians.

`project_orthographic` and `project_perspective` accept already rotated points.
Perspective defaults are `d4=3`, `margin=0.1`, `epsilon=1e-6`. Custom margins
must be positive and at least 100 times epsilon. All parameters must be finite;
d4 and epsilon must also be positive. Supply all rotated scene and tesseract
points together so `d4 >= max(t') + margin` covers the entire geometry. Repeat
the check whenever geometry, rotation, or d4 changes. Invalid geometry raises
`ValueError`; numerical overflow raises `FloatingPointError`. No denominator
clipping is performed. A margin bounds proximity to the singularity, not the
magnitude of arbitrarily large input coordinates. These APIs contain no 3D camera.

`source_time_mask(canonical_points, tau, delta)` returns the inclusive source-time
mask. Apply it before `apply_rotation`; use the same mask on associated metadata.
The caller must retain canonical coordinates: an array cannot identify whether
its time component has already been rotated. Empty batches are supported.

`fourd_video.tesseract.generate_tesseract()` returns vertices and edge index pairs.
Vertices are lexicographic with -1 before +1, t changing fastest; edges have
ascending indices and lexicographic ordering. Use the same math functions as
for scene samples.

`examples/math-parity/reference-cases.json` is a static, hand-calculated reference,
with no timestamps or generated machine-dependent values. Schema 1.0 declares
coordinate order, matrix layout, execution order, radians, and tolerances. Each
case applies `operations` in list order, checks `expected4d`, then applies the
optional `projection` to check `expected3d`. `expected_matrix`, when present,
is a nested list of matrix rows. Quarter-turn zeros are exact analytical values;
consumers compare with the declared absolute and relative tolerances of 1e-6.
The Python tests exercise these cases; a TypeScript consumer is deferred to WO-004.
