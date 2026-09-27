# 4D Asset Specification

**Project:** `4d-video-spacetime`  
**Status:** Canonical v1 specification  
**Purpose:** Define the portable data format exchanged between reconstruction, validation, Colab, tests, and the interactive 4D viewer.

---

## 1. Scope

A 4D asset represents a set of samples in four-dimensional space:

```text
(x, y, z, t)
```

with optional appearance, tracking, confidence, and provenance information.

The format must remain:

- simple;
- reproducible;
- model-agnostic;
- portable between Python and TypeScript;
- suitable for synthetic fixtures and reconstructed video;
- stable enough for Zenodo archival.

The viewer must depend on this asset contract rather than on any specific reconstruction model.

---

## 2. Canonical asset pair

For v1, a complete exported scene consists of:

```text
scene.4dv
scene_metadata.json
```

where:

- `scene.4dv` stores the point/sample data;
- `scene_metadata.json` stores schema, provenance, normalization, source, and rendering-independent metadata.

The binary payload is the canonical high-volume representation.

Human-readable CSV export may be provided for inspection and validation, but it is not the primary viewer format.

---

## 3. Versioning

Every asset must declare:

```text
asset_spec_version = "1.0"
```

The version must appear in metadata.

Any incompatible change to:

- coordinate order;
- binary field order;
- field type;
- normalization semantics;
- required fields;
- time semantics;

requires a specification version update.

---

## 4. Coordinate convention

The canonical coordinate order is:

```text
[x, y, z, t]
```

This must match `docs/4d-math-spec.md`.

No implementation may silently reorder the coordinates.

Spatial coordinates should normally be normalized approximately into:

```text
[-1, 1]
```

Time should normally be normalized into:

```text
[-1, 1]
```

unless metadata explicitly states otherwise.

---

## 5. Required per-sample fields

Every sample must contain:

```text
x
y
z
t
```

All four are required.

Recommended storage type:

```text
float32
```

for viewer assets.

Reference validation data may use `float64` internally before export.

---

## 6. Optional per-sample fields

The following fields may be present.

### 6.1 Identity

```text
point_id
```

Purpose:

- stable sample identity;
- debugging;
- synthetic fixture comparison.

Recommended type:

```text
uint32
```

### 6.2 Track identity

```text
track_id
```

Purpose:

- associate samples belonging to the same tracked trajectory;
- render worldline-like connections;
- compute trajectory metrics.

Recommended type:

```text
int32
```

Use:

```text
-1
```

when no track is assigned.

### 6.3 Color

```text
r
g
b
```

Recommended type:

```text
uint8
```

with values:

```text
0..255
```

Color should represent source appearance when available.

Color must not encode scientific variables unless that encoding is explicitly documented.

### 6.4 Alpha

Optional:

```text
a
```

Recommended type:

```text
uint8
```

with values:

```text
0..255
```

If omitted, assume fully opaque before viewer-side styling.

### 6.5 Confidence

```text
confidence
```

Purpose:

- retain reconstruction or tracking confidence;
- support uncertainty display;
- filter unreliable samples.

Recommended type:

```text
float32
```

Preferred normalized range:

```text
0..1
```

If the source model uses another confidence scale, it must be converted or documented in metadata.

### 6.6 Source frame

```text
frame_index
```

Purpose:

- recover source-frame membership;
- validation;
- temporal filtering.

Recommended type:

```text
uint32
```

### 6.7 Source time

Optional:

```text
source_time_seconds
```

Recommended type:

```text
float32
```

This preserves the original source time independently from normalized `t`.

---

## 7. Canonical v1 record layout

The preferred canonical v1 binary record contains:

```text
x                  float32
y                  float32
z                  float32
t                  float32
point_id           uint32
track_id           int32
r                  uint8
g                  uint8
b                  uint8
a                  uint8
confidence         float32
frame_index        uint32
source_time_seconds float32
```

Logical byte size:

```text
40 bytes per record
```

The writer should use a fixed little-endian representation.

Implementations must not rely on language-specific struct padding.

The serializer must write fields explicitly in the order defined above.

---

## 8. Missing optional values

The canonical binary layout remains fixed.

Use these sentinel values when information is unavailable:

```text
point_id            = 0 if unused, unless stable IDs are available
track_id            = -1
r, g, b              = 255, 255, 255
a                    = 255
confidence           = NaN
frame_index          = 0 if unavailable
source_time_seconds  = NaN
```

Metadata must state whether each optional field contains meaningful data.

---

## 9. Binary file header

`scene.4dv` must begin with a compact header.

Required header fields:

```text
magic
asset_spec_version
record_count
record_stride_bytes
flags
```

Recommended logical structure:

```text
magic                4 bytes   ASCII "4DVS"
version_major        uint16
version_minor        uint16
record_count         uint32
record_stride_bytes  uint32
flags                uint32
reserved             uint32
```

Total header size:

```text
24 bytes
```

For v1:

```text
magic = "4DVS"
version_major = 1
version_minor = 0
record_stride_bytes = 40
```

The `reserved` field must be written as zero.

---

## 10. Flags

The `flags` bit field indicates which optional values contain meaningful information.

Suggested v1 flags:

```text
bit 0 = point_id meaningful
bit 1 = track_id meaningful
bit 2 = RGB meaningful
bit 3 = alpha meaningful
bit 4 = confidence meaningful
bit 5 = frame_index meaningful
bit 6 = source_time_seconds meaningful
```

Unused bits must be zero.

Flags do not change the record layout in v1.

---

## 11. Metadata file

`scene_metadata.json` is required.

Minimum structure:

```json
{
  "asset_spec_version": "1.0",
  "scene_id": "example-scene",
  "record_count": 0,
  "coordinate_order": ["x", "y", "z", "t"],
  "coordinate_system": {
    "spatial_handedness": "right-handed",
    "x": "right",
    "y": "up",
    "z": "toward_viewer_before_3d_camera",
    "t": "increasing_source_time"
  },
  "normalization": {},
  "source": {},
  "provenance": {},
  "fields": {},
  "created_utc": ""
}
```

Additional fields are allowed.

Required keys must not be removed without a specification version change.

---

## 12. Normalization metadata

The asset must state how coordinates were normalized.

Example:

```json
{
  "normalization": {
    "spatial": {
      "applied": true,
      "method": "center-and-uniform-scale",
      "center_original": [0.0, 0.0, 0.0],
      "scale_factor": 1.0,
      "target_extent": [-1.0, 1.0],
      "original_units": "unknown"
    },
    "time": {
      "applied": true,
      "source_min_seconds": 0.0,
      "source_max_seconds": 4.0,
      "target_min": -1.0,
      "target_max": 1.0
    }
  }
}
```

The transformation back to original time must be recoverable.

If metric spatial units are known, preserve them in metadata.

---

## 13. Source metadata

For a reconstructed video asset, include:

```json
{
  "source": {
    "type": "video",
    "filename": "example.mp4",
    "duration_seconds": 4.0,
    "source_fps": 30.0,
    "sampled_frame_count": 20,
    "sampled_frame_indices": [],
    "license": "",
    "source_url": ""
  }
}
```

For synthetic data:

```json
{
  "source": {
    "type": "synthetic",
    "fixture_name": "constant_velocity_x",
    "generator_version": "1.0"
  }
}
```

Do not include private local filesystem paths in archived metadata.

---

## 14. Provenance metadata

Every research asset must preserve enough information to reproduce it.

Recommended structure:

```json
{
  "provenance": {
    "pipeline_version": "",
    "git_commit": "",
    "reconstruction_backend": {
      "name": "",
      "version": "",
      "checkpoint": ""
    },
    "tracking_backend": {
      "name": "",
      "version": "",
      "checkpoint": ""
    },
    "parameters": {},
    "colab_notebook": "",
    "random_seed": null
  }
}
```

If a field does not apply, use `null` or an empty object rather than inventing information.

---

## 15. Field metadata

Metadata must state which optional fields are meaningful.

Example:

```json
{
  "fields": {
    "point_id": true,
    "track_id": true,
    "rgb": true,
    "alpha": false,
    "confidence": true,
    "frame_index": true,
    "source_time_seconds": true
  }
}
```

This must agree with the binary header flags.

Mismatch is an invalid asset.

---

## 16. Synthetic fixture requirements

Synthetic assets should include exact ground-truth descriptions in metadata.

Example:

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
      "y0": 0.0,
      "z0": 0.0,
      "v": 0.5
    }
  }
}
```

The equations are descriptive metadata only.

The canonical numerical truth remains the exported coordinates.

---

## 17. Ordering rules

Records should be sorted deterministically.

Preferred order:

```text
frame_index ascending
then track_id ascending
then point_id ascending
```

If frame information is unavailable:

```text
t ascending
then track_id ascending
then point_id ascending
```

Deterministic ordering supports:

- reproducible hashes;
- clean diffs of derived CSV files;
- test stability;
- archival reproducibility.

---

## 18. Determinism

Given identical:

- source input;
- model/checkpoint;
- parameters;
- random seed;
- software environment;

the exporter should produce numerically equivalent assets within documented floating-point tolerance.

Where upstream models are nondeterministic, that limitation must be documented.

The project should not claim bit-for-bit reproducibility unless it is actually achieved.

---

## 19. Validation requirements

An exported asset is valid only if:

- the header magic is correct;
- the declared version is supported;
- `record_stride_bytes` matches the specification;
- file size matches the declared record count;
- metadata record count matches the binary file;
- coordinate order is `[x, y, z, t]`;
- all required coordinates are finite;
- normalized `t` is within the documented range, subject to tolerance;
- binary flags match metadata field declarations.

Recommended tolerance for normalized bounds:

```text
1e-6
```

---

## 20. Invalid values

Required coordinates:

```text
x
y
z
t
```

must not contain:

```text
NaN
+Infinity
-Infinity
```

Invalid reconstructed samples must be filtered before export.

Optional fields may use `NaN` only where explicitly permitted by this specification.

---

## 21. Confidence filtering

Confidence thresholds are not part of the asset itself.

The asset should preserve the available confidence value.

Filtering belongs to:

- preprocessing configuration;
- validation code;
- viewer settings.

This allows the same archived asset to be re-examined under different thresholds.

---

## 22. Relationship to rendering

The asset stores canonical data.

It must not bake in:

- glow;
- bloom;
- trails;
- temporal color gradients;
- tesseract perspective;
- camera pose;
- artistic deformation.

These belong to the viewer.

Optional recommended viewer presets may be stored separately, for example:

```text
scene_viewer_preset.json
```

but must never replace the canonical asset.

---

## 23. Relationship to the tesseract

The tesseract frame is generated mathematically by the viewer from the definition in `docs/4d-math-spec.md`.

It is not required to be stored in `scene.4dv`.

Video-derived points and the tesseract frame must, however, use the same:

- coordinate convention;
- 4D rotations;
- 4D-to-3D projection.

---

## 24. Human-readable export

For research inspection, the pipeline may additionally export:

```text
scene.csv
```

Recommended column order:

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

The CSV is optional.

If present, it must represent the same canonical samples as `scene.4dv`.

---

## 25. Checksums

For archival releases, include SHA-256 checksums for canonical data files.

Recommended:

```text
checksums.sha256
```

covering at least:

```text
scene.4dv
scene_metadata.json
```

Synthetic fixtures and published example assets should also be included.

---

## 26. Compression

The canonical `scene.4dv` file itself should remain uncompressed in v1.

Repository releases or Zenodo deposits may distribute assets inside:

```text
.zip
.tar.gz
```

Compression must not change the internal file format.

---

## 27. File naming

Recommended naming pattern:

```text
<scene-id>.4dv
<scene-id>_metadata.json
```

Examples:

```text
stationary-point.4dv
stationary-point_metadata.json

constant-velocity.4dv
constant-velocity_metadata.json

hero-video.4dv
hero-video_metadata.json
```

For a single demo scene, `scene.4dv` and `scene_metadata.json` remain acceptable.

---

## 28. Licensing metadata

Archived assets should include licensing information where applicable.

Recommended fields:

```json
{
  "license": {
    "asset": "",
    "source_video": "",
    "code": ""
  }
}
```

Do not assume that permission to process a video implies permission to redistribute the source video.

For the Zenodo artefact, use openly licensed or self-created source footage.

---

## 29. Privacy requirement

No personal or identifying metadata should be embedded unless it is necessary and intentionally included.

Do not store:

- local usernames;
- home directories;
- EXIF-style device metadata;
- private source URLs;
- access tokens;
- API keys.

The export step should sanitize metadata before archival.

---

## 30. Reference scene package

A reproducible example scene should ideally contain:

```text
example/
├── scene.4dv
├── scene_metadata.json
├── scene.csv
├── validation.json
├── preview.png
└── checksums.sha256
```

Only `scene.4dv` and `scene_metadata.json` are required by the asset specification.

The other files support research reproducibility and inspection.

---

## 31. Minimum interoperability tests

The repository must include tests showing that:

1. Python can write a valid v1 asset;
2. Python can read the same asset;
3. TypeScript can read the same asset;
4. sample counts agree across implementations;
5. representative coordinate values agree within tolerance;
6. header flags agree with metadata;
7. malformed headers are rejected;
8. truncated binary files are rejected;
9. unsupported major versions are rejected.

---

## 32. Forward compatibility

Readers must inspect the major and minor version.

For v1:

```text
major = 1
minor = 0
```

A reader may accept a newer minor version only if the required v1 fields and record layout remain compatible.

A reader must reject an unsupported major version.

---

## 33. Non-negotiable architecture rule

The reconstruction backend does not define the viewer data model.

The dependency direction is:

```text
reconstruction backend
        ↓
4D asset exporter
        ↓
canonical 4D asset
        ↓
viewer / validation / research analysis
```

Replacing the reconstruction or tracking model must not require redesigning the 4D viewer.

---

## 34. Definition of done

The v1 asset contract is ready when:

- Python serializer and parser exist;
- TypeScript parser exists;
- round-trip tests pass;
- synthetic fixtures export deterministically;
- metadata and flags are validated;
- required provenance fields are supported;
- malformed files fail clearly;
- the viewer can load the asset without knowing which reconstruction model produced it;
- an example scene package is suitable for GitHub and Zenodo archival.
