# Synthetic examples

These three WO-002 trajectories are analytical ground truth for later validation
of the 4D engine. Each contains 101 samples at `linspace(-1, 1, 101)`:

| Directory | Equation for x | Parameters (y and z remain constant) |
| --- | --- | --- |
| `stationary-point` | `x0` | x0=0.25, y0=-0.20, z0=0.10 |
| `constant-velocity-x` | `x0 + v*t` | x0=0, y0=0.15, z0=-0.10, v=0.60 |
| `constant-acceleration-x` | `x0 + v0*t + 0.5*a*t^2` | x0=-0.10, y0=-0.15, z0=0.20, v0=0.15, a=0.55 |

Coordinates are already normalized and are never recentered or rescaled.
Confidence is 1, track ID is 0, RGBA is white, and point ID and frame index
equal the sample index. Source seconds equal `t + 1` (0 through 2 seconds).

Regenerate offline from the repository root after installing the Python package:

```text
python -m fourd_video.synthetic --reference --output examples/synthetic
python -m pytest
python -m ruff check .
```

The standard library computes the inclusive time grid in double precision.
Each package contains `scene.4dv`, `scene_metadata.json`, `scene.csv`, and
`checksums.sha256`. Binary coordinates use float32; CSV contains these same
rounded values with round-trip precision. Validation uses absolute and relative
tolerances of 1e-6. Tests verify all reference bytes and SHA-256 checksums.
Git attributes preserve binary bytes and LF text endings across platforms.

`--reference` fixes `created_utc` to `2026-09-27T00:00:00Z`. Omit that switch for
ordinary exports, which use current UTC. Generator APIs accept an explicit
timestamp and Git revision. Reference provenance leaves `git_commit` null:
canonical reference regeneration must not depend on the checkout's current HEAD
or Git revision. Generator and pipeline versions are recorded; no randomness is used.

`read_asset(directory)` returns typed samples and metadata and validates the
binary header and metadata agreement. `validate_asset(asset)` checks in-memory
data; both raise `ValueError` for invalid assets. `write_asset(asset, directory)`
sorts records deterministically and exports all four package files.
