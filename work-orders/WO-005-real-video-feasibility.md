# WO-005 — Real-Video 4D Feasibility

## Status

Completed; the real-video feasibility gate passed with documented limitations.

This work order locks the first real-video source and the first tracking/depth backend pair. It remains a feasibility gate. It does not claim general monocular 4D reconstruction.

---

## Result and decision (after execution and human review)

The Grundig Colab run was completed, and the real-video candidate was inspected
in the browser viewer. WO-005 passed the real-video feasibility gate with
documented limitations. These include relative-depth temporal drift and local
tracking/depth failures. The result is a camera-relative, depth-augmented
image-space representation; it does not establish metric 3D, world-space
reconstruction, or physical spacetime. See the
[Grundig human review](../examples/real/grundig/HUMAN-REVIEW.md) for the
detailed evidence and decision.

---

## 1. Purpose

Test whether one short, controlled monocular video can be transformed into a scientifically defensible, viewer-compatible 4D spatiotemporal representation.

This is the first work order using real camera data.

The central question is:

> Can a short real monocular video produce a useful and interpretable `(x, y, z, t)` representation while preserving enough temporal and spatial structure to justify continuing toward the research artefact?

WO-005 must end with evidence.

It must not end with a visually attractive result whose geometric meaning is unclear.

---

## 2. Position in the project

Completed before WO-005:

- WO-001: repository foundation;
- WO-002: deterministic synthetic 4D fixtures and canonical `.4dv` assets;
- WO-003: validated Python 4D mathematics and parity references;
- WO-004: TypeScript parity, canonical asset parser, tesseract viewer, synthetic decision gate.

WO-004 established that the 4D representation and viewer architecture work with known analytical data.

WO-005 tests the next uncertainty:

> Can real monocular observations be mapped into that representation without pretending that uncertain inferred geometry is physical ground truth?

---

## 3. Locked experimental decisions

### Source video

Use exactly:

```text
examples/real/grundig/source.webm
```

This is a temporally trimmed, intentionally VP9-re-encoded derivative of the Wikimedia Commons file:

```text
Grundig Tele Pilot Fernsehfernbedienung.webm
```

Source page:

```text
https://commons.wikimedia.org/wiki/File:Grundig_Tele_Pilot_Fernsehfernbedienung.webm
```

The Commons source is:

- description: turntable video of a Grundig Telepilot 8 television remote, made in Germany by Grundig in 1977;
- creator: Maximilian Schönherr;
- date: 29 July 2018;
- source: uploader's own work;
- license: Creative Commons Attribution-ShareAlike 4.0 International, CC BY-SA 4.0, https://creativecommons.org/licenses/by-sa/4.0/;
- original resolution: 1920 × 1080;
- original video codec: VP8;
- original container: WebM;
- original downloaded file: `Grundig_Tele_Pilot_Fernsehfernbedienung.webm`.

### Original-source checksum

The locally downloaded untouched Commons source had SHA-256:

```text
BC232F1C41734F30242CCA1D107712790F4255F3AB004982939E8E18C5B67CFA
```

The full original is not committed to the repository.

### WO-005 derivative

The human selected approximately 23 s to 26 s of the original. The approved derivative was intentionally re-encoded to VP9 and had audio removed:

```powershell
$src = "$HOME\Downloads\Grundig_Tele_Pilot_Fernsehfernbedienung.webm"
$out = "$HOME\Downloads\grundig-wo005-0023-0026.webm"
ffmpeg -y -i $src -ss 23 -t 3 -an -c:v libvpx-vp9 -crf 15 -b:v 0 $out
```

The first stream-copy seeking attempt produced an incorrect 4.670 s derivative because of keyframe alignment and was rejected.

Observed derivative duration:

```text
3.003000 s
```

The observed derivative is VP9, 1920 × 1080, at average frame rate 24000/1001. The duration is recorded as observed rather than described as exactly 3.000 s.

The derivative was copied into the repository as:

```text
examples/real/grundig/source.webm
```

Its SHA-256 is:

```text
EEED18C4FC74520B7B54759EDCCFA340743B27AFF49660895416D1F5B12AD64A
```

The local trim was performed with:

```text
FFmpeg 9.0.2-full_build-www.gyan.dev
```

Audio was removed from the derivative and is not part of the scientific pipeline.

### Rejected source pilot

The earlier metronome pilot executed the pipeline successfully, but TAPIR did not recover a defensible coherent periodic pendulum trajectory. Stationary regions showed noticeable relative-depth drift. The human feasibility gate rejected that source; it is not the approved WO-005 scene.

### Tracking backend

Use:

```text
Google DeepMind TAPIR
standard offline PyTorch implementation
official google-deepmind/tapnet repository
```

Repository:

```text
https://github.com/google-deepmind/tapnet
```

Use TAPIR for WO-005, not TAPNext, TAPNext++, BootsTAPIR, CoTracker, or another tracker.

The official TAPNet repository and released TAPIR checkpoints are Apache-2.0 licensed.

Use the official offline PyTorch TAPIR pathway. Pin and record the exact upstream repository revision and exact checkpoint identity/checksum used for the experiment.

### Depth backend

Use:

```text
Video Depth Anything Small
relative-depth model
ViT-S / vits encoder
offline inference
```

Repository:

```text
https://github.com/DepthAnything/Video-Depth-Anything
```

Use the relative-depth Small checkpoint, not a metric checkpoint and not the Base or Large relative-depth models.

The Small model is the Apache-2.0 option in the official project.

Use numerical depth output, preferably the project's NPZ pathway, rather than reading values back from a colorized visualization.

Pin and record the exact upstream repository revision and checkpoint identity/checksum used for the experiment.

### Execution environment

Primary research execution environment:

```text
Google Colab with GPU
```

Codex may implement and test project-owned deterministic code locally, but it must not silently download large model weights, change backend, or substitute an unapproved model because a local GPU is unavailable.

Heavy TAPIR and Video Depth Anything inference may be performed by the human in Colab.

---

## 4. Scientific claim boundary

The output of WO-005 is **not** a measurement of physical spacetime.

It is also **not** a metric 3D reconstruction.

It is a constructed 4D spatiotemporal embedding derived from:

- observed image coordinates;
- persistent point tracking through time;
- a temporally coherent monocular relative-depth signal;
- source time.

The selected Video Depth Anything model is used in its **relative-depth** mode. No conversion to metres or other physical distance units is permitted.

The project must not describe the output as:

- metric depth;
- metrically calibrated geometry;
- world-space geometry;
- physically exact geometry;
- ground-truth geometry;
- physical spacetime;
- a physical worldline.

Preferred language for WO-005 includes:

- camera-relative 4D spatiotemporal embedding;
- tracked spatiotemporal trajectory;
- depth-augmented image-space trajectory;
- relative-depth coordinate;
- worldline-like trajectory, when clearly qualified.

The raw relative-depth prediction must be treated according to the upstream model's documented semantics. For this experiment, it is a relative depth/inverse-depth signal with no physically calibrated global scale.

The sign/orientation used when mapping that signal to canonical `z` must be documented explicitly and must remain consistent with the project's coordinate convention.

Uncertainty and failure are valid research results.

---

## 5. Source-video provenance and licensing

The committed derivative `source.webm` is third-party media.

It remains attributable to:

```text
Maximilian Schönherr
CC BY-SA 4.0
https://commons.wikimedia.org/wiki/File:Grundig_Tele_Pilot_Fernsehfernbedienung.webm
https://creativecommons.org/licenses/by-sa/4.0/
```

The derivative must not be presented as MIT-licensed project-owned media.

At minimum, `examples/real/grundig/README.md` must state:

- original title;
- author;
- Commons source URL;
- CC BY-SA 4.0 license and license URL;
- that the file was temporally trimmed, intentionally re-encoded to VP9, and had audio removed;
- original SHA-256;
- derivative SHA-256;
- trim command;
- observed derivative duration;
- that audio was removed and is unused by the research pipeline.

Do not invent missing acquisition metadata.

---

## 6. Required pipeline

The real-video pipeline must remain modular.

Conceptually:

```text
source.webm
    ↓
frame decoding + timestamps
    ↓
TAPIR persistent point tracking
    ↓
Video Depth Anything Small relative-depth inference
    ↓
track + relative-depth association
    ↓
camera-relative (x, y, z, t) embedding
    ↓
sequence-level normalization + provenance
    ↓
canonical .4dv asset
    ↓
existing WO-004 viewer
```

The canonical `.4dv` asset remains the boundary between reconstruction and visualization.

The viewer must not depend directly on TAPIR or Video Depth Anything.

---

## 7. Frame extraction and time

Decode the video deterministically where practical.

For every retained frame, preserve:

- source frame index;
- source timestamp in seconds;
- source width and height.

Use reliable decoded/source timing when available.

Normalized canonical time must follow the existing project convention:

```text
t ∈ [-1, 1]
```

Map the earliest retained source timestamp to `-1` and the latest retained source timestamp to `+1`.

Preserve `source_time_seconds` in the canonical asset.

Do not describe the clip duration as exactly 3.000 seconds. Use the actual decoded timing.

---

## 8. Tracking with TAPIR

Use standard offline PyTorch TAPIR.

The objective is stable, inspectable trajectories, not maximum point density.

### Query-region policy

The notebook must display the first decoded frame before query generation.

The human-approved Grundig tracking region is `(620, 20, 1160, 980)` in top-left-origin source raster coordinates. Record it in experiment metadata; do not tighten or infer a different ROI.

If a human-approved ROI has not yet been supplied, do not silently guess one and treat it as canonical.

A deterministic regular query grid may be generated inside the approved ROI.

The following must be recorded:

- ROI pixel bounds;
- query-grid dimensions or spacing;
- total query-point count;
- query frame;
- any TAPIR resize/inference resolution;
- checkpoint identity;
- visibility/occlusion rule;
- any confidence or quality threshold.

The ROI includes:

- the full remote with margin for its turntable rotation.

A small number of clearly documented background-control points may be used for diagnostics if useful, but they are not required in the canonical exported scene.

### Track retention

Each retained trajectory must have a stable `track_id`.

Record at minimum:

- initial query-point count;
- surviving track count;
- track-length distribution;
- visible observation count per track;
- missing/occluded observation count;
- TAPIR confidence/visibility information where available.

Do not fabricate points through occlusion merely to create smooth trajectories.

Do not interpolate missing track observations unless an explicit diagnostic experiment requires it; any such interpolation must remain separate from the canonical export unless human-approved.

---

## 9. Relative depth with Video Depth Anything Small

Run Video Depth Anything Small in relative-depth mode.

Do **not** pass the metric-depth option.

Prefer offline inference rather than the experimental streaming mode because the source is short and the experiment prioritizes reproducibility and temporal consistency over online processing.

Numerical outputs must be retained.

Preferred output:

```text
NPZ depth tensor
```

Do not derive scientific depth values from an 8-bit or colorized visualization.

Record:

- model name;
- Small / `vits` encoder;
- relative-depth mode;
- exact upstream revision;
- exact checkpoint file and checksum;
- inference resolution/input size;
- processed frame count;
- precision, such as FP16 or FP32;
- device/GPU;
- any source resizing performed by the upstream pipeline;
- any known nondeterminism.

No frame-by-frame independent normalization of depth is permitted before trajectory construction.

The depth signal must remain temporally comparable across the sequence.

---

## 10. Track-depth association

For each valid TAPIR observation:

1. obtain the tracked image location `(u, v)`;
2. sample the corresponding Video Depth Anything relative-depth field for that frame;
3. record the sampled relative-depth value;
4. preserve track identity and source timestamp.

The spatial mapping between TAPIR coordinates and the depth-map resolution must be explicit and tested.

If bilinear sampling is used, document it.

If nearest-neighbor sampling is used, document it.

Do not mix coordinate systems or resized frame dimensions implicitly.

A tracked sample with invalid or unavailable depth must be marked invalid and handled transparently rather than silently assigned a replacement value.

---

## 11. Coordinate construction

The exported representation must use canonical order:

```text
[x, y, z, t]
```

For WO-005, this is a **camera-relative depth-augmented image-space embedding**, not metric 3D unprojection.

### x and y

Construct `x` and `y` deterministically from tracked image coordinates.

Use normalized image coordinates with the image center as spatial origin.

The mapping must:

- preserve left/right ordering;
- preserve the project's `+x right` convention;
- convert image-down coordinates so canonical `+y` is up;
- be documented exactly.

Do not invent focal length or camera intrinsics.

### z

Construct `z` from the Video Depth Anything relative-depth prediction.

Because the model is not being used metrically:

- `z` is a relative depth coordinate;
- its absolute magnitude has no physical distance interpretation;
- no metres may be reported;
- no metric camera reconstruction may be implied.

The mapping from raw relative-depth prediction to canonical `z` must be monotonic, deterministic, sequence-level, and explicitly documented.

The orientation should be chosen so that canonical `+z` remains consistent with the project's convention of pointing toward the viewer.

Do not normalize `z` independently per frame.

Preserve sufficient diagnostics to inspect the raw relative-depth signal before final spatial normalization.

### t

Map actual retained source time monotonically into:

```text
[-1, 1]
```

while preserving `source_time_seconds`.

---

## 12. Spatial normalization

Real reconstructed geometry should follow the spatial-normalization guidance in `docs/4d-math-spec.md`.

Unlike the WO-002 analytical fixtures, the real-video scene may be centered and scaled for viewer compatibility.

Normalization must operate at scene/sequence level.

Record:

- whether normalization was applied;
- centering method;
- scaling method;
- raw coordinate ranges;
- final coordinate ranges;
- relative-depth mapping;
- any outlier policy.

Do not use independent per-frame scaling.

Do not clip, smooth, or normalize away temporal instability without recording the operation.

---

## 13. Canonical asset export

Export a candidate real-video representation to:

```text
examples/real/grundig/
```

The scene package should contain at minimum:

```text
source.webm
scene.4dv
scene_metadata.json
scene.csv
checksums.sha256
README.md
```

The asset must use the existing v1 asset contract.

Do not create a real-video-specific viewer format.

Do not change the `.4dv` record layout or header.

The browser viewer may receive the generated real asset through the same canonical loading pathway used for synthetic scenes.

---

## 14. Provenance

Real-video metadata must identify the complete reconstruction procedure sufficiently for later reproduction.

Record at minimum:

### Source

- Commons file title;
- creator;
- source URL;
- license;
- original SHA-256;
- derivative SHA-256;
- derivative duration;
- source resolution;
- FFmpeg version;
- exact trim command.

### Tracking

- TAPIR;
- official repository URL;
- exact repository revision;
- exact checkpoint identity/checksum;
- PyTorch pathway;
- query ROI;
- query-grid specification;
- inference resolution;
- track filtering/visibility rule.

### Depth

- Video Depth Anything Small;
- relative-depth mode;
- official repository URL;
- exact repository revision;
- exact checkpoint identity/checksum;
- input size/resolution;
- precision;
- runtime/device.

### Project transformation

- frame/timestamp decoding method;
- track-depth sampling method;
- `x/y` normalization formula;
- relative-depth-to-`z` mapping;
- scene-level normalization;
- confidence/quality filters;
- software versions;
- Git revision;
- known nondeterminism.

If an upstream model is nondeterministic, do not claim bit-for-bit regeneration of model outputs.

A committed reference asset may still be checksummed as the specific archived experimental result.

---

## 15. Colab / research workbench

Create a focused notebook suitable for Google Colab:

```text
notebooks/wo-005-real-video-feasibility.ipynb
```

The notebook is the research workbench, not the entire architecture.

Reusable deterministic project-owned operations should live in the Python package where appropriate.

The notebook should expose the scientific stages clearly:

1. verify/import source;
2. display source provenance;
3. inspect source metadata and timestamps;
4. display first frame and ROI coordinates;
5. run/load TAPIR tracking;
6. inspect tracking diagnostics;
7. run/load Video Depth Anything Small relative-depth output;
8. inspect temporal depth diagnostics;
9. associate tracks with relative depth;
10. construct `(x, y, z, t)`;
11. inspect raw and normalized coordinate diagnostics;
12. export canonical asset;
13. validate asset;
14. produce a small set of diagnostic figures/results;
15. prepare viewer-compatible files.

Avoid a long tutorial-style notebook.

Do not hide backend installation or checkpoint download behind opaque helper code. The notebook must make external dependencies and pinned versions visible.

---

## 16. Required diagnostics

WO-005 must produce quantitative or inspectable diagnostics before the viewer is used as evidence.

At minimum report:

- source frame count;
- processed frame count;
- actual first and last retained timestamps;
- initial TAPIR query count;
- retained track count;
- track-length distribution;
- visibility/occlusion statistics;
- proportion of frames represented by persistent tracks;
- raw relative-depth range across the sequence;
- relative-depth range along retained tracks;
- coordinate ranges before scene normalization;
- coordinate ranges after scene normalization;
- missing/invalid track-depth sample count;
- filtering thresholds;
- stationary-background/reference behaviour;
- remote-track coherence during turntable rotation.

### Grundig-specific sanity check

Inspect visible track IDs on the remote and stationary background/reference regions. A query ID is not a semantic label; select IDs by viewing the source frames and tracked paths.

The diagnostics should therefore inspect whether:

- remote tracks persist and move smoothly and coherently in a way consistent with rigid turntable rotation;
- stationary background/reference tracks remain comparatively stable in `x`, `y`, and relative `z`;
- the relative-depth signal does not introduce unexplained temporal drift on stationary regions.

This is a controlled sanity check, not metric ground-truth validation.

A failure of these expectations must be reported rather than cosmetically suppressed.

---

## 17. Viewer integration

The exported real-video asset must be loaded through the existing canonical asset pathway.

Do not modify 4D mathematics to make the real result look better.

Do not create source-specific 4D transforms for the remote.

The same:

- six 4D rotations;
- projection modes;
- source-time slicing;
- perspective safety rules;

must continue to apply.

Small viewer changes required only to discover/select the new asset may be considered.

Visual redesign, hero polish, animation polish, and presentation work remain out of scope.

---

## 18. Failure analysis

WO-005 must make failures visible.

Examples include:

- insufficient persistent TAPIR tracks;
- fragmented or incoherent remote tracks during rotation;
- excessive occlusion/visibility failure;
- large relative-depth drift on stationary structure;
- unstable relative-depth ordering;
- track/depth coordinate mismatch;
- excessive invalid depth samples;
- model/runtime incompatibility;
- output geometry that is mathematically valid but scientifically uninterpretable.

Do not smooth, interpolate, normalize, or filter away a failure without recording the operation.

A negative result is acceptable if it establishes clearly why the selected pipeline is not yet suitable.

---

## 19. Stop conditions

Stop and request human review rather than broadening scope if:

- TAPIR or Video Depth Anything licensing or checkpoint terms differ materially from what is recorded here;
- exact upstream checkpoint provenance cannot be established;
- model downloads are unexpectedly large for the chosen environment;
- the selected Colab runtime cannot execute the approved Small model reasonably;
- the approved ROI proves unsuitable;
- TAPIR cannot retain enough meaningful remote trajectories;
- relative-depth semantics are too ambiguous to support a defensible `z` coordinate;
- the Video Depth Anything signal is temporally unstable enough to undermine interpretation;
- a second tracker or depth model would be required merely to obtain a presentable result;
- implementation would require changing the canonical asset format;
- implementation would require changing validated WO-003 mathematics.

Do not solve a failed feasibility experiment by quietly changing the research question or substituting a model.

---

## 20. Explicit exclusions

WO-005 does **not** include:

- another replacement or multiple canonical real-video sources;
- multiple real-video examples;
- benchmark datasets;
- model training or fine-tuning;
- TAPNext or TAPNext++;
- BootsTAPIR;
- CoTracker;
- metric Video Depth Anything;
- Video Depth Anything Base or Large;
- VGGT or VGGT-Ω;
- model comparison;
- dense general-purpose dynamic-scene reconstruction;
- camera-pose recovery;
- invented camera calibration;
- metric 3D reconstruction;
- long video;
- real-time processing;
- live camera capture;
- object recognition;
- semantic segmentation;
- hero/cinematic rendering;
- deployment;
- mobile support;
- social sharing;
- publication writing;
- changing the `.4dv` specification;
- changing 4D rotation mathematics.

---

## 21. Testing

Add focused tests for deterministic project-owned portions of the pipeline.

At minimum test where applicable:

- source checksum handling;
- video metadata/time mapping;
- normalized `t` endpoints;
- image-coordinate to canonical `x/y` mapping;
- `+y` direction conversion;
- track-ID stability;
- track/depth coordinate mapping;
- relative-depth-to-`z` transformation;
- prohibition of per-frame depth normalization;
- scene-level normalization;
- finite required coordinates;
- canonical asset export;
- `.4dv` round trip;
- provenance presence;
- viewer compatibility;
- handling of missing/invalid reconstruction values.

Use synthetic/mock arrays for deterministic unit tests rather than requiring GPU inference.

Do not create fake tests that merely repeat implementation formulas without testing observable behaviour.

Upstream ML inference itself does not need to be bit-for-bit deterministic if the upstream model cannot guarantee that.

---

## 22. Reproducibility

The repository must clearly separate:

```text
deterministic project-owned transformations and export
```

from:

```text
external model inference
```

Record sufficient information to rerun the experiment as closely as practical.

Do not describe the entire real-video pipeline as bit-for-bit reproducible unless that has actually been demonstrated.

The archived real `.4dv` result should be checksummed even if upstream inference is not bit-for-bit deterministic.

---

## 23. Acceptance criteria

WO-005 passes the feasibility gate only if all of the following are true:

- `examples/real/grundig/source.webm` matches the locked SHA-256;
- source authorship, URL, CC BY-SA 4.0 license, and derivative history are documented;
- Grundig is the sole canonical real-video scene for this work order;
- standard offline PyTorch TAPIR is used;
- Video Depth Anything Small relative-depth mode is used;
- exact upstream revisions/checkpoints are recorded;
- persistent temporal tracking is demonstrated;
- relative-depth semantics and limitations are explicitly documented;
- no metric-depth claim is made;
- no camera intrinsics are invented;
- samples are mapped into canonical `(x, y, z, t)` using an explicit camera-relative embedding;
- normalized time follows the existing specification;
- depth normalization is sequence-level, not frame-by-frame;
- a valid canonical `.4dv` asset is produced;
- the asset passes existing validation;
- the existing viewer can load the asset through the canonical pathway;
- the resulting trajectories are interpretable enough to inspect;
- stationary-reference stability, remote rotation coherence, and relative-depth drift diagnostics are reported;
- diagnostic evidence accompanies the visual result;
- known limitations are stated;
- no WO-003 mathematical convention was changed;
- no asset-spec change was required.

Export alone produces only a candidate asset. The work order passes only after human semantic review confirms these conditions. If they cannot be met, stop with a documented feasibility result rather than fabricate success.

---

## 24. Decision gate

At the end of WO-005, stop.

Human review must answer:

1. Is the camera-relative real-video embedding scientifically interpretable enough to continue?
2. Are TAPIR trajectories stable enough to justify calling them tracked or worldline-like structures?
3. Is Video Depth Anything Small sufficiently temporally coherent on stationary regions?
4. Do stationary background/reference tracks remain sufficiently stable to support the interpretation?
5. Do persistent remote tracks show smooth coherent motion consistent with rigid turntable rotation after `(x, y, z, t)` construction?
6. Does the existing 4D viewer reveal temporal structure rather than merely producing an attractive distortion?
7. Should the next work order deepen this reconstruction path, simplify it, or change backend?

Do not begin the next work order automatically.

---

## 25. Hard stop

Do not commit or push automatically.

Do not silently install or download a different model.

At completion report:

1. files created or modified;
2. exact source video used and checksum verification;
3. source provenance and licensing;
4. TAPIR repository revision/checkpoint and tracking diagnostics;
5. Video Depth Anything repository revision/checkpoint and relative-depth diagnostics;
6. exact coordinate-construction method;
7. normalization method;
8. exported asset and checksums;
9. validation/test results;
10. viewer result;
11. known limitations or failures;
12. reproducibility limitations;
13. `git status --short`.

Then stop for human review.

---

## 26. Locked upstream references

Wikimedia Commons source:

```text
https://commons.wikimedia.org/wiki/File:Grundig_Tele_Pilot_Fernsehfernbedienung.webm
```

Google DeepMind TAPNet / TAPIR:

```text
https://github.com/google-deepmind/tapnet
```

Video Depth Anything:

```text
https://github.com/DepthAnything/Video-Depth-Anything
```
