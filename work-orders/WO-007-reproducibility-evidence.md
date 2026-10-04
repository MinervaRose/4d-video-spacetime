# WO-007 — Reproducibility and evidence package

## Status

Approved for implementation. This is the locked implementation and acceptance
contract. Record the outcome separately in this work order after execution;
approval here does not assert that a fresh run has passed.

## Purpose and scientific objective

Make the accepted WO-005 Grundig real-video experiment independently inspectable
and practically rerunnable from the canonical public repository. Preserve the
original WO-005 evidence exactly, and keep historical evidence separate from
future reproduction tooling. This work follows WO-005 and WO-006.

A third party should be able to identify the exact accepted-run evidence,
verify immutable inputs and historical evidence cryptographically, start a clean
Colab GPU run from a documented canonical project revision, rerun the same
TAPIR plus Video Depth Anything Small experiment through the unchanged 4D
transformation, compare it with the historical baseline, and make a human
scientific judgement about comparability.

The experiment remains a camera-relative, depth-augmented image-space
`(x, y, z, t)` construction. Do not strengthen its scientific claim, assume
deterministic GPU inference, or describe the result as metric 3D geometry.

## Recovered historical evidence

The local, untracked `recovered-evidence/wo-005/` directory contains recovery
inputs, not the permanent evidence package:

| Recovery input | SHA-256 |
| --- | --- |
| `wo_005_real_video_feasibility.ipynb` | `d0cba9885084b5df1f5a19025ab2619cba86516c57c50554d5bd67bf3ada819d` |
| `wo005-grundig-candidate.zip` | `30cb6fd2162b6b1244bdb831465a5e9d3782b763098e751d3ad2c59c12860dea` |

Do not edit either recovery input. Preserve and verify their exact bytes during
implementation. The recovered ZIP contains exactly these seven members:

| ZIP member | Verified SHA-256 |
| --- | --- |
| `checksums.sha256` | `18bfc466b69f49960f0caa037f24f2ee218ca219fae39de460e925fa58cca25d` |
| `scene.csv` | `170b51bba6bda3b7e4214c380823618440d229b92112ccdb326f7db4b721aa97` |
| `scene_metadata.json` | `3b08f98ab76a4c9daffde8e5eef811f49cfc81d3087db7e698db337d64fbe99a` |
| `diagnostics.json` | `d60352ef494cd91dd26795b331c358de637d764d6d4ad7270240faf73847c149` |
| `README.md` | `967a8ba6aba76f405421ca445a11cd80898f1c3297606904f581750582600cfd` |
| `scene.4dv` | `58726d939cccc471c9c35cc3c16d738460e14c903c1d93af67157ab8121cd532` |
| `source.webm` | `eeed18c4fc74520b7b54759edccfa340743b27aff49660895416d1f5b12ad64a` |

The archive manifest verifies successfully. Archived `scene.4dv` is
byte-identical to the reviewed viewer asset; archived `source.webm` is
byte-identical to the tracked canonical source. The archived LF
`scene_metadata.json` matches the reviewed metadata hash. Windows CRLF checkout
differences are line-ending and packaging effects, not scientific differences.
Use the archived bytes when asserting archival SHA-256 identity.

### Recorded historical execution

The recovered executed notebook records:

| Identity | Historical value |
| --- | --- |
| Project commit | `0b8c9f57d425075097ebb47c160b19fd331f2e8b` |
| Runtime | Google Colab GPU; Tesla T4; Python 3.13.15; PyTorch 2.11.0+cu130; OpenCV 4.14.0; NumPy 2.2.6 |
| TAPNet revision | `c2cbab81cc06092b5f05bfe2da7bfec54e2079c9` |
| TAPIR checkpoint SHA-256 | `628611c656b3bd65d4a70fbf5526b62afe82d1b085ce6044685287fb78509daa` |
| Video Depth Anything revision | `4f5ae23172ba60fd7bc11ef671cca678842c7072` |
| Video Depth Anything Small checkpoint revision | `256875362cff76724b920335dfb4b29dd611f66e` |
| Video Depth Anything Small checkpoint SHA-256 | `13379300b739e659f076a59d52e9801bd8d38c541a7e71f73bbca4dcfb013609` |

The run decoded 71 frames over source timestamps 0.042–2.961 s. It began with
651 queries, retained 369 tracks, and exported 22,408 samples. It recorded
15 invalid or outside track positions and zero missing or invalid
retained-track depth samples. Selected stationary track IDs are 21, 128, 233,
337, and 484. Selected remote track IDs are 93, 157, 220, 264, 368, 492,
and 599.

Preserve the observed relative-depth temporal drift and the clear local
failure at query 264. Apply no drift correction, smoothing, or interpolation
intended to hide failures.

## Locked artefact classes

### A. Historical execution evidence

Preserve the recovered executed WO-005 notebook byte-for-byte as an archival
record. Do not clean its outputs, rewrite cells, update paths, change its
candidate-time wording, or convert it into a reproduction notebook. Its
`candidate_pending_human_review` state is historically correct. The later
acceptance is separately documented in
[`HUMAN-REVIEW.md`](../examples/real/grundig/HUMAN-REVIEW.md).

### B. Historical reviewed result package

Preserve the original recovered ZIP intact and record its SHA-256. For direct
inspection, extract exact verified copies of only the previously missing
`scene.csv`, `diagnostics.json`, and `checksums.sha256`. Do not add redundant
extracted copies of `source.webm`, `scene.4dv`, `scene_metadata.json`, or the
archived `README.md` unless implementation review establishes a specific need.

The preferred permanent location is `examples/real/grundig/evidence/wo-005/`.
It should hold the original candidate ZIP, executed historical notebook, and
the three exact extracted evidence files. The recovery staging directory must
not become the permanent location.

### C. Future reproduction tooling

Create a separate clean-room notebook for reproduction. Leave the tracked
`notebooks/wo-005-real-video-feasibility.ipynb` as historical WO-005 development
material; do not overwrite or rename historical notebooks for reuse.

The new notebook must:

1. Obtain the canonical project repository at an explicitly documented
   revision or ref, and record the resolved full project commit SHA at runtime.
2. Verify the canonical Grundig source SHA-256 before inference.
3. Obtain the approved TAPNet and Video Depth Anything revisions and verify
   both checkpoint SHA-256 values before inference.
4. Fail visibly on any immutable-input mismatch and record environment and
   runtime versions.
5. Run the existing approved inference and project transformation unchanged.
6. Export a new candidate run to its own output directory without overwriting
   the historical baseline, while preserving observed failures.

Do not depend on the old private Git-bundle workflow. Do not claim Colab GPU
inference is bit-for-bit deterministic.

### Project revision policy

Avoid a self-referential commit pin. Support an explicit project revision or
ref and record its resolved full SHA. Record the exact public revision for the
final clean-room acceptance run only after implementation exists and the
repository passes the public-release gate. Never silently run arbitrary latest
code without recording the resolved revision.

## Comparison and evidence rules

Require exact equality and SHA-256 where bytes or immutable identities are
expected to be fixed: the canonical Grundig source, historical evidence ZIP,
historical extracted files, approved model checkpoints, pinned upstream Git
revisions, and any archival manifest claiming byte identity. The reviewed
historical `scene.4dv` SHA identifies the reviewed result; it is not an
automatic acceptance hash for fresh GPU inference.

Inspect and report the following for each fresh candidate and its comparison
with the historical baseline:

- asset format and version; header and record validity; finite coordinates;
  ordering and field flags; frame-index validity; normalized time bounds;
- decoded source frame count and timestamp sequence;
- initial query count; retained track count and membership; retained-track
  lengths; record and sample counts; missing and occluded counts;
- coordinate ranges; selected stationary and remote track behaviour;
  query 264 behaviour; raw relative-depth ranges and trends; temporal depth
  drift; and conspicuous new failures.

Where records match by `(frame_index, track_id)`, report useful numerical
differences, including overlap and coordinate-error summaries. Make
differences explicit. Do not invent fixed numerical pass thresholds from a
single historical run. Justify any future tolerance promoted to an acceptance
criterion with repeated-run evidence.

### Focused comparison tool

Add one small comparison tool that reuses existing project asset readers and
validation where possible. It must verify historical archive and member
identities and immutable inputs, inspect a candidate run, compare its structure
and statistics with the historical baseline, and emit a compact inspectable
machine-readable and/or human-readable report. It must not invoke GPU
inference or declare scientific success solely from numerical similarity. A
focused deterministic test may cover its comparison and report logic. Do not
create a benchmarking framework.

## Byte preservation and documentation

Add only narrow `.gitattributes` rules needed to keep archival evidence bytes
free of automatic line-ending transformations. Historical text, JSON, CSV,
and checksum evidence with asserted SHA-256 values must retain the exact
archived bytes. Do not broadly disable repository text normalization.

Provide a concise Grundig reproduction and evidence guide covering the
historical evidence map and provenance; all historical hashes; the distinction
between candidate-time execution and later human acceptance; clean Colab
steps and expected GPU/runtime needs; immutable verification; output
inventory; comparison procedure and interpretation; and known depth drift and
query-264 limitation. Update only the minimum root, notebook, and Grundig
documentation needed for discovery.

## Public-release and human-review gates

The repository need not be public during implementation. Before the final
clean-room acceptance run, perform a narrow public-release readiness review:
check for credentials, secrets, private paths, and unintended exposed files;
verify licensing and Grundig attribution; and obtain the human gate before
making the repository public. Run the final reproduction from the genuinely
public repository. Public release is part of final reproducibility validation.

A completed fresh run is not automatically accepted. A human reviewer must
inspect stationary-reference stability, remote-motion coherence, query 264
and other conspicuous failures, relative-depth temporal drift, source
correspondence, 4D viewer interpretation, and whether observed differences
remain scientifically consistent with the historical experiment. Record one
of: **comparable**, **comparable with documented differences**, or **not
comparable**. Do not rewrite or replace the WO-005 acceptance decision.

## Implementation boundary

Expected permanent changes are limited to:

- `examples/real/grundig/evidence/wo-005/` archival evidence;
- one new clean-room reproduction notebook;
- one focused comparison tool and one focused comparison test;
- narrow `.gitattributes` additions;
- concise Grundig reproduction and evidence documentation;
- minimal root and notebooks README discovery updates; and
- the WO-007 result record after execution.

Choose the new notebook and tool paths to follow repository conventions. Do
not introduce a new subsystem. No viewer modification is expected.

WO-007 excludes another video source, multiple-source evaluation, another
tracker or depth model, model training or fine-tuning, changes to TAPIR or
Video Depth Anything inference semantics, ROI/grid changes to improve the
result, changes to 4D mathematics or coordinate conventions, metric 3D
reconstruction, camera calibration, depth detrending, smoothing,
failure-hiding interpolation, viewer redesign or features, broad benchmarking,
Docker, CI infrastructure, unrelated performance optimisation, a Zenodo
deposit, methods-paper writing, and broad publication packaging.

## Validation

Implementation validation must include, as applicable:

- SHA-256 of the historical executed notebook and original ZIP;
- SHA-256 of every ZIP member, checksum-manifest verification, and exact
  SHA-256 of each extracted archival evidence file;
- canonical source and reviewed viewer `scene.4dv` SHA-256;
- explicit handling of LF archival identity versus CRLF checkout effects;
- existing Python deterministic tests and focused new comparison tests;
- existing viewer tests if viewer files are touched unexpectedly; and
- `git diff --check`.

## Acceptance criteria

WO-007 passes only when:

1. The historical executed notebook is unchanged and its SHA-256 is documented.
2. The original candidate ZIP is unchanged and its SHA-256 is documented.
3. Every preserved or extracted historical evidence file matches its
   recovered SHA-256.
4. Later human acceptance remains distinct from the candidate-time record.
5. The clean-room notebook has no dependency on the private Git-bundle workflow.
6. Immutable source and checkpoint identities are verified before inference.
7. The clean-room run records its resolved project revision and runtime.
8. A candidate run is produced from the genuinely public repository.
9. The comparison tool produces an inspectable historical-baseline comparison.
10. No unsupported bit-for-bit fresh-inference claim is made.
11. Known failure and depth-drift evidence remains visible.
12. Deterministic tests pass.
13. A human reviewer completes the scientific comparability gate.
14. No mathematics, reconstruction semantics, or viewer behaviour is altered
    to obtain a better result.

If any condition cannot be met, record the reproducibility limitation instead
of weakening these criteria.

## Implementation sequence

1. Preserve historical evidence.
2. Add byte-preservation rules.
3. Add the clean-room notebook.
4. Add comparison tooling and tests.
5. Add concise documentation.
6. Perform local validation.
7. Perform the public-release readiness review.
8. Make the repository public after the human gate.
9. Run clean-room reproduction from the public repository.
10. Compare the runs and perform human review.
11. Record the WO-007 result.
