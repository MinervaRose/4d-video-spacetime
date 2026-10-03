# WO-005 Human Review: Grundig real-video feasibility

**Review date:** 2026-10-03
**Experiment commit:** `0b8c9f5` (`Revise WO-005 for Grundig source`)
**Source:** `examples/real/grundig/source.webm`
**Source derivative SHA-256:** `EEED18C4FC74520B7B54759EDCCFA340743B27AFF49660895416D1F5B12AD64A`

## Purpose

This record documents the human semantic review performed after the WO-005
Grundig Colab run and subsequent inspection of the generated candidate in the
browser 4D viewer.

The executed notebook and generated `diagnostics.json` were produced before the
final viewer review. Their recorded status therefore remains
`candidate_pending_human_review`. This document records the subsequent human
decision without retroactively altering that execution record.

## Colab result

The approved Grundig derivative was processed with the locked TAPIR and Video
Depth Anything Small backends.

Observed run:

- 71 decoded frames
- decoded source timestamps: 0.042 s to 2.961 s
- median decoded frame rate: approximately 23.81 fps
- 651 initial TAPIR queries
- 369 tracks retained at the >=50% valid-observation threshold
- 22,408 samples in the candidate asset
- all 71 source frames represented
- 15 invalid or outside track-position samples
- no missing or invalid retained-track depth samples
- retained-track raw relative-depth range: approximately 0.888 to 8.788

Candidate checksums produced by the run:

- `scene.4dv`: `58726d939cccc471c9c35cc3c16d738460e14c903c1d93af67157ab8121cd532`
- `scene_metadata.json`: `3b08f98ab76a4c9daffde8e5eef811f49cfc81d3087db7e698db337d64fbe99a`
- `scene.csv`: `170b51bba6bda3b7e4214c380823618440d229b92112ccdb326f7db4b721aa97`
- `diagnostics.json`: `d60352ef494cd91dd26795b331c358de637d764d6d4ad7270240faf73847c149`

## Tracking review

Selected stationary background/reference tracks:

`21, 128, 233, 337, 484`

These tracks remained visually stable in source x/y over all 71 frames and showed
low raw relative-depth variation. They provide evidence that the sequence is not
dominated by wholesale tracking drift.

Selected remote tracks:

`93, 157, 220, 264, 368, 492, 599`

Most selected remote tracks showed persistent, coordinated image-space motion
consistent with the remote rotating on the turntable.

Query `264` was a clear local failure, with unstable image-space behaviour and
substantially larger relative-depth variation than the other selected remote
tracks. It is retained in the review record rather than silently excluded.

## Relative-depth review

The full-frame raw relative-depth median changed systematically through the
sequence, indicating temporal drift in the relative-depth estimate.

No drift correction, detrending, smoothing, clipping, or per-frame depth
normalization was applied.

Despite this drift, the selected stationary references remained stable in
image-space and most selected remote tracks preserved coherent relative
structure. The remote and background remained meaningfully separated in the
raw relative-depth diagnostics.

The result is interpreted only as a camera-relative, depth-augmented image-space
representation. It is not metric 3D reconstruction, world-space geometry, or
physical spacetime measurement.

## Viewer review

The candidate was loaded in the WO-005 browser viewer as scene `grundig`.

A representative 4D inspection used:

- perspective projection with `d4 = 3`
- `XT` rotation approximately 44 degrees
- other 4D rotation angles at 0 degrees
- source-time slice half-width `delta = 0.12`
- source-time centres approximately `tau = -0.70`, `0.00`, and `+0.70`

The full candidate remained structurally coherent under the XT rotation rather
than collapsing into an unstructured point cloud.

The narrow source-time slices at early, middle, and late source times revealed
visibly different but organized cross-sections of the representation. The
change was interpretable as movement through different temporal regions of the
same constructed 4D object rather than arbitrary sparsification.

Local tracking and relative-depth failures remained visible and were not hidden
by the viewer.

## Decision

**WO-005 passes the real-video feasibility gate with documented limitations.**

The experiment demonstrates that this short monocular video can be transformed
reproducibly into an interpretable `(x, y, z, t)` representation in which:

- stationary scene references remain stable enough to provide a useful control;
- most selected object tracks preserve coherent motion;
- relative depth contributes useful structure despite measurable temporal drift;
- 4D rotations remain visually structured; and
- narrow source-time slices expose different organized temporal cross-sections.

This result establishes feasibility for the project. It does not establish
metric reconstruction accuracy or claim that the representation is physical
spacetime.
